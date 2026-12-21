<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# Implementation Plan: UV-5RX MPCodec Radio (own-controller build)

**Branch**: `001-uv5rx-mpcodec-radio` | **Date**: 2026-12-21 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `specs/001-uv5rx-mpcodec-radio/spec.md`

## Summary

Replace the UV-5RX's undocumented OTP stock MCU (KDHM8F3K8) with an
ESP32-S3 module that drives the radio's FD6818B RF transceiver (BK4829
register-compatible, FSK packet modem in silicon) directly, running the
MPCodec exact codec and rendezvous/energy transport on top. The work is
evidence-first: a complete signal census from bus captures of the stock
firmware precedes any board design; a flying-wire prototype precedes the
carrier; signed A/B OTA with BLE as the field path is designed in from
the first prototype, not bolted on. Technical approach: ESP-IDF on the
ESP32-S3, the program's portable C99 transport core reused unchanged,
the FD6818B driver written from this unit's own captured init set and
register behavior, checked against the public BK4829 datasheet, the
circulating FD6818B register definition, and the open community drivers.

## Technical Context

**Language/Version**: C (ESP-IDF 5.x) for firmware; the codec/transport
core is the program's existing portable C99 (malloc-free, host-tested,
77 checks). Host tooling in Python 3 (capture decode, census tooling,
gate harness), reusing the protocol suite's conventions.
**Primary Dependencies**: ESP-IDF OTA components (`esp_ota_ops`,
app rollback support), ESP-IDF NimBLE stack for BLE OTA, mbedTLS for
image signature verification (ESP-IDF signed-app scheme), the public
BK4829 datasheet (DS-BK4829-E01 V1.0), the FD6818B Registers Definition
document (2025/1/11), and open reference drivers (amoxu UV-5RM/5RH RE
project's BK4829 port, Aura fd6818b branch, RadioFoundry measured
FD6818 notes) as cross-checks only.
**Storage**: ESP32-S3 module flash (WROOM-1, 8-16 MB variants): A/B OTA
application partitions, NVS for configuration and rendezvous state, a
small data partition for the message store-and-forward queue and the
update/health log. The radio's stock configuration image lives in the
program archive, not on the device; the device carries only the
calibration-derived values the census maps from it.
**Testing**: host unit tests for the C99 core and the driver logic
(mock bus); bench tests with a logic analyzer (bus truth), a
current-limited supply with logging (power truth), a dummy load and a
reference receiver/SDR (RF truth); the frozen-corpus gate harness for
FR-031; scripted OTA fault-injection tests for FR-023/FR-024.
**Target Platform**: ESP32-S3 module on (stage 1) a development board
wired to the radio's QFP-44 pads and (stage 2) a custom interposer /
carrier in the stock MCU footprint, inside the unmodified UV-5RX case,
powered from the stock BL-5 pack.
**Project Type**: embedded firmware + one small PCB (stage 2).
**Performance Goals**: FR-003 standby budget (44 mW average design
budget, 10-day target on 13.32 Wh); 1200 baud class FSK packet
operation (2400 a bench question); 1,000-frame packet test at bench
with packet error rate, airtime, and joules per delivered byte
reported; BLE OTA of a full application image in field conditions.
**Constraints**: nothing is ever written to the stock MCU or uploaded
to a stock radio by this project; transmit only cabled/attenuated or
into a dummy load until SC-005 measurements exist; amateur-band
profile is plaintext with station ID (FR-032); no protection attacks
(K-2); bench steps needing hands on the unit are scheduled with the
owner.
**Scale/Scope**: one radio (unit 1, the teardown unit), one
replacement controller, one carrier revision expected (two budgeted),
one peer path for packet tests. Hobby research program; the record is
kept to paper standard (see the journey log).

## Constitution Check

