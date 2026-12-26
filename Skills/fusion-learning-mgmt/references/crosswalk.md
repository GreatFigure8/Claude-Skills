# Crosswalk: HDL component, table, REST resource

## Catalog

| Object | HDL (sequencing on) | HDL (off) | Table | REST |
|---|---|---|---|---|
| Course | `CourseV3` | `Course` | `WLF_LEARNING_ITEMS_F`, `WLF_LI_COURSES_F` | `learningCourses` |
| Offering | `OfferingV3` | `Offering` | `WLF_LEARNING_ITEMS_F`, `WLF_LI_CLASSES_F` | see `find offering` |
| Section | `OfferingActivitySectionV3` | none | `WLF_LI_SECTIONS_F` | none here |
| Self-paced activity | `SelfPacedActivityV3` | `SelfPacedActivity` | `WLF_LI_ACTIVITIES_F` | `learningCourses/activities` |
| Instructor-led activity | `InstructorLedActivityV3` | `InstructorLedActivity` | `WLF_LI_ACTIVITIES_F` | `learningCourses/activities`, `learningEvents/activities` |
| Learning path | `SpecializationV3` | `Specialization` | `WLF_LI_SPECIALIZATIONS_F` | `learningPaths` |
| Course in a path | `SpecializationSectionActivityV3` | `SpecializationSectionActivity` | `WLF_LI_HIERARCHIES_F` | `learningPaths/activitySections/activities` |
| Event | none | none | `WLF_LEARNING_ITEMS_F` | `learningEvents` |
| Content (SCORM, video, PDF, link) | none | none | `WLF_CM_CONTENTS_B`, `WLF_LI_CONTENT_F` | `learningContentItems`, `learningSelfPacedItems` |
| Legacy item | `LegacyLearningItem` | same | `WLF_LEARNING_ITEMS_F` | none |
| Who sees it by default | `CourseDefaultAccessV3`, `OfferingDefaultAccessV3` | none | `WLF_ACCESS_PERMISSIONS_F` | catalog profiles: `learningCatalogProfiles` |
| Price | `OfferingCustomPricing` | same | `WLF_PRICING_RULES_F`, `WLF_PRICING_COMPONENTS_F` | none here |

## People and places

| Object | HDL | Table | REST |
|---|---|---|---|
| Classroom | `ClassroomResource` | `WLF_RESOURCES_B` | `learningClassrooms` |
| Instructor | see Oracle's *InstructorResource* | `WLF_RESOURCES_B`, `WLF_INSTRUCTOR_RESOURCES` | `learningInstructors` |
| Training supplier | `TrainingSupplierResource` | `WLF_RESOURCES_B` | `learningTrainingSuppliers` |
| Booking for an activity | `ClassroomReservationV3`, `InstructorReservationV3` | not in this set | under `learningEvents/activities` |

## Records

| Object | HDL | Table | REST |
|---|---|---|---|
| Assignment, enrollment, completion | `LearningRecord` | `WLF_ASSIGNMENT_RECORDS_F` | `learnerLearningRecords`, `learningAssignments` |
| Initiative (who gets what) | `AssignmentNumber` on the record | `WLF_EVENT_ASSIGNMENTS_F`, `WLF_EVENTS` | `learningAssignmentProfiles` |
| Progress on one activity | `LearningRecordActivityAttemptV3` | `WLF_ASSIGNMENT_TASKS_F`, `WLF_EVENT_ATTEMPTS` | `learnerLearningRecords/completionDetails` |
| SCORM attempt | none | `WLF_LMC_ATTEMPTS`, `WLF_LMC_PERFORMANCES` | none here |
| Certificate | none | `WLF_CERTIFICATES` | link on `learnerLearningRecords` |

## Type codes

`ORA_COURSE` course, `ORA_CLASS` offering, `ORA_SPECIALIZATION` learning path, `ORA_ELEARNING` eLearning,
`ORA_VIDEO` video, `ORA_TUTORIAL` learning journey, `ORA_NONCATALOG` noncatalog, `ORA_LEGACY` legacy.

## Names that differ between layers

| Meaning | HDL | Table | REST |
|---|---|---|---|
| Item number | `CourseNumber`, `LearningItemNumber` | `LEARNING_ITEM_NUMBER` | `learningItemNumber` |
| Title | `Title` | `NAME` | `learningItemTitle` |
| Learner | `LearnerNumber` | `LEARNER_ID` | `assignedToId` |
| Record number | `LearningRecordNumber` | `ASSIGNMENT_RECORD_NUMBER` | `assignmentNumber` in `learningAssignments` |
| Due date | `LearningRecordDueDate` | `CALCULATED_DUE_DATE` | `assignmentDueDate` |
| Completed on | `LearningRecordCompletionDate` | `COMPLETION_DATE` | `completedDate`, `completionDate` |
| Expires on | `LearningRecordExpiryDate` | `EXPIRATION_DATE` | see the resource |
| Status | `LearningRecordStatus` | `STATUS`, `SUB_STATUS` | `assignmentStatus`, `assignmentSubStatus` |

**`AssignmentNumber` in HDL isn't the worker's assignment.** It is the learning initiative that created the record.
