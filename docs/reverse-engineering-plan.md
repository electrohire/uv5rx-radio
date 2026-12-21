<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# Baofeng UV-5RX reverse-engineering and own-firmware plan

Date: 2026-12-18

Status: plan only. Nothing in this document authorizes opening the radio, writing to it, or transmitting with it. Each physical step names its own approval gate. This plan is the companion to the internal-firmware teardown plan (`uv-5rx-internal-firmware-teardown-plan.md`); its kill criteria, spectrum rules, and safety rules carry over unchanged.

Direction from Tristen, 2026-12-18: no public firmware file or updater has been found for this radio. If none exists, we reverse engineer how the board works, and we create our own firmware. This plan defines what "reverse engineer how the board works" actually consists of, in what order the work is safe to do, and the point at which we will know whether own firmware can run on the stock board at all.

## Where we stand

### Proven about Tristen's unit

- Model UV-5RX, classic case and keypad, plain segment LCD with blue backlight, no color display.
- Firmware string, read from the hold-3 and hold-6 power-on screens and concatenated: **BFB298210223MU**. The same 14 bytes live in the configuration image at 0x1EF0.
- Two transmit power levels, HIGH and LOW. SAVE offers OFF/1/2/3/4, ABR offers OFF/1 through 10, menu map is the classic UV-5R family map.
- Battery BL-5, 7.4 V, 1800 mAh. No FCC ID printed on the under-battery label. No USB-C port. Classic Kenwood K1 two-pin speaker/mic jack on the side.
- Band acceptance, tested receive-only from the keypad: 118.000, 200.000, 223.500, 350.000, and 146.520 MHz all accepted and displayed. At 350.000 MHz the green receive LED lit and a tone was audible, meaning the receiver genuinely opened squelch there. Whether that was a real signal, an internal birdie, or an image response is not yet distinguished.
- CHIRP family is WP970I: 8 KiB configuration space, 9600 baud clone protocol over the K1 jack, configuration map and firmware-string location as recorded in the teardown plan. A read-only dump script with a send allowlist and no upload path is built and mock-tested, ready for the first cable session.

### Proven about the family, not about this unit

- A documented teardown of a different BFB298 UV-5R (CHIRP issue 10505) found an MCU marked **KDHM8F3K8**, for which no datasheet has been located, no external EEPROM (that MCU carries an internal EEPROM area), and a broadcast FM chip marked 5807M.
- The earlier BFB297 generation of the classic UV-5R used an ELAN **EM78P568**, an 8-bit microcontroller with one-time-programmable (OTP) ROM.
- FCC ID 2AJGM-5RX exists as a Part 15B scanning-receiver grant, but its accessible exhibits did not identify any chip, and no public firmware file, updater, teardown, or internal photograph has been found for the current UV-5RX/5RX (research 2026-12-16 and 2026-12-17).

### Inference, labeled as such

- The BFB298 firmware string, the classic menu map, and the 2-power configuration together make it likely that Tristen's board belongs to the same broad classic family as the torn-down BFB298 unit. "Likely" is the strongest word the evidence supports.
- Real reception at 350 MHz fits the BK4819 or FD6818 class of RF chip better than a plain AT1846S, which has no 350-390 MHz coverage in its standard form. This is a fit argument, not an identification.

### Unknown, and decisive

- The exact MCU, its architecture, whether its program memory is flash or OTP, and whether any writer, debug, or bootloader route exists for it.
- The exact RF chip and its control bus.
- Whether Tristen's tri-band board matches the torn-down BFB298 board at all. His radio accepts 200-260 MHz and receives at 350 MHz; the torn-down unit was a dual-band radio. The boards may differ in the RF section, the MCU, or both.

Every step below exists to convert those unknowns into facts in the cheapest, least destructive order.

## 1. What "know how the board works" decomposes into

Six separable bodies of knowledge. Each one has its own method and its own evidence standard, and none of them substitutes for another.

