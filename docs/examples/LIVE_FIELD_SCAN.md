<!-- filename_hint: docs/examples/LIVE_FIELD_SCAN.md -->

# 🔬 Example: Live Field Scan

This is a typical result from `live-field-scan`.

## Tested fields

- 🏷️ `tags`
- 📅 `dueDate` without `startDate`
- 🕰️ `createdTime`
- 📦 `status`
- ☑️ `items`
- 🪜 `parentId`

## Typical outcomes

- `accepted`: the field was preserved
- `coerced`: TickTick kept the field but changed the value
- `ignored`: the task was created but the field was not preserved

## Important findings

- `tags` work
- `dueDate` without `startDate` works, but TickTick may fill `startDate` itself
- `createdTime` is ignored
- `status` is not necessarily preserved
- `items[]` produces checklist behavior
- `parentId` works directly on create
