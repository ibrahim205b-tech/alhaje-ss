# APK / Target Metadata Report

## Status: NO APK AVAILABLE — source-level assessment performed instead

| Item | Value |
|---|---|
| Briefed target | Ahjili (احجيلي), `com.home.ahjili`, dev Altatweer, https://ahjili.com/ |
| Artifact actually present | **Source code**, package `iq.haji.cashier` (NOT `com.home.ahjili`) |
| Repository | `ibrahim205b-tech/alhaje-ss` |
| Commit reviewed | `39a3657b89a32a4f9599e1d3aa4ab3d980c7ed7b` (branch `ccr-ce43dc5e-fo7zhr`) |
| APK / AAB on disk | **None found** (filesystem-wide search returned nothing) |
| Java source LOC | ~12,225 lines |

> The two package names are different. If `com.home.ahjili` is a genuinely separate build, its APK
> must be supplied for a package-accurate review. All findings below pertain to `iq.haji.cashier`.

## Build identity (`app/build.gradle`)
| Field | Value |
|---|---|
| `applicationId` / `namespace` | `iq.haji.cashier` |
| `minSdk` / `targetSdk` / `compileSdk` | 31 / 35 / 35 |
| `versionName` | `1.0.<GITHUB_RUN_NUMBER>` (CI-generated) |
| `versionCode` | `GITHUB_RUN_NUMBER + 100` (CI-generated) |
| `minifyEnabled` (release) | **false** (no obfuscation/shrinking) |
| Signing | Release key injected from GitHub Secrets (`HAJI_KEYSTORE_*`); **not committed** to repo (good) |
| `debuggable` | not set (release not debuggable — good) |

## Requested permissions (`AndroidManifest.xml`)
- `BLUETOOTH_SCAN` (neverForLocation), `BLUETOOTH_CONNECT` — printer pairing.
- `INTERNET` — network printer only.
- `READ_PHONE_STATE` — caller-ID capture for order prefill.
- Runtime-granted special access (user-enabled): Notification Listener, Default Dialer (InCallService),
  Call Screening. Broad for a POS, but functionally justified and system-gated.

## Signing certificate
Not verifiable without a built/signed APK. Keystore held in CI secrets; cannot inspect SHA-256 fingerprint
or validity from source. Record as "unverified — APK required".
