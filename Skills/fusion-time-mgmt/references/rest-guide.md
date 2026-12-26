# REST guide: time and schedules

Base: `https://<pod>/hcmRestApi/resources/11.13.18.05/`. Look fields up with `scripts/fusion.py rest <resource>`.

## Conventions

- Header `REST-Framework-Version: 4`; writes use content type `application/vnd.oracle.adf.resourceitem+json`.
- Timestamps carry the offset: `2027-01-04T08:00:00.000-06:00`.
- Request resources take `POST` and `GET` only. To correct something, send another request.
- Page with `limit` and `offset` until `hasMore` is false.

## Read

```
GET timeRecordGroups?finder=filterByPerNumTimeGrp;personNumber=1001,groupType=ProcessedTimecard,startTime=2027-01-04,stopTime=2027-01-10
GET timeRecordGroups?finder=filterByTmRecGrpId;timeRecordGroupId=300100001&expand=timeRecords,timeStatuses
GET timeRecordEventRequests/{timeRecordEventRequestId}?expand=timeRecordEvent
GET workforceScheduleShifts?finder=findByPersonNumberAndDateRange;PersonNumber=1001,StartDate=2027-01-04,EndDate=2027-01-10
```

The `groupType` value above is only an example. Take real ones from a card you can already read.

## Send finished hours (after Oracle's example)

`POST timeRecordEventRequests`

```json
{
  "processInline": "N",
  "processMode": "TIME_SUBMIT",
  "timeRecordEvent": [{
    "startTime": "2027-01-04T08:00:00.000-06:00",
    "stopTime": "2027-01-04T12:00:00.000-06:00",
    "reporterIdType": "PERSON",
    "reporterId": "1001",
    "assignmentNumber": "E1001",
    "comment": "Clock was down",
    "operationType": "ADD",
    "timeRecordEventAttribute": [
      {"attributeName": "PayrollTimeType", "attributeValue": "Regular Hours"}
    ]
  }]
}
```

- `processMode` saves, submits or enters the time. `TIME_SUBMIT` starts approval.
- `processInline` `Y` processes now and suits one person; `N` queues it and suits a batch.
- For an amount with no times, send `measure` and `referenceDate`.
- To change or delete an entry, send its `timeRecordId` and `timeRecordVersion`. An old version is refused or ignored.
- `attributeValue` for the time type must match an element or time type set up on the pod.

## Send punches from a clock (after Oracle's example)

`POST timeEventRequests`

```json
{
  "requestNumber": "20270104-0001",
  "sourceId": "CLOCK_A",
  "requestTimestamp": "2027-01-04T08:01:00.000-06:00",
  "timeEvents": [{
    "deviceId": "111",
    "eventDateTime": "2027-01-04T08:00:00.000-06:00",
    "supplierDeviceEvent": "PUNCH_IN",
    "reporterId": "1001",
    "reporterIdType": "PERSON",
    "timeEventAttributes": [{"name": "PayrollTimeType", "value": "Regular Hours"}]
  }]
}
```

`supplierDeviceEvent` is the clock's own word, mapped to in and out in setup. An unmapped one is stored and never
becomes time. `timeEvents/action/findByAdvancedSearchQuery` finds stuck punches and
`timeEvents/action/resetFailedTimeEvents` retries them.

## Tell Fusion what a consuming system did

`POST statusChangeRequests`: a time record (`buildingBlockId`, `buildingBlockVersion`), a `consumerCode` such as `PYR` or
`PJC`, and a `statusValue`. A wrong status here can stop time from being paid or send it twice.

## Send a schedule (after Oracle's example)

`POST scheduleRequests`

```json
{
  "scheduleRequestNumber": "SR-0001",
  "requestTime": "2027-01-02T13:25:20.010-06:00",
  "requestSource": "LEGACY",
  "scheduleEvents": [{
    "resourceReferenceType": "PERSON_NUMBER",
    "resourceReference": "1001",
    "importMode": "FULL",
    "periodStartDate": "2027-01-04",
    "periodEndDate": "2027-01-10",
    "allowEdits": "Y",
    "publish": "Y",
    "workerNotification": "N",
    "scheduleShiftEvents": [{
      "shiftNumber": "1",
      "shiftAction": "CREATE",
      "referenceDay": "2027-01-04",
      "shiftStartTime": "2027-01-04T07:00:00-06:00",
      "shiftEndTime": "2027-01-04T15:30:00-06:00",
      "shiftCategory": "WORK",
      "shiftType": "TIME"
    }]
  }]
}
```

**`FULL` replaces every shift in the period.** `workerNotification` `Y` messages people: keep `N` while testing.

## Before and after

1. Read the current card or schedule for the period. Show what will be added or replaced, and get a yes.
2. `python scripts/fusion.py check POST <resource> body.json`
3. Send, then read the request back until each event has finished, and read its messages. Don't stop at the 201.
4. Compare hours by person and day with the source.
5. A timeout isn't a failure. Search by your own `requestNumber` first: a repeat can create the same punch twice.
