<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# AEE Claims Register: UV-5RX MPCodec Radio

Spec: [spec.md](./spec.md) | Plan: [plan.md](./plan.md) | Tasks: [tasks.md](./tasks.md)

Rules: every material claim the build rests on is listed here with
its evidence status, the observation that would falsify it (its
falsifier), and at least one named test case (TC-xx, executed by the
task cited) that can produce that observation. A claim whose
falsifier fires is not argued with; the linked spec section's
fallback or kill path runs. Statuses: **PROVEN** (measured on unit 1
or read from a primary artifact in hand), **REPORTED** (named
external source, not verified here), **INFERRED** (reasoning from the
above), **OPEN** (test not yet run).

## Test cases (index)

| ID | Test case | Run by |
|---|---|---|
| TC-01 | Boot capture decodes to a complete init transaction set | T-01, T-03 |
| TC-02 | Register 0x00 readback recorded from unit 1's own bus | T-02 |
| TC-03 | Capture-matrix register attribution (tune, power, squelch, PTT, CTCSS, scan, negative controls) | T-04..T-09 |
| TC-04 | Pinout, battery-divider, and audio traces verified by continuity/meter | T-10..T-12 |
| TC-05 | Front-board interface verdict from trace/capture evidence | T-13 |
| TC-06 | Stock whole-radio current table measured in all FR-005 states | T-14 |
| TC-07 | Bench rig powers the board; bus contention-free after MCU isolation | T-16, T-17 |
| TC-08 | Driver host tests against captured transaction fixtures | T-18 |
| TC-09 | Prototype boot + chip ID milestone | T-19 |
| TC-10 | Tune/receive agreement with a reference receiver at 146.520 and 350.000 MHz | T-20 |
| TC-11 | Prototype sleep/wake currents and FR-003 projection | T-21 |
| TC-12 | Dummy-load transmit measurements and calibration mapping | T-22, T-23 |
| TC-13 | 1,000-frame modem test, each way, with PER/airtime/joules | T-24 |
| TC-14 | Unconfirmed image rolls back automatically; event logged | T-25 |
| TC-15 | Full Wi-Fi OTA cycle with complete version/health report | T-26 |
| TC-16 | Full BLE OTA cycle, Wi-Fi disabled, state verified unchanged | T-27 |
| TC-17 | OTA fault battery (corrupt, mis-signed, interrupted, hanging, unsafe-window) | T-28 |
| TC-18 | Wired K1/UART recovery from both-slots-invalid state | T-29 |
| TC-19 | Integrated exact codec passes host gate harness (no on-air claim) | T-30 |
| TC-20 | Rendezvous transport exchange with injected divergence repaired | T-31 |
| TC-21 | FR-031 gate run on real silicon, frozen corpus, all overhead charged | T-32 |
| TC-22 | 72-hour rendezvous standby run against the FR-003 budget | T-33 |
| TC-23 | Emission measurements on every enabled band | T-34 |
| TC-24 | Carrier design review and carrier re-pass of TC-09/TC-10/TC-13/TC-16 | T-35..T-37 |

## Claims

### Platform claims (settled before this spec)

**C-01. The stock MCU cannot host custom firmware.**
The KDHM8F3K8 is a one-time-programmable, undocumented part; Baofeng's
series FAQ states the firmware cannot be updated; no toolchain, debug
interface, or bootloader route exists in any record the program holds.
Status: **PROVEN** (photo identification 2026-12-21; FAQ and absence of
documentation per the tools package and candidate dossier).
Falsifier: a public datasheet, toolchain, or demonstrated reflash of a
KDHM8F3K8. Consequence if fired: route (a) of the RE plan reopens and
this spec's replacement premise is re-ruled. No test case is scheduled;
the claim is load-bearing history, rechecked only if a falsifier
surfaces. (Spec: Settled inputs; K-1.)