1. **Configuration and calibration map.** The full 8 KiB configuration image: which bytes are channels and settings (already mapped by CHIRP), and which opaque bytes are factory or service data such as squelch thresholds, band limits, deviation, power, or RSSI calibration. CHIRP names some of these and proves none of the calibration roles. The deliverable is an annotated map where every region is labeled proven, inferred, or unknown, with the whole raw image preserved per unit before anything else happens.
2. **MCU-to-RF-chip control bus protocol.** The physical bus (which wires, which signaling), the transaction format (addressing, read/write framing, data width), and the register semantics: what gets written to tune, to change power, to open squelch, to key the transmitter. The deliverable is a register map for the actual RF chip, built from captures on this board, not copied from a sibling.
3. **RF chip identification.** Two independent routes that must agree: the marking on the package, and the chip's behavior on the bus (chip-ID register if one exists, register layout, frequency programming format). Either route alone is a hypothesis.
4. **Audio path.** Where microphone audio goes, where receive audio comes out, which nodes are analog, what levels and bandwidth they carry, and whether any audio node reaches an MCU analog input. This decides whether any internal data mode beyond the RF chip's own modem, and any speech experiment, is possible at all.
5. **Keypad and LCD drive.** The keypad matrix scan arrangement and the LCD segment drive: whether the MCU drives segments directly or through a controller, and what the segment map is. Own firmware cannot present a user interface without this, and it is the least documented part of every radio in this family.
6. **Power states and current draw.** Whole-radio current in off, sleep, squelched receive, open receive at fixed volume, backlight on and off, and transmit at both power levels into a dummy load, plus which blocks the stock firmware gates in each state and which regulator or switch controls each rail. This is the input to every energy claim in the project, and it is measurable without knowing a single chip.

Items 1 and 6 are obtainable with the case closed. Items 2 through 5 need bus access, which in practice means opening the radio (section 3) unless a test point happens to be reachable another way, which is not expected.

## 2. Non-invasive reverse engineering first

Everything in this section is case-closed, read-only, and already within standing approvals. It runs before any request to open the radio, because its results decide whether opening is worth doing.

### 2.1 Cable dump and analysis

- Run the prepared read-only dump (CHIRP download first, then the project script, per the protocol record in `hidden_files/uv-5rx-teardown/protocol/`). Two captures, hashes must match, whole 8 KiB plus the 8 identification bytes preserved before anything else in this plan proceeds.
- Confirm the firmware bytes at 0x1EF0 match the screen string BFB298210223MU. A mismatch is a finding, not an error to work around.
- Diff the image against published WP970I-family images from other units to separate family constants from per-unit data. Regions that vary per unit and are not channels or settings are calibration candidates; they get labeled candidates, not conclusions.
- Change one front-panel setting at a time (a menu value, a saved channel, a power-on message line), re-dump, and diff. Each controlled change that moves exactly the expected bytes is a proven map entry. This is how the settings region stops being CHIRP's claim and becomes our measurement.
- Treat the auxiliary regions (0x1F00-0x1FC0 and the gaps) as read-only forever at this stage. A sibling BFB298 unit is documented corrupting its auxiliary area on upload; this project uploads nothing.

### 2.2 CHIRP protocol evidence

The clone protocol itself is evidence about the firmware's structure: the radio speaks a block-read protocol over a 9600 baud UART on the K1 jack, answers an 8-byte identification, and exposes its whole configuration space to any host that knows the magic. That tells us the stock firmware contains a clone-mode routine with full configuration access, which matters in two ways. First, the configuration (including whatever calibration lives in it) is fully preservable and restorable through a documented, non-destructive path, independent of the MCU question. Second, if a stock bootloader or service mode exists on this board, the K1 UART is the most likely place it would announce itself; listening on that port at power-on, receive-only, is a legitimate non-invasive probe and is part of this phase.

### 2.3 Behavior inferred from stock CPS operations

Using CHIRP (download only) and, if it can be obtained, the vendor CPS, observe what operations the stock firmware supports and how the image changes: band-limit fields, squelch threshold tables, power-on messages, DTMF and PTT-ID structures. Each supported operation is a proven statement about a firmware feature and a configuration field. What this cannot give us: register-level RF behavior, calibration meaning, or anything about the MCU. It bounds the problem; it does not solve it.

### 2.4 What non-invasive work cannot decide

It cannot identify the MCU's program memory type, cannot identify the RF chip, and cannot produce a register map. When sections 2.1 to 2.3 are done, the open unknowns will be exactly the chip-level ones. That is the point at which opening the radio becomes the only remaining source of evidence, and the request to Tristen is made with this section's results in hand.

## 3. The opening step

**Gate: this step requires Tristen's explicit go, naming the unit, before it happens.** The standing rule is unchanged: no opening, flashing, or transmitting beyond a written plan and his approval. This section is that written plan's opening portion.

Preconditions, all from section 2: the unit's configuration image is captured twice with matching hashes and stored in the as-built record; the unit is photographed externally (labels, jack, antenna, battery); the unit is designated in writing as the teardown unit, distinct from any unit kept stock as a reference.

