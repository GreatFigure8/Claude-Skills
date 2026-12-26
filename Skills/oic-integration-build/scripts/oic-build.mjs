#!/usr/bin/env node
// Checks integration plans and builds them in Oracle Integration's own screens, with the step library of AIX-Rekey.
// The library is not part of this skill: `setup` copies it from an AIX-Rekey checkout. Run without arguments for help.
import { execFileSync, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, renameSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { homedir } from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { parseArgs } from "node:util";

const HELP = `Usage: node oic-build.mjs <command>

  setup  --repo <AIX-Rekey checkout> [--ref origin/dev]
         Copies the step library from that commit and installs Playwright. Run it again to update.
  check  <plan.json> --code <CODE>
         Offline. Problems, build steps, connections, steps that write data, and the fingerprint to approve.
  build  <plan.json> --code <CODE> --url <instance URL> --env dev|test --approved <fingerprint>
         [--allow-writes] [--headed] [--env-file <file>]
         Builds, activates and tests. Run it again to go on with a build that stopped.
  stop   --code <CODE>     Stops a running build cleanly after its current step.
  remove --code <CODE> --url <instance URL> --env dev|test --confirm <CODE> [--headed] [--env-file <file>]
         Deactivates and deletes an integration that build made.

Sign-in: OIC_USER, OIC_PASSWORD and OIC_DOMAIN_URL (the identity domain) from the environment or --env-file.
Without them use --headed, and a person signs in in the window.
Records and screenshots: ./oic-builds/<CODE>, or --out <folder>. Library: ~/.oic-builder, or OIC_BUILDER_HOME.
Exit codes: 0 done, 1 failed or problems found, 2 wrong use, 3 stopped on request, 4 built but not tested.`;

const HOME = path.resolve(process.env.OIC_BUILDER_HOME ?? path.join(homedir(), ".oic-builder"));
const STAMP = path.join(HOME, "source.json");
const LOCK = path.join(HOME, "build.lock");
const SOURCES = ["src/lib/integration-builder", "src/lib/oic-ui", "src/lib/jwt-payload.ts"];

class Refusal extends Error {}
const refuse = (text) => {
  throw new Refusal(text);
};
const readJson = (file) => JSON.parse(readFileSync(file, "utf8"));
/** Written beside the old one first, so a crash never leaves half a record. */
const writeJson = (file, value) => {
  writeFileSync(`${file}.new`, JSON.stringify(value, null, 2));
  renameSync(`${file}.new`, file);
};

function setup({ repo, ref = "origin/dev" }) {
  if (!repo) refuse("setup needs --repo, the path of an AIX-Rekey checkout.");
  const git = (...args) => execFileSync("git", ["-C", repo, ...args], { encoding: "utf8", maxBuffer: 1 << 26 });
  const commit = git("rev-parse", "--verify", "--end-of-options", `${ref}^{commit}`).trim();
  const files = git("ls-tree", "-r", "--name-only", commit, "--", ...SOURCES).split("\n").filter(Boolean);
  if (!files.includes("src/lib/integration-builder/build.ts")) refuse(`${ref} of ${repo} has no integration builder. Fetch, or name another --ref.`);
  rmSync(path.join(HOME, "src"), { recursive: true, force: true });
  for (const f of files) {
    const to = path.join(HOME, f);
    mkdirSync(path.dirname(to), { recursive: true });
    writeFileSync(to, git("show", `${commit}:${f}`));
  }
  const theirs = JSON.parse(git("show", `${commit}:package.json`));
  const version = (name) => theirs.dependencies?.[name] ?? theirs.devDependencies?.[name] ?? refuse(`AIX-Rekey does not use ${name} any more.`);
  writeJson(path.join(HOME, "package.json"), { name: "oic-builder-home", private: true, type: "module", dependencies: Object.fromEntries(["playwright", "zod", "tsx"].map((n) => [n, version(n)])) });
  // The installed Chrome or Edge is used, so no browser is downloaded.
  const npm = spawnSync("npm install --no-audit --no-fund", { cwd: HOME, shell: true, stdio: "inherit", env: { ...process.env, PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD: "1" } });
  if (npm.status !== 0) refuse("npm install failed.");
  const source = { commit, date: git("show", "-s", "--format=%cI", commit).trim(), ref };
  writeJson(STAMP, source);
  console.log(`Step library ${commit.slice(0, 7)} (${source.date}) is ready in ${HOME}`);
}

async function library() {
  if (!existsSync(STAMP)) refuse("The step library is not installed. Run setup first.");
  const { register } = await import(pathToFileURL(createRequire(path.join(HOME, "package.json")).resolve("tsx/esm/api")).href);
  register();
  const load = (f) => import(pathToFileURL(path.join(HOME, "src/lib", f)).href);
  const [schema, plan, checks, build, ui, issues] = await Promise.all(["integration-builder/schema.ts", "integration-builder/plan.ts", "integration-builder/checks.ts", "integration-builder/build.ts", "oic-ui/run.ts", "oic-ui/issues.ts"].map(load));
  return { ...schema, checkPlan: plan.checkPlan, neededConnections: checks.neededConnections, ...build, openSignedIn: ui.openSignedIn, toUiIssue: issues.toUiIssue };
}

/** Object keys in a fixed order, so that only a real change gives another fingerprint. */
const sorted = (v) => (Array.isArray(v) ? v.map(sorted) : v && typeof v === "object" ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sorted(v[k])])) : v);
/** The code and the plan. Tests are left out, as in Rekey: a wrong expectation can be corrected after the build. */
const fingerprint = (code, { tests: _tests, ...plan }) => createHash("sha256").update(JSON.stringify(sorted({ code, plan }))).digest("hex").slice(0, 16);

