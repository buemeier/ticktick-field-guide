<!-- filename_hint: docs/TICKTICK_FIELD_GUIDE.da.md -->

# 🧭 TickTick Field Guide

Praktisk guide til at oversætte TickTick-lignende backupfelter til create-payloads, baseret på rigtige live-tests mod TickTick Open API.

Sprog-note:
- Dette er den danske parallelversion.
- Den engelske hovedversion er [TICKTICK_FIELD_GUIDE.md](TICKTICK_FIELD_GUIDE.md).
- De to dokumenter er tænkt til at have samme betydning.

## Formål

Gøre én ting eksplicit, som ellers er spredt og svær at verificere:

- hvordan TickTick-felter ser ud i backup-lignende data
- hvordan de matcher create-payloads
- hvad der faktisk virker live
- hvad TickTick ignorerer eller ændrer

## Bekræftet virkende felter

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

## Bekræftede forbehold

- ❌ `createdTime` bliver ignoreret ved create
- ⚠️ `status` bliver ikke bevaret som sendt; TickTick coerces værdien

## Mapping

| Backup-lignende felt | Create-payloadfelt | Status | Noter |
| --- | --- | --- | --- |
| `List Name` | `projectId` | ✅ verificeret | Kræver opslag fra listenavn til id |
| `Folder Name` | ingen direkte | 🟡 hjælpefelt | Nyttigt til struktur, ikke direkte create |
| `Title` | `title` | ✅ verificeret | Stabilt |
| `Content` | `content` | ✅ verificeret | Stabilt |
| `Priority` | `priority` | ✅ verificeret | Accepteres direkte |
| `Tags` | `tags` | ✅ verificeret | Accepteres direkte |
| `Start Date` | `startDate` | ✅ verificeret | Virker til tidsbestemte og heldagsopgaver |
| `Due Date` | `dueDate` | ✅ verificeret | Virker også uden `startDate` |
| `Timezone` | `timeZone` | ✅ verificeret | Bør følge schedule-felter |
| `Is All Day` | `isAllDay` | ✅ verificeret | Virker sammen med datofelter |
| `Reminder` | `reminders` | ✅ verificeret | Brug `TRIGGER:`-format |
| `Repeat` | `repeatFlag` | ✅ verificeret | Brug `RRULE:`-format |
| `parentId` | `parentId` | ✅ verificeret | Child-task virkede direkte |
| `Is Check list` | `items[]` | ✅ stærkt sandsynliggjort | `items[]` gav checklist-adfærd |
| `Created Time` | `createdTime` | ❌ ignoreret | Stol ikke på det ved create |
| `Status` | `status` | ⚠️ coerced | TickTick ændrede værdien |

## Vigtige live-fund

### Due-only

En task med `dueDate`, `timeZone` og `isAllDay: false` blev accepteret uden `startDate`.

Praktisk læsning:
- du kan sende kun `dueDate`
- TickTick kan selv udfylde `startDate` med samme værdi i svaret

### Checklist

Dette virkede:

```json
{
  "title": "API test • checklist",
  "projectId": "<project-id>",
  "items": [
    { "title": "Første punkt" },
    { "title": "Andet punkt" }
  ]
}
```

Praktisk læsning:
- backup-lignende checklist-logik bør sandsynligvis mappes til `items[]`
- checklist er ikke det samme som subtasks

### Subtasks

Dette virkede:

1. opret parent-tasken
2. opret child-tasken med `parentId = <parent-id>`

Praktisk læsning:
- `parentId` virker direkte i create-payloads

### Status

Vi sendte `status: 1`, men den oprettede task kom tilbage med `status: 0`.

Praktisk læsning:
- behandl ikke `status` som et troværdigt create-felt i første version

### Created Time

Vi sendte `createdTime`, tasken blev oprettet, men feltet blev ikke bevaret i svaret.

Praktisk læsning:
- behandl `createdTime` som læsefelt, ikke create-felt

## Anbefalet create-rækkefølge

1. 🟢 Start med `title`, `projectId`, valgfri `content` og `priority`
2. 🟡 Tilføj `dueDate` eller `startDate` plus `dueDate` og `timeZone`
3. 🟠 Tilføj `isAllDay` til heldagsopgaver
4. 🔔 Tilføj `reminders`
5. 🔁 Tilføj `repeatFlag`
6. 🏷️ Tilføj `tags`
7. 🪜 Tilføj `parentId`
8. ☑️ Brug `items[]` til checklist-opgaver

## Eksempeldokumenter

- [Eksempel: live create](examples/LIVE_CREATE_EXPERIMENT.md)
- [Eksempel: live field scan](examples/LIVE_FIELD_SCAN.md)
