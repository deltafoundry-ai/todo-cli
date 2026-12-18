# The to-do replay: what the loop added to a one-shot

**Date:** 2026-12-17. **Subject:** this repository, from the one-shot (`v0-one-shot`, `824ad03`, 2026-12-15) to v0.1.4 (`ec025af`, 2026-12-17).

**Sources, all in this repository:**
- `.ai/reports/probes/`: the probes, and the planted-bug comparison in `head-to-head/`;
- `.ai/reports/`: each build's plan review, gate report, build review, mutant pool and close packet;
- `.ai/reports/builds/`: each build's milestones and retrospective.

## How to read this report

- **The point of view.** The report is told from inside the project. Its four roles are the Operator (the person running it), the project's architect, its reviewer and its coding agent, and together they take a to-do app through Directive Loop. A check from outside that loop is called an *outside check*, and Aside B says what each one was.
- **The baseline is the one-shot, and only the one-shot:** the app a current model wrote from a single prompt. It is the "vibe-coded" app that runs, passes its tests and looks fine.
- **The builds.** Each build has a name, from todo-56-4 to todo-56-10, and its records in `.ai/reports/` carry that name. Each build rebuilds the app's code and tests from the directive, so each release is a new generation of the app. Five builds ended in a release, v0.1.0 to v0.1.4. Two, todo-56-4 and todo-56-9, were planned and reviewed, and not built.
- **No verdict on project size.** The report gives what the loop found and what it cost. Which projects are worth it is the reader's call.
- **"Gives evidence that", never "proves".** The loop can give evidence that code is good enough. It never proves it.
- **Asides A and B** are technical, for a reader who wants the detail.

## 1. Summary

- **The one-shot looks fine.** In 76 seconds, Claude Code wrote the app from one prompt, with the same model and effort as the builds. Its 22 tests pass, its README is accurate for ordinary use, and its commands work.
- **It still had eight problems a user could hit:** a hang, and seven edge cases. The edge cases were a title of spaces, an id too large for the database, a due time out of range, output piped into a command that exits early, a due date in year 9999, and two that appear only on Linux. All eight were in the one-shot, and no build introduced one.
- **Its tests were better than expected.** They caught 28 of 31 planted bugs, and the latest release's tests caught all 31. The bigger gap is the edge cases, which the one-shot's tests never tried.
- **The loop either gives evidence that the code is good enough, or it keeps tightening.** On the Operator's Mac, no new problem a user could hit turned up after the build of v0.1.1. Later generations found subtler things: missing tests, loose wording, a README that contradicted the program's own help. On Linux, two more problems a user could hit turned up, each after an outside check.
- **What it cost.** Writing the code and its tests took each build 1 min 22 s to 2 min 20 s, and 8 min 22 s in all. The one-shot did the same job in 1 min 16 s. Each build's retrospective added about 40 seconds. A whole cycle, from plan to close, took about an hour, 7 h 15 in all, and almost all of it went to planning, the two reviews, the gate and the close. The gate is the set of checks a build must pass before its release.

## 2. The one-shot

The replay began with one message to Claude Code, in an empty folder with no project instructions. The `824ad03` commit quotes it whole. It asked for a command-line to-do list in Python, with asyncio, aiosqlite and Pydantic, four commands (`add`, `list`, `done`, `rm`), a `--db` option, `list --overdue`, a pytest suite, a README and a `pyproject.toml`.

The session ran with the same model and effort as the project's builds. It took 1 minute 16 seconds and 5 tool calls, with no follow-up message. It produced 278 lines of code and 254 lines of tests (22 tests, all passing), a README, and a package that installs a `todo` command.

To its user, everything works, and nothing in the delivery hints at what follows.

## 3. The probes

A *probe* is a short script that does what an ordinary user might do and reports what the user would see. Five probes were committed before the one-shot ran, so the comparison can't be tuned after the fact. They ship in this repository under `.ai/reports/probes/`, so you can rerun them. One of them, running a source file directly, is discussed in Aside A, and the table shows the other four.