const codeOf = (lib, raw) => {
  const r = lib.codeSchema.safeParse(raw ?? "");
  return r.success ? r.data : refuse(`--code: ${r.error.issues[0].message}`);
};
const read = (lib, file) => {
  if (!file) refuse("Name the plan file.");
  const r = lib.readPlan(readJson(file));
  return "plan" in r ? { plan: r.plan, problems: lib.checkPlan(r.plan) } : { plan: null, problems: r.problems };
};
const list = (title, rows) => console.log(`\n${title}\n${rows.map((r) => `  ${r}`).join("\n")}`);

function check(lib, file, opts) {
  const code = codeOf(lib, opts.code);
  const { plan, problems } = read(lib, file);
  if (problems.length) {
    list("This plan can't be built:", problems.map((p) => `- ${p}`));
    return 1;
  }
  const writes = lib.writingSteps(plan);
  list("Build steps", lib.stepTitles(plan).map((t, i) => `${i + 1}. ${t}`));
  list("Connections it needs, configured", [...new Set(lib.neededConnections(plan).map((n) => `${n.name} (${n.type}, ${n.role})`))]);
  list("Steps that can change data", writes.length ? writes.map((s) => `${s.name}: ${s.do === "erp" ? `${s.service}.${s.operation}` : `${s.method} ${s.path}`}`) : ["none"]);
  console.log(`\nThe plan passes every offline check. Fingerprint to approve: ${fingerprint(code, plan)}`);
  return 0;
}

function target({ url, env }) {
  if (env !== "dev" && env !== "test") refuse("--env must be dev or test. Nothing is built on production.");
  let u;
  try {
    u = new URL(url);
  } catch {
    refuse("--url must be the address of the instance.");
  }
  if (u.protocol !== "https:" || !/\.oraclecloud\.com$/i.test(u.hostname) || !u.searchParams.has("integrationInstance")) refuse("--url must be an https oraclecloud.com address with ?integrationInstance=");
  return u.href;
}

function loginOf(opts) {
  if (opts["env-file"]) process.loadEnvFile(opts["env-file"]);
  const { OIC_USER: userName, OIC_PASSWORD: password, OIC_DOMAIN_URL: domainUrl } = process.env;
  if (userName && password && domainUrl) return { userName, password, domainUrl };
  if (userName || password || domainUrl) refuse("OIC_USER, OIC_PASSWORD and OIC_DOMAIN_URL belong together, and one is missing.");
  if (!opts.headed) refuse("There is no saved sign-in. Set OIC_USER, OIC_PASSWORD and OIC_DOMAIN_URL, or use --headed.");
  return null;
}

/** One at a time: two editors with the same user take each other's edit lock away. */
function takeLock() {
  const alive = (pid) => {
    try {
      process.kill(pid, 0);
      return true;
    } catch (e) {
      return e.code === "EPERM";
    }
  };
  if (existsSync(LOCK)) {
    const pid = Number(readFileSync(LOCK, "utf8"));
    if (pid && alive(pid)) refuse(`Another build is at work (process ${pid}). Builds run one at a time.`);
    rmSync(LOCK, { force: true });
  }
  try {
    writeFileSync(LOCK, String(process.pid), { flag: "wx" });
  } catch {
    refuse("Another build just started. Builds run one at a time.");
  }
  process.on("exit", () => rmSync(LOCK, { force: true }));
}

async function inBrowser(lib, url, opts, dir, work) {
  const login = loginOf(opts);
  takeLock();
  let session;
  try {
    console.log("Signing in to Oracle Integration");
    session = await lib.openSignedIn(url, { headless: !opts.headed, login, signInMs: login ? 90_000 : 15 * 60_000, viewport: lib.VIEWPORT, log: console.log });
    await lib.refuseProduction(session.page).catch((err) => {
      // The library's general advice, to run it again, is wrong here.
      if (/production instance/i.test(err.message)) refuse("Oracle Integration says this is a production instance. Nothing was built or changed.");
      throw err;
    });
    return await work(session.page);
  } catch (err) {
    if (err instanceof Refusal) throw err;
    if (err.screenshot) {
      const shot = path.join(dir, "failed.png");
      writeFileSync(shot, err.screenshot);
      console.error(`Screenshot: ${shot}`);
    }
    // Playwright's own errors can hold page content, so only their first line is shown.
    const issue = err instanceof lib.BuildError ? null : lib.toUiIssue(err);
    refuse(issue ? `${issue.message} ${issue.fix}` : err.message);
  } finally {
    await session?.close().catch(() => undefined);
  }
}