**C-02. The clone protocol exposes exactly 0x0000-0x2000 and no window
onto the program ROM.**
Status: **PROVEN** (address probe 2026-12-20: eight out-of-range reads
plus a boundary-crossing read, all serving 0xFF past 0x2000;
`PROBE-2026-12-20.md`).
Falsifier: any read outside 0x0000-0x2000 returning non-0xFF unit data.
Consequence if fired: the ROM question reopens. No test case scheduled;
the probe script remains in `protocol/` if re-verification is wanted.
(Spec: Settled inputs.)

**C-03. Unit 1's FD6818B is BK4829 register-compatible, and its
register 0x00 reads 0x4829.**
Status: **REPORTED** (amoxu BK4829-driver port onto an FD6818B radio;
MM9PDY marking-to-readback measurements; the FD6818B register
definition), with a **conflicting report** on record (DM-32UV units
reading 0x4819 on both variants). Not yet proven on unit 1.
Falsifier: unit 1's own register 0x00 readback is anything other than
0x4829. Consequence: the BK4829 driver basis is withdrawn for this
board; the register map is rebuilt from captures alone before any
transmit test (spec edge case; K-7 review).
Test case: **TC-02** (T-02).

**C-04. The FD6818B contains a complete FSK packet modem (registers
0x58-0x5F) usable as the MPCodec PHY.**
Status: **REPORTED** (FD6818B register definition and BK4829 datasheet:
preamble/sync, hardware CRC, TX/RX FIFOs, FSK 1.2K/2.4K and FFSK modes).
Falsifier: on unit 1, modem-mode frames cannot be exchanged at 1200
baud class with hardware CRC passing, over 1,000 frames each way, at a
packet error rate the transport can repair (operationally: the T-24
test cannot complete, or PER after repair exceeds 10%).
Consequence: FR-030 falls to an audio-path data mode or the project
re-rules; the modem premise of the paper is withdrawn.
Test case: **TC-13** (T-24).

**C-05. The stock firmware's bus traffic fully determines a working
init and tuning sequence for this board.**
Status: **OPEN** (method proven on sibling boards per the amoxu and
RadioFoundry work; not yet run on unit 1).
Falsifier: after replaying the captured init set verbatim, the
prototype cannot tune and receive in agreement with a reference
receiver at two spot frequencies. Consequence: K-7 review; init
provenance is re-examined before any further driver work.
Test cases: **TC-01** (T-01/T-03), **TC-08** (T-18), **TC-10** (T-20).

**C-06. The FD6818B bus on this board is on chip pins 25/26/27
(SCK/SCN/SDATA) at a 3.0-3.6 V logic level.**
Status: **REPORTED** (BK4829 datasheet pin table and supply range;
FD6818B package marking read on unit 1). Pin-level continuity on this
board not yet measured.
Falsifier: continuity from the traced bus lines lands on different
chip pins, or the measured rail at the chip is outside 3.0-3.6 V.
Consequence: the connection guide is corrected from the measurement
before any capture is trusted.
Test cases: **TC-03** (T-04, trace sanity), **TC-04** (T-10).

### Power claims

**C-07. The 10-day standby target implies a 55.5 mW total average
ceiling, and 44 mW is the right design budget.**
Status: **PROVEN as arithmetic** (13.32 Wh pack nameplate / 240 h;
20% reserve is a stated design choice, not a measurement).
Falsifier: the pack's measured usable capacity at standby discharge
rates is materially below nameplate (operationally: the T-33 run's
integrated consumption implies under 8 days even at budget).
Consequence: the target is re-ruled by the owner with the measured
capacity; FR-003 is amended, not silently missed.
Test case: **TC-22** (T-33), supported by **TC-06** (T-14).

