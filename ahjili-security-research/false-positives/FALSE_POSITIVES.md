# False-Positive Register

Candidate issues investigated and **dismissed** with evidence. Recording these is part of a
defensible assessment — each is a category a scanner would flag.

| Candidate | Verdict | Evidence / reason |
|---|---|---|
| SQL injection | **False positive** | Every query is parameterized with `?` + `String[]` args, incl. the two dynamic builders (`OrderRepository.listOrders:377-404`, `CatalogRepository.getProducts:125-139`), which append user search only as bound `LIKE ?` params. The one string-built path (`VACUUM INTO` in `BackupManager:56`) uses an app-internal absolute path with `'`-escaping, not attacker input. |
| Sensitive data in logs | **False positive** | No `Log.*`, `System.out`, or `printStackTrace` on sensitive data anywhere in the codebase (grep returned none). |
| Hardcoded credentials / API keys / endpoints | **False positive** | No secrets, tokens, passwords, or URLs in source. Signing key is injected from CI secrets, not committed. |
| WebView vulnerabilities (JS bridge, file access, URL loading) | **Not applicable** | App contains **no WebView** and loads no web content. |
| CSV / formula injection in exports | **False positive (mitigated)** | `CsvExporter.cell()` prefixes `= + - @` leading chars with `'` and quote-escapes, before writing (`CsvExporter.java:37-40`). |
| Path traversal via export filename | **False positive (mitigated)** | `CsvExporter.safe()` strips to `[A-Za-z0-9_-]` (`:181-184`). |
| `allowBackup` / adb backup exposure of sandbox | **False positive** | `android:allowBackup="false"` set in manifest. (Note: this makes the *deliberate* public-Downloads export in FND-001 the real leak path, not adb backup.) |
| Insecure `SharedPreferences` world-readable mode | **False positive** | All `getSharedPreferences` calls use `MODE_PRIVATE` (`CallNumberStore.java`). |
| Spoofable `PHONE_STATE` broadcast | **False positive (exploitability)** | `ACTION_PHONE_STATE_CHANGED` is a protected broadcast; third-party apps cannot send it. Logged as hardening-only FND-007 for the needless `exported=true`. |
| Random salt predictability (PIN) | **False positive** | Salt uses `SecureRandom` (`AdminGuard.java:38`). The PIN weakness (FND-002) is entropy + hash cost + no lockout, not the salt. |
