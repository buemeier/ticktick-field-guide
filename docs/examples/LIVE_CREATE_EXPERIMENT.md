<!-- filename_hint: docs/examples/LIVE_CREATE_EXPERIMENT.md -->

# 🧪 Example: Live Create Experiment

This is a typical result from `live-create-experiment`.

## What the test covers

- 🟢 simple task
- 🟡 timed task
- 🟠 all-day task
- 🔁 recurring task

## What it confirmed

- `title` works
- `content` works
- `priority` works
- `timeZone`, `startDate`, `dueDate`, and `isAllDay` work together
- `reminders` work with `TRIGGER:...`
- `repeatFlag` works with `RRULE:...`

## Practical reading

This gives you a stable base for create payloads before you test more uncertain fields.