Procedure:

1. Power off, battery removed. Photograph each stage of disassembly before touching the next fastener or connector, so reassembly is reversible from the photographs alone.
2. Photograph both PCB sides at the highest resolution available, overall and in overlapping close tiles, before any cleaning or probing. Board revision markings, silkscreen references, and any date or lot codes are recorded verbatim.
3. Read and record every chip marking exactly as printed, including faint or partial laser etching (raking light and multiple angles before concluding a marking is absent). The targets, in order: the MCU (largest logic package), the RF transceiver, any SOIC-8 memory part, the broadcast FM chip, the LCD and its driver arrangement, the audio amplifier, and the voltage regulators.
4. Identify test pads and unpopulated headers: clusters of small pads near the MCU are candidate debug or programming points; pads on the RF bus lines are candidate probe points. Record their positions against silkscreen references. No pad is assumed to be a debug port from appearance alone.
5. Power-off continuity and resistance checks only, to associate pads with MCU pins and bus lines. No power is applied with the case open until a separate bench step with a current-limited supply is written and approved.
6. Reassemble, or leave disassembled only if Tristen rules the unit stays a bench unit. Record the as-built state either way.

Acceptance: MCU marking, RF chip marking, memory part (or proven absence of an external one), and board revision are on record from photographs, or the specific reason a marking cannot be read is recorded. If the MCU marking matches the KDHM8F3K8 or EM78P568 class, section 5's gate is evaluated immediately, before any bus work is scheduled.

## 4. Bus-level reverse engineering

This is where the RF register map comes from. It assumes the opening step is done and the board is on the bench under a current-limited supply, per the power-measurement protocol already written for this project. Transmit captures are made keying into a dummy load only, at the lowest power setting, for the shortest time that produces a clean capture. No antenna, no exceptions.

### 4.1 Finding and classifying the bus

- From the PCB photographs, trace the RF chip's control pins to the MCU. The candidate buses in this radio class are I2C (two wires, open-drain, addressed transactions) and the BK4819-style 3-wire SPI (clock, chip-select, one bidirectional data line). AT1846S-class parts use I2C or a 4-wire variant. The wire count and the idle-state levels, measured before any capture, usually classify the bus before a single transaction is decoded.
- Attach the logic analyzer with the shortest practical ground lead, at a sample rate at least 10 times the expected clock (the CY7C68013A class analyzer in the staged buy list is adequate for both candidate buses at their usual speeds). Probe points are the pads or pins identified in section 3; no trace cutting, no lifted pins at this stage.
- Capture the boot sequence first: power-on traffic shows the full initialization write set, which is the single richest capture in the whole exercise. It reveals the bus format, the register address width, and the chip's power-up configuration in one record.

### 4.2 The capture matrix

Each capture is one controlled change against a held-constant baseline, so each register delta has exactly one cause. Baseline: radio idle on a stored channel at 146.520 MHz, squelch closed, backlight off.

| Action | What it isolates |
|---|---|
| Boot, untouched | Initialization write set, chip-ID read if the firmware performs one |
| Tune 146.520 → 223.500 → 350.000 → 440.000 MHz, receive only | Frequency-programming registers and format, band-switch writes, VCO/PLL fields |
| HIGH → LOW power toggle at one frequency | PA gain and bias fields |
| Receive a signal at 350.000 MHz until squelch opens | Squelch/RSSI register reads, any AGC or gain changes, what the 350 MHz path actually switches in |
| Volume up/down, backlight on/off | Confirms which controls are not on the RF bus (negative evidence, keeps the map clean) |
| Key PTT into dummy load, LOW power, 2 seconds | Transmit enable sequence, deviation setting, PA ramp, and the unkey teardown sequence |
| Change CTCSS tone on a channel | Sub-audio generation registers, if the RF chip generates them |
| Scan start/stop | Retune rate and the minimal per-step write set |

### 4.3 From captures to a register map

