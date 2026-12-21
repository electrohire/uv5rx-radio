<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# Tasks: UV-5RX Radio (own-controller build)

Spec: [spec.md](./spec.md) | Plan: [plan.md](./plan.md) | Claims: [claims.md](./claims.md)

Rules for every task: bench steps are done with the owner present or
on his explicit go; transmit steps are into a dummy load or cabled
only until T-28 closes; every task's acceptance check is recorded in
the program record (a dated note or the census), not just performed.
Task IDs are cited by the claims register's test cases.

## Phase 1 - Bus captures and chip confirmation (home bench)

- [ ] **T-01 Boot capture.** Logic analyzer on the three FD6818B bus
  traces per the connection guide (vias/series parts first), trigger
  on SCN falling, recording started before power-on; capture the
  first 5+ seconds of boot.
  *Acceptance*: a decoded transaction log exists; the verbatim init
  write set is preserved as data. (FR-010; TC-01)
- [ ] **T-02 Chip ID readback.** From the T-01 capture (or a
  dedicated early-boot capture), extract the register 0x00 read.
  *Acceptance*: the readback value is on record. Expected 0x4829; any
  other value fires claim C-03's falsifier and stops Phase 3 until
  the driver basis is re-ruled. (FR-011; TC-02)
- [ ] **T-03 Address-encoding settlement.** From the same frames,
  determine which address encoding the stock firmware uses (read bit
  at bit 7, or R/W at bit 0 of a shifted byte).
  *Acceptance*: the encoding is stated in the census with the frame
  bytes that prove it. (FR-010; TC-01)
- [ ] **T-04 Tuning matrix captures.** Tune 146.520 -> 223.500 ->
  350.000 -> 440.000 MHz (receive only), one capture per step;
  include small frequency steps at one band edge for field fitting.
  *Acceptance*: frequency registers and the fitted programming
  formula are in the census, labeled proven/inferred; band-switch
  writes (expected on FD6818B GPIO register 0x33) are identified.
  (FR-010; TC-03)
- [ ] **T-05 Power-toggle capture.** HIGH -> LOW -> HIGH at one
  frequency.
  *Acceptance*: the PA/bias fields that move (expected register
  0x36 and/or gain fields) are in the census. (FR-010; TC-03)
- [ ] **T-06 Squelch-event capture at 350 MHz.** Receive a signal at
  350.000 MHz until squelch opens; capture the bus throughout.
  *Acceptance*: the squelch/RSSI read pattern is in the census, and
  the capture states what the 350 MHz path switches in, resolving
  the signal-vs-birdie-vs-image question as far as bus evidence can.
  (FR-010; TC-03)
- [ ] **T-07 PTT capture.** Key into a dummy load, LOW power, 2
  seconds, capture the full key/unkey sequence.
  *Acceptance*: transmit-enable, deviation/modem, and teardown
  register sequences are in the census. (FR-010; TC-03)
- [ ] **T-08 CTCSS and scan captures.** Change a channel's CTCSS
  tone; start and stop a scan.
  *Acceptance*: sub-audio register writes and the per-step retune
  write set are in the census, or their absence is recorded.
  (FR-010; TC-03)
- [ ] **T-09 Negative controls.** Volume up/down and backlight
  on/off captures.
  *Acceptance*: the census records that these controls do not appear
  on the RF bus (or records the writes if they do). (FR-010; TC-03)

## Phase 2 - Pinout trace and signal census

- [ ] **T-10 MCU pinout trace.** Power-off continuity from the
  QFP-44 pads to: the three bus lines, power rails and their
  switches, reset, crystal, the front-board connector, PTT, side
  keys, battery-sense divider, K1 jack lines, and the audio control
  points.
  *Acceptance*: a pin table with per-pin evidence (continuity,
  photo, or inferred-with-reason) is filed in the census. (FR-012;
  TC-04)
- [ ] **T-11 Battery divider measurement.** Locate the pack-voltage
  sense point, measure divider ratio at two pack voltages.
  *Acceptance*: ratio and ADC point on record; the FR-025 update
  voltage threshold is derivable from it. (FR-013; TC-04)
- [ ] **T-12 Audio path trace.** Trace the mic line to a
  controller-reachable ADC point; confirm the receive path through
  the MIX D2822M; determine the 3PEAK LM2904B's role by tracing its
  inputs and outputs.
  *Acceptance*: each of the three items is stated in the census as
  traced, or as a named unknown with its consequence. (FR-015;
  TC-04)
