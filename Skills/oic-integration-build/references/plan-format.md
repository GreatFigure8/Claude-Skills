# Plan format

One JSON file describes one integration. It holds no OIC ids, namespaces or screen details, because the library works those out.
Unknown fields are refused. The schema is `schema.ts` and the checks are `checkPlan` in `plan.ts` of the step library.

## Contents
Top level · Trigger · Steps · Expressions · What is visible where · Mappings · Tests · Checker messages

## Top level

| Field | |
|---|---|
| `purpose` | What it is for, in words a client understands. Up to 2000 characters |
| `description` | Shown in OIC's list. Up to 500 |
| `trigger` | Below |
| `identifier` | `{"field": "Receive.unitName", "label": "unitName"}`, the primary business identifier. A trigger parameter, or `Schedule.startTime` |
| `steps` | 1 to 60 per block |
| `reply` | REST only. A mapping with a value for **every** field of the trigger's `response` |
| `tests` | REST 1 to 10, schedule 1 to 5 |

The integration's code is not in the plan. It is `--code`: 3 to 32 capitals, digits and `_`, starting with a letter. It is also the
name shown in OIC. The version is always `01.00.0000`.

## Trigger

```json
{"kind": "rest", "connection": "REST_TRIGGER", "name": "Receive", "path": "/business-units",
 "query": ["unitName"], "response": {"result": "FOUND"}}

{"kind": "schedule", "ical": "FREQ=DAILY;BYHOUR=2;BYMINUTE=0;"}
```
`query` needs at least one parameter. There is no request body and no path parameter. `response` is a sample.
A schedule has no connection and no reply. `connection` is the connection's **name** as OIC lists it.

## Steps

Names are unique without regard to case, start with a letter, use letters, digits and `_`, up to 50 characters. They can't be
the trigger's name, `Schedule`, or end in `FaultObject`.

| `do` | Fields |
|---|---|
| `call` | `name`, `connection`, `method`, `path`, optional `pathValues`, `query`, `headers`, `request` + `body`, `requestType`, `response`, `responseType` |
| `erp` | `name`, `connection`, `service`, `operation`, `body` |
| `assign` | `name`, `set`: `{"variable": "expression"}` |
| `log` | `name`, `message` (an expression) |
| `each` | `name`, `list`, `as`, `steps` |
| `scope` | `name`, `steps`, `onFault` |
| `switch` | `name`, `routes`: 1 to 12 of `{"name", "when", "steps"}`, optional `otherwise` (a list of steps) |

- Every block needs at least one step: each route, `otherwise`, loop, scope and `onFault`.
- `request` and `response` are samples that show the real field names and types. Take them from a real answer. A field that isn't in
  the sample doesn't exist for the plan. Give each array one entry.
- `request` (sample) and `body` (mapping) go together. GET and DELETE have neither.
- Each `{name}` in `path` needs a value in `pathValues`.
- `requestType` and `responseType` are for media types other than plain JSON, such as `application/vnd.oracle.adf.batch+json`.
- `erp` picks an operation by service, for example `ErpIntegrationService` and `getESSJobStatus`. The answer has no sample, so
  the checker accepts any field of it. Verify those names yourself.

## Expressions

Every value is an XPath expression, so **text needs its own quotes inside the JSON string**.

| Write | Means |
|---|---|
| `"'NONE'"` | the text NONE |
| `"{Receive.unitName}"` | a trigger parameter |
| `"{GetUnits.items[1].Name}"` | a field of an earlier call's answer. A list needs an index, counted from 1 |
| `"{unit.Name}"` | a field of the loop's current entry, where `as` is `unit` |
| `"{TryUnits.fault.errorCode}"` | also `.reason` and `.details`. Only in that scope's `onFault`, and not in a map |
| `"{Schedule.startTime}"` | only in a schedule, in an assign or log, never in a call |
| `"$result"` | a variable set by an earlier assign |
| `"count({GetUnits.items}) > 0"` | any XPath around references |

Never write a namespace prefix. The library drags each reference into the box, so OIC writes the path itself.

**Quotes in a Fusion filter** must be doubled, or a name like O'Brien breaks the call:
```
concat("Name LIKE '", replace({Receive.unitName}, "'", "''"), "%'")
```
Don't URL-encode query values. The REST adapter does that, and doing it twice breaks them.

## What is visible where

A call's answer can be used after it in the same block, and inside blocks that follow. Nothing made inside a loop, scope or route
can be used outside it. **Variables are the exception:** assign them once before the block, change them inside, read them after.

```json
{"do": "assign", "name": "Start", "set": {"result": "'NONE'"}}
```
An assign can't store `''` or a bare `0`. Use a word such as `'NONE'`, or `'|'` for a list that is built up with
`concat($list, {unit.Name}, '|')`. Assign variables are text; use `number($n)` before calculating.

**Consequence for lists in the reply.** A variable can't hold a list, and a call inside a scope isn't visible to the reply. So a
reply with repeated rows needs its call at the top level, outside a scope. If that call fails, the whole run fails and the
caller gets OIC's error answer. That is a design choice: name it when you present the plan.

## Mappings

`body` and `reply` are objects. A value is an expression, a nested object, or a repeated row:

```json
"reply": {
  "result": "$result",
  "address": {"city": "{GetSite.City}"},
  "units": {"each": "{GetUnits.items}", "row": {"id": "{.BusinessUnitId}", "name": "{.BusinessUnitName}"}}
}
```
- `each` is a plain list, without index or filter. `{.field}` is a field of the repeated entry. `position()` works in a row.
- Reply fields come out as text. Write `"1"`, not `1`, in the response sample and in tests.

`query`, `headers` and `pathValues` map one name to one expression.

## Tests

```json
{"name": "No such unit", "send": {"unitName": "ZZ None"}, "expect": {"result": "NONE"}}
{"name": "One run", "expect": {"log": {"LogResult": "STATUS WAIT"}}}
```
- REST: `send` has every trigger parameter. The status must be 200, and only the fields in `expect` are compared, exactly. Leave out
  what changes from day to day.
- Schedule: the integration runs once by hand, and the named log steps are compared.
- To cause a failure, send a value that makes the call fail, such as an id that doesn't exist, and expect the text the fault
  handler sets. The error code isn't always the HTTP status: a failed POST gave `net.io.error`, an ERP fault `CASDK-0033`.
  Run it once, then write down the real code.

## Checker messages

| Message | Do |
|---|---|
| `{X.y} is not visible there` | Move the use into the same block, or carry it in a variable |
| `no field {X.y} in the sample` | Correct the name, or add the field to the sample if it is real |
| `a loop runs over a plain list` | Drop the filter and put a Switch first in the loop |
| `can't start as empty text or 0` | Use a word |
| `every route, loop, scope and handler needs a step` | Add a log, or turn the condition around |
| `a body needs both a sample and a mapping` | Add `request` or `body` |
| `a call can't use the schedule's own fields` | Assign it to a variable first and use the variable |

The checker works offline. It doesn't know whether a path exists, a connection works, or a filter is valid. OIC accepts a
Fusion path that doesn't exist and fails only at run time, so try each read before asking for approval. The build itself checks that the code
is free and that every connection exists, has the right type and role, and is configured.
