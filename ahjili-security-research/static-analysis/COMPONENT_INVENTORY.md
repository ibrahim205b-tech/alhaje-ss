# Android Component Inventory (`iq.haji.cashier`)

Source: `app/src/main/AndroidManifest.xml`. `allowBackup="false"` (good — blocks adb/cloud auto-backup of the app sandbox).

## Activities
| Component | exported | Notes / risk |
|---|---|---|
| `.SplashActivity` | **true** | LAUNCHER. Runs `autoBackupIfDue()` on boot (see FND-001). |
| `.MainActivity` | **true** | `singleTop`. Intent-filter: `ACTION_DIAL` + `tel:`. Also handles custom action `iq.haji.cashier.NEW_CALL_NUMBER` in `onNewIntent` → **caller-number injection by any app** (FND-003). |
| `.OrdersActivity` | false | — |
| `.OrderDetailsActivity` | false | — |
| `.PrinterSettingsActivity` | false | — |
| `.ProductsActivity` | false | — |
| `.ReportsActivity` | false | CSV export + share. |
| `.ShiftActivity` | false | Shift close triggers `exportToDownloads()` (FND-001). |
| `.DriversActivity` | false | — |
| `.SettingsActivity` | false | PIN set, backup/restore, Downloads export. |

## Services (all system-permission gated — correct)
| Component | exported | Bind permission | Notes |
|---|---|---|---|
| `.CallNotificationListener` | true | `BIND_NOTIFICATION_LISTENER_SERVICE` | Scrapes call notifications for a phone number. System-gated. |
| `.HajiInCallService` | true | `BIND_INCALL_SERVICE` | Default-dialer in-call UI; captures ringing number. System-gated. |
| `.CallerScreeningService` | true | `BIND_SCREENING_SERVICE` | Captures incoming number, always allows call. System-gated. |

## Receivers
| Component | exported | Notes |
|---|---|---|
| `.PhoneStateReceiver` | **true** | Filters `ACTION_PHONE_STATE_CHANGED`. This is a **protected broadcast** (system-only sender) → not spoofable; `exported=true` is superfluous. Hardening only (FND-007). |

## Providers
| Component | exported | Notes |
|---|---|---|
| `androidx.core.content.FileProvider` (`${applicationId}.fileprovider`) | false | `grantUriPermissions=true`. Paths (`res/xml/file_paths.xml`): `cache/exports/` and `files/backups/` only. Shares use `FLAG_GRANT_READ_URI_PERMISSION`. Correctly scoped. |

## Deep links / URI handling
- Only `tel:` via `ACTION_DIAL` on MainActivity. No custom `http(s)`/app-scheme deep links, no
  auto-verified App Links. No URL parsing of untrusted web content. **No WebView anywhere** in the app.