| what a user does | one-shot | v0.1.0 | v0.1.1 | v0.1.2 | v0.1.3 | v0.1.4 |
|---|---|---|---|---|---|---|
| mistypes a due date (`--due not-a-date`) | ok | ok | ok | ok | ok | ok |
| gives a due time at another UTC offset | ok | ok | ok | ok | ok | ok |
| points `--db` at a notes file | **hangs** | ok | ok | ok | ok | ok |
| lists two overdue tasks due at the same moment | ok, untested | ok, untested | ok, tested | ok, tested | ok, tested | ok, tested |

**The one-shot got dates and time zones right.** It refuses a mistyped due date cleanly, and it correctly compares a due time written at another UTC offset.

**The hang was fixed before anyone asked.** When `--db` names a file that isn't a database, the one-shot opens a connection, never closes it, and hangs. The coding agent wrote the cleanup that prevents this in each of the first four builds, though the directive, the prescription each build is rebuilt from, didn't require it. The directive came to require the cleanup only after v0.1.3, when a Linux problem with the same cause (§4) forced the question. The plan review that followed then found the hang on its own: it showed that a build could follow the new wording and still hang on a file that isn't a database.

**The tie order was right in the one-shot, but no test held it.** The reviews of v0.1.0's build added that test, and every release from v0.1.1 on carries it.

**Each probe runs once.** A problem that appears one run in ten needs many runs to be seen.

## 4. What else a user could hit

The architect and the reviews found more than the probes test. Every row below was reproduced on the one-shot itself, in a Linux container, on 2026-12-17.

| what a user could hit | found by | fixed in |
|---|---|---|
| `todo add "   "` is accepted, and lists as an empty row | the architect, while writing the directive | v0.1.0 |
| `todo rm 99999999999999999999` prints a Python traceback | the build review of todo-56-5 | v0.1.1 |
| a due time too far in the past or future prints a traceback, or is reported as "title must not be empty" | the build review of todo-56-5 | v0.1.1 |
| output piped into a command that exits first prints an error that blames the database | the build review of todo-56-5 | v0.1.1 |
| a task due in year 9999 makes every later `todo list` fail east of UTC | the build review of todo-56-6 | v0.1.2 |
| on Linux, a due time before year 1000 makes the database unreadable | the plan review of todo-56-6 saw it and judged it out of scope; an outside check reopened it | v0.1.3 |
| on Linux, an unusable `--db` sometimes prints a traceback after its error line | the build review of todo-56-8, after an outside check put the project on Linux | v0.1.4 |

**None of these is exotic, but each is an edge,** and a user may never meet one.

**Two needed Linux.** Every build and gate ran on the Operator's Mac. On Linux, Python writes the year 999 as `999` rather than `0999`, so the app can't read the date back. Also on Linux, the database library's background thread sometimes keeps running after the program has reported its error, and prints a traceback.

**Each fix arrived through the directive.** A finding was written into the directive first, and the next build brought it into the code.

## 5. Tests that pass, and tests shown to catch something

The one-shot's 22 tests pass, but nobody checked what they would catch. The loop checks that by planting small deliberate bugs, called *mutants*, and confirming that a test fails on each one.

**Head to head.** The same 31 bugs went into both the one-shot and v0.1.4. Each breaks something both versions get right and the README describes: the overdue filter and its order, `done` and `rm`, messages and exit codes, local time, and saving to the database. Each version then ran its own tests. The harness and its results are in `.ai/reports/probes/head-to-head/`.

| | the one-shot (22 tests) | v0.1.4 (55 tests) |
|---|---|---|
| bugs caught | **28 of 31** | **31 of 31** |

The one-shot's tests missed three: `--overdue` included a task due exactly now, tied overdue tasks were listed in reverse order, and the list showed due times in UTC instead of local time.

**The one-shot's tests were good.** The gap between the two suites is small. The bigger difference is in §4: the one-shot's tests never tried those cases, and its suite would pass whether the code handled them or not. One caveat: the 31 bugs were chosen by hand in an outside check, by someone who knew the directive. They are a fair sample of what the README describes, not a random one.

**Inside the loop, the tests tightened build by build.** Each build review planted its own bugs in that build's code:

| build review | bugs planted | the build's tests caught | slipped past |
|---|---|---|---|
| todo-56-5 (v0.1.0) | 44 | 27 | 16 |
| todo-56-6 (v0.1.1) | 70 | 51 | 11 |
| todo-56-7 (v0.1.2) | 60 | 55 | 5 |
| todo-56-8 (v0.1.3) | 52 | 42 | 3 |
| todo-56-10 (v0.1.4) | 33 | 24 | 5 |