- Decode each capture into (timestamp, direction, address, value) transactions. Diff consecutive states in the matrix; a register that changes only when frequency changes is a frequency register, and so on. Fields inside a register are separated by varying one action at a time within that register's action (for example, small frequency steps to find which bits carry the low end of the frequency word).
- Work out the frequency formula from at least four points across at least three bands: if programmed frequency is linear in the register value with one constant across bands, the map states the constant and the band-switch bits separately; if the constant changes per band, the map states each band's divider. The BK4819 family, for reference, programs frequency as a 32-bit value in 10 Hz units split across two registers; whether this chip does the same is a measurement, not an assumption.
- Every register entry is labeled: proven (observed changing with its action, formula or values fitted), inferred (consistent pattern, not isolated), or unknown (seen in initialization, purpose not established). The initialization set is preserved verbatim even where its purpose is unknown, because own firmware will need to replay it exactly.
- Cross-check the finished map against the published BK4819 and AT1846S register layouts and the FD6818 community documentation. Agreement is supporting evidence; disagreement is not an error in the capture. The capture is the primary source for this board.

### 4.4 Distinguishing the RF chip class by register behavior

Markings can be absent, ground off, or misleading on cost-reduced boards, so behavior is the deciding evidence:

- **BK4819 class:** 3-wire SPI, 7-bit register addresses, 16-bit data. Register 0x00 reads back the chip ID 0x4819. Frequency in 10 Hz units across registers 0x38/0x39. A built-in FSK modem register block (mode, sync word, FIFOs, hardware CRC) exists in the 0x58-0x5F range, and RSSI is a readable register. If the captures show this shape, the chip has an internal packet modem and the data-mode project is a firmware project.
- **FD6818 class:** deliberately register-similar to BK4819 in sibling work, including the same 0x4819 chip-ID value, so the ID alone does not separate them. Separation rests on the package marking plus any divergent registers found in the capture diff against the BK4819 map. For our purposes the distinction barely matters: the driver written from our own captures works either way, and the map records whichever name the marking supports. (FD6818B is a different, BK4829-class part and is not register-compatible; if captures match neither map, that possibility is checked before concluding anything.)
- **AT1846S class:** I2C control, a different register organization, CTCSS/DCS/DTMF and VOX handled inside the chip, analog voice pins, and no FSK modem, FIFO, or sync registers anywhere in the map. The capture signature is the absence of the modem block plus I2C framing. This outcome triggers kill criterion 3's branch: internal data would have to be synthesized and sampled as audio by the MCU, which changes the project from firmware to DSP hardware work.

The register map plus the marking, agreeing, closes the RF chip question. Disagreement means more captures, not a guess.

## 5. The MCU decision gate

This is the honest center of the plan, stated before any money or bench time is spent on bus work beyond identification.

> **Decision gate wording.** If the MCU in Tristen's unit is an OTP 8-bit part of the KDHM8F3K8 / EM78P568 class, then custom firmware cannot run on the stock MCU. One-time-programmable ROM cannot be erased or rewritten; no public datasheet or toolchain has been located for the KDHM8F3K8, and the EM78P568's toolchain is a vendor OTP programming flow, not a reflashing route; and a J-Link speaks ARM SWD/JTAG (and RISC-V), none of which these parts have. In that case every "flash the stock board" version of this project is dead, permanently, for this unit. What survives is the reverse-engineering itself: the configuration map, the RF register map, and the power measurements remain valid and reusable, and own firmware becomes a hardware project under one of the routes below, each of which needs its own ruling from Tristen before it starts.

The gate is evaluated from evidence in this order: package marking (section 3), then, if the marking is ambiguous, package and pinout against known parts, then any documented debug or bootloader behavior observable without attacking protection. Readout or write protection, if encountered, is a stop, not an obstacle to defeat: this project does not glitch, decap, or otherwise attack protection, per kill criterion 2.

### Route (a): stock MCU, only if it proves to be a flash part with a writer route

Applies only if the marking identifies a flash-based MCU (for example a Cortex-M or other documented part) with a published programming method: a debug probe over SWD/JTAG, a documented UART or USB bootloader, or a vendor ISP tool. Then the teardown plan's Phase 1 applies as written: preserve configuration and calibration, prove a harmless test program executes, prove recovery, and only then consider erasing anything, on the sacrificial unit, with the one-way-trip risk stated in writing (no stock firmware image exists to restore; a bad flash is final). Cost: probe and cables only. Preserves: everything, if it works, including LCD, keypad, and calibration in place. This is the only route where "internal firmware" means what it originally meant.

### Route (b): replacement or piggyback controller driving the RF chip directly

If the stock MCU is OTP, the RF chip does not care who talks to it. A modern flash MCU (a Cortex-M0+/M4 class part, or the ESP32-S3 class the codec already uses on other hardware) is wired to the RF chip's control bus, the power-control lines, and as much of the rest of the board as we choose to adopt, using the recovered register map as its driver specification. Two sub-variants:

