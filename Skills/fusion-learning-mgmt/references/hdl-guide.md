# HDL guide: learning

`python scripts/fusion.py hdl <Component>` prints the attributes seen in Oracle's examples; the pod's
*View Business Objects* page has the full list. Rules here are Oracle's unless marked.

## First question: is activity sequencing on?

On: use `CourseV3`, `OfferingV3`, `SpecializationV3` and the other V3 objects. Off: `Course`, `Offering`, `Specialization`.
It also changes what loading a completion does (see below).

## Load order

1. Workers. Then classrooms, instructors and training suppliers.
2. Courses and offerings in a first file. **Sections and activities in a second file,** after the first succeeded.
3. Learning paths, the same way: the path first, then sections and activities.
4. Default access, prerequisites and outcomes, translations.
5. Legacy items for old training.
6. Learning records.

## Course and offering

```
METADATA|CourseV3|EffectiveStartDate|CourseNumber|Title|ShortDescription|PublishStartDate|PublishEndDate|MinimumExpectedEffort|MaximumExpectedEffort|OwnedByPersonNumber|SourceType|SourceId|SourceInfo
MERGE|CourseV3|2027/01/04|EX_SAFETY_101|Example Safety|Yearly safety course|2027/01/04|2030/12/31|0|1|1002|LEGACY|EX_SAFETY_101|Legacy course
METADATA|OfferingV3|EffectiveStartDate|OfferingNumber|Title|OfferingType|PublishStartDate|PublishEndDate|LanguageCode|CourseNumber|OwnedByPersonNumber|CoordinatorNumber|SourceType|SourceId|SourceInfo
MERGE|OfferingV3|2027/01/04|EX_SAFETY_101_SP|Example Safety, self-paced|ORA_SP|2027/01/04|2030/12/31|US|EX_SAFETY_101|1002|1002|LEGACY|EX_SAFETY_101_SP|Legacy offering
```

- **Offering and path numbers: 26 characters at most.** Fusion adds a suffix for the default section, and the limit is 30.
- In the second file include the parent `OfferingV3` line even when nothing on it changes. Without it the load fails.
- Activities refer to their section, not to the offering.
- Classroom offerings need a primary location: `PrimaryLocationId` `-1` for a virtual classroom, `-2` for one not defined.
- `FacilitatorType` `ORA_INSTRUCTOR` needs an instructor, `ORA_TRNG_VENDOR` needs a training supplier.
- `MaximumCapacity` is required when `EnableCapacity` is `Y`.
- Times are 24-hour with a time zone name such as `America/Los_Angeles`.
- Set the effective start to today for current learning. A future date hides it until then.
- You can add classrooms to an activity with HDL, but not remove or replace them.
- To delete a section or activity, load it with `DeleteSection` or `DeleteActivity` set to `Y`, with its parents.

## Training history

For training that nobody will take again:

```
METADATA|LegacyLearningItem|EffectiveStartDate|LearningItemNumber|Title|ShortDescription|OwnedByPersonNumber|SourceType|SourceId|SourceInfo|SourceSystemOwner|SourceSystemId
MERGE|LegacyLearningItem|2015/01/01|EX_LEGACY_001|Forklift Basics|Legacy course|1002|LEGACY|EX_LEGACY_001|Legacy history|LEGACY|EX_LEGACY_001
```

- The number must be unique and alphanumeric, and must not start with `OLC`.
- **Start the item on or before the oldest completion.** You can't change its dates later.

Then the completions:

```
METADATA|LearningRecord|LearningRecordEffectiveStartDate|LearningRecordNumber|AssignmentNumber|LearningItemType|LearningItemNumber|AssignmentType|AssignmentSubType|AssignedByPersonNumber|AssignmentAttributionType|AssignmentAttributionNumber|LearnerNumber|LearningRecordStatus|LearningRecordStartDate|LearningRecordCompletionDate|LearningRecordReasonCode|LearningRecordComments
MERGE|LearningRecord|2026/03/10|EX_LR_1001_1|EX_ASN_1001_1|ORA_LEGACY|EX_LEGACY_001|ORA_REQUIRE_ASSIGNMENT|ORA_EVT_SUBT_ADMIN|1002|ORA_SPECIALIST|1002|1001|ORA_ASSN_REC_COMPLETE|2026/03/01|2026/03/10|ORA_SPEC_COMPLT_ELSEWHERE|Loaded from legacy
```

- A completed legacy record shows as *Bypass Complete*. That is normal.
- A completion time is in UTC. A date alone avoids shifting the day.
- Former employees: `ORA_LEGACY` when the course is gone, `ORA_COURSE` when it is still in the catalog.
- Outside training people report themselves is *noncatalog* learning, with type `ORA_NONCATALOG`.

## What a learning record can do

| Type | Create as | Then change to |
|---|---|---|
| Course, required or voluntary | active, completed, withdrawn | completed (from active), withdrawn, deleted |
| Offering | active, withdrawn; **not completed** | withdrawn, deleted |
| Learning path | active, completed, withdrawn | completed (from active), withdrawn, deleted |
| Video, journey | active | withdrawn, deleted |
| Legacy | completed, withdrawn | deleted |

- **With sequencing on,** a new course assignment expires the learner's earlier completion. Load in date order, oldest first
  (our advice).
- You can't create an active course assignment while the learner has an open offering assignment on it.
- For a course with several activities, complete the activity attempts with `LearningRecordActivityAttemptV3`. The course
  then completes itself.
- People who left can't get an active offering assignment.

## Recurring training in mid-cycle

Create an initiative with the renewal rule and an audience of nobody, with **Learner Reconciliation off**. Otherwise the
process withdraws the records you load. Put the initiative's number in `AssignmentNumber`. If learners must be able to open
the eLearning they last completed, leave the newest completion out of this file and follow Oracle's topic on renewal details.

## Delete and purge

Set the status to deleted first. A purge is a `DELETE` line with `LearningRecordPurgeFlag` `Y`, and it removes the whole
history for good. Purging a course assignment also purges its offering assignments, which must all be deleted already.
