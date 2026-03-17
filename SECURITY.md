<!-- filename_hint: SECURITY.md -->

# Security Policy

## Supported scope

This repository is a documentation-first proof-of-concept. Security-sensitive areas are:
- accidental credential exposure
- unintended writes to live TickTick lists
- unsafe examples that encourage testing in non-test lists

## Reporting

Please do not open a public issue for a suspected security problem.

Instead:
1. Remove or redact any secrets first.
2. Send a private report to the maintainer through the safest direct channel available to you.
3. Include reproduction steps, impact, and whether any token or live data may be exposed.

For non-security feedback:
- use GitHub issues
- do not use private contact for general support or feature requests

## Expectations

- `.env` files, tokens, and personal exports should never be committed.
- Live create tests should stay restricted to explicitly allowed test lists.
- If a report affects published guidance, the docs should be corrected quickly and clearly.
