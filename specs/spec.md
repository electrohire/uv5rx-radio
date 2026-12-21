# Feature Specification: UV-5RX MPCodec Radio (own-controller build)

**Feature Branch**: `001-uv5rx-mpcodec-radio`
**Created**: 2026-12-21
**Status**: Draft, owner-directed 2026-12-21
**Input**: Owner order 2026-12-21: spec the ESP32-S3 controller replacement for
Tristen's Baofeng UV-5RX (S/N 5RX251241703, "unit 1") in spec-kit + AEE form;
OTA updates are required, and BLE OTA is specifically required. Evidence base:
`files/uv-5rx-internal-firmware-teardown-plan.md`,
`files/uv-5rx-reverse-engineering-plan.md`, `files/uv-5rx-firmware-candidates.md`,
`files/uv-5rx-fd6818b-research.md`, `files/uv-5rx-fd6818b-connection-guide.md`,
and the unit 1 records under `hidden_files/uv-5rx-teardown/dumps/2026-12-19-unit1/`.

## Settled inputs (not re-opened by this spec)

- The stock MCU is a **KDHM8F3K8** (QFP-44, photo-proven 2026-12-21), an
  undocumented one-time-programmable part. Baofeng's own FAQ states the series
  firmware cannot be updated. The clone protocol exposes exactly the
  0x0000-0x2000 configuration space and nothing else (address probe,
  2026-12-20); the program ROM is not readable over the cable. **No version of
  this project flashes, patches, or reads out the stock MCU.** Own firmware
  means a replacement controller (RE plan route (b), ruled in by the owner
  2026-12-21).
- The RF transceiver is an **FD6818B** (photo-proven), register-compatible
  with the Beken **BK4829**: register 0x00 is expected to read back 0x4829,
  the control bus is a 3-wire serial bus on chip pins 25 (SCK), 26 (SCN,
  active low), 27 (SDATA), and a complete FSK packet modem lives at registers
  0x58-0x5F. A conflicting report exists (DM-32UV units reading 0x4819 on both
  FD variants), so the identification is confirmed on this unit by capture,
  not assumed (FR-010, claim C-03).
- The board is a **5RM3.V03.6** (silkscreen, dated 24.04.24). The battery is
  a BL-5 pack, 7.4 V, 1800 mAh, **13.32 Wh**.
- The unit's full stock configuration is preserved and hash-verified:
  baseline image SHA-256
  `4707c951ef122e8c509aabe6cc7ebaf2a54050c68342aab31e70c4cec66d7ad3`
  (2026-12-19) and post-session final image
  `62f275a0279471ff6f12109449c3b91b41614a1ace1babd25c149571670e2ced`
  (2026-12-20). Nothing has ever been uploaded to the radio by this program.

## User Scenarios & Testing

### User Story 1 - A phone-free MPCodec radio in the UV-5RX case (Priority: P1)

A licensed amateur operator carries the modified UV-5RX with no phone, no
laptop, and no infrastructure. The radio wakes on a pre-agreed rendezvous
schedule, exchanges MPCodec semantic messages with a peer unit over the
FD6818B FSK modem at the lowest energy per delivered message the link allows,
identifies itself as required on amateur bands, and otherwise sleeps. Between
rendezvous windows the radio must survive 10 days on its 13.32 Wh pack.

**Why this priority**: this is the project's reason to exist. Every other
story serves it.

**Independent Test**: two units (or one unit plus a bench loopback through a
second RF path) exchange the frozen 212-message corpus end to end on real
silicon with all overhead charged, and the standby budget is measured over a
72-hour instrumented run and extrapolated against the 10-day requirement.

**Acceptance Scenarios**:

