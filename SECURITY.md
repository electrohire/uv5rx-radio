<!--
SPDX-FileCopyrightText: 2026 ElectroHire, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# Security Policy

## Reporting a vulnerability

If you find a security problem in this project's tools or firmware —
for example, a flaw in the OTA signature verification or rollback
logic, or a way to make the read-only radio tools write to a radio —
please report it privately rather than opening a public issue.

Use GitHub's private vulnerability reporting for this repository
(the "Report a vulnerability" button under the Security tab). If
that is unavailable, contact the maintainers through the AXIOVEX
GitHub organization and ask for a private channel before sending
details.

Please include:

- what the problem is and which component it affects,
- the steps or evidence needed to reproduce it,
- the impact as you understand it.

We will acknowledge the report, investigate, and coordinate any
disclosure with you. There is no bug bounty; this is a small
open-source hardware project.

## Scope notes

- The tools in `tools/` are read-only against a radio by
  construction; a demonstrated write path is in scope and is treated
  as a serious defect.
- The firmware's OTA path (signed images, anti-rollback, automatic
  rollback on failed health check) is in scope once firmware lands
  in `firmware/`.
- Findings about the *stock* Baofeng firmware or chips are out of
  scope for fixes here (this project does not maintain them), but
  factual corrections to the records in `docs/` are welcome through
  the normal contribution process.
