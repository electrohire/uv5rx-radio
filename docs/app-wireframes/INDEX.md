# Android app wireframes: UV-5RX Companion (rev 1)

Rendered HTML wireframes, greyscale, phone-shaped, Android Material chrome.
Governance: each frame is approved by the owner **by frame name**. No app UI
is built from prose alone; a frame marked PENDING is not yet approved to
build from.

Product frame: rev-1 firmware behaves exactly like the stock radio, plus BLE
coupling to this Android app as the phone interface. The public open-source
build is complete without MPCodec. WF-APP-10 is the owner's private codec
build variant and is labeled as such on the frame itself.

| Frame | File | Purpose | Approval |
|---|---|---|---|
| WF-APP-01 | WF-APP-01-connect.html | BLE scan, radio card (model/serial from the radio), pairing state machine | PENDING owner approval |
| WF-APP-02 | WF-APP-02-main-radio.html | Main radio screen: dual VFO A/B with active highlight, SQL, per-VFO TXP, RSSI, phone PTT | PENDING owner approval |
| WF-APP-03 | WF-APP-03-frequency-keypad.html | Direct frequency entry with band validation (valid / incomplete / out-of-band states) | PENDING owner approval |
| WF-APP-04 | WF-APP-04-channel-list.html | Channel list in radio numbering, tone/scan/power badges, empty slots | PENDING owner approval |
| WF-APP-05 | WF-APP-05-channel-editor.html | Channel editor covering every field of the memory record, incl. occupied-slot save warning | PENDING owner approval |
| WF-APP-06 | WF-APP-06-settings.html | Stock menu map grouped as phone settings, menu numbers kept for cross-reference | PENDING owner approval |
| WF-APP-07 | WF-APP-07-status.html | Status: battery, RSSI, board temp, identity/firmware (incl. FD6818B ID readback), BLE link, self-test | PENDING owner approval |
| WF-APP-08 | WF-APP-08-firmware-update.html | OTA over BLE (field) or Wi-Fi (bench): phases, progress, preconditions, rollback note | PENDING owner approval |
| WF-APP-09 | WF-APP-09-data-messages.html | Public build messaging: plain text over the FSK modem, delivery states, energy per message | PENDING owner approval |
| WF-APP-10 | WF-APP-10-semantic-messages-private.html | PRIVATE BUILD VARIANT: MPCodec conversation view with semantic indicators and session gate gauge | PENDING owner approval |

Open questions carried on the frames for the owner's ruling:

- WF-APP-02: phone hold-to-talk PTT over BLE (new capability the stock radio
  never had) — keep, or drop for strict stock parity?
- WF-APP-03: out-of-band entries the radio itself accepts for receive
  (e.g. 118.0000) — block in the app (as drawn), or allow with an RX-only
  warning?
- WF-APP-05: occupied-channel saves behave partially on this radio (proven);
  the editor warns — should the app double-write automatically instead?