const dirOf = (opts, code) => path.resolve(opts.out ?? "oic-builds", code);

async function build(lib, file, opts) {
  const code = codeOf(lib, opts.code);
  const { plan, problems } = read(lib, file);
  if (problems.length) refuse(`The plan can't be built. ${problems.join(". ")}`);
  const print = fingerprint(code, plan);
  if (opts.approved !== print) refuse(`This plan has fingerprint ${print}, which is not the one in --approved. Show the plan again and ask for approval.`);
  const url = target(opts);
  const dir = dirOf(opts, code);
  const recordFile = path.join(dir, "record.json");
  const stopFile = path.join(dir, "stop");
  const kept = existsSync(recordFile) ? readJson(recordFile) : null;
  if (kept && (kept.fingerprint !== print || kept.url !== url)) refuse(`${recordFile} belongs to another plan or instance. Use another code, or remove that build first.`);
  // The library skips what its record says has passed, so a corrected test would never run.
  if (kept && JSON.stringify(sorted(kept.tests)) !== JSON.stringify(sorted(plan.tests))) kept.record.log = kept.record.log.filter((l) => !l.step.startsWith("Test: "));
  mkdirSync(dir, { recursive: true });
  const titles = lib.stepTitles(plan);
  const from = Date.now();
  const result = await inBrowser(lib, url, opts, dir, (page) => {
    rmSync(stopFile, { force: true });
    const save = async (record) => writeJson(recordFile, { code, url, fingerprint: print, library: readJson(STAMP).commit, tests: plan.tests, record });
    writeJson(path.join(dir, "plan.json"), plan);
    return lib.buildIntegration({
      page,
      instanceUrl: url,
      plan,
      code,
      record: kept?.record ?? null,
      allowWrites: opts["allow-writes"] ?? false,
      hooks: {
        save,
        onStep: async (n, status, { secs, note }) => {
          if (status !== "running") console.log(`${status === "passed" ? "ok  " : "FAIL"} ${n}/${titles.length} ${titles[n - 1]}${secs === undefined ? "" : ` (${secs} s)`}${note ? `: ${note}` : ""}`);
        },
        stopRequested: async () => existsSync(stopFile),
        note: (text) => console.log(`     ${text}`),
        doing: async (text) => console.log(`     ${text}`),
      },
    });
  });
  const mins = ((Date.now() - from) / 60_000).toFixed(1);
  if (result === "stopped") console.log(`Stopped after ${mins} min. Run the same command to go on.`);
  else if (result === "untested") console.log(`${code} is built and active, but NOT TESTED: its steps can change data. With the person's yes, run the same command with --allow-writes.`);
  else console.log(`${code} is built, active and passed its tests in ${mins} min. Record: ${dir}`);
  return { done: 0, stopped: 3, untested: 4 }[result];
}

async function remove(lib, opts) {
  const code = codeOf(lib, opts.code);
  if (opts.confirm !== code) refuse("--confirm must repeat the code of the integration to delete.");
  const dir = dirOf(opts, code);
  const recordFile = path.join(dir, "record.json");
  if (!existsSync(recordFile)) refuse(`There is no record of a build of ${code} in ${dir}, so it is left alone.`);
  const kept = readJson(recordFile);
  const url = target(opts);
  if (kept.url !== url) refuse("That build was made on another instance.");
  await inBrowser(lib, url, opts, dir, (page) => lib.removeIntegration({ page, instanceUrl: url, code, record: kept.record }));
  renameSync(recordFile, path.join(dir, `record-removed-${Date.now()}.json`));
  console.log(`${code} is deactivated and deleted.`);
  return 0;
}

async function main() {
  const text = { type: "string" };
  const flag = { type: "boolean" };
  const { values, positionals } = parseArgs({ allowPositionals: true, options: { repo: text, ref: text, code: text, url: text, env: text, approved: text, confirm: text, out: text, "env-file": text, "allow-writes": flag, headed: flag, help: flag } });
  const [command, file] = positionals;
  if (!command || values.help) {
    console.log(HELP);
    return command || values.help ? 0 : 2;
  }
  if (!["setup", "check", "build", "stop", "remove"].includes(command)) {
    console.error(HELP);
    return 2;
  }
  if (command === "setup") return setup(values) ?? 0;
  const lib = await library();
  if (command === "check") return check(lib, file, values);
  if (command === "build") return build(lib, file, values);
  if (command === "remove") return remove(lib, values);
  const dir = dirOf(values, codeOf(lib, values.code));
  if (!existsSync(dir)) refuse(`There is no build in ${dir}.`);
  writeFileSync(path.join(dir, "stop"), "");
  console.log("The build stops after its current step.");
  return 0;
}

main().then(
  (code) => process.exit(code),
  (err) => {
    console.error(err instanceof Refusal ? err.message : (err?.message ?? String(err)));
    process.exit(err?.code?.startsWith?.("ERR_PARSE_ARGS") ? 2 : 1);
  },
);
