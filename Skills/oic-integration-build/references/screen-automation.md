# How the library drives OIC's screens

Read this when a build fails, a resume refuses, or the library needs a new step. Everything here was learned on OIC 3, 26.10, and
belongs to that version until it is seen elsewhere.

## Contents
Where things are · The cycle of a step · What the screens do · A build failed · Resume · Extending the library

## Where things are

In AIX-Rekey, `src/lib/integration-builder` (branch `dev`):

| File | Holds |
|---|---|
| `schema.ts` | the plan format |
| `plan.ts` | references, `checkPlan`, and the XSLT writer |
| `canvas.ts` | adding, naming and moving steps, expressions, saving, waiting |
| `wizard.ts` | the REST and ERP adapter wizards |
| `mapper.ts` | the mapper's Code view |
| `runs.ts` | the integrations list, activation, test runs, schedules |
| `checks.ts` | checks before a build, unlocking, refusing production |
| `build.ts` | the order of work, the record, resume, removal |

`src/lib/oic-ui` holds sign-in. `scripts/oic-build.mjs` of this skill only wraps these. Setup copies them to `~/.oic-builder`; never
change the copy, because the next setup replaces it.

## The cycle of a step

Act, wait until OIC has **stored** it, write down what the canvas is about to look like, save, read back, compare. The record keeps OIC's own id
for each step.

## What the screens do

**Saving and locks**
- OIC stores every change in the background, some time after the click. A second change or a save sent meanwhile is lost, or answered
  with 412 and "This integration has lost its lock". Wait until no changing request to `/ic/` is running.
- Leaving the mapper sends a PATCH to `/transformers/`. Wait for its answer before anything else.
- Leave an editor only by its Back button. Any other way keeps the lock, and the integration opens as "View only". Never reload an open canvas.
- The "please wait" cover sometimes stays for good. Save and Back still work under it. Opening the integration again clears it.

**Canvas**
- New steps appear some time after the click. Compare the canvas before and after instead of waiting a fixed time.
- The canvas doesn't scroll, and the wheel zooms. Drag its empty background to bring a step into view. A large scope can cover all of it; then drag by the scope's own background.
- Adding a second route or Otherwise puts the first switch **inside a new one**. Read the ids again.
- Close a side panel by pressing the search button twice. A click on the canvas can open a loop or scope instead.
- Positions belong to a window of 1600 by 950. Don't change it.

**Expressions**
- Drag each field in with real mouse moves, then edit the text. A typed namespace prefix is rejected, because only dragging registers it.
- Switch to Developer view first. The simple view shortens a path to its last name.
- Read the expression back every time. One condition was once lost without a message.

**Maps**
- Type XSLT in the Code view, press Validate, leave, then open it again. Only a fresh open shows fields that don't exist.
- The order of the target's parts matters: headers, path parameters, query, body, as the mapper shows them.

**Wizards**
- Work by page title, not page number, because OIC adds pages of its own. An unknown title must stop the build.
- A form is drawn again after some fields, and a tick can be lost. Check it again.

**Lists and sign-in**
- The integrations and connections lists open filtered to the signed-in user's own work. Remove the filter before deciding that a name is free.
- An expired session shows no sign-in page. Requests are refused with 401 and parts of the page stay empty.
- After a crash OIC can bring a half-made step back, unsaved. Discard it, then compare.
- The run history lags a few seconds, and a refresh can bring back an older, shorter activity list. Accept only one that stays complete.

## A build failed

Look at the message and `failed.png`, then find the kind:

| Message | Cause | Do |
|---|---|---|
| `Nothing was built. ...` | the code is taken, or a connection is missing, of the wrong type or role, or not configured | Fix that in OIC, or change the plan and get a new approval |
| `Sign-in needed` | session, password or rights | The person corrects the sign-in, then resume. Never try another password yourself |
| `lost its lock` | OIC took the lock, or someone else is editing | The build goes on by itself up to three times, then resume |
| `is locked by another editor`, `is being edited by` | a person, or an older build | Ask who. The library removes only its own user's lock on its own build |
| `Unexpected wizard page`, `No field "..."`, `did not keep` | the screen differs from what the library knows, or a sample doesn't match | Compare the screenshot with the plan. If the plan is right, the library needs a fix |
| `Validate:` or `Designer:` | the map | Check the field names in the plan's samples |
| `Not active` | OIC refused to activate | Read the reason with `oic-rest-api`: `GET integrations/{id}/activationErrors` |
| `The answer differs` | a test | Open that run in the activity stream. First decide whether the design or the expectation is wrong |

Don't repeat a failed build blindly. If the same step fails twice the same way, stop and report it.

## Resume

Before each save the library notes how the canvas is about to look, so it can tell a step that was saved from one that wasn't.
On resume it compares the canvas, then opens every finished map, condition, assign and logger and compares those too. If something differs, it
names it, changes nothing and stops.

It doesn't compare settings inside a finished call's wizard, a loop's list, or the business identifier. If anyone may have edited those, remove
the build and start again.

## Extending the library

For a component that will be needed again. This is work in the AIX-Rekey repository, on its own branch, and it needs the person's go-ahead.

1. **Learn the component.** Oracle's page for it (`components.md`), then add one by hand on a development instance and look at the screens it uses.
2. **Try it** in a throwaway integration named `ZZ_BUILDER_TRIAL_...`. Delete only what the trial made.
3. **Add it in this order:** the step in `schema.ts`, its rules in `checkPlan` with a failing test for each, the XSLT if it takes part in maps, the screen work in
   `canvas.ts` or `wizard.ts`, then its place in `workOf` in `build.ts`. Make it readable on resume.
4. **Use OIC's own names** (`aria-label`, `title`, ids) before positions. Write down why each odd wait is there.
5. **Prove it:** build the same plan twice in a row, stop one build halfway and resume it, and test success and failure.
6. **Update** the assistant's list of what can be built in AIX-Rekey, run `setup` again, and update this skill's tables.

Keep existing waits and coordinates. Each one fixed a real failure.