1. **Given** two built units on a lawful amateur data segment (starting
   segment 223.52-223.64 MHz, per the program's spectrum research),
   **When** the frozen corpus is exchanged in rendezvous operation,
   **Then** every message is recovered exactly, and total on-air bits are
   within the hard gate of FR-031.
2. **Given** a unit in rendezvous standby with the schedule running,
   **When** its current draw is integrated over 72 hours,
   **Then** the implied 10-day consumption is within the pack budget of
   FR-003 with the stated reserve.
3. **Given** a transmission is made, **When** its content is examined,
   **Then** it is plaintext, publicly documented, non-obscuring, carries
   station identification, and stays inside authorized segments, bandwidth,
   and spurious limits.

### User Story 2 - The firmware can be updated in the field, over BLE (Priority: P1)

The owner updates the radio's firmware standing in a field with no Wi-Fi
access point, no cable, and no computer: a phone or tablet pushes a signed
image over Bluetooth Low Energy, the radio verifies it, boots it, reports its
version and health, and if the new image fails to boot or fails its health
check, the radio returns to the previous image by itself. A rendezvous
schedule is never silently broken by an update.

**Why this priority**: owner requirement, stated 2026-12-21: "OTA is also
required, make sure we have BLE OTA too." A radio whose controller cannot be
updated without a bench and a soldering iron cannot carry a research codec
whose wire format is still evolving.

**Independent Test**: a full BLE OTA cycle from a phone-class device with
Wi-Fi disabled on both ends, followed by a forced-failure update (corrupted
image, then an image that hangs before its health check) proving rejection
and automatic rollback.

**Acceptance Scenarios**:

1. **Given** a unit running version N and a signed version N+1 image,
   **When** the image is transferred over BLE and the update is confirmed,
   **Then** the unit boots N+1, reports version N+1 and a passing health
   check, and retains its configuration, calibration-derived settings, and
   rendezvous schedule.
2. **Given** an image with an invalid signature or a corrupted payload,
   **When** it is offered over BLE or Wi-Fi, **Then** the unit refuses it
   and continues running version N untouched.
3. **Given** a validly signed image that boots but never confirms health,
   **When** the confirmation window expires, **Then** the unit rolls back
   to version N automatically and reports the rollback at the next contact.
4. **Given** a rendezvous window falls inside a pending update's quiet
   period, **When** the window arrives, **Then** the schedule runs on the
   currently confirmed image; the update waits for a safe window.

### User Story 3 - The board is fully known before the carrier is designed (Priority: P2)

Before any custom carrier board is laid out, the project holds a complete,
evidence-labeled inventory of everything the new controller must drive or
read: the FD6818B's full register behavior on this board across the capture
matrix, the stock MCU's pin functions at the QFP-44 footprint, and every
board-level signal (power, keys, audio, programming port). Nothing the
carrier needs is discovered after the carrier exists.

**Why this priority**: the carrier is the one irreversible, money-and-weekends
step. The census is cheap; a wrong carrier is not.

**Independent Test**: the census document is checked line by line against the
captures and meter records it cites; every line is labeled proven, reported,
or unknown-with-fallback.

**Acceptance Scenarios**:

1. **Given** the capture matrix has run, **When** the census is reviewed,
   **Then** the FD6818B chip ID readback on this unit is on record, the
   verbatim boot initialization set is preserved, and each register touched
   by tuning, power, squelch, and transmit actions is labeled with its
   evidence.
2. **Given** a board signal cannot be characterized, **When** the census is
   reviewed, **Then** it appears as a named unknown with a named fallback
   (as the front-board LCD does, FR-017), never as a silent gap.

### Edge Cases

- **Chip ID readback is not 0x4829** (the DM-32UV discrepancy): the BK4829
  identification fails on this board; driver work stops and the register map
  is rebuilt from captures alone before any transmit test. (Claim C-03.)
- **The front-board keypad/LCD interface cannot be decoded**: the build
  falls back to a minimal own display and a reduced key set (FR-017). The
  radio still meets Stories 1 and 2; it loses the stock face.
- **An update is interrupted mid-transfer** (battery removed, range lost):
  the unit must boot the last confirmed image; a partial image is never
  booted.
- **Battery voltage sags during a transmit or an update**: the update path
  refuses to start below a defined pack-voltage threshold, and the
  rendezvous scheduler sheds transmit work before it sheds listening.
- **Calibration data does not transfer cleanly to the new controller's
  register values**: transmit milestones stop at the dummy-load stage until
  the discrepancy is named and resolved (kill criterion K-4).
- **A second unit is not available for the gate run**: a bench loopback
  through a second RF path (a second FD6818B-class radio or an SDR-based
  channel) is acceptable for framing and transport tests, but the FR-031
  gate is only claimed on two real units or is reported as not yet run.

## Requirements

### Functional Requirements

**Controller and power**

- **FR-001**: The stock KDHM8F3K8 is fully replaced as the radio's
  controller by an **ESP32-S3 module (WROOM-1 class)**. The stock MCU is
  never flashed, patched, or relied on at runtime. Two masters on the
  FD6818B bus are prohibited; the replacement is a replacement, not a
  coexistence.
- **FR-002**: The build proceeds in two stages. Stage 1 (prototype): the
  stock MCU is removed or isolated and an ESP32-S3 development board is
  wired to the QFP-44 pads (flying-wire prototype). Stage 2 (carrier): a
  small interposer or carrier board in the KDHM8F3K8 footprint, designed
  only after the pinout trace (FR-012) and the signal census (FR-010 to
  FR-017) are complete.
- **FR-003**: **Standby power budget (derived requirement).** The pack is
  13.32 Wh. The 10-day rendezvous standby target therefore allows a total
  average draw of 13.32 Wh / 240 h = **55.5 mW**, from which a 20% reserve
  is withheld, giving a **design budget of 44 mW average** for the whole
  radio in rendezvous standby, including the controller, the RF chip's
  gated rails, regulator quiescent draw, and all wake/listen activity on
  the agreed schedule. Any design element that cannot fit inside this
  budget is cut or re-ruled by the owner; the budget is not renegotiated
  silently.
- **FR-004**: The controller's deep-sleep draw must be in the ESP32-S3
  class (order 10 uA at the module rail) with wake on (a) the rendezvous
  RTC schedule and (b) an interrupt line from the RF chip or a board
  signal, so that listening windows, not idle current, dominate the
  standby budget.
- **FR-005**: Whole-radio current is measured and recorded in every power
  state the design uses (off, deep sleep, rendezvous listen, squelch-open
  receive, backlight/display on, transmit at both stock power levels into
  a dummy load), before and after the controller swap, so the energy
  claims rest on this unit's measurements, not class figures.
- **FR-006**: Ruled-out alternatives, with reasons, are part of this
  requirement and are not re-litigated without new evidence:
  (a) **Linux SoMs (Raspberry Pi CM4/CM5 class)** idle at roughly 2-3 W,
  about 40-50x the FR-003 total budget; the pack would be exhausted in
  roughly 5 hours of idle. Ruled out on power.
  (b) **Stock MCU reflash**: impossible; OTP, undocumented, no toolchain
  (settled input).
  (c) **Piggyback coexistence with the stock MCU live**: two masters on
  one 3-wire bus, and the stock chip contributes nothing the design
  needs. Ruled out.
  (d) **STM32N6** is the named step-up only if the on-device recognizer
  outgrows the ESP32-S3; it is not the starting part, because the MPCodec
  prototype codebase and toolchain already run on ESP32-S3 (T-Deck) and
  continuity is worth more than the N6's neural accelerator until a
  measurement says otherwise.
- **FR-007**: The controller must have enough compute and memory for, in
  priority order: the FD6818B driver and modem framing; the exact codec
  and wire format of FR-030 (the program's portable C99 core measures
  8,670 bytes of host object code and about 8 KB of decoder SRAM, which
  is trivial against the S3); the rendezvous and energy scheduler; and a
  small on-device recognizer (TFLite Micro / ESP-SR class) inside the
  burst-energy budget. General open-ended speech recognition is **not**
  a requirement of this spec.

**Signal census (all of FR-010 to FR-017 complete before carrier design)**

- **FR-010**: **FD6818B register census.** The stock firmware's traffic on
  the 3-wire bus is captured and decoded across the RE plan's capture
  matrix: boot untouched; tuning across 146.520, 223.500, 350.000, and
  440.000 MHz; HIGH to LOW power toggle; a squelch-opening receive at
  350.000 MHz; PTT into a dummy load at LOW for 2 seconds; CTCSS change;
  scan start/stop; plus volume and backlight actions as negative
  controls. The verbatim boot initialization set is preserved as data,
  and every register the matrix touches is entered in the census as
  proven, inferred, or unknown.
- **FR-011**: **Chip ID confirmation.** The first capture must record the
  FD6818B register 0x00 readback on this unit. Expected value 0x4829. Any
  other value falsifies the BK4829 identification for this board and
  triggers the edge-case path in this spec.
- **FR-012**: **MCU pinout trace.** The KDHM8F3K8's QFP-44 pin functions,
  as far as the carrier needs them, are established by power-off
  continuity checks from the FD6818B bus lines, power rails, reset,
  crystal, keypad/LCD connector, audio control, PTT, and battery-sense
  points identified in the teardown photographs. The trace is recorded
  as a pin table with per-pin evidence.
- **FR-013**: **Battery sensing.** The stock battery-voltage divider (or
  its absence) is located, its ratio measured, and its ADC point named,
  so the new firmware's fuel gauge and the MPCodec energy accounting
  price against measured pack voltage on this unit.
- **FR-014**: **Keys and controls.** PTT, the side keys, and the volume
  knob (switch and wiper, as an analog input if it is a potentiometer)
  are characterized as controller inputs, with their board connection
  points named.
- **FR-015**: **Audio path and recognizer input.** The microphone line is
  traced to a point where the controller's ADC can sample it (the
  recognizer input), the receive-audio path through the MIX D2822M
  amplifier is confirmed, and the role of the front-board **3PEAK
  LM2904B** dual op-amp is determined by tracing, not guessed. Whether
  the FD6818B's own audio output (including its FSK-out-for-RX-test
  routing) is a useful ADC source is recorded either way.