- [ ] **T-13 Front-board interface investigation.** Trace the
  main-to-front-board connector; capture keypad presses and display
  changes if a bus or scan lines are reachable.
  *Acceptance*: a written verdict: stock face reusable (with the
  interface described) or fallback invoked under FR-017, with the
  evidence. (FR-017; TC-05)
- [ ] **T-14 Stock power baseline.** Whole-radio current in every
  FR-005 state, stock unit, per the program's power-measurement
  protocol.
  *Acceptance*: the measured table is filed; the stock standby
  figure the K-5 3x comparison uses is named. (FR-005; TC-06)
- [ ] **T-15 Census freeze and carrier inputs.** Assemble the signal
  census document (register census, pin table, board signals, power
  table, unknowns with fallbacks); select the ESP32-S3 module flash
  size from measured firmware + model + partition needs; record the
  OTA security posture (signing scheme, anti-rollback) as a plan
  amendment.
  *Acceptance*: the census is complete per SC-004 or the gaps are
  named unknowns with fallbacks; no carrier design starts before
  this task closes. (FR-010..FR-017; TC-04, TC-05)

## Phase 3 - Dev-prototype bring-up (flying-wire stage)

- [ ] **T-16 Bench rig.** Current-limited supply in place of the
  pack, analyzer and meter points repeatable, dummy load cabled.
  *Acceptance*: the rig powers the opened board at pack voltage
  with a current ceiling, and the stock firmware still boots and
  operates the radio on the rig before any modification. (TC-07)
- [ ] **T-17 Stock MCU isolation.** Remove or isolate the KDHM8F3K8
  per the stage-1 plan; wire the ESP32-S3 dev board to the QFP-44
  pads for power, ground, the three bus lines, and the wake inputs
  found in T-10.
  *Acceptance*: the board powers from the new controller's rails
  with no contention on the bus (analyzer shows the bus idle until
  the ESP32-S3 drives it). (FR-001, FR-002; TC-07)
- [ ] **T-18 Driver host tests.** FD6818B driver written against
  the mock bus; the census's decoded transactions are the fixtures.
  *Acceptance*: host tests pass: init replay matches the captured
  init set byte for byte; tune/power/squelch sequences match the
  matrix captures. (TC-08)
- [ ] **T-19 Boot + ID milestone.** Firmware boots on the dev board,
  initializes the FD6818B from the captured init set, reads the
  chip ID.
  *Acceptance*: readback equals the T-02 value (expected 0x4829);
  current draw recorded. This is RE plan milestone 1. (TC-09)
- [ ] **T-20 Tune and receive.** Program frequencies from the
  fitted formula; open squelch on a known signal; read RSSI.
  *Acceptance*: received frequency agrees with a reference
  receiver on the same signal at 146.520 and at 350.000 MHz; the
  350 MHz question is closed with the T-06 evidence. (TC-10)
- [ ] **T-21 Sleep and wake.** Deep-sleep state entered; wake on
  RTC schedule and on user input demonstrated; sleep and listen
  currents measured on the prototype.
  *Acceptance*: measured standby projection against FR-003 is
  computed from prototype numbers and recorded, pass or fail.
  (FR-003, FR-004; TC-11)

## Phase 4 - Transmit and modem

- [ ] **T-22 Dummy-load transmit.** Key at LOW on an authorized
  segment into the dummy load from the new firmware.
  *Acceptance*: output frequency and power measured; no
  out-of-segment content observed on the bench receiver.
  (TC-12)
- [ ] **T-23 Calibration mapping check.** Compare the new firmware's
  transmit/receive behavior against the stock unit's preserved
  configuration values (deviation, power, squelch thresholds) and
  name any discrepancy.
  *Acceptance*: mapping table filed; discrepancies named or K-4
  invoked in writing. (FR-035; TC-12)
- [ ] **T-24 1,000-frame modem test.** FD6818B FSK modem, fixed
  short frames with sync, CRC, sequence numbers, 1200 baud class,
  unit to peer path and back, cabled/attenuated or dummy-load
  radiated on the bench.
  *Acceptance*: 1,000 frames each way with packet error rate,
  airtime, and joules per delivered byte reported. FFSK and 2400
  variants measured if 1200 passes. (FR-030; TC-13)

## Phase 5 - OTA implementation and tests

- [ ] **T-25 Partition and signing setup.** A/B OTA layout flashed;
  signing key generated and held per the T-15 posture; bootloader
  rollback support enabled and demonstrated with a deliberately
  unconfirmed image on the bench supply.
  *Acceptance*: an image that never marks itself valid is rolled
  back automatically on reset, and the event is in the update log.
  (FR-023, FR-024; TC-14)
