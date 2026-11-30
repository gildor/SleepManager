# SleepManager

SleepManager helps Android handhelds, phones and tablets use less battery while they sleep.

It can temporarily turn off Wi-Fi, Bluetooth and supported background services when the screen turns off, then restore only what it changed when the device wakes. It also includes sleep battery statistics, sync automation and extra features for compatible Android clamshell devices.

**No root, Shizuku or ADB is required for normal use.**

<p align="center">
  <a href="https://github.com/Baggio94/SleepManager/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/Baggio94/SleepManager?style=for-the-badge&amp;label=Stars&amp;labelColor=1A1B20&amp;color=2A4174" height="26"></a>
  <a href="https://github.com/Baggio94/SleepManager/releases"><img alt="Downloads of SleepManager APK across all releases" src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FBaggio94%2FSleepManager%2Fmain%2F.github%2Fbadges%2Fapk-downloads.json&amp;style=for-the-badge&amp;label=DOWNLOADS&amp;labelColor=1A1B20&amp;cacheSeconds=300&amp;v=40391" height="26"></a>
  <a href="https://baggio94.github.io/SleepManager/"><img alt="SleepManager website" src="https://img.shields.io/badge/Website-SleepManager-2A4174?style=for-the-badge&amp;labelColor=1A1B20" height="26"></a>
  <a href="LICENSE"><img alt="GPL-3.0 license" src="https://img.shields.io/badge/License-GPL--3.0-2A4174?style=for-the-badge&amp;labelColor=1A1B20" height="26"></a>
</p>

## Main Features

- Turn **Wi-Fi** and **Bluetooth** off during sleep and restore them safely on wake.
- Enable **Android Battery Saver** during sleep on supported devices and restore its previous state on wake.
- Manage **Syncthing-Fork, BasicSync, RAOfflineProxy, Tailscale, JamesDSP and Key Mapper 4.7+** during sleep and wake.
- Run optional syncs **before sleep, after wake or periodically while sleeping** with supported providers.
- Track sleep battery drain, measured mAh use, deep sleep, drain rate and standby estimates.
- Protect compatible **clamshell handhelds** from closed-lid false wakes.
- Add clamshell-specific **lid, dock, power-button and Charging Separation** behavior on supported devices.
- Use optional **grace periods, custom delays, battery, charging, Battery Saver and schedule conditions** to control when sleep actions run.
- Keep a detailed **Activity log** and generate copyable diagnostics for troubleshooting.
- Keep the **Home screen responsive** with lightweight background live-status checks that refresh only changed sections.
- Check, download, verify and install stable **SleepManager and Helper updates** directly from the app.

SleepManager is designed mainly for Android gaming handhelds such as **AYN**, **Retroid**, **ANBERNIC**, **AYANEO** and **KONKR** devices, but it also works on regular Android phones and tablets.

## Quick Start