**C-08. An ESP32-S3 build can meet the FR-003 budget in rendezvous
standby on this board.**
Status: **INFERRED** (module deep-sleep figures are datasheet class;
the board's other loads are unmeasured until T-14/T-21).
Falsifier: the prototype's measured standby projection exceeds
44 mW average on the agreed schedule, or the 72-hour run does.
Consequence: K-5 review; load-shedding redesign or owner re-rule of
the 10-day target. Linux SoMs remain ruled out regardless (C-09).
Test cases: **TC-11** (T-21), **TC-22** (T-33).

**C-09. Linux SoMs (Pi CM4/CM5 class) cannot meet the standby
budget.**
Status: **PROVEN as arithmetic on reported figures** (2-3 W idle vs
a 55.5 mW ceiling is a ~40-50x miss; no plausible schedule closes
it).
Falsifier: a measured Linux-SoM build on this pack demonstrating
10-day rendezvous standby. Consequence: FR-006(a) is re-ruled.
No test case scheduled; the burden is on the falsifier.
(Spec: FR-006.)

**C-10. Rendezvous duty cycling beats stock standby by at least 3x
on this unit.**
Status: **OPEN** (the program's value analysis models it; the stock
baseline is unmeasured until T-14).
Falsifier: measured stock standby average is already within 3x of
the built unit's measured rendezvous standby average.
Consequence: K-5 fires; the energy headline of the project is
withdrawn and the paper leads with a different result.
Test cases: **TC-06** (T-14), **TC-22** (T-33).

### Board-signal claims

**C-11. The KDHM8F3K8's needed pin functions can be traced well
enough to design the stage-1 wiring and the stage-2 carrier.**
Status: **OPEN**.
Falsifier: at census freeze (T-15), any signal the carrier must
carry is neither traced nor covered by a pre-ruled fallback.
Consequence: carrier design does not start (T-15 gate); the gap is
named and either worked or the affected feature is cut by ruling.
Test case: **TC-04** (T-10..T-12).

**C-12. The microphone reaches a point the new controller's ADC can
sample, so a small on-device recognizer is physically possible.**
Status: **OPEN** (the LM2904B's role is untraced; the FD6818B's
FSK-out audio routing is documented but unmeasured here).
Falsifier: the T-12 trace finds no mic-path node reachable without
board modification beyond the carrier's scope, at a level the ADC
can use. Consequence: the recognizer is cut from this build; input
is keys and canned/domain phrases only, and the paper's speech
claim is scoped accordingly.
Test case: **TC-04** (T-12).

**C-13. The front-board keypad/LCD interface is either decodable or
cleanly replaceable.**
Status: **OPEN** (named unknown, FR-017; the chip-on-board LCD
driver is unidentified).
Falsifier: the T-13 investigation shows the stock face cannot be
driven **and** the case geometry admits no own-display fallback.
Consequence: the build proceeds headless-with-keys only if the
owner rules it; otherwise the carrier waits on a case solution.
Test case: **TC-05** (T-13).

**C-14. The K1 jack can serve as the new controller's wired console
and recovery path.**
Status: **INFERRED** (the stock clone UART runs over this jack at
9600 baud; the new controller's UART can be routed to the same
contacts per the T-10 trace).
Falsifier: the T-29 recovery test cannot reflash a signed image
over the K1 path from a both-slots-invalid state.
Consequence: FR-027 fails; a dedicated recovery header is added to
the carrier design before T-35 closes.
Test cases: **TC-04** (T-10), **TC-18** (T-29).

### OTA claims

**C-15. A complete firmware update can be delivered over BLE alone,
in field conditions.**
Status: **OPEN** (ESP32-S3 BLE OTA is a documented platform
capability; undemonstrated on this build).
Falsifier: the T-27 cycle cannot complete end to end with Wi-Fi
disabled on both ends, at phone-class range, without a cable.
Consequence: K-8 fires; the controller choice is re-ruled before
carrier design.
Test case: **TC-16** (T-27).

**C-16. A bad update can never brick the radio: unsigned, corrupt,
interrupted, and non-confirming images all leave a bootable,
previously confirmed image running.**
Status: **OPEN**.
Falsifier: any arm of the T-28 fault battery ends with the unit
unbootable, running an unconfirmed image, or requiring board-level
intervention. Consequence: the OTA design is reworked and the
battery re-run in full; the carrier does not ship on a partial
pass.
Test case: **TC-17** (T-28), supported by **TC-14** (T-25).

**C-17. Updates preserve configuration, calibration-derived
settings, and the rendezvous schedule.**
Status: **OPEN**.
Falsifier: after the T-27 cycle, any of the three differs from its
pre-update state without a logged, intended migration.
Consequence: FR-025 fails; the NVS/data-partition design is fixed
and T-27 re-run.
Test case: **TC-16** (T-27).

**C-18. An update is never applied in an unsafe window.**
Status: **OPEN**.
Falsifier: in T-28 arm (e), an update starts below the voltage
threshold or overlapping a rendezvous window. Consequence: FR-025
fails; the safe-window logic is a release blocker.
Test case: **TC-17** (T-28).

### Codec and value claims

**C-19. The exact codec plus transport meets the standing hard gate
on this build.**
Total on-air bits, all overhead charged, <=60% of the best
compressed-text baseline (medium/long) and <=80% (short), exact
recovery, >=200 held-out messages, real silicon.
Status: **OPEN, with adverse prior evidence stated plainly**: every
prior host-side run of this gate failed (best 72-82% on the frozen
corpus in the 2026-12-17 exact/ARM proof; 63.6-92.4% range across the
reconfiguration leg's stronger baselines). The claim is that the
owed integration work (phrase copy, continuations, domain packs,
C-20's wire savings) closes the gap on this hardware. It may not.
Falsifier: the T-32 gate run's published numbers exceed either
threshold or any message fails exact recovery. Consequence: the
gate failure is published as the result; the build keeps the
compressed-text fallback as its primary mode and the MPCodec claim
is scoped to what the numbers support.
Test case: **TC-21** (T-32), supported by **TC-19** (T-30).

**C-20. The compact wire format cuts session overhead materially
against the recorded MPCodec device format.**
Status: **PROVEN in prototype accounting** (2026-12-02 record:
135,520 -> 52,080 bits per 160-chunk session, -61.6%, ACKs 41,472
-> 160 bits; plaintext prototype, no encryption charged, short
preamble unvalidated at the time).
Falsifier: on the T-31 bench exchange, measured session overhead
with the compact format is not below the recorded format's
accounting for the same messages. Consequence: the wire-format
change is not adopted; the gate run uses whichever format measures
better, and the discrepancy is reported.
Test case: **TC-20** (T-31).

**C-21. Rendezvous and sleep, not codec bits, are the largest
energy lever on this radio.**
Status: **REPORTED from the program's own value analysis**
(2026-12-16: stock standby ~1,998 J/hour modeled; the entire codec
saving on a medium message is about one minute of stock standby).
The stock figure is a class figure, not yet this unit's
measurement.
Falsifier: T-14's measured stock standby and T-33's measured
built-unit figures show codec airtime energy dominating standby
energy at the reference message rate. Consequence: the paper's
emphasis is reordered to match the measurements.
Test cases: **TC-06** (T-14), **TC-22** (T-33).

**C-22. The amateur-band profile stays lawful by construction.**
Transmitted content on amateur bands is plaintext, documented,
non-obscuring, identified, and inside authorized segments and
limits.
Status: **OPEN** (design property; verified by measurement and
inspection, not by a single run).
Falsifier: any transmitted test artifact contains encrypted or
obscured content, lacks station ID, or measures outside segment,
bandwidth, or spurious limits. Consequence: K-6 fires; on-air work
stops until the artifact is explained and the build corrected.
Test cases: **TC-23** (T-34), plus artifact inspection at T-31/T-32.

**C-23. Calibration provenance is preserved through the controller
swap.**
Status: **OPEN** (the stock image is preserved and hashed; the
mapping to register values is census work).
Falsifier: T-23 finds a transmit or receive discrepancy against the
stock behavior that cannot be attributed to a named register value
or setting. Consequence: K-4 review; transmit milestones hold at
the dummy-load stage.
Test case: **TC-12** (T-22, T-23).

## Claim count

23 claims (C-01..C-23): 5 PROVEN (two of them proven as arithmetic
on stated figures, C-07 and C-09; one proven in prototype
accounting, C-20), 4 REPORTED, 2 INFERRED, 12 OPEN. Every OPEN
claim names its test case above; every test case names its task
in tasks.md.

## Amendment 1 additions (2026-12-21): parity, coupling, codec boundary, documentation

Added under the owner's 2026-12-21 12:28 ET ruling (spec Amendment
1, FR-040 to FR-046). New test cases:

| ID | Test case | Run by |
|---|---|---|
| TC-25 | Rev-1 stock parity matrix: every FR-040 feature exercised on a stock unit and on the rev-1 build, behavior compared line by line | T-38 |
| TC-26 | Public-build codec-boundary audit: public tree scanned for codec material; public firmware artifact scanned for codec symbols/strings; full non-codec feature checklist run on the public (null-codec) build | T-40 |
| TC-27 | BLE coupling + Android app session: the app drives every FR-040 control surface over BLE; radio state and app readback compared after each action; telemetry agreement checked | T-39, T-42 |
| TC-28 | Mod-guide reproducibility review: a reviewer with only the repo documents and photos identifies every chip and connection point and follows each disassembly step | T-41 |

**C-24. Rev-1 can reach full stock feature parity on the
replacement controller.**
Status: **OPEN** (the feature set is evidence-mapped in FR-040;
nothing is built yet). Known soft spots, named in advance: FM
broadcast receive depends on identifying the unidentified MSOP-10
tuner candidate; the stock face depends on the FR-017 investigation
(C-13); settings fields the config map labels UNKNOWN are
uncharacterized.
Falsifier: any FR-040 feature fails the TC-25 matrix for a
hardware or interface reason (not merely "not yet implemented") —
for example the tuner cannot be identified or driven, or a stock
behavior traces to hardware the replacement does not have.
Consequence: that feature becomes a recorded parity exclusion
under FR-040 with its evidence; if the failing feature is core
(dual VFO, channels, tones, scan), the rev-1 premise is re-ruled
by the owner before the carrier ships.
Test case: **TC-25** (T-38).

**C-25. The public build contains no MPCodec code and loses no
non-codec feature.**
Status: **OPEN** (the boundary is specified at FR-043; no build
exists yet).
Falsifier: the TC-26 audit finds codec source, objects, symbols,
or assets in the public tree or the public build's artifacts; or
the non-codec feature checklist differs between the public build
and the owner's build in anything but the codec modes.
Consequence: the boundary is redesigned and the audit re-run in
full before any public release is tagged; a public artifact found
to contain codec material is withdrawn and the incident recorded
in the journey log.
Test case: **TC-26** (T-40).

**C-26. BLE coupling and the Android app can operate the radio's
full control surface without breaking the standby budget.**
Status: **OPEN**.
Falsifier: the TC-27 session finds an FR-040 control the app
cannot exercise over BLE; or the standby projection with the
FR-041 default BLE availability policy in force exceeds the
FR-003 budget when re-measured under TC-22 conditions.
Consequence: the coupling protocol is extended, or the BLE
availability policy is re-ruled by the owner with the budget
consequence stated; rev-1 does not ship claiming both app
coupling and the 10-day standby until one of them measures true.
Test cases: **TC-27** (T-39, T-42), supported by **TC-22** (T-33).

**C-27. The published breakdown and mod guide are sufficient for
an independent builder to reproduce the hardware identification
and connection steps.**
Status: **OPEN** (the teardown record and photos exist; the mod
guide is a skeleton with marked photo placeholders as of
2026-12-21).
Falsifier: the TC-28 review finds a step, identification, or
connection point that cannot be followed from the documents and
photographs alone. Consequence: the guide is amended and the
review re-run before the phase closes (FR-045); a step that needs
a photograph gets one, or is rewritten until it does not.
Test case: **TC-28** (T-41).

## Claim count (updated by Amendment 1, 2026-12-21)

27 claims (C-01..C-27): the original 23 (5 PROVEN, 4 REPORTED,
2 INFERRED, 12 OPEN) plus 4 OPEN claims added by Amendment 1
(C-24..C-27), each with its falsifier and named test case
(TC-25..TC-28) above.
