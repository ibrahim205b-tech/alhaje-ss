# Evidence Index

All evidence is **static source** at commit `39a3657b89a32a4f9599e1d3aa4ab3d980c7ed7b`
(repo `ibrahim205b-tech/alhaje-ss`). No dynamic/production evidence collected (authorization boundary).

| Finding | File | Key lines | What it shows |
|---|---|---|---|
| FND-001 | `app/src/main/java/iq/haji/cashier/data/BackupManager.java` | 96-97, 104-130, 139-141 | Public `Download/AlHaji/` target; full-DB cleartext copy; 30-copy retention; "survives uninstall" comment |
| FND-001 | `app/src/main/java/iq/haji/cashier/SplashActivity.java` | 45-51, 62-70 | Automatic headless export on boot (`autoBackupIfDue`) |
| FND-001 | `app/src/main/java/iq/haji/cashier/ShiftActivity.java` | 190-200 | Automatic export on shift close |
| FND-001 | `app/src/main/java/iq/haji/cashier/data/DatabaseHelper.java` | 80-136 | Schema: customer PII columns + `settings` (holds PIN hash) in the exported DB |
| FND-002 | `app/src/main/java/iq/haji/cashier/data/AdminGuard.java` | 35-59 | 4-8 digit PIN, single-round SHA-256, SecureRandom salt |
| FND-002 | `app/src/main/java/iq/haji/cashier/util/PinDialog.java` | 26-45 | No lockout/throttle on PIN entry |
| FND-003 | `app/src/main/java/iq/haji/cashier/MainActivity.java` | 310-320 | Exported activity trusts `NEW_CALL_NUMBER` + `caller_number` extra |
| FND-003 | `app/src/main/AndroidManifest.xml` | MainActivity block | `android:exported="true"` |
| FND-004 | `app/src/main/java/iq/haji/cashier/data/BackupManager.java` | 212-258 | `validate()` shape-only; `installFromTemp()` wholesale replace incl. settings |
| FND-005 | `app/src/main/java/iq/haji/cashier/data/DatabaseHelper.java` | whole | No SQLCipher/encryption |
| FND-006 | `app/src/main/java/iq/haji/cashier/print/NetworkTransport.java` | whole | Raw TCP:9100, no TLS |
| FND-007 | `app/src/main/AndroidManifest.xml` | PhoneStateReceiver | `exported="true"` on protected-broadcast receiver |
| FND-008 | `app/build.gradle` | release block | `minifyEnabled false` |

## Negative evidence (supports false-positive register)
- `grep` for `Log.`/`System.out`/`printStackTrace` → none.
- `grep -niE 'password|secret|api_?key|token|http://|https://|bearer|AKIA'` over `.java` → no secrets/endpoints.
- `grep` for `WebView|loadUrl|addJavascriptInterface` → none.
- `grep` for `getExternalStorage|MODE_WORLD|openFileOutput` → none (only MediaStore Downloads in FND-001).
- All `getSharedPreferences` → `MODE_PRIVATE`.
