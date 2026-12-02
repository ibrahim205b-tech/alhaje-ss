# API / Backend Inventory

## Summary: the app has NO application backend
Exhaustive source search found **no HTTP/REST/gRPC client, no base URLs, no API keys/tokens, no
auth endpoints, no cloud SDKs**. `grep` for `http://`, `https://`, `password`, `secret`,
`api_key`, `token`, `bearer`, `AKIA` across all `.java` → **no secrets, no endpoints**.

The app is a self-contained **offline POS**. All state lives in a local SQLite DB.

## The only network I/O
| Channel | Where | Protocol | Auth | Notes |
|---|---|---|---|---|
| Thermal printer | `print/NetworkTransport.java` | **Raw TCP**, default port 9100 (JetDirect/RAW) | none | Cleartext ESC/POS. Host/port **user-configured** in settings. Receipt data (customer name, phone, address, items, totals) sent in cleartext over the LAN (FND-006, informational — ESC/POS has no TLS). |
| Bluetooth printer | `print/BluetoothTransport.java` | Bluetooth SPP | pairing | Local, out of network scope. |

## Endpoint classification
- **Observed endpoints:** none (no backend).
- **Inferred endpoints:** none.
- **Verified endpoint behavior:** N/A — no production traffic generated (authorization boundary respected).

## Implication
Classic API-centric classes — BOLA/IDOR, broken auth tokens, mass assignment, SSRF to internal
services — **do not apply**: there is no server, no multi-tenant data, no network trust boundary
beyond the local printer. The real attack surface is **local data-at-rest, on-device authorization
(manager PIN), and IPC/exported components**, which is where the confirmed findings sit.
