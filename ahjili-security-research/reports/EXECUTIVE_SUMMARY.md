# Executive Summary — Security Assessment

**Target as briefed:** Ahjili (احجيلي), `com.home.ahjili`, Altatweer.
**Actually assessed:** source of `iq.haji.cashier` (restaurant cashier POS), repo
`ibrahim205b-tech/alhaje-ss`, commit `39a3657`. **No APK of `com.home.ahjili` was available on the
machine, and the package name differs** — see note below. This is a **static source-code** review
within a strict authorization boundary (no production/dynamic testing).

## What the app is
An **offline** Android POS: SQLite storage, Bluetooth/network thermal printing, and caller-ID capture
to prefill orders. **No backend/API exists**, so API-centric classes (IDOR/BOLA, token auth, SSRF,
mass assignment) do not apply. The real attack surface is **local data-at-rest, the on-device manager
PIN, and IPC/exported components** — and that is where the confirmed issues are.

## Headline result
The engineering quality is generally sound: SQL is fully parameterized, there are no hardcoded secrets,
no WebView, no sensitive logging, `allowBackup=false`, CSV/formula injection and path traversal are
already mitigated, and the signing key is kept in CI secrets. The notable problems are about **where
sensitive data goes** and **how strong the single authorization gate is**.

1. **FND-001 (High):** the app **automatically** copies its **entire unencrypted database** — all
   customer names, phones, WhatsApp numbers, addresses, order/payment history, and the manager-PIN
   hash — into the **public `Download/AlHaji/` folder on every launch and shift close**, keeps 30
   copies, and **keeps them after uninstall**. No consent. This is a serious customer-PII exposure and
   it also leaks the credential hash.
2. **FND-002 (Medium):** the manager PIN (4–8 digits, single-round SHA-256, **no lockout**) is
   brute-forceable — on-device via unlimited UI attempts, and **offline in milliseconds** once the hash
   leaks (which FND-001 makes easy). This defeats the controls on voiding orders, editing prices,
   editing printed invoices, and restoring backups.
3. **FND-003 (Low):** an exported activity accepts a `NEW_CALL_NUMBER` intent from any app, allowing
   injection of arbitrary customer phone numbers into the live order.
4. **FND-004 (Low):** backup restore accepts any structurally-valid database without authenticity
   checks, so a socially-engineered import can set an attacker-known PIN and poison records.

Chained, **FND-001 → FND-002** is the key risk: the PIN hash leaves the device in cleartext and is then
cracked offline, collapsing the app's only authorization control. Fixing FND-001 (stop auto-exporting;
encrypt; keep the PIN hash out of exports) and FND-002 (slow KDF + lockout) addresses the bulk of the
risk.

## Package-name discrepancy (action needed)
`iq.haji.cashier` ≠ `com.home.ahjili`. If `com.home.ahjili` is a distinct published build, provide its
APK for a package-accurate review. All findings here apply to the `iq.haji.cashier` source provided.

## Final table
| Finding | Severity | Confidence | Evidence | Status |
|---|---|---|---|---|
| FND-001 Auto unencrypted DB backup (PII + PIN hash) to public Downloads | High | Confirmed | `BackupManager.java:97,104`; `SplashActivity.java:62-70`; `ShiftActivity.java:198` | Open |
| FND-002 Weak manager PIN (entropy + fast hash + no lockout) | Medium | Confirmed | `AdminGuard.java:35-59`; `PinDialog.java:26-45` | Open |
| FND-003 Exported MainActivity caller-number injection | Low | Confirmed | `MainActivity.java:310-320`; manifest | Open |
| FND-004 Restore trusts any valid DB (no authenticity) | Low | Strong evidence | `BackupManager.java:212-258` | Open |
| FND-005 DB not encrypted at rest | Informational | Confirmed | `DatabaseHelper.java` | Open |
| FND-006 Cleartext receipt to network printer | Informational | Confirmed | `NetworkTransport.java` | Open |
| FND-007 PhoneStateReceiver exported needlessly | Informational | Confirmed | manifest | Open |
| FND-008 No obfuscation/minification | Informational | Confirmed | `app/build.gradle` | Open |
| SQL injection | — | **False positive** | parameterized queries | Dismissed |
| Hardcoded secrets / logging / WebView / CSV injection / path traversal | — | **False positive** | see register | Dismissed |

*Severities reflect this app's offline threat model; a public bug-bounty program may re-rate per its own
rules and exclusions.*
