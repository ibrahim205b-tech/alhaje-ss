# Security Findings Register — `iq.haji.cashier`

Commit `39a3657`. Severity reflects this app's threat model (offline POS, attacker = another app on
the device, a person with physical/ADB access, or recipient of an exported file).

| ID | Title | Severity | Confidence | CWE | MASVS | Evidence |
|----|-------|----------|------------|-----|-------|----------|
| FND-001 | Automatic unencrypted full-DB backup (customer PII + PIN hash) to public Downloads, surviving uninstall | **High** | Confirmed | CWE-312, CWE-359 | MASVS-STORAGE-1/2 | `BackupManager.java:97,104`; `SplashActivity.java:62-70`; `ShiftActivity.java:198` |
| FND-002 | Weak manager-PIN: low entropy + fast single-round SHA-256 + no attempt lockout | **Medium** | Confirmed | CWE-307, CWE-916 | MASVS-AUTH-2, MASVS-CRYPTO-1 | `AdminGuard.java:35-59`; `PinDialog.java:26-45` |
| FND-003 | Exported `MainActivity` accepts `NEW_CALL_NUMBER` from any app → caller-number injection into live order | **Low** | Confirmed | CWE-926, CWE-200 | MASVS-PLATFORM-1 | `MainActivity.java:310-320`; manifest `exported="true"` |
| FND-004 | Backup restore trusts any structurally-valid DB (no authenticity check) → settings/PIN & data poisoning | **Low** | Strong evidence | CWE-345 | MASVS-STORAGE-2 | `BackupManager.java:212-258` (`validate`/`installFromTemp`) |
| FND-005 | SQLite DB not encrypted at rest (no SQLCipher) | Informational | Confirmed | CWE-311 | MASVS-STORAGE-1 | `DatabaseHelper.java` (no cipher) |
| FND-006 | Cleartext receipt data to network printer (TCP/9100, no TLS) | Informational | Confirmed | CWE-319 | MASVS-NETWORK-1 | `NetworkTransport.java` |
| FND-007 | `PhoneStateReceiver` exported unnecessarily (protected broadcast, not spoofable) | Informational | Confirmed | CWE-926 | MASVS-PLATFORM-1 | manifest `.PhoneStateReceiver exported="true"` |
| FND-008 | No code obfuscation/minification (`minifyEnabled false`) | Informational | Confirmed | CWE-656 | MASVS-RESILIENCE-2 | `app/build.gradle` |

## Priority buckets
- **Critical:** none confirmed.
- **High:** FND-001.
- **Medium:** FND-002.
- **Low:** FND-003, FND-004.
- **Informational / hardening:** FND-005, FND-006, FND-007, FND-008.

## Note on FND-001 severity
Rated **High** because the export is automatic (no consent), contains the PII of *all* customers plus
the authorization secret's hash, lands in user-/cloud-accessible storage, and persists after uninstall.
Reviewers who weight modern Android scoped-storage app-to-app isolation may rate it **Medium**; the
device-user, cloud-sync, `MANAGE_EXTERNAL_STORAGE`, resale/repair, and ADB vectors remain regardless.
