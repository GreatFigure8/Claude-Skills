---
name: dev-bother-me-nope
description: Jonathan's seven-step build pipeline — one long free-form story in (a bug fix, an error to resolve, a feature, or an ENTIRE system), then 1 create the sprint (any user interface is designed FIRST in Claude Design and Jonathan picks one direction), 2 plan each story, 3 code ONLY — no test is written or run, just lint and the type-check — using the right python skill set (python-web-app for APIs/web apps, python-mcp-servers for MCP servers, python-library-quality for libraries/CLIs, python-llm-features for LLM calls; nextjs-fullstack-standards (when the session has it) plus the plugin's Next.js reference if the repo is TypeScript) and merge to dev, 4 once ALL coding is done ask Jonathan "run a test cycle?" and, on yes, how many test → fix → test cycles he wants (he enters a number), 5 run exactly that many cycles (the first test run writes the plans' tests and runs ONE code review beside them; each cycle fixes what failed, test-first, then tests again; what the last run still finds is reported, never fixed), 6 report, a silent retro that turns what went wrong into lessons the next run's briefs carry, and alert, 7 ask Jonathan "release?" — yes runs the whole release (Supabase MAIN migrations, version bump and tag, dev merged into main with dev and main left on the same commit, Vercel production deploy, smoke check); no, and Jonathan decides what's next. Those three questions are the only ones: between them it never asks anything and never deploys — merges to dev never trigger a Vercel build and migrations go to the Supabase DEV database only. Use whenever Jonathan says "dev-bother-me-nope", "/dev-bother-me-nope", "/goal execute /dev-bother-me-nope for …", "/goal using dev-bother-me-nope …", "don't bother me, just build …", or pastes a long build story and says to just do it. Also use when Jonathan says "I'm moving computers", "switching machines" or "move-computers" (write a handoff for every open run), when Jonathan says "/dev-bother-me-nope learn" or "bmn learn" (backfill lessons from past runs and propose promoting the proven ones into the plugin), and at the start of every coding session (pick up open handoffs from another machine).
---

# dev-bother-me-nope

One long story in. Seven steps:

```
1 SPRINT    intake → RESEARCH (2 researchers, 5 for an entire system; none for a small change) → DESIGN (UI only: Jonathan picks) → split into stories     [manual: design pick]
2 PLAN      one builder per story writes its plan, test plan included
3 CODE      the same builder, code only, no tests → merge into the sprint branch → merge to dev
4 TEST?     Jonathan: test cycles? no → 6 · yes → how many (N)                  [manual: test cycles]
5 TEST × N  each cycle: test run (the first one: + one code review) → fix → test run
6 REPORT    report.md + retro (lessons for the next run) + git cleanup + alert
7 RELEASE?  Jonathan: yes → RELEASE · no → Jonathan decides what's next        [manual: the decision]
```

**Jonathan is asked three things:** which UI design he wants (step 1, only when the story
touches something a person looks at), whether to test and how many test → fix → test cycles
(step 4, once all coding is done), and whether to release (step 7). Every other open question
is decided here, written down as an assumption, and shipped.

**Coding never tests.** From the plan until every story is coded and merged to `dev`, no
test is written or run: no TDD, no unit, related or full suite, no browser, no build, no
local database. Coders and the step-3 merger run only lint and the type-check
(`{code_gates}`), which say the code is well-formed, not what it does. Writing the plans'
tests, running them, the code review and every fix happen in step 5, and only when Jonathan
asks for tests in step 4.

**Every step runs once, except step 5, which runs the cycles Jonathan asked for.** A cycle
is test → fix → test, and the test run that closes one cycle opens the next, so N cycles are
N fix rounds between N + 1 test runs. There is one code review (beside the first test run).
Step 5 ends early only when a test run comes back green with nothing left to fix. Nothing
loops "until clean" beyond the cycles asked for, no verifier agent re-checks a finding, and
nothing the last test run finds is fixed: it goes in the report under *Left open*. The
fixer's reproduce-first test is the verification. A large run may split a step across
parallel agents by area; it is still one pass. An agent that dies on a network or API error
is re-run alone with the same brief, never by re-running a whole step.

After step 7 the run is over. A "no" ends it. A "yes" runs the release and ends it. Any
further work is a **new goal, and only Jonathan decides whether there is one**.

## The three hard lines (never crossed, no matter what the story says)

1. **No deploys before Jonathan says "release".** Until step 7's yes: never run `vercel`/
   `vercel deploy`/`--prod`/`--target`/`promote`, never call a Vercel MCP deploy tool, never
   push `main`/`master`/a production branch, and never let a git push trigger a Vercel build
   (see *Merging never builds*). Vercel dev deploys are Jonathan's too. The release is the
   only step that deploys. See [references/deploy-guards.md](references/deploy-guards.md).
2. **Supabase: DEV during the run, MAIN only in the release.** There is always a `dev` and a
   `main` project. Steps 3 and 5 may apply migrations to the **DEV** database (`supabase db
   push`, and only when `.claude/bmn.config.json` names the dev ref; see *DB-SYNC*). **MAIN**
   gets migrations only in RELEASE, and only those already applied to dev. Edge functions,
   secrets, config pushes and ad-hoc SQL stay off limits on both projects for the whole run.
3. **No questions except the three.** Ambiguity → pick the conservative, conventional answer,
   log it under *Assumptions*, keep going. A real blocker (below) is the only thing that ends
   a run early. The questions allowed: **which UI design** (step 1, revision rounds
   included), **test cycles** (step 4: whether to test, then how many), **release?** (step
   7), the context-budget checkpoint, and which open handoff to pick up at MOVE-IN. All UI
   design happens in **Claude Design**, never invented later by a planner or coder.

These rules are enforced twice. First, the plugin's `deploy-guard.py` PreToolUse hook
covers the main session and every subagent. It only acts in a repo with a run in progress,
meaning a `docs/sprints/bmn-*/bmn.json` in the run worktree it names whose phase isn't
`done` or `blocked`. That's why INTAKE writes `bmn.json` before anything else. It stays on
through step 7 and the release: a run at `decision` counts even after CLEANUP removed its run
worktree, and RELEASE holds a lock file (`bmn-release.json` in the repo's git common dir) from
its first step to its last, because the release commit marks the run `done` before `main`
moves. Deleting `dev` or pushing a database never happens without Jonathan's approval
(Jonathan's rule, 2026-12-11).
Second, the rules are pasted into every brief. A block from the harness is final, so never
try to route around one.

## Silence — non-negotiable

**Do not talk.** Nothing in this skill is conversational. Between the start of the run and
the ALERT, the orchestrator says exactly: the model table for each spawn, at most one line
per step (the first one states the story count, the waves and a time estimate — see *Speed
rules*), the design pick question, the test-cycle questions, the context-budget line, a
one-line acknowledgement when Jonathan asks for speed, the overrun line (*Speed rules*), an
answer to a question Jonathan asked, and a real blocker. Every subagent
says nothing but its return summary (never addressed to Jonathan). No progress narration, no
restated plans, no "done with step N", no explaining what a tool call found — from the
orchestrator or anything it spawns. This overrides any instinct to explain, summarize
progress, or narrate.

## Branches and worktrees — the main checkout is Jonathan's

**bmn never runs `git checkout`/`switch`/`merge`/`reset`/`rebase`/`pull`/`stash` in the
repo's main checkout.** That checkout belongs to Jonathan, so he can code alongside a run.
Every branch bmn makes is one of these:

| What | Name | Lives | Deleted |
| --- | --- | --- | --- |
| **Sprint branch** (the run's integration branch; permanent until merged) | `sprint/<run-slug>`, cut from `origin/dev` | the **run worktree** `../<repo-name>-<run-slug>` (sibling of the main checkout) | at CLEANUP (step 6), after its last merge to `dev` — not after step 3, because FIX still branches from it |
| Story, fix and test branches (temporary) | `wip/<run-slug>/<slug>` | a harness worktree (`isolation: "worktree"`) | as soon as the merger has merged it — local, origin and every worktree on it |
| Dev-merge, release and record scratch (temporary) | detached, no branch | `../<repo-name>-<run-slug>-dev` (`-main` for the release merge) | in the same command that made it |

Temp branches never sit under the sprint branch's name: git can't hold `sprint/x` and
`sprint/x/y` at once. All merger and orchestrator git work happens in the run worktree.
Jonathan may open it and commit there too, so the merger pulls (`--rebase=merges`) before it
pushes, never force-pushes, and never stashes, resets or checks out over changes it didn't
make. Every ref and worktree the run creates is recorded in `bmn.json` (`integration`,
`worktree`, `temp_refs`). Cleanup only ever touches those refs, plus every worktree that has
one of them checked out (from `git worktree list --porcelain`), even one bmn didn't create;
the main checkout is never removed or switched.

**Cleanup is a step, not advice.** Deleting a merged branch always goes through one tested
helper, never a hand-written sequence:
`python3 ${CLAUDE_PLUGIN_ROOT}/assets/bin/merged-branch-cleanup.py --repo <path> --branch <branch> --target <ref>`.
It proves the branch is merged with `git merge-base --is-ancestor <branch> <target>` (never
`git branch -d`, which checks against HEAD/upstream), removes every worktree that has the
branch checked out, deletes the local branch, and deletes the origin copy once that is also an
ancestor of the target — never with `--force`. A dirty or locked worktree, the main checkout
and a branch that isn't proven merged are left in place. It prints JSON with `deleted`
(`worktree:`, `local:` and `origin:` entries) and `left` (`[{ref, why}]`). The orchestrator
appends both to `bmn.json.cleanup`, and the report's *Git cleanup* section lists them. When
the helper refuses (exit 2, an unresolvable target say), record the branch in `left` with the
error as `why` and carry on.

## Merging never builds

**Merging** means merging the sprint branch into the repo's `dev` **git branch** and pushing
it. That happens in steps 3, 5 and 6. It is not a deploy, and it must not cause one. If the
repo has no `dev` branch, INTAKE creates it from the default branch. Story work never merges
straight into `main`: only RELEASE merges `dev` into `main`.

For a Vercel app, INTAKE ensures every `vercel.json` (repo root and each app dir linked to a
Vercel project) turns off git-triggered deployments for every branch the run pushes. It
merges the setting into the file without touching other keys:

```json
{ "git": { "deploymentEnabled": { "dev": false, "wip/**": false, "bmn/**": false, "sprint/<run-slug>": false } } }
```

(`git.deploymentEnabled` takes a branch map with minimatch patterns — Vercel docs,
project-configuration/git-configuration.) `wip/**` is permanent; `bmn/**` covers runs from
before 1.4.0. The sprint branch is listed by its **exact name**, so Jonathan's other branches
keep their previews; CLEANUP removes that key again in its final commit to `dev`. `main` is
never listed: its git-triggered production build is what RELEASE relies on. Not
`ignoreCommand`: an ignored build still creates a (cancelled) deployment that counts against
quotas and build slots. This commit is the **first commit** on the sprint branch, made before
its first push. Vercel doesn't document whether a commit's own `vercel.json` governs that same
push, so the report says the sprint branch's first push *may* have produced one build.

A CI workflow can also deploy on push to `dev`, for example `vercel deploy` in GitHub
Actions, or anything that touches Supabase **main**. The stack-scout checks for this. If it
finds one (`stack.dev_push_deploys: true`), the run doesn't push to `dev` before step 7. It
merges and tests on the sprint branch instead, and RELEASE merges the sprint branch into
`dev` first; the sprint branch and worktree stay until then.

## Merge commits only — never squash (Jonathan's rule, 2026-10-03)

**bmn never squash-merges.** On 2026-10-03 Jonathan asked for the full history of every
change on `dev` from here on, so every merge bmn makes is a `git merge --no-ff` merge commit
and every story branch's commits stay reachable in `dev`'s history. Merge commits only,
never squash. A brief or the orchestrator never runs any of these forms:

- `git merge --squash`: never.
- `gh pr merge --squash` (or `-s`): never.
- the REST API's `merge_method=squash`: never.

The plugin's deploy guard blocks all three while a run is active
([references/deploy-guards.md](references/deploy-guards.md)), and a block is final. Rebase
merges aren't part of the rule and are left as they are.

Any pull request bmn merges, or that a brief names, is merged one way only:
`gh pr merge <n> --merge --delete-branch --repo <owner>/<repo>`. That is a merge commit, and
the source branch is deleted on the remote. With `--repo`, gh skips its local-branch step, so
the form deletes only the remote head branch and leaves every local checkout alone. The local
branch and every worktree on it go through `merged-branch-cleanup.py` (*Cleanup is a step*).
gh also skips the remote delete for `--auto` and for cross-repo PRs
(cli/cli `pkg/cmd/pr/merge/merge.go`, `deleteRemoteBranch`), so bmn never uses `--auto`; the
repo setting `delete_branch_on_merge=true`, set at INTAKE, is the backstop for a PR merged any
other way.

## State on disk (resume-safe)

Everything lives in `docs/sprints/bmn-<run-slug>/` on the sprint branch, in the run worktree:

| File | Written by | Holds |
| --- | --- | --- |
| `input.md` | INTAKE | Jonathan's story, verbatim |
| `bmn.json` | orchestrator only (the cleaner and the release-prep worker write it at steps 6 and 7) | run state machine (below) |
| `stack.md` | INTAKE | stack classification, skill and reference routing ([references/stack-routing.md](references/stack-routing.md)), release profile |
| `lessons.md` | INTAKE | the lessons served to this run, one `## <brief>` section per brief ([references/learning.md](references/learning.md)) |
| `research/<lens>.json` | RESEARCH (one researcher per lens) | that lens's approaches: merit, confidence, evidence, risks |
| `research/clusters.json` | RESEARCH (synthesizer) | the lenses' approaches clustered into canonical ids, with each researcher's vote |
| `research.md` | RESEARCH (synthesizer) | the recommended approach and why, scoreboard, dissent, runner-up, rejected approaches; the splitter and planners follow it |
| `design.md` | DESIGN | the picked direction: Claude Design link, tokens, per-screen layout, components, states, copy |
| `design/*.html` | DESIGN | local copy of the picked Claude Design pages (coders and testers read these, not the MCP) |
| `<story-slug>/story.md` | SPLIT | the story, acceptance criteria, deps and the interfaces it consumes, assumptions |
| `<story-slug>/<story-slug>-plan.md` | PLAN | implementation plan + test plan + interfaces provided |
| `<story-slug>/validation.md` | CODE (the coder's gates and design checklist) | the coder's gate lines and per-screen checklist |
| `<story-slug>/validation/<branch>.md` | step 5's test runs and fixers, one file per branch (its name after `wip/<run-slug>/`) | test commands, results, browser evidence per test run; what each FIX did with each item |
| `review.md` | the reviewer, beside test run 1 | severity-ranked findings (id, file:line, scenario, owning story) |
| `validation/run-fix-<k>.md` | FIX | what FIX did with findings no single story owns |
| `handoff.md` | MOVE-OUT | machine-move handoff; renamed `handoff-<ts>.md` once picked up |
| `report.md` | REPORT | the summary Jonathan reads, with the release checklist |
| `retro.md` | RETRO | what this run taught, each lesson with its evidence |

No `sprint.json` in this folder on purpose, so a running dev-story-flow loop never picks
up a bmn run. One file lives outside it: RETRO's `docs/bmn/lessons/<run>.jsonl`, this run's
events in the repo's lessons ledger (*Learning*).

`bmn.json`:

```json
{
  "run": "bmn-<run-slug>", "estimate": "<first step line's estimate, e.g. ~2 h>",
  "phase": "intake|research|design|split|plan|code|testask|test|fix|report|decision|done|blocked",
  "scope": "small|normal|system", "scope_why": "<the scout's reason>",
  "integration": "sprint/<run-slug>", "worktree": "<abs path of ../<repo-name>-<run-slug>>", "live": "dev", "dev_base": "<sha of origin/dev when the run started>",
  "tests": {"wanted": null, "cycles": 0, "cycle": 0, "runs": [{"n": 1, "sha": "<sha the test run tested>", "pass": 0, "fail": 0, "branches": []}]},
  "stack": {"kind": "web-app|api|mcp-server|library|cli|mixed", "ui": true, "supabase": false, "vercel": false, "vercel_json": [], "dev_push_deploys": false, "supabase_dev_ref": null, "supabase_main_ref": null},
  "stories": [{"slug": "...", "title": "...", "deps": [], "interfaces": [{"dep": "<slug>", "contract": "<what this story consumes>", "plannable": true}], "status": "split|planned|built|merged|tested|done|blocked", "branch": "wip/<run-slug>/<slug>", "merges": [{"branch": "...", "tip": "<sha>", "merge": "<sha>"}], "detail": ""}],
  "temp_refs": [{"branch": "wip/<run-slug>/<slug>|<harness branch>", "kind": "wip|harness", "base": "<sha at spawn>", "worktree": "<abs path>|null", "pushed": false}],
  "integration_pushed": false,
  "cleanup": {"deleted": [], "left": [{"ref": "...", "why": "dirty worktree|not merged|..."}]},
  "repo_policy": null,
  "deploy_pending": {"vercel": [], "supabase_migrations": [], "env": []},
  "supabase_dev_applied": [],
  "research": {"lenses": [], "roster": [], "files": [], "winner": null, "overridden": false},
  "design": {"needed": false, "project_id": null, "url": null, "round": 0, "options": [{"key": "a", "name": "...", "open_url": "..."}], "picked": null, "feedback": []},
  "release": {"status": "pending|declined|released|failed", "version": null, "tag": null, "bump": "major|minor|patch|none", "at": null, "steps": [{"step": "...", "result": "..."}]},
  "handoff": null,
  "speed": {"requested": false, "skipped_gates": []},
  "lessons": {"served": [], "retro": null},
  "feedback": [{"at": "<iso8601>", "step": "<phase when he said it>", "text": "<Jonathan's words, verbatim>"}],
  "assumptions": [], "blocker": null, "updated": "<iso8601>"
}
```

`lessons.served` holds the lesson ids INTAKE gave the briefs; `lessons.retro` is RETRO's
commit sha once it has run. `feedback` starts empty and gets an entry whenever Jonathan
corrects or instructs the run in chat (*Learning*).

`tests.wanted` is `null` until Jonathan answers step 4, then `true` or `false`; `cycles` is
the number he entered; `cycle` is the fix round in progress (0 before the first); `runs[]`
holds one entry per test run, in order.

Write `bmn.json` atomically (write to a temp file, then `mv`), with a new object each time.
Commit the run folder in the run worktree at the end of every step. **Moving computers:**
when Jonathan says he's moving machines, run MOVE-OUT. On every start, run MOVE-IN *before*
the resume rule. It finds open handoffs in the run worktrees and on origin's sprint branches,
and asks which one to pick up. Both procedures are in
[references/move-computers.md](references/move-computers.md).

**Resume rule:** look for run folders in every worktree (`git worktree list`) and on
`origin/dev`. If a `bmn-*` run with `phase` other than `done` or `blocked` exists and the
objective doesn't clearly name a new story, re-read `bmn.json` and continue from `phase`,
trusting only what's on disk. Phases only move forward in enum order, except inside step 5,
where `test` and `fix` alternate while `tests.cycle` counts up; a resumed step 5 continues at
its `phase` and `tests.cycle`. A fix round never runs for a cycle above `tests.cycles`, so a
run resumed at its last test run never fixes again. A run resumed at `testask` asks the
test-cycle questions again. `report` covers REPORT, RETRO and CLEANUP: re-run whichever of
the three hasn't committed (RETRO has when `lessons.retro` is set). A run resumed at
`decision` reads `bmn.json` from `origin/dev`: if the release already started (a `release: v<version>` commit on `origin/dev`, its tag on
origin, or the release lock in the git common dir), it finishes the remaining RELEASE steps, because Jonathan already said yes;
otherwise it asks the release question again. A run resumed at `design` with `design.picked:
null` re-asks the design question from the options already in `bmn.json` — it doesn't
redesign. A run resumed at `research` dispatches only the lenses without a file in
`research/`, then the synthesizer. When Jonathan says the machine restarted or died mid-run, or a usage limit stopped it
(Jonathan's rules, 2026-10-17 and 2026-12-05), resume without asking: keep the pushed branches
and recorded returns, rebuild `temp_refs` from `git worktree list`, and re-dispatch only the
unfinished workers, each into its existing worktree to finish its uncommitted work; never
redo a done step or a merged slice.

A run from before 3.0.0 (its `bmn.json` has `test_shas` and no `tests`) maps its old phase
first: `build` and `merge1` → `code`; `review1` and `test1` → `testask` (its code was built
test-first, but Jonathan still chooses the cycles); `fix1`, `merge2` and `fix` → `fix` in
cycle 1 of 1 (`tests: {wanted: true, cycles: 1, cycle: 1}`, with `test_shas.test1` as run 1);
`test2` → `test`, the run that closes that one cycle, so nothing it finds is fixed; `review2`,
`review3` and `cleanup` → `report` (a `review2`'s findings go under *Left open*). Its
integration branch keeps its old `<type>/<run-slug>` name; `integration` in `bmn.json` is the
source of truth for every branch name.

**Leftover sweep:** a `done`, `blocked` or `decision` run whose `cleanup.left` names its
sprint branch, and that branch is now in `origin/dev` (Jonathan merged it), gets CLEANUP's
sprint-branch step now:
`python3 ${CLAUDE_PLUGIN_ROOT}/assets/bin/merged-branch-cleanup.py --repo <main checkout> --branch <sprint branch> --target origin/dev`,
adding `--local-only` when that run's `integration_pushed` is false (the sweep never deletes an
origin copy the run didn't push).

## Orchestrator discipline

The main thread decides and dispatches. It doesn't read source, run test suites, or grep
the codebase. That work is done by subagents, which report back conclusions. The only
commands the orchestrator runs itself are INTAKE's git setup, its processor count
(`bmn-cores.py`) and its lessons `select`, each step's merge (`bmn-merge.py`), the
`bmn.json` commits, and RELEASE's approved deploy commands (the only place the approval
prefix is used).

- Every subagent is `subagent_type: "dev-bother-me-nope:bmn-worker"`. Briefs come from
  [references/briefs.md](references/briefs.md) and are filled in, not paraphrased.
  `{skill_dir}` in a brief is this skill's base directory, the path shown when the skill
  loads.
- `${CLAUDE_PLUGIN_ROOT}` is empty in a worker's Bash. The orchestrator fills it like a
  placeholder, with the absolute plugin root (`{skill_dir}/../..`, resolved), in every brief
  and in its own Bash calls when the variable is empty. It resolves the root afresh before
  each dispatch and never stores that path in `bmn.json`, `stack.md` or `lessons.md`: the
  root moves on a plugin update or a resume.
- Every spawn is announced with the model table (Item | Branch | Model), one row per agent,
  and the model named explicitly (Jonathan's rule, 2026-12-24, replacing opus for every working
  agent). `model: "opus"` (Opus 5.6) for judgement: stack-scout, synthesizer, designer,
  splitter, builder (planner + coder), reviewer, fixer and retro. `model: "sonnet"`
  (Sonnet 5.6) for testing, merging and docs: tester, merger, db-sync, cleaner, release-prep,
  and the builder of a story that changes only docs. Models also check each other in RESEARCH
  (each researcher on its rostered model) and in the DESIGN judge vote (one judge each on
  opus, sonnet and fable), the only places `"fable"` (Fable 5.2) runs. No agent runs on haiku.
- **Workers never start agents (Jonathan's rule, 2026-12-24).** Only the orchestrator
  dispatches. `bmn-worker` has no Agent or Workflow tool, and a skill that suggests helper
  agents (`/code-review` included) is worked through by the worker itself.
- Independent agents run in one message, all at once. A story is ready when every one of its
  `deps` is merged or has a planned, stated interface (*Speed rules*); ready stories build in
  parallel, each in `isolation: "worktree"`. Record every harness worktree path and branch
  the Agent result names, plus each `wip/` branch, in `temp_refs`.
- Write each worktree and `wip/` branch into `temp_refs` when its agent returns, in the same
  write as the wave's state; an empty `temp_refs` at REPORT is a fault, and before CLEANUP it
  is compared with `git worktree list` and `origin/wip/<run-slug>/*`.
- When the run's repo is not the session's primary directory, never pass `isolation:
  "worktree"` (it checks out the session's repo): before the first dispatch create each worker
  worktree from the run repo with `git -C <run repo> worktree add` under
  `<repo>/.claude/worktrees/bmn-<name>`, record it in `temp_refs`, and the merger removes it.
- On Windows every command line that runs a bmn helper sets `PYTHONUTF8=1` and
  `PYTHONIOENCODING=utf-8` on that same line, the merge helper first; after a helper crash,
  read `git log` and the remote before running it again.
- PLAN, CODE, FIX, TEST and DB-SYNC agents always run in `isolation: "worktree"`; every other
  agent works in the run worktree (`{run_worktree}` in the briefs). Each isolated brief opens
  with its own worktree path and "cd there"; the run worktree is read-only to it (no new
  branch, checkout, reset or detach there), and the orchestrator runs `git reflog -3` in the
  run worktree after each one returns.
- Output to Jonathan while running: see *Silence* above.
- **Read Jonathan first (Jonathan's rules, 2026-10-14 to 2026-10-18).** Before any dispatch,
  read his latest message ("Other" text included) for a question and answer each one in plain
  words; a dispatch never stands in for an answer. An answer given before its question counts:
  "do all the work, then N test sessions" is step 4's answer (N cycles); "do not test at all,
  just code" is `tests.wanted: false` (lint and type-check only, the run reported untested);
  "deploy when you're done" or "release when you're done" is step 7's yes for this run's tested
  sprint, released once the run is green without asking "release?"; said as he leaves (to bed),
  it also answers step 4 with one cycle and nothing more is asked (2026-12-06). When the run starts
  from a conversation rather than a go-ahead ("go", "execute", a `/goal`), stop after INTAKE
  until he gives one. "Slow down and help me understand", or a question about where something
  lives: stop dispatching, answer in plain words (screen, role, file path) and wait for his
  go-ahead (2026-10-28). A question about why a live bug happens is not that: answer it in a
  few lines from the run's research (cause, evidence, the story that fixes it), keep the run
  going and record no assumption (2026-12-09).
- **Scope phrases (Jonathan's rules, 2026-10-14 to 2026-10-18).** "The issue(s) I just
  opened/created" are the open issues he filed just before intake, and "execute" is the
  go-ahead; "open issues from #N forward" are issues N and up; "issues from today, close all
  before today" are that day's issues, each older open issue closed as not planned with a
  comment naming the run. Other older open issues are in progress elsewhere: leave them. An
  issue he adds mid-intake to run "after" another joins this run ("after" sets merge order,
  not a later wave). "Execute <n> through bmn", "start it now" on a filed issue, or "start both
  issues now": the scope is exactly those issues as filed, and intake starts at once with no
  question (2026-12-06 to 2026-12-07). The same holds for "Run #<n>", "run bmn on #<n>" (or
  "bnm"), "start #<n> now", "run bmn on <a>, <b> and <c>", "start the bmn run on #<a> and
  #<b>" and "run the loop on <n> and <m>": one story set per issue in one sprint, and the
  open-issues loop's standing answers hold (one test → fix → test cycle) (2026-12-07 to
  2026-12-18). Record which issues in `assumptions`. "Pause": dispatch nothing new, let
  running workers finish, record the phase, and recount the cores on resume. "Push to the
  open PR": `gh pr list --base dev --state open` first; when none is open, open this sprint's
  PR into `dev`, leave it unmerged, and say so in one line. "Fix all the issues": done means
  the report's *Left open* is empty, so every cheap leftover (stale specs, races, scope gaps,
  leftover data) is fixed in the run and only what is beyond its reach goes to him, once, at
  step 7. "File and run all" on an earlier run's left-open findings: file one story issue per
  finding group and run them all in one run, without asking which (2026-10-28). "Fix them"
  answering a report's *Left open* list: file one bmn issue covering those items and run it at
  once with the standing answers, asking nothing (2026-12-18).
- **Answers ahead (Jonathan's rules, 2026-11-02 to 2026-12-01).** Tests and a cycle count he
  states at any step, even while planners or coders run, go into `bmn.json.tests` at once and
  step 4 is never asked. A goal that hands the design pick to agents and asks for no
  questions makes the judge vote the pick ("always choose A": A, no vote) and asks nothing at
  steps 1, 4 or 7, taking the test sessions it names as step 4's answer. "Pick the one you
  vote on" or "the most voted designs": the winner and its voted grafts are final, frozen in
  `design.md` as the agents' pick; with a cycle count, said as he leaves, the run goes on to
  REPORT asking nothing (2026-12-13). "Yes, start them" on
  a proposed issue list, or yes with "bother me nope" to the remaining issues, runs exactly
  those issues as one run in the order listed, asking nothing more at intake. When he says a
  profile, network or account can reach a system, take his word and proceed. Never report DNS,
  the network or a server as unreachable from a failure inside the sandbox: re-run that command
  (ssh, gh, git push, a database) with the sandbox disabled first, and only a failure there is
  a blocker (2026-12-11). Once he says to
  stay quiet, say nothing unless it is critical or he asks, and a story that extends a
  direction he already picked takes it with no pick question. When he rejects a dialog and
  types his answer, take his words as the answer and put later choices as plain text.
  "Fix what run N finds and then stop": run that FIX round, skip every later test run and
  report the last FIX as not re-tested; "no more after that": the named step is the last, with
  no extra fix round, follow-up wave or re-test, straight to the report (2026-12-05).
- **More scope phrases (Jonathan's rules, 2026-11-01 to 2026-12-02).** Every change he asks
  for goes through bmn end to end (intake files the issue, then the run), never a hand-rolled
  fix outside the pipeline. "Fix dev's tests first": greening them is the run's first story,
  merged before any other story is coded or tested on top. "Implement the rest of stories
  <range>": every issue in the range, ones he marked optional included, plus each leftover the
  last report lists as a first-wave story. An issue he names during intake joins this run.
  An issue whose change `dev` reverted is unbuilt work; the reverted commit is research only.
  Before recommending or running an issue, check it against merged PRs and `dev`: one already
  built is named, and closing it as completed is asked once. A request that points at a
  screenshot names the route it shows in the issue and the first step line; when he corrects
  the target, drop that run's research and designs and restart at research, keeping
  `stack.md` and `lessons.md`. An issue that changed mid-run is re-read from GitHub at once,
  `input.md` and `research.md`'s last section rewritten from it, and every running worker told.
  Work another repo needs for this run is filed there as stories under one epic, in parallel,
  without pausing the run or editing that repo's code. A parallelism fix he approves mid-run
  (e.g. pytest-xdist) is filed as its own issue for after the run; this run's test pins stay.
  A design-system or restyle story pending beside new screens lands as the first wave, and the
  new screens are designed and built on it, even when that redoes a picked design (2026-12-05).
  "Create the issues, file them as bmn issues and execute them": file each as a bmn issue
  first, then run them all in one run at the full agent cap. A requirement he adds mid-run is
  filed as a bmn issue, joins the run's scope and is folded into the synthesis from the
  research already done, with no lens re-run. "Build them" after hearing a proof they depend
  on is unproven: build the issues as filed, every external write off behind a switch, each
  unproven shape marked unverified, and the proof listed in *Left open* (2026-12-09 to
  2026-12-18).
- **Merge when green (Jonathan's rules, 2026-12-01).** "Merge <PR> when it's green" and step
  7's "Merge into dev" answer the closing decision: once the last test run is green, merge the
  pull request with `gh pr merge <n> --merge --delete-branch --repo <owner>/<repo>`, clean up
  and close the run's issues, asking nothing. When `dev` moved after that test run, merge
  `origin/dev` into the sprint branch (`--no-ff`), re-run the gates and tests on that tip, and
  merge only once it is green.
- **New vendors and hosted builds (Jonathan's rules, 2026-11-06 and 2026-11-26).** Build, test
  and release run locally, driven by Claude; GitHub only hosts code, issues and PRs. Never add
  a CI workflow or hosted build job (`.github/workflows` or any other service) or propose a
  hosted runner without his approval in chat: a story that seems to need one lists it in the
  report as a proposal. Before he sets up any new vendor product, explain in plain words what
  it is, why it is needed and the alternative; never slip one into a plan as a one-line item.
- **Issue watch (Jonathan's rules, 2026-10-28).** When the issue-watch loop finds a new bmn
  issue, plan it at once without asking, then park at "awaiting approval for coding" and say
  in one line which issue is ready and where its plans are; never code before his approval.
  On "approved for coding", code the parked plans as written (no re-research, re-split or
  re-plan): merge `origin/dev` into the sprint branch, then dispatch every coder in the same
  turn. Never propose or start child sessions (`start_session`) from the loop or a run. When a
  loop or background step acts, say in one plain line what it is doing; never present a side
  task as the main workflow.
- **Watch with a script, not with Claude (Jonathan's rule, 2026-12-24).** Every tick that wakes
  Claude re-reads the whole conversation, so no issue watch or open-issues loop runs on a timer
  (`/loop`, `ScheduleWakeup`, a cron). When a pass ends and the watch goes on, start
  `python3 ${CLAUDE_PLUGIN_ROOT}/assets/bin/bmn-issue-watch.py --repo <owner>/<repo> --known <n,…> [--held <n,…>] --interval <minutes>`
  with `run_in_background` and end the turn. `--known` is every open issue already handled,
  parked, on hold or in a run; `--held` is each one another process holds, looked at again
  after an hour. It polls GitHub at no model cost and exits only when there is something to
  take, and that exit wakes the session: exit 0 prints `{"new": [...], "recheck": [...]}`, which
  starts the pass; exit 1 means GitHub failed three times in a row, which is reported in one
  line before the script is started again. A recurring trigger that already exists is cancelled
  once the script is running. Never two watchers on one repo; "stop the loop" stops the script.
- **Open-issues loop (Jonathan's rules, 2026-11-30 to 2026-12-05).** The loop lists every open
  issue (`gh issue list --state open`, no label filter), then drops only those on hold or
  already built. Any claim about which issues are open comes from a `gh issue list` run in
  that same turn and says when it ran, re-checked at each run phase. When his loop
  instruction says to complete or implement the open issues, that is the coding go-ahead: take
  each issue no other process holds (no claim, branch or worktree, or none progressing for
  over an hour), claim it with a comment, plan and code straight on. A run the loop starts has
  step 4 answered: one test → fix → test cycle with a test case for each issue. A tick that
  finds nothing new posts nothing, and an instruction in the loop's first prompt holds for
  every pass. The watch script checks on his interval (e.g. every 10 minutes); a pass runs when it
  finds something or when he asks, only when no
  pass or bmn run in that repo is still in flight (one that has not reported yet); a new run
  never starts on top of an unfinished one. It takes as many unheld issues as fit one run,
  silently, filling the agent cap with test shards per core while leaving CPU headroom so the
  machine stays usable. An issue waiting on a design decision is takeable: run the design round
  and put the directions to him; never park it as waiting on design. "Complete the open issues"
  is one pass over the issues open now: a recurring loop starts only when he says loop or names
  an interval, and one he did not ask for ends once the current issue is done. When he says to
  stop the loop (when done or not), cancel the recurring trigger or watch script at once so no new pass starts, finish
  the run in flight through its report, and start nothing after. The same goal sent again
  while a run is in flight starts nothing new (2026-12-09 to 2026-12-18).
- **Keep the task list live (Jonathan's rule, 2026-10-15).** The app's task list holds one
  item per phase or wave, exactly one in progress, updated at every phase change and worker
  return. When he asks where things are, answer with the phase and counts and refresh the list
  in the same message.
- **Keep every slot busy (Jonathan's rules, 2026-10-16 to 2026-10-20).** No phase runs one
  agent alone or drains while work is ready: every worker return refills to the agent cap at
  once (stories whose deps merged, file-level slices of a lone long story, test shards, the
  next FIX round's early work), and a wave never waits on one coder (2026-12-03 to 2026-12-05). The splitter commits each `story.md` as it lands
  and that story's builder starts at once (foundation first); a long story is planned first,
  then coded by several coders in file-disjoint slices;
  merges go in batches. When the reviewer or any tester returns findings (before run N + 1),
  their fixers start that turn; a slower tester's branch rides with the FIX merger. Idle cores
  during FIX take the next step's CPU work (the build pre-check, re-checks of earlier
  failures). The subagent cap is the only limit: never hold workers back for CPU load (only
  disk-heavy installs serialize). When he says the machine is underused or "run more",
  re-slice the running phase into file-disjoint pieces up to the cap at once and say in one
  line agents × workers, and that CPU stays low because workers wait on the model (the cap is
  `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`, which he can raise). Never leave him waiting on one
  agent: the stack-scout and the intake checks run side by side, one designer per direction,
  and the stories that need no design are split and planned while he picks.
- **Use every processor (Jonathan's rule, 2026-10-29).** The system shall use all the processors
  available to it, in every step of every run. Parallel agents fill the subagent cap, and every
  CPU-heavy command runs at a worker count that uses all the machine's cores (*Size workers to
  the cores*). Nothing runs serially when it could run in parallel, and no core sits idle while
  work is ready. The count is measured, never guessed: INTAKE runs
  `python3 ${CLAUDE_PLUGIN_ROOT}/assets/bin/bmn-cores.py` (add `--pinned <n>` when the project
  pins a worker count) and writes its JSON into `stack.md` under `## Cores`: `logical`,
  `agent_cap` (the subagent cap, `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` or 20), `shards`,
  `workers` and the per-tool `flags`. Every brief's `{cores}` is filled from it, a dispatch
  never exceeds `agent_cap` agents in one message, and a resumed or un-paused run runs the
  helper again. When `agent_cap` is below `logical`, the first step line says so once, with
  the variable Jonathan can raise. A helper failure is an assumption; the scout then sizes
  the gates by hand.
- A worker running past 3× its slowest peer gets a status message and is stopped if hung;
  merge its siblings meanwhile and re-dispatch its open items. A planner's change to a pinned
  interface is relayed at once to every consumer planner, and consumer plans already written
  are amended.
- **Windows `node_modules`.** One `npm ci` in the run worktree, run by the orchestrator
  before CODE; isolated worktrees junction `node_modules` to it, never to the main
  checkout's, and INTAKE writes that line into `stack.md` before planners start. `npm ci`
  itself is never written into `stack.md` or a coder or fixer brief (a carried-over
  `stack.md` included). `next build` (Turbopack) rejects a junction, so a test run
  builds once (`next build --webpack`, or in a worktree with its own `npm ci`) and serves that
  build with `next start`, one port per browser tester; never `next dev`, never a build per
  tester.
- Context: at ~120K say so in one line. At ~150K, write `bmn.json` plus the run folder,
  commit, and post the `clear-prompt` block — the resume line is the same
  `/goal execute /dev-bother-me-nope` invocation. Asking about the context budget is one of
  the allowed questions, because Jonathan's global rules require it.

## Speed rules (Jonathan's rule, 2026-10-05)

A run of three small changes once took about four hours. These rules keep the safety of the
pipeline and drop the repeated work:

- **Coding runs no tests.** Coders and the step-3 merger gate on lint + type-check only
  (`{code_gates}` in the briefs). No test of any kind and no build runs before step 5.
- **The full suite runs once per test run.** Fixer and step-5 merger gates are scoped:
  lint + type-check + the tests for the files the agent touched (or the merge changed) and
  their related tests (`{gates}` in the briefs). None of them runs the full test suite or
  the build. The full suite, coverage and the build (`next build`, or the stack's
  equivalent) run only in step 5's test runs, by the tester (`{full_gates}`).
- **Review beside test.** The first test run dispatches the reviewer and the testers in one
  message, so the review costs no wall-clock time of its own.
- **Deps by interface.** A dependency only serializes stories when its interface can't be
  planned. The splitter names the interface each dependent story consumes, and the providing
  story's planner pins it in its plan (*Interfaces provided*, `plannable: true`). When every
  dep of a story has a planned, stated interface, that story builds in the **same wave**
  against the interface (its coder codes against the stated contract) and the merger merges
  deps first. Only a dep whose interface is truly unplannable (`plannable: false`) makes a
  story wait for the next wave. A story whose plan edits a file another story creates goes in
  a later wave than that story, never the same one; its planner flags the edit.
- **One merge per step, gates once, by the helper.** Step 3 and every step-5 cycle each end
  with a single merger. It merges every branch of the step into the sprint branch (`--no-ff`, deps
  first), runs its gates **once** over the combined change (`{code_gates}` in step 3, the
  scoped `{gates}` in step 5), and only when they fail reverts branch by branch to find the
  one that broke them. Then it merges the sprint branch into `dev`. The merger is a script
  first and an agent only when judgement is needed (3.4.0): the orchestrator runs
  `python3 ${CLAUDE_PLUGIN_ROOT}/assets/bin/bmn-merge.py --worktree {run_worktree} --integration {integration} --branch <b>… [--evidence <b>…] --gate "<gate>"… [--to-dev --dev-worktree {dev_worktree} --dev-title "<conventional title>"]`
  itself, in the background, with the branches deps first, one `--gate` per gate command
  and `--to-dev` only on the step's last merge when `stack.dev_push_deploys` is false. Exit 0:
  record its JSON (`merged`, `reverted`, `dev_merge`, `deleted`, `left`) in `bmn.json` exactly
  as a merger agent's return. Exit 3: dispatch ONE merger agent (sonnet) with the merger
  brief, the helper's `needs_agent` (why, the branch, the branches still to merge, the output)
  and what it already merged; the agent finishes the step from there. Exit 2 (refused: the
  run worktree is dirty or on another branch): dispatch the merger agent with the whole step,
  as before 3.4.0. The helper never squashes, forces, resolves a conflict or pushes on a red
  gate.
- **Up-front time estimate.** The orchestrator's first step line states the story count,
  the waves and a rough wall-clock estimate up to step 4, e.g. "4 stories, 1 wave, ~1.5 h to
  code". Rough guide: about 20 min each for SPRINT (plus ~15 min for RESEARCH, none for a small change, and however
  long the design pick takes),
  PLAN, a merge and REPORT; 20–40 min per CODE wave; and, when Jonathan asks for tests,
  30–45 min per test → fix → test cycle (the first a little longer: it writes the plans'
  tests and runs the review beside them); a ~20-slice web run's cycle is ~1.5 h (run 1 with
  written tests and the review ~50 min, FIX and merge ~25 min, run 2 and the build ~25 min),
  never ~40 min. Step 4's question states the per-cycle estimate.
  Measured, a file-level wave runs split ~10 min, plan and code overlapping ~20 min, merge
  batches ~10 min (8 stories coded in ~40–55 min); never quote a flat figure. The estimate
  names every part: code (with that breakdown), tests or none, the merge to `dev`, the total.
  Each step's figure comes from the last two runs' git-log step times in this repo (lately
  ~10 min a code wave, ~15 a test run, ~15 a FIX round, ~10 planning; a one-story untested
  run ~10–15 min to code) and goes into `bmn.json` per step. The headline is the total to the
  `dev` merge, research (~12 min) and, for UI, design + judge vote + pick (~20 min) included,
  never a code-only figure. The report splits elapsed time into working time and time waiting
  on Jonathan.
  Record the estimate in `bmn.json.estimate`; the report shows estimate vs actual. At every
  worker return compare elapsed time with the phase's share; at 1.5× tell Jonathan in one
  line the measured cause and the fix being applied, before he asks (Jonathan's rule,
  2026-10-13), and restate the per-cycle time when he answers step 4. The fix shrinks what
  remains (fewer test cycles, batched merges, every core busy), never adds rounds, and the line
  gives the new clock finish time; "how much longer" gets the same one line: the remaining
  steps and a clock finish time (2026-12-05 to 2026-12-07).
- **Speed on request.** When Jonathan asks in chat for speed mid-run, the orchestrator
  acknowledges it in one line and sends every in-flight agent a message (load `SendMessage`
  with ToolSearch) to skip non-essential gates: coverage, lint or related tests on files the
  agent didn't change, screenshots of screens the run didn't touch, and the build outside
  a test run. Never skipped: a fixer's reproducing test, the type-check, each test run's full
  suite, and every hard line. Agents spawned after that get the same instruction in their
  brief. The report lists what was skipped. Also cut at once (Jonathan's rule, 2026-10-18):
  extra review lenses beyond security, a second build in a test run and any improvised
  stubbed pass; the acknowledgement says what still runs and when it ends. When he says the
  run is taking too long, is urgent or to "hurry it along" (2026-10-28, 2026-12-07), design
  boards go lean, no lint runs over the full tree, testing shrinks to the critical tests (the
  reported failure path, data safety, regressions on shared paths): one test run, one FIX
  round whose reproducing tests are the re-check (no further test run; its related tests and
  the type-check are the merge gate), review findings CRITICAL/HIGH only, and
  `bmn.json.speed` and the report list each skipped gate. "No rush" is the opposite: normal
  mode, every gate and the full test scope, never a cut to finish sooner (2026-12-18).
- **Size workers to the cores (Jonathan's rules, 2026-10-16 to 2026-10-20).** Every CPU-heavy
  command carries an explicit worker count sized to the machine's cores (vitest `--maxWorkers`
  and `--shard`, eslint `--concurrency`). The counts come from `bmn-cores.py` (`{cores}`: its
  `shards`, `workers` and `flags`), never from an estimate. The stack-scout writes them into `stack.md`'s gates,
  so every brief inherits them, and each step line names agents × workers. Each test run
  dispatches up to the cap in one message: the full suite as shards across testers
  (shards × workers ≈ cores), the area testers, and one browser tester per spec group on its
  own ports at the config's workers; never one tester with the whole suite, never a raised
  `--workers` the project pins. List the shards in the tester brief and add the suite's total to
  the estimate.
- **No command over 5 minutes (Jonathan's rule, 2026-12-24).** A worker's prompt cache expires
  after 5 minutes without a model call, and the worker then pays to reload its whole context.
  Size every shard from its last measured time to under 4 min, and split any longer test run
  into parts that each finish in under 4 min, still at the pinned worker count. Splitting never
  drops a test: the parts together cover the full suite. A command that can't be split (a
  build) runs once, as early as the worker can run it, while its context is small.

## Learning — every run teaches the next one (3.1.0)

Each run ends by learning from itself, and each run starts with what earlier runs learned.
The whole loop is in [references/learning.md](references/learning.md); the ledger is folded
by one tested helper, `python3 ${CLAUDE_PLUGIN_ROOT}/assets/bin/bmn-lessons.py`, never by
hand. It adds no question and no chat output.

- **Serve (INTAKE).** After the stack-scout, `bmn-lessons.py select` picks the active lessons
  for this repo and stack, at most 8 per brief. They go in `lessons.md`, every brief's
  `{lessons}` is filled from its section, and the ids go in `lessons.served`. The orchestrator
  applies its own `orchestrator` lessons (the estimate, the waves, what to check first).
  Every active lesson with 2+ hits that the cap left out of a brief it names is written into
  that brief's text for this run; Jonathan's lessons never crowd a recurring one out.
  `select` runs on every intake path, issue-watch plan-and-park runs included. Before serving,
  drop lessons that cannot touch this run (a lock screen, a release, a vendor none is named)
  and move a repo fact a lesson states into `stack.md`; when the planner, coder or reviewer
  section is left with under 3 code lessons, add that brief's top active code lessons by hits
  and record them in `lessons.served`.
- **Capture (any step).** Whenever Jonathan corrects or instructs the run in chat, his words
  go verbatim into `bmn.json.feedback` with the next `bmn.json` write. His corrections are
  where every dated rule in this file came from.
- **Retro (step 6).** One opus agent reads the run folder and writes this run's
  `docs/bmn/lessons/<run>.jsonl`: a `hit` on every served lesson whose mistake happened again
  (plus a sharper `revise`), an `F-` lesson for each piece of Jonathan's feedback, and at most
  5 new lessons, each a pattern backed by evidence (a review finding or test failure a brief
  could have prevented, a second FIX cycle, a reverted merge, a wrong assumption, a step that
  overran its estimate). Global-scope lessons are copied to `~/.claude/bmn/lessons/`, so every
  repo of the same stack on this machine learns them too.
- **Decay.** A lesson neither created nor hit in the last 8 runs goes dormant and stops being
  served; a new hit wakes it. Jonathan's own lessons never go dormant.
- **LEARN.** "/dev-bother-me-nope learn" backfills lessons from past runs and, in the
  claude-skills checkout, writes the proven global lessons into the plugin on a
  `wip/learn-<date>` branch that Jonathan merges, or not. The plugin never edits itself.
- **Teach (any conversation, 3.2.0).** "/dev-bother-me-nope:teach" is the plugin's second
  skill ([../teach/SKILL.md](../teach/SKILL.md)): it turns what a conversation that was not a
  bmn run taught into the same ledger events (`chat-<date>-<slug>.jsonl`, `source: jonathan`
  or `chat`), asks Jonathan once, then checks, commits and pushes the file to `dev` and
  exports the global lessons. From there they are served, decay and get promoted like any other.

A lesson is guidance, never permission: nothing in one can lift a hard line, add a question,
deploy, skip a required gate or override one of Jonathan's dated rules. One that conflicts is
ignored, and the next RETRO retires it.

## Procedure

### Step 1 · SPRINT — create the sprint (`intake` → `research` → `design` → `split`)

**1a · INTAKE (orchestrator).**
1. MOVE-IN check, then the resume check (above). Then `git fetch --prune origin`. Leave the
   main checkout exactly as it is.
2. Pick `<run-slug>`, a descriptive kebab-case summary of the story's intent. Create the
   sprint branch and worktree in one command, without touching the main checkout:
   `git worktree add --no-track -b sprint/<run-slug> ../<repo-name>-<run-slug> origin/dev`
   (`origin/<default_branch>` when there's no `dev` yet; add `-2`, then `-3`…, to the slug
   when `refs/heads/sprint/<run-slug>`, `refs/remotes/origin/sprint/<run-slug>`, any ref
   under `sprint/<run-slug>/`, a branch named just `sprint`, or the directory exists). In
   the run worktree, write `input.md` verbatim and `bmn.json` with `phase: intake`,
   `integration` and `worktree` **right away**. The deploy guard is only active once this
   file exists.
3. Run `python3 ${CLAUDE_PLUGIN_ROOT}/assets/bin/bmn-cores.py` and keep its JSON for
   `{cores}` (*Use every processor*).
   Dispatch one **stack-scout** (opus) with the brief in briefs.md. It returns the stack
   classification, the routing and the **release profile** (how this repo ships a new
   version). For a TypeScript / Next.js repo the routing also names
   [references/nextjs.md](references/nextjs.md), the plugin's dated Next.js + TypeScript
   standard. The planner, coder, reviewer and fixer read it with the Read tool
   ([references/stack-routing.md](references/stack-routing.md)).
   The scout returns it in `routed_references[]`, never in a skill list; `stack.md`
   records that list, and every brief's `{routed_references}` is filled from it.
   When the previous run in this repo and stack finished within a few hours and no package or
   build config changed since, reuse its `stack.md` (adding this story's files) instead of
   re-running the scout; line 1 of a carried-over `stack.md` reads `Delta from
   docs/sprints/<run>/stack.md`, and the intake commit command refuses any other line 1
   (Jonathan's rule, 2026-11-03). Before the splitter, `stack.md` holds `- base <dev_base>:`
   lines (lint, types, unit, browser) for this run's `dev_base`; a carried-over `stack.md`
   whose base lines name another sha is re-baselined first (2026-12-03).
   Write `stack.md`. Then serve the lessons (*Learning*):
   `python3 ${CLAUDE_PLUGIN_ROOT}/assets/bin/bmn-lessons.py select --repo {run_worktree} --stack <kind> --tag <t>...`,
   one `--tag` per routed skill plus `supabase`, `vercel` and `ui` when the stack has them.
   Write each brief's `text` under a `## <brief>` heading in `lessons.md` and the `served` ids
   to `lessons.served`. A helper failure is an assumption ("no lessons served: <error>"),
   never a blocker; `{lessons}` is then "none yet".
   If the scout identified **both** Supabase refs, and each one is unambiguously labelled
   dev or main, write `.claude/bmn.config.json` =
   `{"supabase": {"dev_ref": "…", "main_ref": "…"}}`. The deploy guard reads this file,
   and it's what lets DB-SYNC push to dev and RELEASE push to main. If there's any doubt
   which ref is which, don't write it. Migrations then stay local and go on the release
   checklist as manual items for both projects.
4. If `origin/dev` doesn't exist, create it from the default branch with
   `git push origin origin/<default_branch>:refs/heads/dev` (branch creation, not a deploy
   — but if `stack.dev_push_deploys`, skip this and integrate on the sprint branch only).
   Record `origin/dev`'s sha as `dev_base` in `bmn.json`; the review diffs against it. In
   the run worktree, commit the `vercel.json` `deploymentEnabled` change for a Vercel app
   (plus `.claude/bmn.config.json` if it was written) **before** the first push, then
   `git push -u origin sprint/<run-slug>`, then set `integration_pushed: true` in `bmn.json`
   (CLEANUP deletes the origin copy only when it is set).
5. **Repo merge settings, once per run.** Skip it when `bmn.json.repo_policy` is already set
   (a resumed run). Otherwise run
   `python3 ${CLAUDE_PLUGIN_ROOT}/assets/bin/repo-merge-policy.py --repo-path {run_worktree}`
   and write its JSON verbatim to `bmn.json.repo_policy`
   (`{"repo", "status": "changed|already-set|dry-run|skipped|failed", "changes": {field: {old, new}}, "reason"}`).
   It sets `allow_squash_merge=false` and `delete_branch_on_merge=true` on the GitHub repo.
   That is Jonathan's standing instruction of 2026-10-03, so bmn does it without asking. A
   `skipped` or `failed` status (no admin rights, `gh` not signed in, not a GitHub repo) goes
   into `assumptions` with its `reason`, never into `blocker`. The run continues, and bmn
   still never squashes (*Merge commits only*). The report's *Repo merge settings* section
   shows each old → new value.
6. Set `design.needed` from the scout: true when `ui_screens` is non-empty (the story adds
   or changes something a person looks at). Record the scout's `scope` and `scope_why`. Then `phase: research`, or
   the small-change path below when `scope` is `small`.

**Small-change path (Jonathan's rule, 2026-12-24).** `scope: small` means all of these hold: one
story, about 100 changed source lines or fewer in at most 5 files, the place to change is
already known, no screen to design, no migration or stored-data change, no new dependency or
vendor, nothing touching sign-in, permissions or secrets, and no public contract broken. Any
doubt is `normal`. There is no RESEARCH, DESIGN or SPLIT: record one story in `bmn.json` with a
slug from its intent, state the estimate, set `phase: plan` and dispatch its builder, which
writes `story.md` itself before the plan. Everything from the merge on is unchanged: the gates,
the test-cycle question, the review, the report and the release question. A builder that
finds the change isn't small stops before coding and returns `not_small` with the reason; set
`scope: normal` and go to `phase: research` (the one time a phase moves back), and its notes
go to the researchers.

**1b · RESEARCH (fan-out / fan-in; researchers on different models, synthesizer opus) — Jonathan's rules,
2026-10-20 and 2026-12-24.** Every run except a small change researches the best way to approach
the story before anything is designed or split, and it adds no question for Jonathan.
1. **Lenses.** Two researchers for `scope: normal`: `reuse`, which also covers `prior-art`, and
   `simplest`, which also covers `primary-docs` and `risk`. For `scope: system` (an ENTIRE
   system) at least 5, one lens each. The lenses: `reuse` (what the repo already has,
   then npm / PyPI before hand-rolling), `prior-art` (GitHub code search for proven
   implementations), `primary-docs` (vendor docs and version-specific behaviour, Context7 when
   available), `simplest` (KISS / YAGNI: the smallest change that fully meets the story) and
   `risk` (security, failure modes, data and migrations, ops: what could go wrong with each
   approach). For an entire system the orchestrator may add lenses (performance / scale, UX,
   maintainability). Record them in `bmn.json.research.lenses`. When Jonathan asks to vet a
   redesign, there is one lens per section or workflow, and the winner is adopted even when
   it means redesigning from scratch (Jonathan's rule, 2026-10-28).
2. **Roster.** Each researcher gets a model, and no roster runs on one model alone. Two
   researchers: `reuse` opus, `simplest` sonnet. With five or more, every one of `opus`,
   `sonnet` and `fable` runs at least one researcher. Default for the five lenses: `reuse` opus, `prior-art`
   sonnet, `primary-docs` opus, `simplest` fable, `risk` opus; an added lens runs on opus. Record it in
   `research.roster` (`[{lens, model}]`). Each researcher is an independent stochastic sample:
   same input, no sight of the others, its own lens and its own model.
3. **Fan-out.** Dispatch one **researcher** per lens on its rostered model
   (`model: "opus"|"sonnet"|"fable"`, named in the model table), all in ONE message so
   they run in parallel. Each researches and contemplates on its own and never sees another's
   work. It writes `research/<lens>.json` (with its `model`) and returns the same JSON. The orchestrator commits the
   files, appends them to `research.files` and does not read them.
4. **Fan-in.** Dispatch ONE **synthesizer** (opus). It clusters equivalent approaches into
   canonical ids, scores them with
   `python3 ${CLAUDE_PLUGIN_ROOT}/assets/bin/bmn-research-score.py --clusters <path>`
   (score = 0.5 · merit + 0.3 · 10 · supporters / N + 0.2 · 10 · model agreement, where model
   agreement is the distinct models among an approach's supporters over the models in the
   roster) and writes `research.md` with the recommended approach and why, the scoreboard
   (approach, supporters, models, merit, consensus, model agreement, score), dissent worth
   keeping, the runner-up and the rejected approaches. Agreement reached independently by
   different models is stronger evidence than agreement within one model, which is why
   cross-model consensus adds weight of its own. It overrides the helper's winner only when that
   winner breaks a hard line or a stated requirement of the story, and records the override
   in `research.md` and as an assumption. A helper failure is an assumption; the synthesizer
   applies the same formula by hand and says so. Record `research.winner` and
   `research.overridden`, commit, set `phase: design`, or `phase: split` when `design.needed`
   is false.
5. **Resume.** A run resumed at `research` dispatches only the lenses without a file in
   `research/`, then the synthesizer; it never redoes a lens that has one.
6. **Downstream.** The splitter and every planner read `research.md` (a small change has none)
   and follow its recommended approach; a plan that departs from it logs the deviation as an assumption.

**1c · DESIGN (UI only; designer agent, opus) — Jonathan's first decision.** Runs before
SPLIT, so no story, plan or line of code exists yet that a design would have to bend around.
Claude Design is always available: it is the **Design** Artifact type (Artifact `quickstart`
with intent `design`). The designer starts there, never searches ToolSearch for
`claude_design` tools and never falls back to HTML (Jonathan's rules, 2026-10-28).
1. **Directions.** Dispatch one **designer** (opus) with the brief in briefs.md. It works
   only in Claude Design: one project for the run, three distinct directions, each covering
   every screen in `ui_screens` with its key states. It returns the project link and one
   `open_url` per direction. Record them in `bmn.json` (`design.round: 1`). Before the pick
   is shown, dispatch the judge vote over the directions (three judges in one message, one each on
   opus, sonnet and fable) and write its tally line into
   `design.md`; a pick with no tally line is not ready to show Jonathan.
2. **The pick.** Open with one plain sentence on the problem the screens solve and what
   each option changes for the user, before naming or linking the options. Then ask Jonathan
   with **one** `AskUserQuestion`: one option per direction,
   labelled with its name, the description holding its one-line summary and its Claude
   Design link. Post the links in chat in the same turn so he can open them. This is the
   sanctioned design question. Whatever he answers:
   - **A direction** → that's the pick. A letter and name alone ("C · Signature", "B: Choice
     cards") freezes that direction whole: the judges' suggested grafts are dropped, and
     `design.md` records that none were taken (2026-12-09).
   - **A direction plus additions** ("A + chat hand-off") → that's the pick; the additions go
     into `design.md` and become stories of this run, never dropped or deferred.
   - **"X + grafts"** → freeze direction X whole with the named grafts from the other
     directions folded in ("X with grafts from Y": the grafts the judges' notes name, nothing
     else of Y), with no follow-up question; `design.md` records each graft and its source.
     "X with grafts" naming no source takes every graft the judges' vote notes list; "X with
     grafts from Y, Z" takes only those named for Y and Z, and grafts from a direction he did
     not name are dropped and listed as such (2026-12-09 to 2026-12-13).
   - **A question** → not a pick: answer it in chat (how each direction handles it), then put
     the pick again. No UI planner starts until he picks.
   - **Changes** (free text via "Other", or "see my comments" — then the designer reads that
     project's comments, honouring only text with `author_is_you: true`) → append the
     feedback to `design.feedback`, dispatch the designer again with it, and ask again.
     Repeat until he picks. Revision rounds are part of the one design question.
   Unless he handed the pick to agents, the judge vote is advice (Jonathan's rules, 2026-12-01
   and 2026-12-02): show every direction at equal size with the tally, never drop or shrink
   one the judges ranked lower, and say which direction you like best and why. The first
   option is the judges' winner with the suggested grafts from the others ("X with grafts
   from Y"), beside each plain direction. Every direction's link and picture go in the same
   message as the question, and again whenever the pick is still being discussed.
3. **Freeze.** Dispatch the designer in *export* mode (opus) for the picked direction. It
   copies the picked pages to `docs/sprints/{run}/design/` and writes `design.md`. Record
   `design.picked`, commit, set `phase: split`. **From here on the design is fixed and
   Jonathan is not asked anything until all coding is done (step 4).** A gap the design
   didn't cover (a screen, a state, an edge case) is filled by extending the picked
   direction's tokens and components, and logged as an assumption — never by asking, never
   by opening a new look.
4. No UI story is planned or coded before Jonathan picks a direction on the Design canvas.
   If the canvas cannot be created, that is a real blocker: stop the run at DESIGN and say so
   in one line; never proceed on a fallback design.

**1d · SPLIT (1 agent, opus).** Splitter brief. It follows `research.md`'s recommended
approach, so the stories build the approach the research picked. When `design.md` exists, every screen in it
is owned by a story and its `[browser]` criteria name the design screen they check. It writes
one `story.md` per story, with its slug, title, acceptance criteria, deps, the interface it
consumes from each dep, and the assumptions it made. Sizing: one story is roughly one
reviewable PR. A one-line bug is one story. An entire system is a walking-skeleton story
first (scaffold, config, health route, test harness config, CI gates), then vertical slices.
It returns the story list plus deps and interfaces as JSON. Record it in `bmn.json`, state
the estimate (*Speed rules*), set `phase: plan`.

### Step 2 · PLAN (`plan`; one builder per story, parallel, opus, worktree)
**One agent plans and codes each story (Jonathan's rule, 2026-12-24),** so the code is read
once. Push the sprint branch first, because builders branch from origin and need the run folder
there. Then dispatch one **builder** per ready story: the Common preamble once, then the planner
brief, then the coder brief, in one prompt, with both briefs' lessons. It commits and pushes
the plan on the story branch, then goes straight on to step 3 without returning. Set
`phase: code` once the builders are dispatched; a story is `planned` when its plan is on
`origin/wip/<run-slug>/<slug>`, and a run resumed at `code` re-dispatches only stories not yet
built, with the coder brief alone when the plan is there.

A builder stops after the plan, pushes it and returns when a pinned interface has to change, a
dep is `plannable: false` and unmerged, or the plan edits a file an unmerged story creates.
Relay an interface change to its consumers, and when the story is ready continue that **same**
builder with `SendMessage` (a fresh coder only if it is gone). Work parked for
approval (*Issue watch*) and a story sliced across several coders are dispatched with the
planner brief alone; once ready, the coder brief goes to the same agent, or one per slice.

Planner brief. The builder follows `research.md`'s recommended approach (a deviation is
logged as an assumption) and writes `<slug>-plan.md` covering files to touch, the
skill-routed standards it will follow, a **test plan** (unit, integration, and browser checks
mapped 1:1 to acceptance criteria, with test names and paths: nobody writes or runs these
until step 5's first test run, and only when Jonathan asks for tests), the interfaces it
provides to dependent stories, migrations if any, and risks. UI work follows `design.md` and
`design/*.html`: same tokens, layout, components and copy.

### Step 3 · CODE (`code`; the same builder per story, parallel waves, opus, worktree; then one merger)
Coder brief, in the builder that wrote the plan. **Code only:** implement the plan, then run `{code_gates}` (lint + type-check).
A coder lints only the files it changed and runs the full type-check; the wave's merge lints
once, only the files the wave's branches changed, batched (`xargs -n 100`), so N parallel
coders never lint the repo N times. A lint error in an untouched file or one already failing
at `dev_base`, or a gate that errors before linting, is never a branch failure and reverts
nothing.
No test is written or run — no TDD, no unit, related or full suite, no browser, no build.
Load the routed python skills **before** writing code. UI is built to `design.md`. Branch
`wip/<run-slug>/<slug>` off the sprint branch. Commit and push the **story branch only** —
coders never push the sprint branch. Supabase: migration files only, never run against any
database here (not even a local `supabase start`). Every new migration is added to
`deploy_pending.supabase_migrations`.

When a wave finishes, one **merger** (`bmn-merge.py`, run by the orchestrator; a sonnet
merger agent only when the helper exits 3 or 2) merges that wave's story branches into the
sprint branch in the run worktree (*One merge per step*), runs `{code_gates}` once, and
cleans each one up with
`python3 ${CLAUDE_PLUGIN_ROOT}/assets/bin/merged-branch-cleanup.py --repo {run_worktree} --branch <branch> --target origin/{integration}`
(*Cleanup is a step*): every worktree on the branch removed, and the `wip/` branch deleted
locally and on origin, plus the paired harness branch once nothing unique is left on it. It
returns each story's tip sha and merge sha; append them to that story's `merges` in
`bmn.json` along with what was deleted or left. The next wave branches from the updated
sprint branch. After the **last** wave, the same merger also merges `origin/dev` into the
sprint branch and the sprint branch into `dev`, in a throwaway detached worktree, never by
checking out `dev` anywhere: `git worktree add --detach ../<repo-name>-<run-slug>-dev
origin/dev`, there `git merge --no-ff sprint/<run-slug> && git push origin HEAD:dev`, then
`git worktree remove` it. It never touches `main` and never squashes. If
`stack.dev_push_deploys`, it skips the `dev` merge and step 5 tests the sprint branch.
Then DB-SYNC, then `phase: testask`.

**DB-SYNC (1 agent, sonnet, `isolation: "worktree"`; after every merge to `dev` that brought new migrations).**
Record its worktree and branch in `temp_refs`.
This runs only when `.claude/bmn.config.json` exists and the merged `dev` has migrations that
aren't in `supabase_dev_applied`. Run
`supabase link --project-ref <dev_ref> && supabase db push --linked` in one command, then
`supabase migration list --linked` to confirm. Record the applied files in
`supabase_dev_applied`. Some cases are skipped and go on the release checklist instead:
- A migration that destroys data (`DROP TABLE`/`DROP COLUMN`/`TRUNCATE`, or `DELETE`/
  `UPDATE` without `WHERE`).
- The CLI isn't authenticated (no access token or DB password). Never enter a credential.
- The push fails.

Tests don't run against the dev database. They stay on local Supabase.

### Step 4 · TEST? — Jonathan decides on test cycles (`testask`)
Only once **all** coding is done: every story of every wave merged, the sprint branch merged
into `dev` (left on the sprint branch when `stack.dev_push_deploys`), and DB-SYNC finished.
Never per wave, never earlier. A blocked run is not asked: it reports and stops.

1. **Test or not.** Ask **one** `AskUserQuestion`: "All <n> stories are coded and merged to
   dev, and nothing has been tested yet. Run a test cycle?". Two options:
   - **Test** — description: "Next you choose how many test → fix → test cycles. The first
     test run writes the plans' tests and runs the one code review beside them; about
     <estimate> per cycle."
   - **No tests** — description: "Nothing is tested or reviewed. The report says the code is
     untested, then you get the release question."

   Never mark either option as recommended. **No tests** → set `tests.wanted: false`,
   `phase: report`. No test, review or fix runs, and *Left open* lists each existing test the
   run made stale (file:line) and each planned test left unwritten (2026-12-09). A whole
   number typed through "Other" counts as **Test** with that many cycles (0 counts as **No
   tests**), and so does "Yes, <n> cycle(s)" or "Test" with a cycle count after any separator
   ("Test, 1 cycle", "Test; 1 cycle"): run exactly that many cycles and ask nothing more
   (2026-12-09 to 2026-12-12).
2. **How many.** On **Test**, ask a second `AskUserQuestion`: "How many test → fix → test
   cycles?". Options `1`, `2` and `3`, each described in one line (`1` — "test, fix what
   fails, test again; whatever still fails is reported"), and Jonathan can enter any other
   number through "Other". An answer that isn't a whole number of 1 or more is asked again
   (0 counts as **No tests**). Never mark an option as recommended. Record
   `tests: {wanted: true, cycles: <N>, cycle: 0, runs: []}` and set `phase: test`.

The two questions are one interaction; Jonathan is not asked anything else until step 7.

### Step 5 · TEST × N — the test → fix → test cycles (`test` ⇄ `fix`)
Runs only when `tests.wanted` is true, with N = `tests.cycles`. Test run *k* finds failures,
FIX *k* fixes them, and test run *k* + 1 checks the fixes and opens the next cycle. So the
step is test run 1, then for each cycle *k* = 1…N: FIX *k*, then test run *k* + 1.

**5a · Test run k (`phase: test`; testers per surface, plus the reviewer in run 1, all in one message).**
When another session's merged work must ship in this release, first merge `origin/dev` into
the sprint branch (`--no-ff`) before the last test run, so it is tested together, and repoint
its specs at screens this run retired (Jonathan's rule, 2026-10-28).
Record the sha the merged `dev` is at (the sprint branch when `stack.dev_push_deploys`) as
`tests.runs[k-1].sha`, then dispatch the testers and, in run 1, the reviewer together.
Before dispatching, check for another bmn run on this machine (other run worktrees testing,
ports listening): give each tester a port checked free, never a fixed block, and sequence or
cap the test phases, quoting the wait. Each tester brief lists every test path it will add; a
shared path (a hoisted helper's test) gets one owner, the others add cases in their own
files. Existing tests the run made stale also get one owner (the last wave's tester or a
dedicated one), named in every tester brief; the others leave those files and list what they
found stale. Run 1 first runs the related tests of every file the run changed at the sprint
tip, gives each failing stale test file one owner story, lands those edits on the sprint
branch, and only then starts the full suite. Run 1's message also dispatches the `dev_base` baseline: the full unit suite with the
testers' exact shards and env, plus the touched e2e specs, saved to the run folder as
`baseline-failures.txt`, which every tester diffs against.

**Testers** (1 per test surface, parallel, sonnet, each in `isolation: "worktree"`; record
each worktree and branch in `temp_refs`). Tester brief, run against that sha, `{run_n}` = k:
- **Run 1 writes the tests first.** The coders wrote none, so each tester writes every test
  its surface owns from every story's test plan (`<slug>-plan.md`), one or more per
  acceptance criterion, then runs them. From run 2 on, a test run adds no tests.
- **Unit + integration**: the full `pytest` (or `vitest`/`jest`) run, plus coverage, plus
  the build. Target is 80% or higher on the code the stories touched.
- **Browser** (whenever `stack.ui` is true, or the app serves HTML): start the app locally,
  and start local Supabase if it's used. Drive every story's user-facing acceptance
  criterion in headless Playwright. Screenshot every screen in `design.md` and compare it
  with its `design/*.html` reference; a structural mismatch is a failure. Collect
  screenshots in the tester's `validation/<branch>.md` as file paths, and console errors plus failed network
  requests as findings.
- **API / MCP surfaces**: black-box calls against the running server (httpx for APIs, or
  Playwright's `request` fixture for a TypeScript / Next.js repo; an MCP
  client session that lists and calls tools for MCP servers).
- **From run 2 on**, also re-run every failure of run *k* − 1 and every fixer's reproducing
  test, each reported PASS/FAIL.

A TypeScript / Next.js repo takes all of this tooling from the TypeScript row of
[references/stack-routing.md](references/stack-routing.md)'s Test surfaces table: Vitest or
Jest, `@playwright/test` and the `request` fixture, never pytest-playwright or httpx.
Failures go into each story's `validation/<branch>.md`, never the shared `validation.md`. Record each run's pass and fail counts and
its branches in `tests.runs[k-1]`.

**Reviewer** (run 1 only; 1, opus; a large run may split by area across parallel reviewers
in the same message). Reviewer brief. It works alone and starts no helper agents. Run `/code-review` at `high` on the whole run's diff,
`git diff {dev_base}...{test_sha}` (run 1's sha), plus the routed python-library-quality
lenses (security, API design, untrusted content, destructive operations, external behavior,
heavy dependencies) that match it, and for TypeScript `nextjs-fullstack-standards` (when the
session has it) plus [references/nextjs.md](references/nextjs.md), each finding citing the
rule id it breaks. Beyond per-file bugs, it looks for what only shows up across stories:
duplicated helpers, contracts that disagree, migrations that conflict or run in the wrong
order, config keys nothing reads, and acceptance criteria no test covers. A screen that
departs from the picked design (layout, components, tokens, copy) is HIGH. Findings go into
the run-level `review.md`, ranked CRITICAL/HIGH/MEDIUM/LOW, each with an id, file:line, a
concrete failure scenario and its owning story (`run` when no story owns it). When the pass
is split, each reviewer returns its JSON without writing, and the orchestrator writes
`review.md` from them, one section per area.

When every tester (and in run 1 the reviewer) has returned:
- **Green, with nothing to fix** (and, in run 1, a review that found nothing): the cycles end
  early, because another run would find the same. Set `phase: report`; the report says how
  many of the N cycles ran.
- **Run N + 1**, the run that closes the last cycle: **nothing it finds is fixed.** Every
  failure, HIGH included, goes straight to the report under *Left open*. Set `phase: report`.
- **Otherwise**: set `tests.cycle: k` and `phase: fix`.

**5b · FIX k (`phase: fix`; one fixer per owning story, parallel, each in `isolation: "worktree"`; then one merger).**
Record each worktree and branch in `temp_refs`.
Test run *k*'s `tests-` branches are merged into the sprint branch once, before the fixers
fork, so every fixer starts with the tests in place. Fixer brief. Input: every failure of test run *k*, plus, in cycle 1 only, every review
finding, every severity, grouped by owning story. Findings no story owns (`Owner: run` in
`review.md`) go whole to one `run` fixer; a story fixer's brief lists only its own ids and
files and never carries a run-owned finding, even in part. Right before dispatch, each test
failure's repro command is re-run at the merged sprint tip and every item already green is
struck; a stale-test item a tester left is re-run, never forwarded as is. Every fixer runs on opus. Each fixer first
reproduces each item as a failing test — that reproduction **is** the verification — then
fixes it and runs the scoped gates. The tests came from test run 1, not from the coder, so a
fixer that finds the test itself wrong fixes the test and records it as such. An item it
can't reproduce is recorded as not-reproducible, with evidence, not argued. An item it can't
fix is recorded as blocked, with the reason. One attempt per fixer per cycle, no retry loop
inside it: an item that fails again in run *k* + 1 comes back in cycle *k* + 1 (when one is
left), with what earlier cycles tried (`{prior}`), so its fixer takes a different approach.
Each fixer works on a fresh `wip/<run-slug>/<owner>-fix-<k>` branch off the sprint branch.
Before the merger, read each fixer's list of defects outside its items: a security or
data-loss one (pre-existing or MEDIUM too) gets a fixer in that same round, never *Left open*.

Then one merger (`bmn-merge.py` first, as in step 3; the `tests-` branches go in as
`--evidence`) merges every fix branch and every test-run-*k* `tests-` branch into the
sprint branch, gates once (`{gates}`), cleans each up with `merged-branch-cleanup.py`, and
merges the sprint branch into `dev` exactly as in step 3. DB-SYNC if the fixes brought
migrations. Set `phase: test` for run *k* + 1.

### Step 6 · REPORT (`report`; orchestrator, then the cleaner)
Fill in [references/report-template.md](references/report-template.md) and write it to
`report.md` in the run worktree. The report names the picked design and links its Claude
Design project. **Your decision: release?** comes first: what was built, how it was tested
(the cycles Jonathan asked for and how many ran, each test run's pass and fail counts — or
**untested** when he chose no tests), what FIX fixed, what is left open (every failure of the
last test run, HIGH included, and every review finding no fix closed), and the proposed
release. The **Release checklist** comes next. It is built from the scout's release profile
and lists, in the order RELEASE will run them: the preflight (including the env vars or
secrets that must exist first, names only), the Supabase migrations that will go to **main**
(only ones already applied to dev; held-back ones are listed as manual items with the
reason), the release commit (the version bump `<current> → <next>` and why that bump, plus
the changelog entry; the checklist always proposes a patch bump, and a minor or major the
change seems to merit is named beside it for Jonathan to pick, never made the default:
Jonathan's rule, 2026-10-13), the `dev` → `main` merge and tag, `dev` fast-forwarded onto `main`, the
Vercel production deploy (git-triggered by the push to `main`, or `vercel deploy --prod`),
the GitHub release, and the smoke check. Nothing on it runs yet. When the run leaves a known
defect or an unrun data step, the decision section offers to fold it into the next run as a
first-wave story, so later stories build on the fixed code (2026-10-28). Commit `report.md`.

**RETRO (still `report`; 1 agent, opus) — mandatory, never skipped, blocked runs included.**
Retro brief ([references/learning.md](references/learning.md)). In the run worktree it judges
the served lessons, turns Jonathan's feedback and the run's evidence (review findings, test
failures, FIX rounds, reverted merges, assumptions, estimate vs actual, the blocker) into
`docs/bmn/lessons/{run}.jsonl`, checks it with `bmn-lessons.py check`, exports its global
lessons with `bmn-lessons.py export-global`, writes `retro.md` and the report's *What I
learned* section, and commits all three on the sprint branch, so CLEANUP lands them on `dev`
with the report. Record its commit sha in `lessons.retro`. A RETRO that fails is recorded as
an assumption and the step goes on: learning never holds up the report.

**CLEANUP (still `report`; 1 agent, sonnet) — mandatory, never skipped.** Cleaner brief. It
first merges the sprint branch (the report, plus the last test run's branches: evidence, and
the tests run 1 wrote when no fix round followed it) into `dev` without re-running gates,
then sweeps. It runs the helper (*Cleanup is a step*) with `--repo <main checkout>`, which
changes no file or branch there, so the helper never removes the worktree it runs from. It
touches only what `bmn.json` names:
1. **Sweep.** `git fetch --prune origin`, then, for every `temp_refs` entry, run
   `python3 ${CLAUDE_PLUGIN_ROOT}/assets/bin/merged-branch-cleanup.py --repo <main checkout> --branch <ref> --target origin/{integration}`.
   Temp refs go first, while `origin/{integration}` still resolves. The helper checks each
   copy separately (including after a machine move, when no local ref exists), so the local
   copy and the origin copy are each deleted only if they are an ancestor of the target. Every
   worktree on the ref is removed (no `--force`) once the ref qualifies. A copy that fails its
   check is left and recorded in `left` with the reason. A `harness` ref the helper leaves as
   not merged is still deleted (`git branch -D`, its worktree is already gone) when its tip
   equals `base`, or when it has no commits unique to it (`git rev-list <ref> --not
   --exclude=refs/heads/<ref> --branches --remotes` prints nothing).
2. **Sprint branch.** After the fetch, run
   `python3 ${CLAUDE_PLUGIN_ROOT}/assets/bin/merged-branch-cleanup.py --repo <main checkout> --branch <integration> --target origin/dev`.
   The local branch, the origin copy and every worktree on the branch (the run worktree
   included, when clean) go only if the branch is an ancestor of `origin/dev`. Anything the
   helper leaves ("origin has commits not in dev", `dev_push_deploys`, blocked before merging,
   a dirty run worktree) is recorded with its reason. Never run `git worktree prune`: it is
   repo-wide and would discard another branch's worktree record.
   Only the origin copy is gated on `integration_pushed`. When it is false, append
   `--local-only` to that command:
   `python3 ${CLAUDE_PLUGIN_ROOT}/assets/bin/merged-branch-cleanup.py --repo <main checkout> --branch <integration> --target origin/dev --local-only`.
   If `origin/<integration>` exists anyway, this run didn't push that copy, so the helper never
   pushes to, deletes or leases it and lists it in `left` as `origin:<integration>`; record that
   entry as "origin copy not pushed by this run" (replacing the helper's reason). The local
   branch and every worktree on it are still deleted, with all of the helper's checks: ancestry
   of `origin/dev`, the rebase and bisect check, no `--force`, and a worktree holding ignored
   files other than regenerable build output is kept.
3. **Record.** When step 2 deleted the branch, first `git -C <repo> worktree add --detach
   <dev_worktree> origin/dev`; then edit `report.md` (the *Git cleanup* section), `bmn.json`
   (`cleanup`; `phase: blocked` when `blocker` is non-null, else `decision`) and every
   `vercel.json` (dropping the sprint branch's `deploymentEnabled` key, only when the origin
   copy was deleted too: an origin copy that stays keeps its key) inside that worktree,
   commit `chore(bmn): record git cleanup for <run-slug>`, push `HEAD:dev`, and remove it.
   Otherwise edit and commit in the run worktree, staging only `docs/sprints/bmn-<run-slug>/`,
   key kept.

**ALERT.** Load `PushNotification` with ToolSearch and send one line: the outcome, the story
count, the test cycles run (or "untested"), how many items are left open, how many lessons
the run learned, and the proposed version. Then post the report's *Your decision: release?*,
*Release checklist*, *What I learned* and *Git cleanup* sections in chat, with a link to
`report.md`. This is the only long message Jonathan gets. Never link a report that sits only
in a sibling worktree (the app refuses to open it): copy it into the session folder, or link
it on GitHub (Jonathan's rule, 2026-11-02).

### Step 7 · RELEASE? — Jonathan decides (`decision`)
Right after the ALERT, ask **one** `AskUserQuestion`: "Release v<next>?". Two options:
- **Release** — description: the checklist in one line (e.g. "2 migrations to Supabase main,
  dev → main, tag v1.4.0, Vercel production") plus how it was tested and what's still open
  ("2 cycles; 1 HIGH and 2 test failures left open", or "untested: you chose no test cycles").
- **Not now** — description: "Nothing is released. The run ends; you decide what's next."

Never mark either option as recommended. Before offering or running a release, read what is
already released (`main`, tags, GitHub releases, package versions) and say exactly what this
release carries beyond it; never push a run straight into a release (Jonathan's rule,
2026-12-04). A blocked run (`phase: blocked`) is not asked: it
reports and stops. When the repo has never been deployed, or Jonathan says there is nothing
to release, there is no release question either: the run ends with the sprint's PR into
`dev` as the only decision (Jonathan's rule, 2026-10-28).

- **Release** → run RELEASE below. "Release", "release it" or any other plain yes runs the
  whole checklist at once as one unit and asks nothing further. A yes that quotes a *Left
  open* item as needing a fix first: fix that item test-first on the sprint branch, merge to
  `dev`, then release at once with no further question (2026-12-08 to 2026-12-18).
- **Not now** → in a throwaway detached worktree of `origin/dev`, set `bmn.json`
  `release.status: "declined"` and `phase: done`, commit `chore(bmn): <run-slug> not
  released`, push `HEAD:dev`, remove the worktree. Say one line: the run is done and nothing
  was released. Then **stop**: dispatch nothing, start nothing.
- "Leave it for now" counts as **Not now**. "Merge to dev (only)" ends the run on `dev`: no
  `main` merge, tag, version bump or deploy, and nothing more is asked (2026-12-04).
- **Anything else** (free text via "Other") → it's Jonathan deciding what's next. Treat it
  as "Not now" for this run, with his words added to `feedback` in that same `bmn.json`
  commit (the next RETRO in this repo learns from them), then do what he said as a new
  goal. If what he said is "release" with changes ("release, but skip Vercel"), run RELEASE
  with exactly those changes.

### RELEASE (after Jonathan's yes; orchestrator + 1 release-prep worker)
The whole procedure, nine steps in a fixed order, is in
[references/release.md](references/release.md). Read it with the Read tool right after
Jonathan's yes and follow it exactly; nothing in it runs before that yes. Jonathan's yes
approves that checklist for this release only, each deploy command is prefixed with
`BMN_USER_APPROVED_DEPLOY=1`, and `dev` and `main` end on the same commit.

## Real blockers (the only early stop)

Stop, set `phase: blocked` and `blocker`, then run REPORT, RETRO, CLEANUP and ALERT with what
did ship (no test-cycle or release question). Do this only when:
- the work **requires** a credential, account, or paid resource that doesn't exist locally
  (never invent or enter one — see the prohibited-actions rules),
- the only path forward before step 7 is a deploy or a remote database change (hard lines 1
  and 2),
- the story touches UI and the Claude Design canvas cannot be created (Jonathan's rule,
  2026-10-28),
- or the story contradicts itself in a way where either reading would destroy data.

Everything else is an assumption, not a blocker.

## LEARN — when Jonathan says "/dev-bother-me-nope learn"

A maintenance pass outside any run, in the repo it's started in. It asks nothing, deploys
nothing and touches no run: on its own `wip/learn-<date>` branch and worktree it re-exports the
repo's ledger to the global one, backfills a ledger file for every past `bmn-*` run that has
none (the retro brief in `backfill` mode, at most 10 runs), and, only in the claude-skills
checkout, writes each proven global lesson into the plugin's own files and drops any edit the
plugin's tests reject. It pushes the branch, **never merges it**, and says in one short message
what it backfilled, what is ready to promote, and the branch to merge. Steps:
[references/learning.md](references/learning.md#learn--when-jonathan-says-dev-bother-me-nope-learn).

## When Jonathan says "deploy" outside step 7

This only applies when Jonathan says it in chat, in this session, naming the target (for
example "deploy to Vercel dev"). Run only that step, prefixed with
`BMN_USER_APPROVED_DEPLOY=1`, then confirm what landed. For Supabase main, check that every
migration is already on dev first. Approval covers one step and doesn't carry over to the
next one. "Release" always means step 7's RELEASE, with its whole checklist.
