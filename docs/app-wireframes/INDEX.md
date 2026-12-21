<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# Android app wireframes: UV-5RX Companion (rev 1)

Rendered HTML wireframes, greyscale, phone-shaped, Android Material chrome.
Governance: each frame is approved by the owner **by frame name**. No app UI
is built from prose alone; a frame marked PENDING is not yet approved to
build from.

**Approval of record:** all 10 frames below were APPROVED by the owner on
2026-12-21, together with the 3 rulings in the Decisions section. T-39's
frame-approval gate is satisfied as of that date.

Product frame: rev-1 firmware behaves exactly like the stock radio, plus BLE
coupling to this Android app as the phone interface. The public open-source
build is complete without MPCodec. WF-APP-10 is the owner's private codec
build variant and is labeled as such on the frame itself.

| Frame | File | Purpose | Approval |
|---|---|---|---|
| WF-APP-01 | WF-APP-01-connect.html | BLE scan, radio card (model/serial from the radio), pairing state machine | APPROVED 2026-12-21 |
| WF-APP-02 | WF-APP-02-main-radio.html | Main radio screen: dual VFO A/B with active highlight, SQL, per-VFO TXP, RSSI, phone PTT | APPROVED 2026-12-21 (ruling 1: phone PTT kept) |
| WF-APP-03 | WF-APP-03-frequency-keypad-warn-allow.html | Direct frequency entry with band validation; warn-and-allow RX-only state, TX hard block state | APPROVED 2026-12-21 (revised frame, ruling 2) |
| WF-APP-04 | WF-APP-04-channel-list.html | Channel list in radio numbering, tone/scan/power badges, empty slots | APPROVED 2026-12-21 |
| WF-APP-05 | WF-APP-05-channel-editor.html | Channel editor covering every field of the memory record, incl. occupied-slot save warning | APPROVED 2026-12-21 (ruling 3: warning stands) |
| WF-APP-06 | WF-APP-06-settings.html | Stock menu map grouped as phone settings, menu numbers kept for cross-reference | APPROVED 2026-12-21 |
| WF-APP-07 | WF-APP-07-status.html | Status: battery, RSSI, board temp, identity/firmware (incl. FD6818B ID readback), BLE link, self-test | APPROVED 2026-12-21 |
| WF-APP-08 | WF-APP-08-firmware-update.html | OTA over BLE (field) or Wi-Fi (bench): phases, progress, preconditions, rollback note | APPROVED 2026-12-21 |
| WF-APP-09 | WF-APP-09-data-messages.html | Public build messaging: plain text over the FSK modem, delivery states, energy per message | APPROVED 2026-12-21 |
| WF-APP-10 | WF-APP-10-semantic-messages-private.html | PRIVATE BUILD VARIANT: MPCodec conversation view with semantic indicators and session gate gauge | APPROVED 2026-12-21 |

Superseded frames (kept for the record, not approved to build from):

| Frame | File | Status |
|---|---|---|
| WF-APP-03 (original) | WF-APP-03-frequency-keypad.html | SUPERSEDED 2026-12-21 by WF-APP-03-frequency-keypad-warn-allow.html, per ruling 2. The original drew out-of-band entry as a full block; the ruling changed the behavior, so the frame was redrawn and re-approved under a fresh file name. |

## Decisions: owner rulings, 2026-12-21 (questions closed)

The owner approved all 10 frames with the 3 recommended rulings:

1. **Phone PTT: KEPT.** The hold-to-talk button on WF-APP-02 stands as
   drawn. The phone PTT is a kept capability even though the stock radio
   never had it; stock parity governs the radio's own features, not a ban
   on additions the owner asked for.
2. **Out-of-band entry: WARN-AND-ALLOW for receive, HARD BLOCK on
   transmit.** An entry outside the radio's stored limits (e.g. 118.0000)
   is allowed for receive with a warning, and the VFO is marked RX-only;
   transmit at such a frequency is hard blocked, enforced by the firmware,
   with its own blocked state shown in the app. WF-APP-03 was redrawn to
   this behavior (see the superseded-frames table above).
3. **Occupied channel saves: the warning stands as drawn.** WF-APP-05's
   occupied-slot save warning stays; the app does not silently
   double-write. The partial save behavior is proven hardware behavior,
   and the editor says so instead of hiding it.
