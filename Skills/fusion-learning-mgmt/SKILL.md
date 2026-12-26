---
name: fusion-learning-mgmt
description: Create, change, query and convert learning data in Oracle Fusion Cloud Learning (OLC) - courses, offerings, activities, learning paths, eLearning content, classrooms, instructors, training suppliers, assignments, enrollments, completions, renewals and learning history - across REST APIs (learnerLearningRecords, learningAssignments, learningAssignmentProfiles, learningCourses, learningPaths, learningContentItems), HCM Data Loader files (CourseV3, OfferingV3, SpecializationV3, LearningRecord, LegacyLearningItem) and the WLF_ tables. Use whenever someone loads or reads training data by API or HDL, connects an outside learning system, writes SQL or BIP on enrollments, completions, overdue or expiring training, or uploads a training history or course catalog extract to profile it or judge load-readiness. Triggers include LMS, OLC, SCORM, transcript, compliance training, class roster, recertification, specialization. Not for licenses held on a talent profile, or goals and reviews.
---

# Fusion learning management

Learning in three views: **REST** resources, **HDL** objects and the `WLF_*` **tables**.
Work out which one the task needs, then load only that file.

## Load what the task needs

| Task | Read |
|---|---|
| Which table / HDL component / REST resource holds X | `references/crosswalk.md` |
| Assign, complete or read learning, or build the catalog by REST | `references/rest-guide.md` |
| Build or debug an HDL file | `references/hdl-guide.md` |
| Write SQL or a BIP data model on learning | `references/sql-guide.md` |
| Profile a training history or course extract | `references/profiling-learning.md` |
| Lessons from past projects (none so far) | `references/learnings.md` |

Don't open the `.jsonl` files whole. Look up one record at a time:

```bash
python scripts/fusion.py find classroom                       # search all three layers
python scripts/fusion.py rest learnerLearningRecords          # methods, finders, fields
python scripts/fusion.py hdl LearningRecord                   # attributes in Oracle's examples
python scripts/fusion.py table WLF_ASSIGNMENT_RECORDS_F date  # key, or columns matching a word
python scripts/fusion.py check POST learningClassrooms body.json  # validate a body before sending
```

The script is offline and sends nothing. Without Python, search the files for one line:
`references/rest/*.jsonl` by `"r":"learning`, `references/tables/*.jsonl` by `"t":"WLF_`,
`references/hdl/components.jsonl` by `"c":"`.

## REST or HDL?

| Situation | Use |
|---|---|
| Read a learner's records or history | REST `learnerLearningRecords` |
| Assign learning to a group | REST `learningAssignmentProfiles`, or the pages |
| Change the status or dates of assignments | REST actions on `learningAssignments` |
| One course, path or content item | REST `learningCourses`, `learningPaths`, `learningContentItems` |
| Load a catalog | HDL `CourseV3`, `SpecializationV3` |
| Load training history | HDL `LegacyLearningItem` with `LearningRecord` |
| Delete or purge assignments | HDL `LearningRecord` |

## Rules that hold in every layer

1. **Everything in the catalog is a learning item:** course, offering, learning path, eLearning, video, journey. The type
   code tells them apart, and one table holds them all.
2. **A course isn't something people attend. An offering is.** A learner gets a course assignment and an offering
   assignment, linked.
3. **Activity sequencing decides which HDL objects you use.** On: the `V3` objects. Off: the ones without `V3`. Ask first.
4. **Every assignment is a dated record** in `WLF_ASSIGNMENT_RECORDS_F`, with a status and a sub status.
5. **Old training belongs in legacy learning items,** not in rebuilt courses, unless people will take the course again.
6. **A learning path was a specialization, an initiative was an event assignment.** Old names live on in codes and tables.
7. **Assignments send alerts.** A history load can mail thousands of people. Switch the alerts off first.
8. Field lists come from Oracle's published docs. Flexfields and pod changes aren't in them: use `GET .../describe`
   (REST) or *View Business Objects* (HDL). A name marked † comes from general Fusion knowledge, not those docs: check it.

## Safety

- Before anything that writes to a pod, show the request, name the pod, and get a yes. Purging can't be undone.
- **Completion records can be legal evidence** (safety, food, medical). Never invent, backdate or "tidy" a completion date
  or score. Flag it, and let the owner of the record decide.
- Scores and failed attempts are personal. Prefer counts.
- Never write credentials into a command or file. SQL here is read-only.