- **Piggyback:** the new controller is added alongside the stock board, the stock MCU is held in reset or its bus lines are isolated (series resistors lifted or traces cut on the sacrificial unit), and the new controller drives the RF chip, reads the keypad matrix, and drives the LCD if its interface is decoded (section 1, item 5). The stock battery, case, speaker, and RF front end are reused.
- **Replacement:** the stock MCU is removed and the new controller takes its footprint area on flying leads or a small carrier board. Electrically the same project as the piggyback with worse mechanics; chosen only if the piggyback cannot physically fit.

Cost: a controller board or module, fine soldering on the sacrificial unit, and the full driver stack written from the register map (RF control, keypad scan, LCD drive, power gating). Realistically the largest bench effort in this plan, measured in weekends, and it is a new project, not a continuation of the firmware spike. Preserves: the RF front end, its calibration-relevant hardware, the case, battery, and ergonomics. Loses: the stock user interface behavior entirely (our firmware replaces it), the stock LCD segment map unless decoded first, and any board function we do not re-implement. Calibration data from the configuration image remains ours to apply, but how calibration values map onto RF registers is known only as far as section 4 established.

### Route (c): RF front end only, our own controller and board

The fallback if the board resists route (b): harvest the RF section conceptually rather than physically. The register map and the measured front-end behavior (filters, PA, band switching) become the specification for a radio built around the same RF chip class on our own board, or the recovered knowledge feeds the existing codec hardware program directly and the UV-5RX returns to being a stock radio. Cost: highest, and it is no longer a UV-5RX project in any meaningful sense. Preserves: knowledge only. Loses: the radio, the case, the price point, and the original premise. This route is listed for completeness; it is the documented stop, not a recommendation.

**Recommendation (recommended):** evaluate the gate the moment the MCU marking is read. If it is a flash part, route (a). If it is OTP class, stop and take route (b) to Tristen as a separate decision with the register-map work (sections 2 and 4) as its justification, because that decision is really "build a new radio inside this case" and should be made with open eyes. Do not drift into route (b) as if it were still the firmware spike.

## 6. First own-firmware milestone

Whichever of routes (a) or (b) is ruled in, the first milestone is the same shape, and it deliberately excludes the codec until the radio underneath it is proven.

Inputs that already exist:

- The portable C99 codec core built for this project (in `hidden_files/uv-5rx-teardown/core/`): plaintext framing with station ID and CRC-16, Hamming(12,8) FEC, shared-state seam with divergence detection and repair, cumulative ACK plus selective retransmit, integer-millijoule energy optimizer, rendezvous drift math, store-and-forward queue. It is hardware-agnostic, malloc-free, and tested on the host (77 checks, sanitizer-clean). It was written for exactly this moment: it needs a radio driver under it, not a rewrite.
- The recovered RF register map (section 4), including the verbatim initialization set.
- The preserved configuration image, as the source of per-unit calibration and limits.

Milestone sequence, each step gated on the previous one's measurements:

1. **Boot and blink.** Firmware boots on the target controller, initializes the RF chip by replaying the captured initialization set, and reads back the chip ID or an equivalent register. Acceptance: the readback matches the capture values; current draw recorded.
2. **Tune and receive.** Program a frequency from the fitted formula, open squelch on a known local signal, read RSSI. Acceptance: received frequency agrees with a reference receiver or the stock unit on the same signal, at 2 m and at 350 MHz, and the 350 MHz tone question from identification is resolved (real signal path versus birdie) as a by-product.
3. **Transmit into a dummy load.** Key at LOW power on an authorized segment, cabled or dummy-load only. Acceptance: output frequency, power, and spurious content measured and inside limits; deviation or FSK spectrum recorded; calibration preserved or the discrepancy named.
4. **Packets.** If the RF chip has the FSK modem (BK4819/FD6818 branch): fixed short frames, sync, CRC, sequence numbers through the modem registers, 1200 baud class first. If it does not (AT1846S branch): this step is where that project stops and is re-ruled, per kill criterion 3. Acceptance: 1,000 frames each way on the bench with packet error rate, airtime, and joules per delivered byte reported, matching the teardown plan's Phase 3.
5. **Codec on top.** The C99 core's framing and transport replace the test framing; shared-state text, divergence repair, and energy accounting run end to end between two units (the modified unit and a second unit on the same route, or a bench loopback through a second RF path). Acceptance: the teardown plan's Phase 4 comparison against plain and compressed text, all overhead charged.