- [ ] **T-26 Wi-Fi OTA cycle (bench path).** Full update over
  Wi-Fi: transfer, verify, boot, health check, mark valid, version
  report.
  *Acceptance*: the cycle completes and FR-026's report fields are
  all present in the log. (FR-022, FR-026; TC-15)
- [ ] **T-27 BLE OTA cycle (field path).** Full update over BLE
  from a phone-class device, Wi-Fi disabled on both ends, update
  window opened by the radio's physical button.
  *Acceptance*: the cycle completes end to end; configuration,
  calibration-derived settings, and the rendezvous schedule are
  verified unchanged afterward. (FR-021; TC-16)
- [ ] **T-28 OTA fault battery.** (a) Corrupted image; (b) wrongly
  signed image; (c) transfer interrupted at about 50% (link drop,
  then battery pull on the bench supply); (d) valid image that
  hangs before its health check; (e) update attempted below the
  pack-voltage threshold and inside a rendezvous window.
  *Acceptance*: (a) and (b) are refused with the running image
  untouched; (c) boots the last confirmed image and the transfer
  resumes or restarts cleanly on the next attempt; (d) rolls back
  automatically and reports the rollback; (e) is refused with the
  next safe window offered. (FR-023..FR-026; TC-17)
- [ ] **T-29 Wired recovery proof.** From a state with both OTA
  slots deliberately invalidated on the bench, reflash a signed
  image over the K1/UART path.
  *Acceptance*: the unit returns to service by wire alone.
  (FR-027; TC-18)

## Phase 6 - Codec integration and the gate

- [ ] **T-30 Exact codec integration.** Phrase copy, continuations,
  and domain packs integrated into the exact codec in
  `components/codec`; host gate harness re-run on the integrated
  build.
  *Acceptance*: host results filed; no on-air claim is made from
  host numbers. (FR-034; TC-19)
- [ ] **T-31 Rendezvous transport on air (bench).** The C99 core's
  framing, ACK/repair, and rendezvous scheduling run over the
  T-24 modem path between the unit and the peer path.
  *Acceptance*: a scripted message exchange completes with
  divergence repair exercised (an injected state mismatch is
  detected and repaired), and joules per message are logged.
  (FR-030, FR-033; TC-20)
- [ ] **T-32 The gate run.** Frozen corpus (212 messages) exchanged
  on real silicon under rendezvous operation, all overhead
  charged, against the best compressed-text baseline.
  *Acceptance*: SC-001's numbers are computed and published in the
  program record, pass or fail, with raw logs preserved.
  (FR-031; TC-21)
- [ ] **T-33 72-hour standby run.** Rendezvous standby on the pack,
  instrumented.
  *Acceptance*: SC-002's average is computed against the FR-003
  budget and published, pass or fail. (FR-003; TC-22)
- [ ] **T-34 Emission measurements.** Output frequency, power, and
  spurious content on every enabled band, dummy load and bench
  receiver.
  *Acceptance*: SC-005 table filed; any out-of-limit result stops
  on-air work until resolved. (FR-032; TC-23)

## Phase 7 - Carrier (stage 2)

- [ ] **T-35 Carrier design.** Interposer/carrier in the QFP-44
  footprint from the frozen census (T-15), including the FR-017
  outcome (stock-face lines or own-display provision) and the OTA
  button and K1 routing.
  *Acceptance*: design reviewed against the census line by line;
  every census signal the carrier must carry appears on the
  schematic. (FR-002; TC-24)
- [ ] **T-36 Carrier bring-up.** Fit the carrier; repeat T-19,
  T-20, T-24, T-27 acceptance checks on the carrier build.
  *Acceptance*: all four re-pass on the carrier; the flying-wire
  prototype is retired or kept as the bench unit, recorded.
  (TC-24)
- [ ] **T-37 As-built record.** Photographs, BOM, firmware version,
  partition map, signing-key custody note, and the unit's final
  configuration state filed; the journey log updated.
  *Acceptance*: another builder could reproduce the unit from the
  record alone. (TC-24)

## Ordering constraints (summary)

T-02 gates Phase 3. T-15 gates T-35. T-19 gates T-20..T-24.
T-24 gates T-31; T-30 and T-31 gate T-32. T-25 gates T-26..T-29.
Kill criteria K-2, K-4, K-5, K-6, K-7 can stop the program at any
phase; a stop is recorded with the last verified measurement.

