# REST guide: learning

Base: `https://<pod>/hcmRestApi/resources/11.13.18.05/`. Look fields up with `scripts/fusion.py rest <resource>`.
Oracle publishes a request example for `learningContentItems` only. The other bodies here follow the schema: prove one in a
test pod before relying on it.

## Conventions

- Header `REST-Framework-Version: 4`; writes use content type `application/vnd.oracle.adf.resourceitem+json`.
- Field names start with a lower-case letter in most learning resources, unlike the rest of HCM.
- Page with `limit` and `offset` until `hasMore` is false.
- Take item keys from the `self` link.
- `dataSecurityPrivilege` in a finder says in which role you are asking. Without the right one you see only your own records.

## Read

```
GET learnerLearningRecords?finder=findByAssignee;learnerId=300100001&fields=learningItemTitle,assignmentStatus,assignmentDueDate,completedDate
GET learnerLearningRecords?finder=findByAssignmentRecordId;assignmentRecordId=300100900&expand=completionDetails
GET learningCourses?finder=findByLearningItemNumber;learningItemNumber=EX_SAFETY_101
GET learningPaths?finder=findByLearningItemNumber;learningItemNumber=EX_PATH_1
GET learningTrainingSuppliers?finder=findByKeyword;Keyword=Example
```

## Assign learning

Three resources, three jobs:

| Resource | Use |
|---|---|
| `learningAssignmentProfiles` | An initiative: what, to whom, due when, renewed how |
| `learningAssignments` | One assignment, as an administrator |
| `learnerLearningRecords` | The learner's own view, and self-enrollment |

`POST learningAssignmentProfiles` needs `assignmentProfileStatus` and `assignmentType`. The item goes in the child
`learningItem` (number and type), the audience in `learningAssignmentProfileCriteria`. Then
`learningAssignmentProfiles/action/process` creates the records. Copy the codes from an initiative made in the pages.

**Count the audience before you process.** One wrong criterion assigns a course to everybody, with an alert each.

## Change assignments

`learningAssignments/action/updateStatus` changes many at once: `assignments`, `action`, `reasonCode`, `comments`,
`completionDate`, `actualScore`. `learningAssignments/action/updateDates` changes due and expiry dates. `sendAlert` mails the
learners.

## Content (after Oracle's example)

A SCORM package takes three steps: create the record, upload the zip, then start the ingestion with `PATCH`.

`POST learningContentItems`

```json
{
  "Title": "Example Safety Course",
  "FileName": "example_safety.zip",
  "Description": "Yearly safety course",
  "ItemNumber": "EX_CONTENT_101",
  "TrackingType": "ORA_SCORM_12",
  "StartDate": "2027-01-01",
  "EndDate": "2030-12-31"
}
```

The response holds the upload location and token. Read `IngestionStatus` until it finishes before you attach the content to a
course. Treat the upload token as a secret.

## Classroom

`POST learningClassrooms`

```json
{
  "classroomTitle": "Example Training Room",
  "classroomDescription": "Second floor",
  "classroomCapacity": 20,
  "locationCode": "EX_HQ",
  "contactPersonNumber": "1002"
}
```

## Before and after

1. Read what exists. Show the change, and get a yes.
2. `python scripts/fusion.py check POST learningClassrooms body.json`
3. Send, then read the record back. Search in the catalog can lag behind.
4. A timeout isn't a failure. Read before retrying, or you create a second item.
