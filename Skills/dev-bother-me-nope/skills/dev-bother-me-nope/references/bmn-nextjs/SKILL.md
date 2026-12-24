---
name: bmn-nextjs
description: Jonathan's dated Next.js + TypeScript house standard, the same one dev-bother-me-nope builds with, usable in any session without a bmn run. Use when writing, changing, reviewing or standardizing .ts/.tsx code in a Next.js repo, scaffolding a new Next.js app, or when Jonathan says "bmn-nextjs", "standardize this code" or "check this against my standards" in such a repo.
---

# bmn-nextjs: the Next.js standard, without the pipeline

This applies the standard to ordinary work. It does not start a bmn run: no sprint, no agents,
no lessons ledger, no merge and no release.

## Read first

1. Read [nextjs.md](../nextjs.md): its Non-negotiables, Folder structure and Topic index. Skip
   "How bmn agents use this" and "Authoring contract", which are for the pipeline and for editing
   the standard.
2. Read the topic files the Topic index routes this work to. `typescript.md` applies to any
   `.ts`/`.tsx` change. Read `testing-and-observability.md` when the work touches tests, error
   handling or monitoring.
3. Check the `next` version in the repo's `package.json` against the as-of line. On an older
   major, don't apply a rule that needs a newer API: say which rules wait for the upgrade.

On a conflict, the repo's own CLAUDE.md and its established layout win, then this standard, then
`nextjs-fullstack-standards`. In a TypeScript repo without Next.js, apply only the `TS` and
`TEST` rules that don't depend on Next.js.

## Then do what was asked

- **Write or change code**: follow the rules in the code you touch. Don't rewrite code around it;
  mention a serious violation you notice nearby.
- **Review or check**: change nothing. List each finding with `file:line`, the rule id it breaks
  (such as `SEC-3`, or "Non-negotiable 3") and the fix, most serious first.
- **Standardize existing code**: stay within the files or folder named; with none named, use the
  current diff, and if there is no diff, ask which part to do. Find the violations with each topic
  file's Review checklist, then fix them, keeping behaviour the same. Report first and leave alone
  a fix that would change behaviour, a public API or the folder layout. Finish with the repo's own
  type-check, linter and related tests, and list what changed by rule id.