## Phase 8 - Rev-1 parity, BLE coupling, Android app, codec boundary (Amendment 1, 2026-12-21)

Added under the owner's 2026-12-21 12:28 ET ruling (spec FR-040 to
FR-046). **T-30 is amended by T-40**: the exact codec is integrated
only in the owner's private build; the public tree receives the
codec interface and the null-codec stub. T-30's host-harness work
still runs, against the owner's build.

- [ ] **T-38 Rev-1 stock parity matrix.** Build the FR-040 feature
  list into a test matrix; run every row against a stock unit and
  against the rev-1 build (carrier build after T-36; a prototype
  pre-pass after T-20 is allowed but does not close the task).
  Settings rows are checked against the config map's values and
  encodings; channel rows against the session-proven save/delete
  semantics.
  *Acceptance*: every row passes, or stands as a recorded parity
  exclusion with its evidence and ruling (FR-040). (TC-25)
- [ ] **T-39 Android app.** FIRST: rendered wireframes for every app
  surface, claims and test cases registered, **approved by frame
  name before any app code is written** (standing UI governance;
  this task does not start its build step without that approval on
  record). Then build the app in the public repo (`apps/android/`)
  against the FR-041 protocol: VFO control, channel programming,
  settings, telemetry, BLE OTA flow.
  *Gate status (2026-12-21)*: the frame-approval gate is SATISFIED.
  The owner approved all 10 frames by name (WF-APP-01..WF-APP-10) on
  2026-12-21, with 3 rulings: (1) phone PTT kept as drawn on
  WF-APP-02; (2) out-of-band entry is warn-and-allow for receive with
  a hard block on transmit, and WF-APP-03 was redrawn to that behavior
  as WF-APP-03-frequency-keypad-warn-allow.html, the approved frame of
  record (the original WF-APP-03 frame is superseded and kept for the
  record); (3) the occupied-slot save warning on WF-APP-05 stands as
  drawn. Approval of record: docs/app-wireframes/INDEX.md.
  *Acceptance*: the TC-27 session passes end to end with the
  approved frames matching the shipped surfaces. (FR-042; TC-27)
- [ ] **T-40 Codec component boundary.** Implement the FR-043 codec
  interface in the public firmware tree with the null-codec
  implementation; the public build links the stub and provides the
  FR-044 plain data mode; the owner's build process (private)
  supplies the proprietary component from the private codec repo
  by build-time overlay. Audit tooling: tree scan + artifact
  symbol/string scan, runnable in one command.
  *Acceptance*: TC-26 passes: no codec material in the public tree
  or artifacts, and the non-codec feature checklist is identical
  between public and owner builds. **This task gates any public
  release tag.** (FR-043, FR-044; TC-26)
- [ ] **T-41 Mod guide completion and reproducibility review.**
  Keep `docs/mod-guide.md` current as photos land (QFP pad
  close-ups, bus-trace vias, front-board connector, the two
  unidentified parts, case screw locations); each photo closes its
  marked placeholder. Run the TC-28 review with a reviewer who has
  only the repo.
  *Acceptance*: TC-28 passes, or every failing step is amended and
  re-reviewed. (FR-045; TC-28)
- [ ] **T-42 BLE coupling protocol.** Implement the FR-041 GATT
  service in firmware and write its public specification
  (`docs/ble-protocol.md`): services, characteristics, state and
  telemetry model, availability policy and its power cost.
  *Acceptance*: the document alone is sufficient for the T-39 app
  build to be written against; the TC-27 session runs over this
  implementation. (FR-041; TC-27)

## Ordering constraints (Amendment 1 additions)

T-40 gates any public release tag. T-39's build step is gated on
wireframe approval by frame name. T-38 closes only on the carrier
build (T-36). T-42 precedes T-39's build step. T-41 runs at every
phase close (FR-045), not once.

## Phase 9 (Amendment 3, provisional, 2026-12-21)

- **T-43** KISS TNC over BLE (FR-047): implement the KISS framing on the BLE coupling; interop-test against APRSdroid and WoAD (C-28).
- **T-44** CHIRP retention (FR-048): keep the clone-protocol server in the replacement firmware against the parity memory layout; round-trip test with the real CHIRP (C-29).
- **T-45** CAT over USB serial (FR-049): first extension after rev 1; Hamlib/flrig control of frequency, mode, and PTT; the USB audio question is a carrier-board input, not part of this task.