- **FR-016**: **K1 port reuse.** The Kenwood K1 two-pin jack's UART path
  is characterized for reuse as the new controller's wired console and
  recovery path (the same FTDI cable class already in the program's
  possession), including its behavior at the new controller's boot.
- **FR-017**: **Front-board keypad/LCD interface (named open unknown).**
  The interface between the main board and the front board (keypad
  matrix and the chip-on-board LCD driver) is investigated by capture
  and continuity work during the census. **Fallback, pre-ruled**: if the
  interface cannot be decoded with reasonable effort, the build uses a
  minimal own display and reduced key set, and the stock face is
  abandoned. This fallback does not block Stories 1 or 2 and does not
  require a new owner ruling to invoke, but invoking it is recorded.

**OTA (owner requirement, 2026-12-21)**

- **FR-020**: **OTA is a hard requirement.** The radio's firmware must be
  updatable over the air after the carrier build; a build that can only
  be updated by opening the case or attaching a bench cable does not
  satisfy this spec.
- **FR-021**: **BLE OTA is required** as the infrastructure-free field
  path: a complete firmware update over Bluetooth Low Energy from a
  phone-class device, with no Wi-Fi access point, no cable, and no
  computer assumed present.
- **FR-022**: **Wi-Fi OTA** is provided as the bench path (higher
  throughput, same image format, same signature and rollback rules).