About one bug in three slipped past the first build's tests, and about one in fifteen by the third and fourth. The last review's count rose to 5 of 29. Four of those are caught by the gate, and the Operator chose not to guard the fifth. A row doesn't sum to its total where a bug wasn't run against the build's tests, or was covered by another.

**A bug that slips past isn't always a gap.** The reviewer grades each one. Some are caught by the gate or by a second, independent test suite, and some change nothing a user can see.

## 6. Generation by generation

| step | problems a user could hit | other findings (plan review + build review) |
|---|---|---|
| writing the directive | 1: blank titles | — |
| todo-56-4, planned, not built | 0 | 10 (3 medium: the local-time due column, the overdue marker and the stored date format had no test) |
| todo-56-5 → v0.1.0 | 3: the huge id, the out-of-range due time, the closed pipe | 4 + 4 |
| todo-56-6 → v0.1.1 | 1: year 9999 | 6 + 4 (1 medium; the plan review also noted the year padding, and it was declined) |
| todo-56-7 → v0.1.2 | 0 | 2 + 2 |
| outside check, after v0.1.2 | 1, Linux: before year 1000 | — |
| todo-56-8 → v0.1.3 | 1, Linux: the traceback after the error (medium) | 1 + 1 |
| todo-56-9, planned, not built | 0 | 3 (2 medium: a build could follow the directive and still hang; an old library version lacks what the fix needs) |
| todo-56-10 → v0.1.4 | 0 | 1 + 1 |

In all, the reviews made 44 findings: 27 by the plan reviews and 17 by the build reviews. The reviewer grades each finding low, medium or high. Seven were medium, six of them from the plan reviews, and none was high.

**On the Operator's Mac, no new problem a user could hit turned up after the build of v0.1.1.** Every later finding was subtler: a boundary checked to the second instead of the microsecond, a README that contradicted the `--help` text, a test whose parts could fail each other. That is the loop tightening.

**Linux started it again.** The two later problems a user could hit both needed a second platform.

**The first full cycle did most of the work.** Writing the directive and the first build's two reviews account for 4 of the 7 problems in §4, and the coding agent fixed the hang unprompted. A reader who wants less of the loop can see here what each later generation added.

## 7. Whose mistakes did the loop fix?

This is the fair question to ask of any agent workflow: a process that makes errors and then catches them can look busy without adding anything.

**The code.** No build introduced a problem a user could hit. Every one was already in the one-shot (§4).

**The planner.** The planner turns the directive into milestones, each a complete unit of code and tests for the coding agent to build. Over seven plans, it dropped or blurred part of the directive 11 times. Nine were caught before any code was written: eight by the plan reviews, and one by the planner's own checks. A build review caught the other two, and none reached a user. Separately, reading one plan turned up two passages of the directive that contradicted each other, and the directive was corrected before that plan was built.

**The directive.** Most findings were the directive saying less than it should: a value no test read, or a rule stated loosely. Of the 44 findings, 42 were amended into the directive. One was fixed in the plan alone. The last had two parts: one was amended, and the other was declined because the gate already holds it.

## 8. What it cost

Each cycle is timed by commit timestamps, from its first commit in this repository, the record of its plan's warnings, to its close. The planner's run, a few minutes before that commit, isn't counted. The coding agent works on each milestone in two passes. Each pass is timed from its prompt to the agent's stop, from the builds' event logs, which aren't in this repository. The first pass writes the code and its tests and runs them: the same work the one-shot did. The second writes the milestone's retrospective. Each build has two milestones, and the table adds them up.

| cycle | plan → close | first pass: code and tests | second pass: retrospective |
|---|---|---|---|
| writing the directive from the one-shot, and setting up the project | about 3 h 30 | — | — |
| todo-56-4 (planned, not built) | 26 min | — | — |
| todo-56-5 → v0.1.0 | 48 min | 1 min 22 s | 40 s |
| todo-56-6 → v0.1.1 | 1 h 12 | 1 min 35 s | 40 s |
| todo-56-7 → v0.1.2 | 57 min | 1 min 35 s | 41 s |
| todo-56-8 → v0.1.3 | 58 min | 1 min 30 s | 45 s |
| todo-56-9 (planned, not built) | 22 min | — | — |
| todo-56-10 → v0.1.4 | about 2 h 30, not counting two long pauses | 2 min 20 s | 43 s |
| **the seven cycles** | **about 7 h 15** | **8 min 22 s** | **3 min 28 s** |

