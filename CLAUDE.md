# claude-skills — repo conventions

## Branching: `dev` integrates, `main` is prod, one branch per sprint

1. **`dev` is the integration branch. `main` is prod.** Work merges to `dev`; `dev` merges to
   `main` (`--no-ff`) when it is ready to go live. Push both.
   **After every release, `dev` and `main` are the same commit.** Nothing reaches `main`
   except a release from `dev`: never merge a feature, sprint or plugin branch straight into
   `main`. Before releasing, `git log --oneline origin/dev..origin/main` must print nothing;
   if it doesn't, merge `origin/main` into `dev` first. Right after pushing the release merge
   to `main`, fast-forward `dev` onto it (`git push origin origin/main:dev`, plus
   `git merge --ff-only origin/main` in any checkout on `dev`), and confirm
   `git rev-parse origin/dev origin/main` prints the same sha twice.
2. **Every sprint gets its own branch**, `sprint/<sprint>`, cut from `origin/dev` and merged back
   to `dev` when the sprint completes. Parallel sprints may use worktrees but never have to.
3. **Skills install from this repo's marketplace, not `~/.claude/skills` symlinks.** Every skill
   is a plugin in `.claude-plugin/marketplace.json` (repo root), a marketplace
   named `claude-skills`, installed and updated through the Claude Code plugin manager (UI or
   `claude plugin install <skill>@claude-skills`). Only dev-bother-me-nope ships
   its own `Skills/dev-bother-me-nope/.claude-plugin/`; every other entry has no `plugin.json` — the
   marketplace entry is the manifest (`source: <skill dir>`, `strict: false`, `skills: ["./"]`,
   plus a `category` for its type). A new skill folder needs its own entry there, or it won't
   appear. `bmn-nextjs` is the exception in layout: its source is dev-bother-me-nope's
   `skills/dev-bother-me-nope/references/` folder, so both plugins share one copy of the Next.js
   standard. A change to `nextjs.md` or `nextjs/*.md` there needs a version bump in both entries.
   Do not add symlinks into `~/.claude/skills` for skills in this repo — that loads
   them twice.
   The marketplace is registered from GitHub (`claude plugin marketplace list` shows
   `Source: Git (https://github.com/GreatFigure8/Claude-Skills.git)`) and follows `main`, so
   `claude plugin marketplace update claude-skills` and a plugin update pick up only what is
   released to `main`: never this checkout, `dev` or an uncommitted edit. A plugin update also
   needs a new `version` in the marketplace entry (and in `plugin.json`, for a plugin that has
   one). So installing a change means: land it on `dev`, bump the version, release `dev` to
   `main`, then run the update (`claude plugin marketplace update claude-skills`, then update
   the changed plugins). A machine that registered the marketplace from a local path reads its
   checkout instead: check the source with `claude plugin marketplace list` first.
   A plugin install only loads the skill; anything a skill's `assets/install.sh` does beyond
   that (e.g. a settings.json merge, commands or hooks) still has to be run separately.

## The checkout is shared

Concurrent sessions work in this same checkout and switch its branch out from under each
other. Before any commit or merge, either check `git branch --show-current` in the same
command, or work in a detached scratch worktree and push with `HEAD:main`.
