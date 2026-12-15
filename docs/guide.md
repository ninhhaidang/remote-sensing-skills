# Getting started

A short, practical guide for people. You talk to your AI agent; the skills tell it how to run the
project. [Tiếng Việt](guide.vi.md)

## 1. What you need

- An AI coding agent that reads **Agent Skills** (`SKILL.md` folders): Claude Code, Codex, Antigravity,
  Cursor, Gemini CLI, GitHub Copilot, OpenCode, Hermes Agent, OpenClaw, OpenBot and many others.
- Python 3.8 or newer. The scripts use only the standard library (PyYAML and matplotlib are used
  when installed).
- For `npx skills`: Node.js.

## 2. Install

Install **all 17 skills together**: the setup skill copies scripts from the others.

**Claude Code (recommended, adds the safety hooks):**

```text
/plugin marketplace add ninhhaidang/remote-sensing-skills
/plugin install remote-sensing-skills@remote-sensing-skills
```

**Any other agent**, with the [skills CLI](https://github.com/vercel-labs/skills); it asks which
agent(s) to install for:

```text
npx skills add ninhhaidang/remote-sensing-skills
```

Without questions, e.g. for Codex in the current project, or for Cursor for your user account:

```text
npx skills add ninhhaidang/remote-sensing-skills --skill '*' -a codex -y
npx skills add ninhhaidang/remote-sensing-skills --skill '*' -a cursor -g -y
```

**By hand:** download this repository and copy every folder in `skills/` into your agent's skills
folder. Most agents read `.agents/skills/` in the project (Claude Code: `.claude/skills/`); user-wide
folders differ by agent (for example `~/.cursor/skills/`, `~/.gemini/skills/`). Check your agent's
documentation.

**Updating:** in Claude Code from the `/plugin` menu (update the marketplace, then the plugin); elsewhere `npx skills update`. In Claude Code the project's
copy of the scripts (`.rs/bin`) refreshes itself at the next session; in other agents the status
line says it is out of date and the agent runs the refresh command it prints.

## 3. First session

Open your agent in the project folder and say what you are working on, for example:

> Set up a remote sensing project here: flood mapping with Sentinel-1 and Sentinel-2.

It asks only for what it cannot guess (name, sensors, task) and creates `.rs/`, the folders,
`AGENTS.md` (the rules your agent follows) with a one-line `CLAUDE.md` pointing to it, and adds data
and product files to `.gitignore`. **Already have code?** Say so ("set this up for my existing
code"): it keeps your layout, adds only its own folders and files, and runs your own scripts. Your
agent reads another rules file (Gemini CLI reads `GEMINI.md`)? Add the line `@AGENTS.md` to it, or
set the agent to read `AGENTS.md`.

Every later session starts with a few lines on where the project stands and one suggested next
step. Say yes, or say what you want instead.

## 4. What to say

You never need a command. Some examples:

| You say | What happens |
|---|---|
| "What has been done on rice mapping with SAR?" | literature, data, methods, 2–3 options, with checked citations |
| "Try a quick U-Net run" | runs it now; before a plan exists this is a *probe*: fine for learning, never cited in the paper |
| "Let's plan this properly" | a full draft plan, its own choices marked *(proposed)* |
| "Get the data and make the split" | downloads (asks first if large), preprocesses, splits by block, documents it; before or after the plan |
| "Try adding SAR to the baseline" | one run, one change, a verdict against the noise |
| "Where are we? What next?" | status and a suggestion, changes nothing |
| "Note that we drop the learning-rate idea" | a journal entry |
| "Draft the study area section" / "Write the results" | early sections any time; results from a claims list tied to runs |

## 5. Decisions only you take

Three steps fix what your results will mean: **locking the plan**, **changing a locked plan**, and
**opening the test set** (once, for the final result). The agent asks, for example *"Lock the plan?
After this the question, the metric and the codes B1–A1 stay fixed. Reply yes to lock."* (The
plan names each planned run by a code: B1 a baseline, H1 a hypothesis to test, A1 an ablation,
which removes one part to see what it was worth.) Reply **yes** (or "ok", "đồng ý"); a yes in other
languages is not recognised, so answer "ok". Anything else means no, and it asks again later. You
can also type `/rs-lock plan`, `/rs-lock amend <reason>` or `/rs-lock test` yourself (in Codex:
`$rs-lock plan`). Your words are kept in the journal.

## 6. Where to look

| File | What it tells you |
|---|---|
| `experiments/REPORT.md` | starts with *In short*: best run, what helped, what did not |
| `experiments/NNN-name/README.md` | one run: what changed, why, the result in plain words |
| `docs/protocol.md` | the plan: question, metric, what will be tested |
| `docs/data-card.md` | the data and how it was split |
| `journal/INDEX.md` | open questions, decisions, dead ends, lessons |
| `paper/claims.md` | every claim the paper makes and the runs behind it |

Results are said in plain words with a verdict in brackets: **better** or **worse** (beyond the
noise), **within-noise** ("no measurable effect", even if the number went up), **no-noise-estimate**
("can't tell yet": a few repeat runs of the baseline are needed).

## 7. Claude Code or another agent?

The skills and scripts are the same everywhere. The Claude Code **plugin** adds three hooks (skills
copied by hand into `.claude/skills/` do not): the status appears by itself at the start, direct
edits to evidence files (metrics, the locked plan, the journal) are blocked, and your "yes" is
recorded by the hook rather than by the agent. Without them the agent does these steps itself,
following the project's `AGENTS.md`, and the scripts still catch an edited locked plan, edited
metrics of a finished run and test-set leaks. That is weaker protection: the agent records your yes
in your words, and nothing stops a careless agent from writing it without you. Read
[limits.md](limits.md) before relying on it for a paper.

## 8. Common questions

- **Can I skip planning?** Yes, for exploring. Runs before a plan are probes; a promising one is
  re-run under the plan before it goes into the paper.
- **I want a different metric now.** Say so. The agent writes an amendment and asks you to confirm;
  earlier comparisons may no longer hold, and it tells you.
- **How do I stop it from running something expensive?** It asks before any run longer than
  `compute.ask_above_hours` in `.rs/config.yaml` (default 1 hour), and before large downloads.
- **Where do the numbers come from?** From your evaluate script, through the project's scripts.
  The agent copies them; it never types or rounds them.
- **Documents in Vietnamese?** Set `language: vi` in `.rs/config.yaml`, or just write to it in
  Vietnamese.
