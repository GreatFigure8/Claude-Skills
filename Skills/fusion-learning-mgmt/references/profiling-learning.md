# Profiling a learning extract

Goal: say whether the data will load cleanly, and what the source shows about how training is run. Skip what the file can't
support, and say so.

## 1. Detect before you profile

Parse with code. Read person, course and record numbers **as text**. Then say what the file is:

| Artifact | One row is | Feeds |
|---|---|---|
| Training history | person, course and completion | `LegacyLearningItem` with `LearningRecord` |
| Open assignments | person, course and due date | `LearningRecord`, active |
| Course catalog | one course | `CourseV3` or `Course`, or legacy items |
| Class schedule | one session | `OfferingV3` with instructor-led activities |
| Curriculum | path and course | `SpecializationV3` |
| Licenses and certificates | person and license | The talent profile, not learning |
| Content folder | one package | `learningContentItems` |

First reply: what the file is, row, person and course counts, the date range, and the findings that matter most.

## 2. Read the program from the data

- **Which courses are alive?** Completions by course and year. Courses with none in two years are candidates for legacy items.
- **Compliance or choice?** Many people at the same time each year means required training. Occasional means voluntary.
- **Renewal cycle.** Measure the gap between completions per person and course. Peaks at 12, 24 or 36 months show the rule.
- **Same course, several codes.** Versions and languages often sit under separate codes. Group them before counting.
- **Who delivers it.** Instructor, supplier or online, and from when that is recorded.
- **How many years to bring.** Show counts by year, beside the retention rule for required training.

## 3. Load-readiness checks

| Check | Fails when |
|---|---|
| Person exists | not in the worker load. Former employees need a decision |
| Course exists | in no catalog or legacy item list |
| Course number | not unique, not alphanumeric for legacy items, or starting with `OLC` |
| Offering number | longer than 26 characters |
| Completion date | missing, in the future, or before the hire date |
| Legacy item start | after its oldest completion |
| Status | complete with no date, or a date with an open status |
| Score | in the wrong scale, or text such as "pass" |
| Same completion twice | same person, course and date |
| Expiry | before the completion, or missing for renewable training |
| Session | no location, instructor or time zone |
| Content | package missing, or a type the pod doesn't take |

Report missing dates. **Don't fill them in:** these records can be evidence.

## 4. Verdict

Rate each area ready, ready after cleanup, blocked, or can't tell. Close with the decisions only the client can make, each
with who decides and what waits on it. The usual ones: years of history, whether former employees' records come along, which
courses stay alive, and when alerts go on.
