# Android device testing option — AWS Device Farm

**Owner question answered, 2026-11-21: read-only feasibility check.** This is a future option, not an Android test result or change to the web-first gates.

## Observed account facts

AWS Device Farm in `us-west-2` supports real physical phones, not just emulators. Account read-only GetAccountSettings: **1,000 total / 1,000 remaining free trial device minutes**, no unmetered subscriptions. ListProjects returned zero. ListDevices first response included Samsung Galaxy S24 Ultra (Android 14, arm64-v8a, highly available, remote access enabled), Google Pixel 8 Pro and Pixel 8 (Android 14, highly available), Pixel 8a (available). Availability can change; the result is not an exhaustive inventory. No project, upload, device session, test, or charge initiated. The exact owner's S24+ is not established available.

- Official [pricing](https://aws.amazon.com/device-farm/pricing/): one-time trial, currently 1000 minutes; after trial $0.17/device-minute. No monthly reservations. Do not assume AWS promotional credits cover Device Farm beyond the remaining trial. Recheck trial/availability at time of use.
- Official [overview](https://docs.aws.amazon.com/devicefarm/latest/developerguide/welcome.html): manual remote browser control and managed automated app tests.
- [Device Connect](https://docs.aws.amazon.com/devicefarm/latest/developerguide/device-connect.html) can connect adb from an authorized cloud machine (Linux/amd64 supported) to eligible metered Android 9+ devices; install APK, shell, copy test files, collect logs. Normal configured AWS credentials, no credentials on the phone. This capability was documented 2026-11-19. Do not work around restricted commands or permissions.

## Proposed later M4/M5 plan, still HOLD

After W1.7 + K1.6/K1.7: build a private debug APK or authorized on-device runtime and package/download the exact private model with hash verification; no public endpoint or shared credentials. Validate package transfer, cold start, local model execution, library/search, history/restore and benign inference under network loss on one available device, initially cap at 30 device-minutes. Collect model size/SHA, elapsed load, throughput/RAM if measured, UI evidence and logs; no claim of battery/thermal or offline validation without actual tests. Device Farm supports network shaping; verify that the selected method tests app offline operation without breaking the test control channel. Do not assume full airplane mode remains remotely controllable. Use one device initially; stop the session and verify trial balance afterward. Repeat on other device profiles only when useful. Current 396.7 MB GGUF needs private transfer to an on-device runtime; existing web/CPU results are not a mobile application.