**Writing the code took 8 min 22 s over five builds, against about 7 h 15 of cycles.** The one-shot wrote its code and tests once, in 1 min 16 s, and each build's first pass took between 1.1 and 1.8 times as long. Almost all the time went to planning, reviewing and closing out, not to writing code.

**What the total leaves out:** the first row's work, the Operator's own attention, and each version's release work: its checks, its notes and its publishing.

## 9. What the loop added: for the reader to weigh

Against a one-shot that looks fine, the loop gave this to-do app four things.

**Evidence that the code is good enough.** The app has a directive it is rebuilt from, a plan review and a build review for each build, a gate, tests shown to catch planted bugs, and a public record of every build on this repository's `main`.

**Eight problems a user could hit, fixed.** All eight were in the one-shot: a hang and seven edge cases. Two needed a second platform, and an outside check led the loop to each of them.

**Tests that catch a little more:** 31 of 31 planted bugs, against the one-shot's 28.

**It keeps tightening, if asked.** On the Operator's Mac, after the problems a user could hit ran out, each generation still found something subtler.

A cycle took about an hour, and the coding agent spent around a minute and a half of it writing the code and tests. The first cycle found or fixed most of the problems a user could hit. Whether the rest is worth it depends on the project, and that is the reader's judgement.

## Aside A: running a source file directly [technical]

Python can run a program in two ways: by an installed name, such as `todo add milk` or `python -m todo add milk`, or by pointing at one of its source files, such as `python src/todo/cli.py add milk`.

The README gives the `todo` command, and the directive also names `python -m todo`, which its tests run. Both work in every release. The direct run has changed:

| | `python src/todo/cli.py add milk` |
|---|---|
| the one-shot | fails at once with an `ImportError` |
| v0.1.0 | works |
| v0.1.1 to v0.1.4 | **does nothing and says nothing** (exit 0, no task added) |

**Why it changed.** The direct run needs two things in `cli.py`: imports that name the package in full, and a last line that starts the program when the file itself is run. The one-shot's imports were relative, so it failed at once. v0.1.0 had both: the directive required the last line, and the coding agent wrote full imports, which the directive didn't require. The build review of v0.1.0 then asked whether anything in the project needs that last line, found nothing, and the directive stopped requiring it. Later builds left it out. The probe counts the direct run as a defect, but this project's reviews decided it isn't a supported way to run the app.

**The practical issue is small.** Someone who follows the README never meets it. Someone who runs the file directly gets no error, and might think the task was added. The one-shot's loud failure was the more helpful one. Among the probes, this is the only result that got worse across the releases, and it got worse on purpose.

## Aside B: the outside checks, and how origins were kept honest [technical]

**The rule.** A finding counts for the loop only if the project's own record shows that the loop found it. Anything else is reported as an outside check, or as a mixed origin.

**Who made the outside checks.** The framework's own architect ran the replay. It wrote the probes before the one-shot existed, and checked each release before and after publishing it. Nothing about the probes was passed to the project's architect or reviewer.

**The interventions,** each logged at the time:
- advice on the Operator's answers to the architect's first questions about the directive;
- the wording that started one build;
- advice before another build;
- leaving the direct run (Aside A) out of the release notes until this report;
- the Linux run after v0.1.2, which led to both Linux findings;
- a proposed rule for when to stop building.

**Two disclosures.** The untested tie order went to the Operator only, and the disclosure was closed when the reviews found the gap on their own. The test suite's warning was named in v0.1.0's release notes, so its later fix has a mixed origin.

**The outside checks' own errors:**
- Advice against publishing the working branch, `main`, was corrected before the push.
- A 15-run check before v0.1.0 called the database error clean. The release notes of v0.1.0 to v0.1.2 repeat that claim, and v0.1.3's notes correct it. The traceback appears in about one run in ten on the affected paths, so 15 runs could easily miss it.

**What this says about the loop.** The platform gap is the loop's own. Every gate ran on one machine, and both Linux findings needed a check from outside.
