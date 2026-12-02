# FND-003 — Exported MainActivity Accepts Unauthenticated `NEW_CALL_NUMBER` Intent (Caller-Number Injection)

**Severity:** Low  **Confidence:** Confirmed
**CWE:** CWE-926 (Improper Export of Android Components), CWE-200 (Exposure/Injection via IPC)
**OWASP MASVS:** MASVS-PLATFORM-1  **MASTG:** MASTG IPC/exported-component tests

## 1. Executive summary
`MainActivity` is exported and, in `onNewIntent`, trusts a custom action
`iq.haji.cashier.NEW_CALL_NUMBER` with a `caller_number` string extra, saving it as the pending
customer phone number and inserting it into the active order. Any other installed app (no special
permission) can send this explicit intent and inject an arbitrary phone number into the cashier's
current order draft.

## 2. Affected component
`app/src/main/java/iq/haji/cashier/MainActivity.java:310-320`; manifest `.MainActivity android:exported="true"`.

## 3. Technical root cause
```java
protected void onNewIntent(Intent intent) {
    ...
    if (intent != null && "iq.haji.cashier.NEW_CALL_NUMBER".equals(intent.getAction())) {
        String phone = intent.getStringExtra("caller_number");   // attacker-controlled
        if (phone != null && !phone.trim().isEmpty()) {
            CallNumberStore.save(this, phone);                   // stored as pending customer phone
            applyPendingCallerNumber(); refreshOrderUi();
        }
    }
}
```
Because the activity is exported, an explicit intent to `iq.haji.cashier/.MainActivity` with this
action is delivered regardless of the declared `tel:` intent-filter, with no caller identity check.
The related `ACTION_DIAL`/`tel:` filter similarly lets any app launch the order flow with a chosen
number.

## 4. Reproduction steps (static / safe)
From a second app on the same device:
```java
Intent i = new Intent();
i.setClassName("iq.haji.cashier", "iq.haji.cashier.MainActivity");
i.setAction("iq.haji.cashier.NEW_CALL_NUMBER");
i.putExtra("caller_number", "07700000000");
i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
startActivity(i);   // number appears as the current order's customer phone
```
*(Not executed — no device; delivery semantics follow directly from `exported="true"` + the handler.)*

## 5. Expected vs actual
- **Expected:** only the app's own telephony services feed caller numbers; external IPC cannot.
- **Actual:** any app can push arbitrary numbers into the live order.

## 6. Security impact
Local data-integrity/spoofing: a malicious or buggy app can inject or overwrite the customer phone on
in-progress orders (wrong delivery contact, nuisance, minor fraud enabler). No data is read back to
the caller, and impact is confined to the local order draft — hence **Low**.

## 7. CVSS 4.0 (indicative)
`CVSS:4.0/AV:L/AC:L/AT:N/PR:N/UI:N/VC:N/VI:L/VA:N/SC:N/SI:N/SA:N` → ~**2–3 (Low)**.

## 8. Recommended remediation
1. Deliver caller numbers via an **internal, non-exported** channel (e.g. `LocalBroadcastManager`/
   in-process call, or a `signature`-protected permission) instead of an action on an exported activity.
2. If MainActivity must stay exported for the launcher/dial flow, **ignore `NEW_CALL_NUMBER` from
   external callers** — verify the sender, or move that handling to a non-exported entry point.
3. Validate/normalize the injected number and require explicit cashier confirmation before it mutates
   an order.
