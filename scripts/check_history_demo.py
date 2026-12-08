"""Native emulator smoke check: separate install, offline UI, no automation/history writes."""

import json
import os
import re
import shutil
import struct
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "build/history-demo-smoke"
PACKAGE = "com.med.sleepmanager.history"
ACTIVITY = PACKAGE + "/com.med.sleepmanager.history.HistoryDemoActivity"


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    sdk = os.environ.get("ANDROID_HOME", "")
    executable = shutil.which("adb") or str(Path(sdk) / "platform-tools/adb")
    serial = os.environ.get("ADB_SERIAL") or os.environ.get("ANDROID_SERIAL")
    if not serial:
        raise SystemExit("Set ADB_SERIAL to the explicit test device.")
    command = [executable, "-s", serial]

    def adb(*arguments, check=True):
        return subprocess.run(command + list(arguments), capture_output=True, text=True, check=check, timeout=40)

    def status():
        output = adb("shell", "content", "call", "--uri", "content://" + PACKAGE + ".status", "--method", "status").stdout
        return json.loads(re.search(r"status=(\{.*?\})", output).group(1))

    def hierarchy():
        adb("shell", "uiautomator", "dump", "/sdcard/history-demo-smoke.xml")
        xml = adb("exec-out", "cat", "/sdcard/history-demo-smoke.xml").stdout
        (OUTPUT / "screen.xml").write_text(xml)
        return ET.fromstring(xml)

    def text(tree):
        return " ".join((node.get("text", "") + " " + node.get("content-desc", "")) for node in tree.iter("node"))

    def tap(label):
        matches = [node for node in hierarchy().iter("node")
                   if node.get("text") == label or node.get("content-desc") == label]
        # WebView exposes <select> by its label, alongside a non-clickable label node.
        for node in sorted(matches, key=lambda node: node.get("clickable") != "true"):
            bounds = [int(value) for value in re.findall(r"\d+", node.get("bounds", ""))]
            if len(bounds) == 4 and bounds[2] > bounds[0] and bounds[3] > bounds[1]:
                adb("shell", "input", "tap", str((bounds[0] + bounds[2]) // 2), str((bounds[1] + bounds[3]) // 2))
                return
        raise AssertionError("Demo button not accessible: " + label)

    original = adb("shell", "pm", "path", "com.med.sleepmanager").stdout.strip()
    assert original.startswith("package:"), "Install the canonical app before the coexistence check."
    helper = adb("shell", "pm", "path", "com.med.sleepmanager.helper", check=False).stdout.strip()
    adb("install", "-r", "-t", str(ROOT / "app/build/outputs/apk/history/app-history.apk"))
    launcher = adb("shell", "cmd", "package", "resolve-activity", "--brief", "-a", "android.intent.action.MAIN", "-c", "android.intent.category.LAUNCHER", PACKAGE).stdout
    assert "HistoryDemoActivity" in launcher, launcher
    adb("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    adb("shell", "wm", "dismiss-keyguard")
    launch = adb("shell", "am", "start", "-W", "-n", ACTIVITY)
    (OUTPUT / "launch.txt").write_text(launch.stdout + launch.stderr)
    assert "Status: ok" in launch.stdout, launch.stdout + launch.stderr
    deadline = time.monotonic() + 35
    while True:
        tree = hierarchy()
        if "simulated data" in text(tree).lower():
            break
        assert time.monotonic() < deadline, "Bundled demo did not render."
        time.sleep(0.4)
    assert "Battery history" in text(tree)
    assert "4h 12m" in text(tree)
    screenshot = subprocess.run(command + ["exec-out", "screencap", "-p"], capture_output=True, check=True, timeout=15).stdout
    (OUTPUT / "demo-phone.png").write_bytes(screenshot)
    tap("Choose time range")
    tap("Range")
    tap("Last 7 days")
    tap("Apply range")
    assert "28h 33m" in text(hierarchy())
    tap("Reset demo")
    assert "4h 12m" in text(hierarchy())
    # Verify that the new permanent tracks survive Activity recreation in landscape.
    try:
        adb("shell", "wm", "user-rotation", "lock", "1")
        tree = hierarchy()
        screenshot = subprocess.run(command + ["exec-out", "screencap", "-p"], capture_output=True, check=True, timeout=15).stdout
        (OUTPUT / "demo-landscape.png").write_bytes(screenshot)
        assert tree.get("rotation") == "1", "Device did not rotate to landscape."
        assert screenshot.startswith(b"\x89PNG\r\n\x1a\n"), "Expected a PNG screenshot."
        width, height = struct.unpack(">II", screenshot[16:24])
        assert width > height, "Landscape screenshot is still portrait."
        assert "Battery history" in text(tree)
        # Android groups the visual legend under its aria-label; the chart's
        # accessible description carries the actual color/state meanings.
        assert "Green means awake, blue means standby" in text(tree)
    finally:
        adb("shell", "wm", "user-rotation", "free", check=False)
    current = status()
    assert current["enabled"] is False and current["serviceRunning"] is False, current
    adb("shell", "run-as", PACKAGE, "id")
    assert adb("shell", "run-as", PACKAGE, "test", "-e", "databases/behavior_history.db", check=False).returncode == 1
    assert adb("shell", "pm", "path", "com.med.sleepmanager").stdout.strip() == original
    assert adb("shell", "pm", "path", "com.med.sleepmanager.helper", check=False).stdout.strip() == helper
    (OUTPUT / "results.json").write_text(json.dumps({"demo_rendered": True, "range_picker_and_reset": True, "landscape_recreation": True, "status": current, "canonical_packages_preserved": True, "sample_history_database_created": False}, indent=2))
    print("PASS: demo launcher, week/reset, coexistence, no automation and no sample history database")


def capture_failure():
    """Keep evidence even if the app crashes before its accessibility tree appears."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    executable = shutil.which("adb") or str(Path(os.environ.get("ANDROID_HOME", "")) / "platform-tools/adb")
    serial = os.environ.get("ADB_SERIAL") or os.environ.get("ANDROID_SERIAL")
    if not serial:
        return
    command = [executable, "-s", serial]
    for filename, arguments in [
        ("failure-crash.txt", ["logcat", "-b", "crash", "-d"]),
        ("failure-logcat.txt", ["logcat", "-d", "-t", "1500"]),
        ("failure-exit-info.txt", ["shell", "dumpsys", "activity", "exit-info", PACKAGE]),
        ("failure-activities.txt", ["shell", "dumpsys", "activity", "activities"]),
        ("failure-windows.txt", ["shell", "dumpsys", "window", "windows"]),
    ]:
        try:
            result = subprocess.run(command + arguments, capture_output=True, text=True, timeout=15)
            (OUTPUT / filename).write_text(result.stdout + result.stderr)
            if filename in ("failure-crash.txt", "failure-logcat.txt"):
                lines = result.stdout.splitlines()
                for index, line in enumerate(lines):
                    if "FATAL EXCEPTION" in line:
                        print("\n".join(lines[index:index + 24]), flush=True)
        except (OSError, subprocess.TimeoutExpired) as error:
            print("Diagnostic capture failed:", filename, type(error).__name__, flush=True)
    try:
        result = subprocess.run(command + ["exec-out", "screencap", "-p"], capture_output=True, check=True, timeout=15)
        (OUTPUT / "failure-screen.png").write_bytes(result.stdout)
    except (OSError, subprocess.SubprocessError) as error:
        print("Screenshot capture failed:", type(error).__name__, flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        capture_failure()
        raise
