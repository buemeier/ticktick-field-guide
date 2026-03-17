<!-- filename_hint: docs/TICKTICK_FIELD_GUIDE.md -->

# 🧭 TickTick Field Guide

Practical guide for translating TickTick backup-oriented concepts into create payloads, based on real live tests against the TickTick Open API.

Language note:
- This is the English primary version.
- The Danish counterpart is [TICKTICK_FIELD_GUIDE.da.md](TICKTICK_FIELD_GUIDE.da.md).
- They are intended to carry the same meaning.

## Goal

Make one thing explicit that is otherwise scattered and hard to verify:

- how TickTick fields appear in backup-style data
- how they map to create payloads
- what actually works live
- what gets ignored or changed by TickTick

## Confirmed working fields

- ✅ `projectId`
- ✅ `title`
- ✅ `content`
- ✅ `priority`
- ✅ `tags`
- ✅ `startDate`
- ✅ `dueDate`
- ✅ `timeZone`
- ✅ `isAllDay`
- ✅ `reminders`
- ✅ `repeatFlag`
- ✅ `parentId`
- ✅ `items`

## Confirmed caveats

- ❌ `createdTime` is ignored on create
- ⚠️ `status` is not preserved as sent; TickTick coerces it

## Mapping

| Backup-oriented field | Create payload field | Status | Notes |
| --- | --- | --- | --- |
| `List Name` | `projectId` | ✅ verified | Requires list-name-to-id lookup |
| `Folder Name` | none directly | 🟡 helper only | Useful for structure, not direct create |
| `Title` | `title` | ✅ verified | Stable |
| `Content` | `content` | ✅ verified | Stable |
| `Priority` | `priority` | ✅ verified | Accepted directly |
| `Tags` | `tags` | ✅ verified | Accepted directly |
| `Start Date` | `startDate` | ✅ verified | Works for timed and all-day tasks |
| `Due Date` | `dueDate` | ✅ verified | Also works without `startDate` |
| `Timezone` | `timeZone` | ✅ verified | Should travel with schedule fields |
| `Is All Day` | `isAllDay` | ✅ verified | Works together with date fields |
| `Reminder` | `reminders` | ✅ verified | Use `TRIGGER:` format |
| `Repeat` | `repeatFlag` | ✅ verified | Use `RRULE:` format |
| `parentId` | `parentId` | ✅ verified | Child task creation worked directly |
| `Is Check list` | `items[]` | ✅ strongly indicated | `items[]` produced checklist behavior |
| `Created Time` | `createdTime` | ❌ ignored | Do not rely on it for create |
| `Status` | `status` | ⚠️ coerced | TickTick changed the value |

## Important live findings

### Due-only

A task with `dueDate`, `timeZone`, and `isAllDay: false` was accepted without `startDate`.

Practical reading:
- you can send only `dueDate`
- TickTick may fill `startDate` to match it in the response

### Checklist

This worked:

```json
{
  "title": "API test • checklist",
  "projectId": "<project-id>",
  "items": [
    { "title": "First item" },
    { "title": "Second item" }
  ]
}
```

Practical reading:
- backup-style checklist logic should likely map to `items[]`
- checklist is not the same thing as subtasks

### Subtasks

This worked:

1. create the parent task
2. create the child task with `parentId = <parent-id>`

Practical reading:
- `parentId` works directly in create payloads

### Status

We sent `status: 1`, but the created task came back with `status: 0`.

Practical reading:
- do not treat `status` as a trustworthy create field in a first implementation

### Created Time

We sent `createdTime`, the task was created, but the field was not preserved in the response.

Practical reading:
- treat `createdTime` as a read field, not a create field

## Recommended create order

1. 🟢 Start with `title`, `projectId`, optional `content`, and `priority`
2. 🟡 Add `dueDate` or `startDate` plus `dueDate` and `timeZone`
3. 🟠 Add `isAllDay` for all-day tasks
4. 🔔 Add `reminders`
5. 🔁 Add `repeatFlag`
6. 🏷️ Add `tags`
7. 🪜 Add `parentId`
8. ☑️ Use `items[]` for checklist tasks

## Example docs

- [Example: live create](examples/LIVE_CREATE_EXPERIMENT.md)
- [Example: live field scan](examples/LIVE_FIELD_SCAN.md)
