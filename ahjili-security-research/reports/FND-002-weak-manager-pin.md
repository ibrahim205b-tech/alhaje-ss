# FND-002 — Manager PIN Weak Against Brute Force (Low Entropy + Fast Hash + No Lockout)

**Severity:** Medium  **Confidence:** Confirmed
**CWE:** CWE-307 (Improper Restriction of Excessive Authentication Attempts), CWE-916 (Password Hash With Insufficient Computational Effort)
**OWASP MASVS:** MASVS-AUTH-2, MASVS-CRYPTO-1  **MASTG:** MASTG local-auth / weak-crypto tests

## 1. Executive summary
The manager PIN that gates every sensitive POS operation is a 4–8 digit number hashed with a single
round of SHA-256. The PIN-entry dialog enforces **no attempt limit, delay, or lockout**, so an
attacker with the device can brute-force a 4-digit PIN through the UI. If the PIN hash is obtained
(trivial via FND-001's public backup), a 4-digit PIN is recoverable **offline in milliseconds**.

## 2. Affected version / component
- `app/src/main/java/iq/haji/cashier/data/AdminGuard.java` (hashing/verify).
- `app/src/main/java/iq/haji/cashier/util/PinDialog.java` (entry UI; no throttling).

## 3. Technical root cause
```java
// AdminGuard.java
if (!p.matches("\\d{4,8}")) throw ...;                 // entropy: 10^4 … 10^8
byte[] saltBytes = new byte[8]; new SecureRandom().nextBytes(saltBytes);   // salt OK
settings.set(KEY, salt + ":" + hash(salt, p));
private static String hash(String salt, String pin) {
    MessageDigest md = MessageDigest.getInstance("SHA-256");               // single round — fast
    return hex(md.digest((salt + pin).getBytes(UTF_8)));
}
```
```java
// PinDialog.java — positive button: unlimited retries, no backoff, no lockout counter
if (guard.verify(et.getText().toString())) { onOk.run(); }
else { et.setError("الرمز غير صحيح"); et.setText(""); }   // just try again, forever
```
Two weaknesses compound: (a) a fast, single-iteration hash over a tiny keyspace (a GPU/CPU cracks all
10^4–10^8 candidates near-instantly), and (b) no rate limiting on interactive entry.

## 4. Reproduction steps (static / safe)
1. Set a 4-digit manager PIN. Confirm `settings.admin_pin_hash` = `"<16-hex-salt>:<64-hex-sha256>"`.
2. **Offline:** extract the hash (e.g. from a `Download/AlHaji/*.db` per FND-001) and run a 0000–9999
   loop computing `sha256(salt+candidate)` — match found in well under a second on commodity hardware.
3. **On-device (no hash needed):** open any PIN-gated action and enter PINs repeatedly — the dialog
   never locks or delays, so manual/automated UI brute force of 10,000 combinations is feasible.

*(Not executed — no device. Keyspace and absence of a counter are evident in source.)*

## 5. Safe proof of concept
```python
import hashlib
salt="..."; target="..."          # from settings.admin_pin_hash "salt:hash"
for n in range(10000):
    p=f"{n:04d}"
    if hashlib.sha256((salt+p).encode()).hexdigest()==target:
        print("PIN:",p); break      # completes in milliseconds
```

## 6. Expected vs actual
- **Expected:** PIN-gated controls resist brute force via a slow KDF and attempt lockout/backoff.
- **Actual:** fast hash + unlimited attempts; low-entropy secret recoverable instantly once hash leaks.

## 7. Security impact
Bypass of the manager authorization that protects: voiding/cancelling orders, editing prices, editing
**already-printed invoices** (fraud/receipt tampering), and **restoring backups** (see FND-004). In a
cash-handling POS this enables till fraud and record manipulation by staff or anyone with brief device
access.

## 8. CVSS 4.0 (indicative)
`CVSS:4.0/AV:P/AC:L/AT:N/PR:N/UI:N/VC:L/VI:H/VA:N/SC:N/SI:N/SA:N` → ~**5–6 (Medium)** for the physical/UI
path; higher when chained with FND-001 (hash already exfiltrated → offline, no device needed).

## 9. Recommended remediation
1. Replace SHA-256 with a slow KDF — **PBKDF2-HMAC-SHA256 (≥200k iters), scrypt, or Argon2id**.
2. Add **attempt throttling + lockout** in `PinDialog` (exponential backoff, e.g. lock after 5 fails),
   persisted so it survives dialog/app restarts.
3. Increase minimum PIN length (≥6) or allow alphanumeric passphrases.
4. Use a constant-time comparison for the stored hash.
5. Keep the PIN hash out of exported backups (ties to FND-001).