- **FR-023**: **A/B partitions with automatic rollback.** The ESP32-S3
  flash layout provides two OTA application partitions. A new image is
  written to the inactive partition, verified, and booted once as
  pending-confirm; if it does not mark itself valid after passing its
  health check inside the confirmation window, the bootloader returns
  to the previous image automatically. A partial or interrupted
  transfer is never booted.
- **FR-024**: **Signed images.** Every OTA image, on both paths, is
  cryptographically signed; the device verifies the signature before
  writing and again before first boot of the new image. Unsigned or
  corrupt images are refused and the running image is untouched.
  Secure-boot / flash-encryption configuration is recorded in the plan;
  the anti-rollback version counter is enabled so a signed but obsolete
  image cannot be replayed after a security-relevant update.
- **FR-025**: **Safe update windows.** An update never preempts or
  silently breaks the rendezvous schedule: updates are applied only in
  a declared safe window (adequate pack voltage, no rendezvous window
  inside the update-plus-confirmation interval), and the schedule,
  configuration, and calibration-derived settings survive every update,
  successful or rolled back.
- **FR-026**: **Version and health reporting.** After any update attempt
  the device reports, at the next BLE/Wi-Fi contact and in its wired
  console log: running version, partition state, health-check result,
  and whether a rollback occurred. A silent update outcome is a defect.
