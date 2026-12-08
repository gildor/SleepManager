# Behavior and battery history

The production contribution adds recording and session reconstruction. It does not
change the production UI, foreground UI refresh, sleep/wake policy, Helper protocol
or existing battery averages. The branch includes upstream 0.8.1 and its background
Home refresh. The separate history test APK also includes an offline dashboard demo;
connecting a production dashboard to recorded data remains a later step.

## Upstream integration and test installs

Updated against upstream `main` at `8547469` on 30 November 2026, including the
0.8.0 Home refresh and Key Mapper integration, and 0.8.1 RAOfflineProxy API v3
support. History hooks still follow the service's accepted/protected wake decisions
and remain independent of the foreground Home refresh. This branch does not yet
add a history viewer or charts.

The official signing identity is unchanged. Test builds use the repository's
emulator test key (`.github/emulator-test-signing.jks.b64`), matching the November
history test build. Keep that key consistent for the app, Helper and instrumentation
APK. A 0.8.1 test build can update the earlier 0.7.3 history test build while retaining
local settings and history; it cannot update an official release signed with the
maintainer's key. Uninstalling the app removes its local settings and history.

### Separate device test copy

`gradle :app:assembleHistory` builds `com.med.sleepmanager.history`, labelled
**SleepManager History**. It can coexist with the official app and has its own
data, FileProvider, status provider and signature permission. The normal debug
and release identities are unchanged. Use the same test signing configuration as
above for repeatable updates to this copy.

The history copy does not use the official Compatibility Helper or automatically
check for official-package updates. On a supported Thor it can use the direct
radio backend when testing automation. A fresh install leaves setup and automation
disabled; do not run two copies managing the same controls at once. Installing the
preview does not migrate settings or enable automation. Its launcher opens a demo
dashboard immediately, with no setup or permissions required.

### Offline dashboard demo

The history-only `HistoryDemoActivity` displays the bundled HTML/SVG interaction
prototype from `app/src/history/assets/history-demo.html`. It includes a sample week,
a two-minute opening, longer usage, overnight standby, suppressed wakes, docked
charging with a closed lid and a tracking gap on the third day. Each day has distinct
usage timings, durations, battery load, power and dock schedules. A direct range
selector offers the last 24 hours or seven days and applies immediately. No wrapper
dialog, custom date fields or confirmation step is needed for the seven-day fixture.
Chart selection, adjacent period navigation, zoom, keyboard navigation and reset
are interactive.

The landscape layout keeps the trend compact: a solid battery line, three percentage
guides, an explicitly labelled green Awake / blue Standby track, and permanent Power,
Dock and Lid open tracks. There are no layer toggles, day-button rows or named
usage categories. Previous, Zoom and Next share one compact control group. Selected
period details show duration, one start → end battery readout and power/dock/lid
context directly. There is no duplicate battery-used amount or percentage-point label;
the demo has no expandable statistics, rate or mAh estimates.

The visible demo badge, notes and session details identify all measurements as
simulated. The screen never reads recorded history, imported diagnostic fixtures or
live battery state, and never writes sample observations into the history database.
The WebView loads only bundled content; network, file/content access, navigation
and JavaScript-to-native bridges are unavailable. No service or automation is started.
The original setup Activity remains in the test APK but is not its launcher. Normal
debug and release launchers remain unchanged.

#### Demo screenshots

The separate history preview uses bundled simulated data. These captures render
that same bundled UI at a 760-pixel landscape width, matching the compact Thor layout.

**24-hour overview:** battery trend aligned with awake/standby, power, dock and lid;
the selected period shows its duration and start/end battery readings.

![24-hour battery and activity demo with permanent power, dock and lid tracks](images/behavior-history-demo/24-hours.png)

**Seven-day overview:** varied usage and charging patterns, with a hatched recording gap.

![Seven-day demo showing varied usage, charging and a recording gap](images/behavior-history-demo/7-days.png)

**Short opening, zoomed:** a two-minute wake remains distinct from the surrounding standby.

![Zoomed two-minute opening between standby periods](images/behavior-history-demo/short-opening-zoom.png)

Optional browser checks require Playwright and its Chromium installation:

```sh
python3 scripts/check_history_demo_browser.py \
  --html app/src/history/assets/history-demo.html --output build/history-demo-browser
```

The emulator workflow also installs the history APK alongside the canonical app,
checks the demo launcher and accessible UI, uses the range picker, rotates to landscape
and resets,
then verifies automation stays disabled and no history database was created:

```sh
gradle :app:assembleHistory
ADB_SERIAL=emulator-5554 python3 scripts/check_history_demo.py
```

That smoke check expects a fresh preview and an already installed canonical app;
it preserves both canonical packages and does not clear existing app data.

### Optional official-data fixture

The official release disables Android backups and is not debuggable, so ordinary
ADB access cannot copy its private preferences or database. Its **Activity → Copy
log** report can still provide a real, read-only fixture for tests. After copying
the report, open the importer included only in the history variant:

