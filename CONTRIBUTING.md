<!-- filename_hint: CONTRIBUTING.md -->

# Contributing

Thanks for helping improve this repo.

## Scope

Good contributions for this project:
- clarify TickTick field behavior with reproducible evidence
- improve safety around live create tests
- improve docs, examples, and report readability
- add small, focused tests

Out of scope for this repo:
- large framework rewrites
- hidden automation that writes to arbitrary TickTick lists
- personal backup files or private account data

## Before opening a PR

Please keep changes:
- small
- easy to review
- documented in the README or field guide if behavior changes

If you change live-test behavior, also update:
- `docs/TICKTICK_FIELD_GUIDE.md`
- `docs/TICKTICK_FIELD_GUIDE.da.md`

## Safety rules

- Only target an explicit test list
- Do not commit tokens, `.env`, or personal export files
- Prefer examples and synthetic payloads over personal data

## Local checks

Run:

```bash
python -m pytest -q
```

If you change public-facing wording, keep English as the primary public language and update the Danish companion docs when needed.