- **FR-027**: **Recovery floor.** If both OTA partitions were ever
  unusable, the wired K1/UART path (FR-016) must still accept a bench
  reflash of a signed image. OTA is the field path, not the only path.

**MPCodec integration**

- **FR-030**: **PHY.** The FD6818B's built-in FSK packet modem
  (registers 0x58-0x5F: preamble and sync word, hardware CRC, TX/RX
  FIFOs, FSK 1.2K/2.4K and FFSK modes) is the physical layer. Planning
  rate is 1200 baud class; 2400 is a bench question, not an assumption.
  The program's portable C99 transport core (plaintext framing with
  station ID and CRC-16, Hamming(12,8), shared-state repair seam,
  cumulative ACK with selective retransmit, millijoule energy
  optimizer, rendezvous drift math, store-and-forward) runs on top,
  hardware-agnostic as written.
- **FR-031**: **The standing hard gate (unchanged from the program's
  prior work).** On at least 200 held-out messages (the frozen corpus:
  212 real messages, 43,115 words), with **all** overhead charged
  (preamble, sync, station ID, FEC, ACKs, rendezvous cost), total
  on-air bits must be **at most 60%** of the best compressed-text
  baseline for medium and long messages and **at most 80%** for short
  messages, with **exact recovery** of every message, measured on
  **real silicon** (this build), not on a host. Failing the gate is a
  reportable result, not a defect to be tuned away by re-measuring;
  the compressed-text fallback mode remains in the build regardless.
- **FR-032**: **Amateur-band profile (lawful emissions).** On amateur
  bands the transmitted profile is plaintext, publicly documented, and
  non-obscuring: no encryption or obfuscation of message content,
  CRC-based integrity only, station identification in every session,
  licensed control operators, and operation inside authorized data
  segments (starting segment 223.52-223.64 MHz), bandwidth, and
  spurious limits. The encrypted MPCodec envelope used elsewhere in
  the MPCodec program is **never** transmitted on amateur bands; it is
  confined to shielded bench testing or another lawful authorization.
- **FR-033**: **Rendezvous and energy scheduling are the headline
  behavior.** The firmware's first-class job is energy per intelligible
  message: synchronized sleep/wake rendezvous with drift handling,
  burst transmission, adaptive transmit power where the link allows,
  and per-message joule accounting against FR-013's measured pack
  voltage. The value analysis on record (2026-12-16) found sleep and
  rendezvous worth more than codec bits; the demo and the paper lead
  with standby, codec rate second.