1. Install the latest **SleepManager APK** from [Releases](https://github.com/Baggio94/SleepManager/releases).
2. Open SleepManager and choose what you want it to manage.
3. If needed, SleepManager will guide you through installing and setting up the **Compatibility Helper**.
4. Enable **SleepManager**, then tap **Finish setup**.

SleepManager always tries to **restore only what it changed**. For example, if Wi-Fi was already off before sleep, it stays off after wake.

Recent compatible **AYN and Retroid** handhelds can control Wi-Fi and Bluetooth directly and do **not** require the Helper. Other devices use the Compatibility Helper for radio control.

Depending on the features you use, Android may ask for additional permissions. See [Permissions](#permissions) for details.

> [!WARNING]
> **AYANEO / KONKR devices — disable DuraSpeed.**
>
> On devices with **DuraSpeed**, turn it **OFF** in Android Settings. DuraSpeed may restrict SleepManager, its Compatibility Helper and sync integrations in the background, preventing Wi-Fi/Bluetooth restoration after long standby.
>
> **Battery usage → Unrestricted is not enough:** DuraSpeed must be disabled separately. This resolved overnight restoration failures on a KONKR Pocket Advance.

> **Note:** The Helper has no launcher icon or separate interface.

## System Controls

SleepManager can manage several Android system features during sleep.

- **Wi-Fi** — turns Wi-Fi off during sleep and restores it on wake only if SleepManager changed it. SleepManager uses direct radio control automatically on supported recent AYN and Retroid devices; other devices use the Compatibility Helper.
- **Bluetooth** — uses the same state-aware behavior as Wi-Fi and the same automatic direct-control / Compatibility Helper fallback.
- **Battery Saver** — enables Android Battery Saver during sleep on supported devices and restores the previous state on wake.

SleepManager tracks ownership of these changes so it does not overwrite a state that was already set by the user before sleep.

## Sleep Behavior

SleepManager can delay sleep actions after the screen turns off, which helps avoid unnecessary state changes during very short screen-off periods.

- **Grace Period** — choose Immediate, 5 s, 10 s or Custom on Home before SleepManager starts configured sleep actions.
- **Custom** — choose 1, 2, 3, 5, 10, 15 or 30 minutes, or 1 hour, in the Home Grace Period dialog.

If the device wakes before the delay finishes, the pending sleep actions are cancelled.

## Clamshell Options

On compatible clamshell handhelds, SleepManager can use the device lid sensor to add extra sleep and dock behavior.

- **Closed-Lid Protection** — if the device wakes while the lid is still closed, SleepManager returns it to sleep instead of running the normal wake sequence. An active external display is treated as intentional docked use.
- **Sleep When External Display Disconnects** — with the lid closed, put the device to sleep when an external display is disconnected.
- **Power Button Sleeps With Lid Closed** — when the device is awake with the lid closed, pressing Power puts it back to sleep, including while docked or after disconnecting an external display.
- **Disable Charging Separation With Lid Closed** — on supported devices, temporarily disables Charging Separation while the lid is closed so the battery can charge normally, then restores the previous setting when appropriate.

These options are shown only when SleepManager detects the required hardware support.

Compatible clamshell devices may include handhelds such as **AYN Thor**, **Retroid Pocket Duo** and **Retroid Pocket Flip** when they expose a supported lid sensor and the required system controls.

## App Integrations

SleepManager can temporarily control supported background apps during sleep and restore them on wake.

### Syncthing-Fork

SleepManager can stop Syncthing-Fork before sleep and send **FOLLOW** on wake so Syncthing-Fork can resume according to its own run conditions.

In Syncthing-Fork, enable:

**Settings → Behaviour → Service Control by Broadcast**

Then enable **Syncthing-Fork** in SleepManager.

### BasicSync

SleepManager can stop BasicSync during sleep and restore its previous mode on wake.

In BasicSync, enable:

**Allow remote control**

- **BasicSync 3.18+** supports state-aware sleep/wake control.
- **BasicSync 3.19+** also supports completion-aware advanced sync features.

See [Advanced Sync Behavior](#advanced-sync-behavior) for the additional sync modes.

### RAOfflineProxy

SleepManager can automatically stop **RAOfflineProxy** during sleep and restore it on wake. If RAOfflineProxy is still caching, waiting for its next cache window or has pending RetroAchievements awards to process, SleepManager keeps the proxy and Wi-Fi available until it is safe to stop them.

For reliable background restart on Android 12+, set RAOfflineProxy **Battery usage** to **Unrestricted**:

**Settings → Apps → RAOfflineProxy → Battery usage → Unrestricted**

RAOfflineProxy **v2.0.0-alpha1 or newer** exposing Automation API v1, v2 or v3 is supported by SleepManager 0.8.1.

### Tailscale

SleepManager can disconnect Tailscale during sleep and reconnect it on wake only when SleepManager performed the disconnect.

Install and sign in to the official **Tailscale Android app**, then enable **Tailscale** in SleepManager.

### JamesDSP

SleepManager can turn supported JamesDSP builds **OFF during sleep** and **ON again on wake**.

Supported apps include **JamesDSP Manager** and **RootlessJamesDSP**.

Unlike the other state-aware integrations, JamesDSP does not currently expose a reliable power-state query, so SleepManager uses explicit OFF/ON control when this integration is enabled.

### Key Mapper

With **Key Mapper 4.7.0 or newer**, SleepManager can pause active key mappings during sleep and resume them on wake.

- Install or update Key Mapper, then enable **Key Mapper** under **App Integrations** in SleepManager. The integration is **off by default**.
- SleepManager uses Key Mapper's mapping-state broadcasts to check whether mappings are **Running** or **Paused** before taking action.
- If mappings were already paused manually, SleepManager leaves them paused, including after wake.
- If the current mapping state has not yet been reported, SleepManager makes **no automatic pause request**. Open Key Mapper to let it announce its state before testing.
- SleepManager pauses/resumes mappings through Key Mapper's supported interface. It does **not** disable Key Mapper's accessibility service, stop its process or remove mappings.

Only Key Mapper **4.7.0+** exposes the state API needed for this integration. Older versions are not compatible.

## Advanced Sync Behavior

SleepManager can automate synchronization around sleep and wake transitions with supported completion-aware sync providers.

- **Periodic Sync While Sleeping** — while the device remains asleep, SleepManager can run a sync every 24 hours, wait for it to complete, then stop the sync app and restore the previous sleep state.
- **Sync Then Stop on Sleep & Wake** — runs a sync before sleep and again after wake. Once each sync completes, SleepManager stops the sync app to reduce unnecessary background activity. For example, when the device wakes, SleepManager starts the sync client, syncs your latest saves and states, waits for completion, then stops the client again to save battery while you play. When you're done playing and put the device back to sleep, SleepManager starts the client again, syncs the changes from your gaming session, waits for completion, stops the client, and then runs your configured sleep automation cycle.

These features currently require **BasicSync 3.19+** with **Allow remote control** enabled.

**Syncthing-Fork** continues to support normal STOP/FOLLOW sleep and wake control. Completion-aware Advanced Sync support for Syncthing-Fork is currently **pending / in progress**.

## Advanced Sleep Conditions

SleepManager can apply additional conditions before running the configured sleep actions.

All enabled conditions use **AND logic**: every enabled condition must be true for the sleep automation to run.

- **Grace Period Custom** — configure a longer Home delay before sleep actions start (1, 2, 3, 5, 10, 15, 30 minutes or 1 hour).
- **Battery Level** — run sleep actions only when the battery is below the selected threshold.
- **Not Charging** — run sleep actions only when the device is unplugged.
- **Battery Saver** — run sleep actions only when Android Battery Saver is ON or OFF, or ignore its state.
- **Schedule** — restrict sleep actions to a selected time window.

If one enabled condition is not met, SleepManager skips the sleep actions for that sleep cycle.

## Battery Stats

SleepManager tracks battery behavior during sleep sessions and provides both recent and long-term standby information.

- **Last Sleep** — shows the battery change during the most recent sleep session, along with its duration and drain rate.
- **Measured mAh** — when Android exposes charge-counter data, SleepManager can estimate the actual amount of battery used during sleep.
- **Battery Health** — compares reported full-charge capacity with battery design capacity when Android exposes trustworthy values; suspect readings are shown as unavailable rather than as a misleading percentage.
- **Deep Sleep** — shows how much of the sleep session the device spent in deep sleep.
- **7-Day Average** — calculates the average sleep drain rate from eligible recent sleep sessions.
- **Estimated Standby** — estimates how long the device could remain in standby based on the measured average drain.
- **Best / Worst Drain** — shows the best and worst measured standby drain rates from eligible sessions.

Short sleep sessions still appear in **Last Sleep**, but only non-charging sleep sessions of at least **3 hours** are used for long-term averages and standby estimates.

When more precise battery data is available, SleepManager uses it automatically.

## Activity and Diagnostics

The **Activity** page shows recent SleepManager actions with timestamps, making it easier to see what happened during sleep and wake transitions.

Optional **Advanced diagnostics** adds deeper multi-cycle troubleshooting while keeping normal operation lightweight. When enabled, SleepManager can retain per-cycle system and memory snapshots, false-wake counts, sleep/wake timings and Android process-exit information when available.

Use **Copy log** to generate a detailed diagnostic report that includes:

- SleepManager version, enabled state and service status
- Device model, Android version and supported hardware capabilities
- Enabled system controls, clamshell options and app integrations
- Current Wi-Fi, Bluetooth, Battery Saver and integration states
- Active sleep/wake transaction and pending restore information
- Multi-cycle sleep/wake history and false-wake information
- System and memory snapshots captured for diagnostic cycles
- BasicSync runtime state and sync counters when available
- Key Mapper integration setting, observed mapping state and owned restoration status when available
- RAOfflineProxy runtime, queue, pending-award and restore state when available
- Recent SleepManager activity
- Recent Android process-exit information on Android 11+ when available

The diagnostic report is designed to make troubleshooting and bug reports easier without requiring ADB.

## Read-only Status API

Starting in SleepManager 0.7.3, launchers can read the user's enabled setting and the foreground service lifecycle using `content://com.med.sleepmanager.status`. This is a versioned, read-only API, without control commands or private diagnostics. See [Status API v1](docs/status-api.md).

## Updates

SleepManager includes a built-in updater for both the main app and the optional Helper.

- **Automatic Checks** — when enabled, SleepManager checks for new stable releases when you open the app and periodically in the background.
- **Manual Checks** — use **About → Updates → Check for updates** at any time.
- **Main and Helper Updates** — SleepManager tracks the main app and Compatibility Helper independently. On devices with direct radio control, Helper installation and update prompts are not shown because the Helper is not needed.
- **Update Notifications** — SleepManager can notify you when a new stable version is available.
- **Release Notes** — available directly from the update section before installing a new version.
- **Secure Installation** — downloaded APKs are verified before Android's installer opens, including the SHA-256 digest, package identity, version information and SleepManager signing certificate.

Official releases keep the same package IDs and signing identity, so normal updates preserve your settings.

## Permissions

SleepManager requests only the permissions needed for the features you choose to use.

- **Notifications** — used for SleepManager's foreground-service and update notifications. On Android 13+, Android may ask you to allow notifications.
- **Install Unknown Apps** — required only when installing SleepManager or Helper updates directly from inside the app. SleepManager verifies downloaded update packages before opening Android's installer.
- **Exact Alarms** — required when using a **Custom Delay** so SleepManager can apply the configured delay reliably while the device is sleeping.
- **Device Admin** — required only for **Closed-Lid Protection**. It allows SleepManager to immediately return a compatible clamshell device to sleep after an accidental closed-lid wake.

SleepManager also checks Android's **Battery Optimization** and **Unused App Restrictions** under **About → Background Reliability**. These are not required for every device, but restrictive Android background settings can prevent SleepManager from running reliably during long sleep periods.

On devices that need it, the **SleepManager Compatibility Helper** handles Wi-Fi and Bluetooth control. Grant its battery-optimization exemption when requested. If SleepManager reports that Wi-Fi control access is required, enable **Settings → Apps → Special app access → Wi-Fi control → SleepManager Helper**. The Helper has no launcher icon or separate interface and communicates only with the signed SleepManager app.

## Compatibility

- Android **9 / API 28 or newer**
- Recent compatible **AYN and Retroid** devices use direct Wi-Fi/Bluetooth control automatically and do **not** require the Helper
- Other devices use the **SleepManager Compatibility Helper** for Wi-Fi and Bluetooth control
- RAOfflineProxy **v2.0.0-alpha1 or newer** for SleepManager integration
- Key Mapper **4.7.0 or newer** for optional state-aware mapping pause/resume
- Main package: `com.med.sleepmanager`
- Helper package: `com.med.sleepmanager.helper`
- Clamshell-specific controls appear only when a compatible lid sensor and the required hardware support are detected

## Troubleshooting

### Wi-Fi or Bluetooth Does Not Change

On **AYANEO / KONKR devices that have DuraSpeed**, switch **DuraSpeed OFF** in Android Settings first. DuraSpeed may interfere with background sleep/wake restoration even when the app's Android battery setting says **Unrestricted**.

SleepManager uses direct radio control automatically on supported recent AYN and Retroid devices.

If your device requires the **Compatibility Helper**, make sure it is installed, up to date and exempt from battery optimization. If SleepManager reports that Wi-Fi control access is required, enable **Settings → Apps → Special app access → Wi-Fi control → SleepManager Helper**.

Then check **Activity** for the latest sleep/wake actions and use **Copy log** if you need more details.

### Syncthing-Fork Does Not Stop or Resume

Make sure this option is enabled in Syncthing-Fork:

**Settings → Behaviour → Service Control by Broadcast**

Then confirm **Syncthing-Fork** is enabled in SleepManager.

### BasicSync Does Not Respond

Make sure **Allow remote control** is enabled in BasicSync.

For state-aware sleep/wake control, use **BasicSync 3.18+**. Advanced completion-aware sync features require **BasicSync 3.19+**.

### RAOfflineProxy Does Not Start on Wake

Confirm that RAOfflineProxy **v2.0.0-alpha1 or newer** is installed and that its Android battery usage is set to **Unrestricted** under **Settings → Apps → RAOfflineProxy → App battery usage**.

If SleepManager shows **Control permission missing**, install/update RAOfflineProxy first and then reinstall/update SleepManager so Android can grant RAOfflineProxy's control permission.

Use **Activity → Copy log** to check the proxy state, queue state, pending ownership and any background-start error.

### Tailscale Does Not Reconnect

Open the official Tailscale Android app and confirm that you are signed in and that Tailscale can connect normally.

SleepManager reconnects Tailscale only when it performed the sleep disconnect.

### JamesDSP Does Not Switch State

Make sure a supported **JamesDSP Manager** or **RootlessJamesDSP** build is installed and that the JamesDSP integration is enabled in SleepManager.

### Key Mapper Does Not Pause or Resume Mappings

Confirm that **Key Mapper 4.7.0+** is installed, its accessibility service is enabled, and the **Key Mapper** switch is enabled under SleepManager's App Integrations.

Open Key Mapper once if SleepManager shows the mapping state as **Unknown**. SleepManager deliberately avoids pausing mappings until Key Mapper has reported their state. Look for **Key Mapper pause requested** and **Key Mapper state restored** events in SleepManager's Activity log. These messages confirm the commands were requested; check Key Mapper's own **Running / Paused** status to verify that they took effect.

### Closed-Lid Protection Does Not Work

Make sure SleepManager detects a compatible lid sensor and that **Closed-Lid Protection** is enabled.

If Android asks for **Device Admin** permission, it must be granted for SleepManager to return the device to sleep after a closed-lid false wake.

### Custom Delay Does Not Trigger Correctly

Make sure Android has granted the required **Exact Alarm** permission.

### SleepManager Unexpectedly Stops or Does Not Run Reliably in the Background

Open:

**About → Background Reliability**

Check **Battery Optimization** and **Unused App Restrictions**.

On Android 11+, you can also use **Activity → Copy log** to include recent Android process-exit information when available.

### Still Having an Issue?

Use **Activity → Copy log**, then open a GitHub issue and include:

- your device model
- Android version
- SleepManager version
- Helper version, if installed
- the features and integrations you are using
- steps to reproduce the issue
- the copied diagnostics

[Open a GitHub issue](https://github.com/Baggio94/SleepManager/issues)

## Build from Source

Requirements:

- JDK 17+
- Android SDK 36
- Android build-tools 36.0.0

On macOS:

```bash
chmod +x bootstrap_and_build.sh
./bootstrap_and_build.sh
```

Generated debug APKs:

```text
app/build/outputs/apk/debug/app-debug.apk
helper/build/outputs/apk/debug/helper-debug.apk
```

## More Information

- [Latest Release](https://github.com/Baggio94/SleepManager/releases/latest)
- [RELEASE_NOTES.md](RELEASE_NOTES.md) — what's new in the current release
- [CHANGELOG.md](CHANGELOG.md) — full version history

## License

SleepManager is licensed under the **GNU General Public License v3.0** (GPL-3.0-only).

See the [LICENSE](LICENSE) file for the full license text.
