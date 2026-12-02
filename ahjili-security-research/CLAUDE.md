# CLAUDE.md — Ahjili / iq.haji.cashier Security Research Rules

## Scope & authorization
- **Primary target as briefed:** Ahjili (احجيلي), `com.home.ahjili`, developer Altatweer, https://ahjili.com/.
- **Actual artifact available in this environment:** full Java source for a **different** package,
  `iq.haji.cashier` ("مطعم الحجي" / Al-Haji cashier POS), git repo `ibrahim205b-tech/alhaje-ss`,
  commit `39a3657b89a32a4f9599e1d3aa4ab3d980c7ed7b`, branch `ccr-ce43dc5e-fo7zhr`.
- **No APK of `com.home.ahjili` (or any APK) exists on this machine.** The package-name mismatch is
  recorded in every report. This assessment covers the **source actually provided**, which is the
  user's own connected repository (strong authorization for static review).

## Authorization boundary (hard rules)
- Local **static** source analysis only. No traffic to production servers.
- No testing against live accounts, no auth bypass on live systems, no accessing other users' data.
- No destructive testing, no DoS, no intrusive dynamic testing without written owner authorization.
- Dynamic/Frida testing only in a locally owned emulator, and only if explicitly authorized later.

## Evidence rules
- Every finding cites exact `file:line`, class, method, or config entry.
- A suspicious pattern is NOT called exploitable without a concrete, reproducible path.
- Severity never exaggerated. No fabricated PoC. Confirmed ≠ Potential.
- Map each finding to CWE + OWASP MASVS/MASTG. CVSS only when inputs justify it.

## App facts (from source)
- Type: **offline** Android POS (restaurant cashier). No backend API in code; `INTERNET` used only
  for raw-TCP thermal printers (ESC/POS, port 9100). Bluetooth printing also supported.
- Storage: single SQLite DB `alhaje_ss.db` (orders, customers, shifts, settings, audit log).
- Auth model: optional 4–8 digit **manager PIN** gating sensitive ops (void, price edit, post-print
  edit, restore). No user accounts, no server-side authz (none exists to have).
- Sensitive telephony surface: NotificationListener + InCallService + CallScreeningService +
  PhoneStateReceiver capture the **incoming caller number** to prefill orders (`READ_PHONE_STATE`).

## Workspace layout
`target/ extracted/ static-analysis/ dynamic-analysis/ source-review/ network-analysis/
findings/ evidence/ reports/ false-positives/ scripts/ documentation/`
