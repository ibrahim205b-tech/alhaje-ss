# Static Security Analysis Report — `iq.haji.cashier`

**Method:** manual source review (JADX/APKTool/MobSF not required — raw source available and reviewed
directly). Commit `39a3657`. ~12.2k LOC Java. Tooling present: JDK 21, Python, Docker; absent: adb,
jadx, apktool, aapt, frida, MobSF (not needed for source-level work; no APK to decompile).

Findings by the briefed categories (A–I):

## A. Authentication & session security
- No user accounts / sessions (offline single-operator POS). Only a **manager PIN** gates sensitive ops.
- PIN hashed salted-SHA-256 (good: not plaintext, SecureRandom salt) **but** low entropy + fast hash +
  **no lockout** → **FND-002 (Medium)**.
- No tokens, no session expiry/invalidation concepts (N/A). Password-reset N/A.

## B. Authorization & access control
- Authorization is the manager PIN, enforced **client-side** — acceptable here because there is **no
  server**; nothing to enforce server-side. No IDOR/BOLA surface (no API). Informational only.
- The PIN gate is defeatable via FND-002/FND-001/FND-004 — that is the real authz weakness.

## C. Sensitive data exposure
- **No hardcoded credentials, API keys, secrets, or URLs** (confirmed by grep). Signing key from CI
  secrets, not committed.
- Customer PII (name/phone/WhatsApp/address) and PIN hash **leave the sandbox in cleartext** →
  **FND-001 (High)**.
- No sensitive data in logs (no logging at all).

## D. Local data security
- SQLite `alhaje_ss.db` in private storage; `allowBackup=false` (good).
- DB **not encrypted** at rest → **FND-005 (Info)**.
- SharedPreferences (`haji_call_data`) all `MODE_PRIVATE` (good). Holds last caller number — sandboxed.
- Public-Downloads backup → **FND-001**. Restore trust → **FND-004**.

## E. Android component security
- Exported `MainActivity` accepts external `NEW_CALL_NUMBER` → **FND-003 (Low)**.
- Telephony services exported but **system-permission gated** (correct).
- `PhoneStateReceiver` exported needlessly (protected broadcast) → **FND-007 (Info/hardening)**.
- FileProvider correctly non-exported, scoped paths, read-grant only.
- No PendingIntent misuse found; no custom deep links beyond `tel:`.

## F. WebView security
- **No WebView** in the app. Entire category N/A.

## G. Cryptography
- Only crypto use: PIN hashing (FND-002) and `SecureRandom` for salt (correct).
- No custom encryption, no hardcoded keys, no weak ciphers (AES/DES/ECB) present. No TLS code (no HTTPS).

## H. Network security indicators
- No HTTP client. Only raw-TCP ESC/POS printing (cleartext, inherent) → **FND-006 (Info)**.
- No Network Security Config file; not needed (no `http(s)` traffic; raw sockets are out of NSC scope).
  `targetSdk 35` → cleartext HTTP disabled by default anyway.

## I. Business-logic indicators
- Cash/till logic (shifts, opening/closing cash, discounts) guarded by the manager PIN — weak per
  FND-002. Post-print invoice edit is PIN-gated and audit-logged (good control), but inherits PIN
  weakness. No payment-processor/entitlement/subscription code (cash POS). Client-side trust is
  acceptable given no backend, but the PIN must actually resist local attackers.

## Injection review
All SQL parameterized; CSV formula-injection and export-filename traversal both mitigated in code.
See `false-positives/FALSE_POSITIVES.md`.