Project governance (from the program's standing rules and the RE plan):

- **Spec before build**: this package exists before any controller
  hardware is ordered or fitted. PASS.
- **Evidence labels**: every material claim in the design carries
  proven / reported / inferred status and a falsifier in
  [claims.md](./claims.md). PASS.
- **Preservation before modification**: unit 1's configuration is
  preserved twice with matching hashes before any board work
  (done 2026-12-19, before this spec). PASS.
- **No protection attacks, no leaked vendor material**: the design
  uses only the unit's own captures, public documents, and open
  drivers. PASS.
- **Lawful emissions**: FR-032 profile and dummy-load discipline are
  requirements, not aspirations. PASS.
- **Owner gates**: opening (done, owner's hands, 2026-12-21),
  controller-route ruling (done, 2026-12-21), transmit milestones,
  and any purchase remain the owner's calls. PASS.

## Project Structure

### Documentation (this feature)

```text
specs/001-uv5rx-mpcodec-radio/
├── spec.md              # requirements (FR-001..FR-035, K-1..K-8)
├── plan.md              # this file
├── tasks.md             # ordered task list with acceptance checks
└── claims.md            # AEE claims register: claim, falsifier, test case
```

### Source and bench artifacts (repository / goal workspace)

```text
hidden_files/uv-5rx-teardown/
├── protocol/            # existing: read-only dump, diff, intake, addr probe
├── core/                # existing: portable C99 transport core (reused)
├── census/              # NEW: bus captures (raw), decoded transaction logs,
│                        #      register census, pinout table, signal census doc
├── firmware/            # NEW: ESP-IDF project
│   ├── components/fd6818b/   # RF driver from census data
│   ├── components/mpcodec/   # exact codec + C99 transport core (imported)
│   ├── components/ota/       # BLE + Wi-Fi OTA, signature and health logic
│   └── main/                 # rendezvous scheduler, UI, power management
└── gate/                # existing + NEW: frozen corpus, gate harness runs
```

**Structure Decision**: firmware and census live with the program's
existing teardown tree so the paper record (journey log) can cite one
tree. The ESP-IDF project is a new subtree; nothing in the stock-radio
protocol tooling is modified.

## Design

### D-1 Controller and power architecture

- ESP32-S3-WROOM-1 module (8 MB or 16 MB flash variant; the larger if
  the recognizer model plus two OTA slots plus the message store
  needs it — decided at task T-14 from measured sizes, not guessed).
- Power tree: the stock pack feeds the board's existing rails where
  they suit; the module's 3.3 V rail is gated by the design so that
  deep sleep means the module plus RTC only. The FD6818B's supply
  (3.0-3.6 V, measured on this board during the census) is switched
  by a GPIO-controlled load switch so the RF chip draws nothing
  outside listen/transmit windows. Every switched rail is listed in
  the census with its controlling signal (FR-012 trace output).
- Wake sources: RTC timer (rendezvous schedule), FD6818B interrupt or
  squelch-state line if the trace shows one reachable (else scheduled
  polling inside listen windows only), PTT and side keys (user wake),
  K1 UART activity (bench wake).
- Budget bookkeeping: the firmware integrates pack current estimates
  per state from FR-005's measured table and logs joules per day
  against the FR-003 budget; the 72-hour SC-002 run is the proof, the
  log is the early warning.

### D-2 FD6818B driver

- 3-wire bus from ESP32-S3 GPIOs (bit-banged, as the stock firmware
  does on its board and as the 5RH sibling does; the bus runs at
  about 500 kHz stock, far inside GPIO timing) on the lines the
  census traces to FD6818B pins 25 (SCK), 26 (SCN), 27 (SDATA).
- Initialization replays this unit's captured boot set verbatim,
  then applies BK4829-documented semantics for tuning (0x38/0x39,
  10 Hz units), RSSI (0x67), squelch (0x78, 0x4D-0x4F, state in
  0x0C), CTCSS/CDCSS (0x51/0x52), GPIO band switching (0x33), PA
  bias (0x36), and the modem block (0x58-0x5F). Where the capture and
  the documents disagree, the capture wins and the disagreement is
  recorded (the address-byte encoding disagreement — read bit at
  bit 7 vs R/W at bit 0 — is settled by the boot capture's 0x00 read,
  per the connection guide).
- Chip ID is read at every driver init; a value other than 0x4829
  halts RF bring-up and is reported (FR-011 enforced in code, not
  just in the census).
- The driver is written against a mock-bus host test first (the
  census's decoded transactions are the test fixtures), so register
  sequences are verified on the host before they touch the board.

### D-3 Signal census method

- Captures follow the connection guide's probing order (vias/series
  parts on the three traces first; MCU-end QFP pins second; chip
  pins third; soldered fly wires only after a first successful
  hand-held capture). Analyzer: 4+ channels, >= 25 MSa/s, threshold
  about 1.6 V, trigger on SCN falling, recording started before
  power-on.
- Each matrix action (FR-010) produces: one raw capture file, one
  decoded transaction log (timestamp, direction, address, value),
  and census entries. Raw captures are preserved unedited; decoding
  is a separate, re-runnable step.
- Board-signal work (FR-012 to FR-016) is power-off continuity and
  power-on meter work only, recorded in the pin table and signal
  census with photographs. No rail is powered with the case open
  except under the current-limited bench supply protocol already in
  the program's records.
- Current measurements (FR-005) repeat the program's
  power-measurement protocol on the stock unit first (baseline),
  then on the prototype.

### D-4 OTA design (FR-020 to FR-027)

- **Partitions**: ESP-IDF A/B OTA layout (`ota_0`, `ota_1`), factory
  partition retained only if flash size allows it as a third,
  wired-recovery image; NVS and the message store are outside the
  OTA partitions and are never erased by an update.
- **Signing**: ESP-IDF secure-boot-style signed applications
  (ECDSA signature appended, verified by the bootloader and again by
  the running app before marking an image pending), with the signing
  key held in the program's custody and the anti-rollback secure
  version counter advanced on security-relevant releases. The exact
  secure-boot v2 / flash-encryption posture is set at task T-15 and
  recorded here by amendment; the floor is: unsigned images never
  boot, on either path.
- **BLE OTA (field path)**: a GATT service modeled on the ESP-IDF /
  Nordic DFU pattern: control characteristic (begin, size, hash,
  confirm, abort), data characteristic (sequenced chunks with
  resume), status characteristic (progress, result, running
  version). Transfer is resumable after a link drop; the image is
  hashed on-device over the received bytes before the signature
  check. Pairing requires a physical button press on the radio to
  open a time-boxed update window (no standing BLE attack surface),
  and BLE is otherwise off in rendezvous operation (it would break
  the FR-003 budget if left advertising).
- **Wi-Fi OTA (bench path)**: HTTPS pull or push to the same
  verification code path; Wi-Fi is bench-only and never part of
  field operation or the standby budget.
- **Health check and rollback**: after first boot of a new image,
  the firmware must, inside the confirmation window: read the
  FD6818B ID successfully, restore its configuration and schedule
  from NVS, complete one rendezvous-schedule evaluation, and pass
  its built-in self-test. Only then does it mark the image valid.
  Any failure, hang, or brown-out before that point leaves the
  image pending and the bootloader rolls back on the next reset
  (ESP-IDF app-rollback). Outcomes are written to the update log
  (FR-026) before any subsequent update is accepted.
- **Safe windows**: the updater refuses to start below a pack-voltage
  threshold (set from FR-013's measured divider and the pack's
  discharge curve) or when a rendezvous window falls inside the
  update-plus-confirmation interval; it offers the next safe window
  instead.

### D-5 MPCodec integration

- PHY: FD6818B modem in FSK 1.2K mode first (FFSK and 2.4K are
  measured variants, tasks T-24), sync word and preamble from the
  register definition, hardware CRC on, controller CRC-16 in the
  C99 core retained as the end-to-end check (the two CRCs protect
  different spans; both are charged to overhead in the gate).
- Stack: modem FIFO <-> frame layer (C99 core framing) <-> exact
  codec <-> message store. Rendezvous scheduler owns the radio's
  state machine; the codec never keys the transmitter directly.
- The exact codec integration owed by the program (phrase copy,
  continuations, domain packs) lands in `components/mpcodec` before
  the gate run (task T-26), with the host gate harness re-run on the
  integrated build before any on-air claim.
- Amateur profile (FR-032) is a build-time and run-time property:
  the ham build has no encryption code path for transmitted
  content; station ID is inserted by the frame layer from
  configuration, not by the codec.

### D-6 Front board

- Census first (FR-017): the header/connector between main and front
  boards is traced; if the keypad matrix scans from lines the new
  controller can reach and the LCD's chip-on-board driver speaks
  something decodable from captures, the carrier routes those lines
  to the ESP32-S3 and the stock face is kept.
- Fallback (pre-ruled): a minimal own display (small OLED or
  segment LCD on the carrier, fitted in the case window if geometry
  allows, else a bezel change recorded as a case modification) and
  PTT + side keys + a reduced key set. The fallback decision is a
  census output, recorded with its evidence either way.

## Complexity Tracking

| Violation / risk | Why it is accepted | Simpler alternative rejected because |
|---|---|---|
| Custom carrier PCB (stage 2) | The stock MCU footprint is the only mechanically sound way to put a module in this case long-term | Flying wires forever: unreliable in a carried radio, and the paper's build must be reproducible |
| BLE OTA stack on a power-starved build | Owner requirement (2026-12-21); BLE is windowed and off by default so the budget holds | Cable-only updates fail FR-020 outright |
| Two RF receive paths for packet tests before a second build | The 1,000-frame and gate tests need a peer before two carriers exist | Delaying all RF tests until two full builds exist serializes the whole program behind the hardest step |
| Recognizer kept in scope at all | It is the difference between a text terminal and the MPCodec speech claim; kept small (command/phrase class) and burst-budgeted | Dropping it silently would re-scope the project's headline without an owner ruling |

## Risks carried openly

- The DM-32UV ID discrepancy (C-03's falsifier may fire). Mitigation:
  the census settles it before driver code depends on it.
- Per-board FD6818B init divergence (a sibling project shipped B-chip
  support ~9 MHz off frequency once). Mitigation: this unit's own
  captured init set is the source of truth (FR-035).
- The front-board interface may consume the census budget and still
  fail. Mitigation: the fallback is pre-ruled (FR-017), so failure
  costs a feature, not the project.
- ESP32-S3 sleep current at module level vs the FR-003 budget on the
  real board (regulators, the RF chip's off-state leakage, the stock
  board's other loads). Mitigation: FR-005 measures the stock board
  first, and the prototype measures the swap before the carrier is
  designed; K-5 fires early if the numbers cannot work.

## Amendment 1 note (2026-12-21): codec placement superseded

Under the owner's 2026-12-21 12:28 ET ruling (spec Amendment 1,
FR-043), the source-structure line `components/mpcodec/ # exact
codec + C99 transport core (imported)` and section D-5's statement
that the exact codec "lands in `components/mpcodec`" are
**superseded for the public tree**. The public firmware tree
carries `components/codec_if/` (the codec component interface) and
a null-codec implementation; the C99 transport core stays public
(it is transport, not the codec). The proprietary codec component
is supplied only to the owner's build, from the private MPCodec
repo, by build-time overlay (task T-40). D-5's stack description
otherwise stands, read with "exact codec" meaning "the codec
component behind the interface, present only in owner builds".
Rev-1 scope (stock parity, BLE coupling, Android app) is specced
at FR-040 to FR-042 and tasked at T-38/T-39/T-42; the Android app
lives at `apps/android/` in the public repo.
