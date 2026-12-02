# FND-001 — Automatic Unencrypted Database Backup to Public Storage Exposes All Customer PII and the Manager-PIN Hash

**Severity:** High  **Confidence:** Confirmed
**CWE:** CWE-312 (Cleartext Storage of Sensitive Information), CWE-359 (Exposure of Private Personal Information)
**OWASP MASVS:** MASVS-STORAGE-1, MASVS-STORAGE-2  **MASTG:** MASTG-TEST-0001/0003 (local storage of sensitive data)

## 1. Executive summary
The app automatically copies its **entire unencrypted SQLite database** into the device's public
`Download/AlHaji/` folder on every launch (at most once per day) and after every shift close. That
database contains every customer's name, phone number, WhatsApp number and delivery address, the full
order and payment history, and the salted SHA-256 hash of the manager PIN. The copy is placed in
user-visible shared storage, is deliberately designed to **persist after the app is uninstalled**, and
up to 30 historical copies are retained. No user consent is requested for the automatic exports.

## 2. Affected version / component
- App: `iq.haji.cashier`, commit `39a3657`.
- Component: `app/src/main/java/iq/haji/cashier/data/BackupManager.java` — `exportToDownloads()`,
  `PUBLIC_FOLDER`.
- Automatic triggers: `SplashActivity.java` `autoBackupIfDue()` (app start), `ShiftActivity.java:198`
  (shift close).

## 3. Technical root cause
```java
// BackupManager.java
public static final String PUBLIC_FOLDER = Environment.DIRECTORY_DOWNLOADS + "/AlHaji/";   // line 97
public static synchronized void exportToDownloads(Context ctx) {                           // line 104
    File backup = createBackup(ctx, "public_");           // full VACUUM copy of alhaje_ss.db
    ...
    cv.put(MediaStore.Downloads.RELATIVE_PATH, PUBLIC_FOLDER);   // → /sdcard/Download/AlHaji/
    ... copyStream(in, out);                              // plaintext DB bytes, no encryption
}
```
```java
// SplashActivity.java  — runs headless on boot
private static void autoBackupIfDue(Context app) {                 // line 62
    ... if (backup_ < 24h old) return;
    BackupManager.createBackup(app, "backup_");
    BackupManager.exportToDownloads(app);                          // line 69
}
```
The database is **never encrypted** (no SQLCipher; see FND-005). The export target is the shared
`Download/` MediaStore collection, not the app's private sandbox. `KEEP_PUBLIC_BACKUPS = 30`.

**Data exposed** (schema from `DatabaseHelper.onCreate`): `orders(customer_name, phone, whatsapp,
address, driver, notes, totals, payment_method)`, full `order_items`, `shifts`, and
`settings(admin_pin_hash = salt:sha256(salt+pin))`.

## 4. Reproduction steps (static / safe)
1. Build and install the app on a test device; create a few orders with customer phone/address.
2. Set a manager PIN in Settings.
3. Relaunch the app the next day (or close a shift) to trigger the automatic export.
4. Using a file manager (or `adb pull /sdcard/Download/AlHaji/`), retrieve `alhaji-backup-*.db`.
5. Open it with any SQLite viewer: `SELECT customer_name, phone, whatsapp, address FROM orders;`
   returns all customer PII in cleartext; `SELECT value FROM settings WHERE key='admin_pin_hash';`
   returns the crackable PIN hash.

*(Not executed here — no device/emulator and authorization boundary limits dynamic testing. The code
path is deterministic and fully traced above.)*

## 5. Safe proof of concept
`adb shell run-as` is **not** required — the file is world-visible in `Download/`:
```
adb pull /sdcard/Download/AlHaji/            # any user/file-manager/cloud-sync can read these
sqlite3 alhaji-backup-YYYY-MM-DD_HH-mm.db "SELECT phone,customer_name,address FROM orders LIMIT 5;"
```

## 6. Expected vs actual
- **Expected:** sensitive data stays inside the app's private sandbox; any external copy is encrypted
  and user-initiated.
- **Actual:** the whole DB is auto-written in cleartext to shared storage, retained in 30 copies, and
  survives uninstall.

## 7. Security impact
- Disclosure of **all customers' PII** (names, phone, WhatsApp, delivery addresses) — a privacy/GDPR-
  class exposure for a business handling customer data.
- Disclosure of the **manager-PIN hash**, which (given FND-002) is crackable offline in milliseconds,
  defeating every PIN-gated control.
- Exposure vectors that bypass Android app sandboxing: the device user and any file-manager, **cloud
  backup/sync of the Downloads folder**, apps holding `MANAGE_EXTERNAL_STORAGE`, ADB/physical access,
  and **device resale/repair/disposal** (data persists after uninstall).

## 8. CVSS 4.0 (indicative)
`CVSS:4.0/AV:L/AC:L/AT:N/PR:L/UI:N/VC:H/VI:L/VA:N/SC:N/SI:N/SA:N` → Base ~**6.8 (Medium-High)**.
Local vector; confidentiality-heavy. Rated High operationally due to PII + auth-secret aggregation,
no consent, and uninstall persistence.

## 9. Recommended remediation
1. **Do not auto-export to public storage.** Make any public/Downloads export strictly user-initiated.
2. **Encrypt backups.** Use SQLCipher for the DB, or encrypt the exported file with a key derived from
   a user passphrase (Argon2id/scrypt) — never store the key beside the file.
3. Keep automatic backups **inside the app sandbox** (`files/backups`, already `allowBackup=false`).
4. If a shareable export is needed, use SAF (`ACTION_CREATE_DOCUMENT`, as `exportBackupToUri` already
   does) so the user chooses the destination, and encrypt it.
5. Minimize: exclude `admin_pin_hash` and unnecessary PII from exports; add retention/purge controls.
6. Provide an in-app "delete all exported backups" action and document the data-at-rest model.