- **FR-034**: **Exact codec.** Message recovery is byte-exact (the
  program's exact-text construction, proven in prototype 2026-12-17),
  with phrase copy, continuations, and domain packs integrated into the
  exact codec before the FR-031 gate run, per the program's owed-work
  list. A lossy or approximate recovery does not satisfy the gate.
- **FR-035**: **Stock-radio coexistence of knowledge.** The preserved
  stock configuration image remains the source of per-unit calibration
  and limits for the new firmware. How each calibration value maps to
  FD6818B register values is established from the census (FR-010), not
  assumed from sibling radios; per-board init values come from this
  unit's own captures, checked against the open BK4829/FD6818B drivers.

**Kill criteria (carried from the teardown and RE plans, updated 2026-12-21)**

- **K-1 (FIRED, route changed)**: The MCU is OTP/undocumented with no
  debug or bootloader route. Fired 2026-12-21 by photo identification
  of the KDHM8F3K8. Consequence already taken: the stock-MCU firmware
  route is dead; this spec's replacement route is the successor, under
  the owner's 2026-12-21 ruling.
- **K-2 (standing)**: Readout or write protection prevents a lawful
  clean-firmware route. This project does not attack protection: no
  glitching, decapping, or leaked vendor material, at any stage.
- **K-3 (DISCHARGED)**: The RF chip is AT1846S class with no internal
  data path. Discharged 2026-12-21: the chip is an FD6818B with a full
  FSK packet modem. The criterion is retained here so the discharge is
  on the record.
- **K-4 (standing)**: Calibration or factory service data cannot be
  preserved or mapped well enough for clean, lawful emissions.
- **K-5 (standing)**: Whole-radio sleep current is so high that
  rendezvous duty cycling cannot beat stock standby by at least 3x
  (see also FR-003's absolute budget; both must hold).
- **K-6 (standing)**: Emissions cannot be kept inside authorized
  amateur segments, bandwidth, spurious limits, and identification
  rules.
- **K-7 (standing, adapted)**: The FD6818B's behavior on this board
  cannot be characterized well enough by the capture matrix to drive
  it lawfully and reliably (the RE plan's unidentified-chip criterion,
  narrowed now that the chip is identified: what must not survive the
  census is an unexplainable init or tuning behavior, not an unknown
  name).
- **K-8 (new, OTA)**: If BLE OTA with signed images and automatic
  rollback cannot be demonstrated on the chosen controller, the
  controller choice fails the owner's 2026-12-21 requirement and is
  re-ruled before carrier design. (The ESP32-S3's OTA support makes
  this unlikely; the criterion exists so the requirement has teeth.)

### Success Criteria

- **SC-001**: A built unit completes the FR-031 gate run on real
  silicon: >=200 held-out messages, all overhead charged, <=60%
  (medium/long) and <=80% (short) of the best compressed-text baseline,
  exact recovery, and the result (pass or fail) is published in the
  program record with its raw numbers.
- **SC-002**: A built unit in rendezvous standby measures inside the
  FR-003 design budget (44 mW average) over a 72-hour instrumented run,
  supporting the 10-day standby claim with the stated reserve.
- **SC-003**: A full BLE OTA cycle and a forced-failure rollback are
  demonstrated and logged (FR-021, FR-023, FR-026), with Wi-Fi
  disabled throughout the BLE test.
- **SC-004**: The signal census is complete: every FR-010 to FR-017
  item is proven, or is a named unknown with its pre-ruled fallback
  invoked and recorded.
- **SC-005**: Transmit tests into a dummy load measure output
  frequency, power, and spurious content inside amateur limits on
  every band the build enables, with calibration provenance stated.

### Assumptions

- The owner performs or attends the bench steps that need hands on the
  unit (bus capture sessions, MCU removal, carrier fitting); those
  steps are scheduled with him, not delegated to batch jobs.
- A second FD6818B-class receive path (second unit on the same route,
  or an SDR bench path) is available for packet tests before a second
  full build exists.
- Transmit work is cabled, attenuated, or into dummy loads until the
  SC-005 measurements exist; on-air tests happen only on lawful
  segments under the owner's license.
- The frozen corpus and the compressed-text baselines from the
  program's 2026-12-17 work are reused as-is for the FR-031 gate; no
  new corpus is collected for this spec.

## Out of Scope

- Any modification of, or firmware for, the stock KDHM8F3K8.
- General open-ended speech recognition or a voice assistant.
- Encrypted transmission on amateur bands, in any mode.
- A production product, a second radio model, or a kit for other
  owners' radios.
- The MPCodec wire-format redesign owned by the main MPCodec program;
  this spec consumes the exact codec and wire format as its input.