```sh
adb shell am start -n com.med.sleepmanager.history/com.med.sleepmanager.history.OfficialDiagnosticsFixtureActivity
adb exec-out run-as com.med.sleepmanager.history cat files/official-diagnostics.txt > official-diagnostics.txt
```

The importer accepts only a clipboard item labelled `SleepManager log` whose text
starts with `SleepManager diagnostics`, with a two-million-character size limit.
It reads while its window is focused and saves the original report atomically in
the test app's private files. It does not import settings, restore ownership,
schedule actions or synthesize observations. The report can be incomplete when
advanced diagnostics was disabled; missing battery samples, monotonic boundaries
and context must remain unknown. Keep real device exports outside the public Git
repository. The importer Activity is absent from normal debug and release APKs.

## Recorded observations

`BehaviorHistoryRecorder` is owned by `SleepManagerService` while SleepManager is
enabled. It records:

- Initial observed state, accepted awake/standby transitions and tracking stop.
- Protected closed-lid wake decisions and preserved re-sleep callbacks, without
  creating an ordinary usage session for a suppressed wake.
- Fresh lid observations from the existing enabled lid monitor. Missing, stopped
  or failed monitoring stays unknown; persisted/recovered lid guesses are not
  promoted to observed positions. The history does not start another lid monitor.
- External display connected/active observations from a separate display listener,
  even when lid protection is disabled. The detection uses the existing recognized
  display names; it is a dock context proxy, not a universal USB dock detector.
- External power and actual charging/discharging/full/not-charging status as
  separate facts. The existing battery-statistics charging policy is unchanged.
- Battery percentage and available charge/capacity readings at boundaries and
  battery percentage or status changes. Counter provenance is preserved, including
  normalization scale. App identification, gameplay and wake causes are not inferred.

The sticky battery intent and fallback charge counter are captured when the event
arrives. Normalization and SQLite writes run on a single worker in arrival order.
There is no additional timer, polling loop, alarm, wake lock or permission. History
is independent of advanced diagnostics and of whether a battery level is available.

## Persistence and retention

`BehaviorHistoryStore` uses a separate versioned SQLite journal (`behavior_history.db`)
with WAL. Reads must also run off the main thread. Records retain append sequence,
wall time, elapsed realtime, available boot count, recorder run identity and a
versioned payload. The journal covers today and the preceding six local dates,
including DST days, with one older predecessor and a hard limit of 4,096 observations.
The cap can shorten coverage during a burst of events; it never implies older data
was observed. Pruning is transactional with insertion.

Tracking starts fresh on each service lifetime. Startup in an awake state is not
counted as a new wake. Disabling recording stops listeners immediately; already
queued writes drain without waiting on the main looper. A process kill can lose
queued observations, so recovery must never extend the last persisted state through
the intervening gap. A failed write likewise gives the next record a fresh run ID.
Malformed/unsupported payloads become explicit gap observations rather than being
silently skipped.

## Reading sessions

Read `BehaviorHistoryStore.observations(context)` off-main, then call
`BehaviorTimeline.build(observations)`. Whole sessions keep their recorded start/end,
elapsed duration, battery boundaries, protection count, context observations and
whether both boundaries were actual state transitions. The first retained session,
recovery fragments and tracking stop are partial sessions.

Only a live recorder can justify extending the final interval to now. For an ongoing
view, pass `BehaviorHistoryRecorder.activeRunId`, current wall time and elapsed
realtime to `build`. This ID is process-local and available only after persistence;
a run ID read back from disk does not establish liveness. No battery reading is
invented at now. Recorded samples remain available in the observation stream.

Reconstruction breaks coverage at a new run/boot, an explicit gap or a material
wall/elapsed clock discontinuity. Duration uses elapsed realtime, not local clock
subtraction. A future chart must clip intervals to its display range without
allocating a whole-session battery change proportionally to unmeasured fragments.

`batteryChangePercent` and `chargeChangeMah` are signed net changes. Compatible
counter sources/scales are required for mAh and counter-derived percentage change;
otherwise integer battery percentage is used where available. `drainMah` is only
available for a positive measured loss across known battery-powered discharging
observations. Zero or unresolved loss is not a precise zero-consumption claim.
Powered/mixed-session net battery change is not total device or charger energy use.

Existing deep-sleep estimates remain in `BatterySleepStore`; this journal does not
invent a CPU sleep-stage timeline. It does not backfill old logs or infer awake time
from missing battery sessions.

## Validation

JVM tests cover short usage, battery boundaries, protected wakes, dock/lid context,
unknown battery/power, counter compatibility, zero loss, recovery, clock changes,
live intervals, append order, DST retention and payload validation. Android tests
cover SQLite reopening/order, retention/cap, corrupt payload gaps and recorder
integration. Existing sleep/protection tests remain applicable.

Useful checks:

```sh
gradle :app:testDebugUnitTest :app:lintDebug :app:assembleDebug :app:assembleDebugAndroidTest
gradle :app:connectedDebugAndroidTest
```

Real-device standby battery impact and device-specific lid/display signals still
need physical-device testing. A build/test result does not establish overnight
hardware behavior.
