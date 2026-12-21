<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# Contributing

Thank you for your interest in the UV-5RX MPCodec Radio project.
This is a hardware reverse-engineering and firmware project, and its
value rests on the quality of its evidence. Contributions that meet
the standards below are welcome, whether they are captures, code,
documentation, or corrections.

## Ways to contribute

- **Captures and measurements.** Logic-analyzer captures of the
  FD6818B bus, current measurements, and register observations from
  real boards are the project's scarcest resource. If you have a
  UV-5RX, a 5RM-family Baofeng, or another FD6818B/BK4829 radio, your
  captures are valuable even when they only confirm what is already
  recorded.
- **Code.** The protocol tools in `tools/` and, later, the ESP-IDF
  firmware in `firmware/`.
- **Documentation and corrections.** The records in `docs/` are the
  project's memory. A correction with evidence is a first-class
  contribution.

## Evidence standards

These are not style preferences; they are how the project works.

1. **Label every claim.** Use the project's three labels, and never
   blur them:
   - *Proven*: measured on actual hardware, or read from a primary
     document in hand.
   - *Reported*: a named external source says it; not independently
     verified here.
   - *Inferred*: reasoning from the above, labeled as such.
2. **Date every record.** Hardware findings go into dated records,
   the way the unit 1 records in `docs/teardown/` are written. A
   finding without a date and a unit/board identity is not usable.
3. **Hash artifacts.** Any binary artifact a claim rests on (a
   configuration capture, a firmware image, a capture file) is cited
   by SHA-256 in the record that uses it. Raw radio configuration
   images are **not** committed to this repository; cite the hash.
4. **One change, one measurement.** When a result depends on changing
   something on a radio, change one thing, measure, revert, and
   verify the revert, the same controlled-diff discipline used in
   the 2026-12-20 session record.
5. **Record the failures.** A capture that shows nothing, a hypothesis
   that died, a step that damaged nothing but taught something: all
   of it goes in the record with the same care as a success. Do not
   silently rewrite earlier records when a later result supersedes
   them; add a dated correction so the history stays honest.
6. **Never cross-flash.** Configuration and calibration data are
   per-unit. Nothing in this project uploads another unit's image to
   a radio, and the published tools are read-only by construction.
   Contributions that add a write path to a radio will not be merged
   without a spec change and a safety review.

## Process

- Open an issue first for anything larger than a small fix, so the
  work can be aimed at the current spec phase (`specs/tasks.md`).
- Material design claims belong in the claims register
  (`specs/claims.md`) with a falsifier and a named test case before
  or alongside the work that rests on them.
- Keep pull requests scoped to one change, with the evidence (dated
  record, capture, or test output) linked from the description.
- Tests: the tools carry host test suites (`tools/test_*.py`); run
  them and include the result. Firmware work follows the test lanes
  named in the spec package.

## Conduct and security

Participation is governed by the [Code of Conduct](CODE_OF_CONDUCT.md).
Security issues are reported as described in [SECURITY.md](SECURITY.md),
not in public issues.

## License

By contributing, you agree that your contributions are licensed under
the Apache License 2.0, the license of this repository.