Only after step 5 does the energy work (rendezvous, adaptive power, sleep states from section 1 item 6) begin, because only then is there a working radio whose energy is worth optimizing.

## 7. Kill criteria and stop conditions

Inherited from the teardown plan, unchanged:

1. The MCU is mask ROM, one-time programmable, unidentifiable, or has no usable debug or bootloader route. (Under this plan, this criterion kills the stock-MCU firmware route specifically; routes (b) and (c) in section 5 are separate projects requiring separate rulings, not loopholes in this criterion.)
2. Readout or write protection prevents a lawful clean-firmware route. This project does not attack protection.
3. The RF chip is AT1846S class and no practical internal audio path exists.
4. Calibration or factory service data cannot be preserved well enough for clean, lawful emissions.
5. Whole-radio sleep current is so high that rendezvous duty cycling cannot beat stock standby by at least 3 times.
6. Emissions cannot be kept inside authorized amateur segments, bandwidth, spurious limits, and identification rules.

Added by this plan, specific to the reverse-engineering phase:

7. The MCU and RF chip markings cannot be read and bus behavior cannot be classified after the section 4 capture matrix. An unidentified RF chip cannot be calibrated or kept lawful, and an unidentified MCU cannot be programmed; unknowns that survive the full non-destructive method end the spike.
8. The configuration image cannot be captured repeatably (two matching hashes) before opening. No preservation, no opening.
9. Any step would require defeating readout protection, glitching, decapping, or using leaked vendor material. Stop, record, and report; the step is not redesigned around the restriction.

Standing stop conditions at every stage: any unexpected transmit outside a dummy load or cabled path, any sign of board damage during opening or probing, any battery swelling, heating, or damage, and any instruction from Tristen to stop. A stop preserves state and is reported with the last verified measurement, per the as-built record rules in the teardown plan.

## 8. Bench list delta for the RE phase

The earlier staged list (teardown plan) already covers: the programming cable (ordered, FTDI K1), the CY7C68013A 8-channel logic analyzer, the Raspberry Pi Debug Probe, a 10 W 50 ohm dummy load, and deferred items (ST-Link, CH341A clip kit, attenuator) that stay deferred until a chip identification justifies them. This plan adds only what sections 3 and 4 actually use:

| Item | Why this plan needs it | Notes |
|---|---|---|
| Current-limited bench supply, 0-15 V, with current readout | Powering the opened board at battery voltage without the battery, and enforcing a current ceiling during first power-on | The power-measurement protocol already assumes this class of supply; if one is on hand, nothing to buy |
| Fine-tip soldering station and 0.1-0.2 mm enamel or wire-wrap wire | Attaching analyzer leads to pads and pins; route (b) work later if ruled in | Only if not already on hand |
| Flux, solder wick, and tweezers | Probe attachment and cleanup without lifting pads | Consumables |
| USB microscope or a phone macro lens | Reading faint laser-etched markings (section 3) and photographing both PCB sides legibly | A loupe is the minimum; markings are the whole point of opening |
| ESD mat and wrist strap | The board is open and handled repeatedly across sections 3 and 4 | Cheap insurance for the only teardown unit |
| SMA adapters and a short coax jumper, radio antenna port to dummy load | Keying into the dummy load for the section 4 transmit capture without adapters improvised per session | Exact genders confirmed against the actual unit before ordering, per the staged list's rule |
| Spare sacrificial unit (second UV-5RX, same matching rule: same firmware string, same power choices) | The staged list already calls for 3 units (stock reference, teardown, sacrificial); this plan's route (b) is destructive by design and must never be the only identified unit | Buy only when the opening step is approved; matching rule from the teardown plan applies, never model name alone |

Explicitly not added: a J-Link (no identified target for it; see section 5), a hot-air station (only route (b) replacement work would need one, and that is a separate ruling), and any chip-specific programmer (named only after a marking names the chip).

## Bottom line

The reverse engineering is worth doing in its own right and most of it is useful no matter how the MCU gate falls: the configuration map, the RF register map, and the power measurements are the complete behavioral specification of this radio, and they are obtainable with the case closed first and a logic analyzer second. The own-firmware question is narrower and harsher. On the evidence available today, the stock MCU is more likely than not an OTP 8-bit part, and if it is, own firmware on the stock board is impossible and no tool changes that. The plan therefore front-loads the cheap evidence, reads the MCU marking as early as Tristen allows, and treats everything after that gate as an explicit choice between a flash-part reprieve, a controller transplant, and stopping with the knowledge banked.
