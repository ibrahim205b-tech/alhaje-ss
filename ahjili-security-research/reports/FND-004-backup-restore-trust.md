# FND-004 — Backup Restore Trusts Any Structurally-Valid Database (No Authenticity Verification)

**Severity:** Low  **Confidence:** Strong evidence (requires user to import a file)
**CWE:** CWE-345 (Insufficient Verification of Data Authenticity)
**OWASP MASVS:** MASVS-STORAGE-2

## 1. Executive summary
The restore path replaces the entire live database with a user-selected `.db` file after checking only
SQLite integrity, a version range, and the presence of expected table names. It does **not** verify the
file's authenticity or constrain its contents. A crafted backup — which includes the `settings` table,
and therefore `admin_pin_hash` — can set a manager PIN known to the attacker (or blank it) and inject
arbitrary financial/customer data. Because exported backups are plaintext `.db` files (FND-001), one is
easy to author.

## 2. Affected component
`app/src/main/java/iq/haji/cashier/data/BackupManager.java` — `validate()` and `installFromTemp()`
(≈ lines 212-258); entry points `restoreFromUri` (SAF picker) and `restoreFromFile` (in-app list).

## 3. Technical root cause
```java
private static void validate(File f) {
    ... integrity_check == "ok";                         // file not corrupt
    if (v < 1 || v > DB_VERSION) throw ...;              // version band only
    for (table : REQUIRED_TABLES) assert table exists;   // shape only — no content/authenticity check
}
private static void installFromTemp(...) {
    validate(tmp);
    createBackup(ctx,"pre_restore_");                     // safety copy (good)
    deleteDbFiles(dbFile); copyFile(tmp, dbFile);         // wholesale replace, incl. settings/PIN
}
```
There is no signature/HMAC/provenance check. Whatever `settings.admin_pin_hash`, prices, orders, and
audit entries the supplied file contains become authoritative.

## 4. Reproduction steps (static / safe)
1. Create a valid backup from any install; open it in SQLite.
2. `UPDATE settings SET value='<salt>:<sha256(salt+"1234")>' WHERE key='admin_pin_hash';` (attacker-known PIN),
   and/or alter prices/orders. Keep tables intact so `validate()` passes.
3. Get the operator to import it via Settings → "استعادة من ملف". After restore, the attacker's PIN and
   data are active.

*(Not executed — no device. Requires the legitimate user to perform the import, which bounds severity.)*

## 5. Expected vs actual
- **Expected:** restore only accepts backups produced by this app/operator (authenticity verified).
- **Actual:** any well-formed SQLite file with the right tables is accepted and becomes the live state.

## 6. Security impact
Integrity/authorization compromise contingent on social engineering (operator imports a malicious file):
attacker-controlled manager PIN, falsified sales/audit records, poisoned catalog. Mitigated by the
required user action and the automatic `pre_restore_` safety copy → **Low**.

## 7. Recommended remediation
1. Sign backups with an app-held HMAC/MAC (or detached signature) and **verify before restore**;
   reject unsigned/foreign files.
2. On restore, **do not import authorization material** — preserve the current `admin_pin_hash` (or
   re-prompt to set it) rather than overwriting it from the file.
3. Require manager-PIN confirmation for restore (already PIN-gated elsewhere — apply here too) and show
   a clear provenance/overwrite warning.
4. Validate value ranges/row sanity, not just table presence.
