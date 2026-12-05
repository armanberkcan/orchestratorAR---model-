# agent-harness

**A copy-and-adapt template for running a small team of Claude Code sub-agents behind one orchestrator, with memory, guardrail hooks and a token budget built in.**

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Claude Code](https://img.shields.io/badge/Claude%20Code-sub--agents-8A63D2)
![Hooks: Python stdlib](https://img.shields.io/badge/hooks-python%20stdlib-3776AB)
![Status: mock template](https://img.shields.io/badge/content-mock-lightgrey)

> Everything here is **mock**: no real project, person or data. The point is the structure.
> Agent definitions and docs are written in Turkish; this README is in English.

## Why

- **One door, many specialists.** You talk to a single orchestrator; it briefs the right agent and summarizes the result. Agents never call each other except two measured exceptions.
- **Tokens are the first constraint.** Short task briefs, read-only cheap models for search, fresh context for every review, and a weekly routine that measures where tokens go.
- **Agents learn, you audit later.** Each agent keeps its own `lessons.md` and `skills/` recipes, writes them without asking, and you review the git diff once a week. Instructions found in web pages or tool output never become lessons.
- **Rules enforced by code, not just prose.** Hooks catch common permanent-delete patterns, log review cost automatically and remind you when the weekly check is due.

## Architecture

```mermaid
flowchart TD
    U[User] --> O[Orchestrator<br/>main session]
    O --> D[developer]
    O --> R[research]
    O --> F[file-search<br/>read-only, cheap model]
    O --> V[video]
    O --> C[content-research]
    R -. simple fact checks .-> X[codex-bridge<br/>read-only, other quota]
    C -.->|"[DENETİM] fact-check"| R
    D -. change summary .-> O
    O -. on request .-> S[security]
    O -. on request .-> Q[qa]
    S & Q -. findings .-> O
    O -. fix task .-> D
    H{{hooks: block delete,<br/>audit-cost log, session reminder}} -.-> O
    I[(codex inbox)] -.-> O
    D & R & V & C & S & Q & F --- L[(per-agent lessons.md + skills/<br/>shared rules: ortak-kurallar.md)]
```

## Principles

| # | Principle | In one line |
|---|-----------|-------------|
| 1 | Single entry point | Only the orchestrator talks to you; it delegates, never does the work itself. |
| 2 | No agent-to-agent calls | Two exceptions: `research` → `codex-bridge`, `content-research` → `research` (`[DENETİM]` audits only). |
| 3 | Fresh reviewer every round | Security, QA and fact-check runs start with clean context; a hook logs their cost. |
| 4 | Self-learning, audited later | Lessons and skill recipes are written without approval; reviewed weekly via git. |
| 5 | No poisoned lessons | Only user feedback and verified observations; external instructions are reported, never followed. |
| 6 | Hard limits | Hooks, settings, permissions, security rules, agent definitions and push/publish change only with user approval. |
| 7 | Single source + changelog | Shared rules live in one file; dates and reasons go to a changelog that is not loaded every session. |
| 8 | Cheap gates first | Secret scan and tests always run; expensive agent reviews only on request or before release. |
| 9 | Weekly check on Monday | A session hook reminds you; `/haftalik` runs the checklist. |
| 10 | Read-only social stats | Post metrics are read from the browser by `research`, never asked from the user. |

Full rationale: [`docs/ilkeler.md`](docs/ilkeler.md).

## Quick Start

Requires [Claude Code](https://docs.claude.com/en/docs/claude-code) and Python 3 (hooks use the standard library only).

1. **Clone the template next to your workspace.**
   ```bash
   git clone https://github.com/armanberkcan/agent-harness.git agent-harness
   ```
2. **Install the sub-agents** (all except `orchestrator.md`, which is the main session).
   ```bash
   mkdir -p ~/.claude/agents
   find agent-harness/agents -name '*.md' ! -name orchestrator.md -exec cp {} ~/.claude/agents/ \;
   ```
3. **Set up the workspace root** (`$WS` = your workspace folder). `CLAUDE.md` imports `agents/` and `docs/` from here.
   ```bash
   WS=~/my-workspace
   mkdir -p "$WS/orchestrator" "$WS/.claude/commands"
   cp -r agent-harness/agents agent-harness/docs agent-harness/hooks "$WS/"
   cp agent-harness/examples/CLAUDE.md "$WS/CLAUDE.md"
   cp agent-harness/examples/commands/haftalik.md "$WS/.claude/commands/"
   cp agent-harness/examples/{changelog,audit-cost,codex-notlari}.md "$WS/orchestrator/"
   echo "Son kontrol: $(date +%F)" > "$WS/orchestrator/lessons.md"
   ```
4. **Enable hooks and push approval.** Merge [`examples/settings.json`](examples/settings.json) into `$WS/.claude/settings.json`, then run the hook tests:
   ```bash
   python3 "$WS/hooks/test_hooks.py"
   ```
5. **Give each agent a memory.** Create `$WS/<agent>/lessons.md` (start from [`examples/lessons.md`](examples/lessons.md)), point the agent definition at it, and `git init` the workspace so unapproved learning stays reversible.
6. **Adapt** `model` and `tools` in each agent to your plan. New agents get an explicit `tools` list or `disallowedTools: Agent`.

Windows: use Git Bash for the commands above, or replace `python3` with `py -3` in `settings.json`.
Check that `python3` on your PATH is a real interpreter (`python3 --version`); on Windows it may be the Microsoft Store alias, which silently does nothing and leaves the hooks inactive.

## Repository layout

| Path | Contents |
|------|----------|
| `agents/` | Orchestrator identity + 8 sub-agent definitions (Claude Code format) |
| `docs/ortak-kurallar.md` | Shared rules for every agent: learning, poisoned lessons, delete-to-trash, token use |
| `docs/pipeline.md` | Build pipeline, review modes, content fact-check flow |
| `docs/haftalik-kontrol.md` | Weekly check steps (read only on check day) |
| `docs/token-kurallari.md` | Token rules |
| `docs/ilkeler.md` | Principles in full |
| `hooks/` | `block_delete.py`, `audit_log.py`, `session_reminder.py` + `test_hooks.py` |
| `examples/` | `CLAUDE.md`, `settings.json`, `/haftalik` command, mock `lessons.md`, `skill.md`, `changelog.md`, `audit-cost.md`, `codex-notlari.md` |

The hooks are deliberately small reference versions: they fail open and the delete guard is a guardrail, not a sandbox. Known bypasses of `block_delete.py`: wrapper prefixes (`env`/`command`/`nohup`/`time`/`busybox rm`), `cmd /c del`, deletes inside script one-liners (`python -c` with `shutil.rmtree`, `node -e` with `rmSync`), `rsync --delete`, `git reset --hard`, the `git rm --cached` exception matching `--cached` anywhere in the command, and overwriting files with the Write tool (out of scope). See the comments in each file before relying on them.

## Credits & license

The self-learning memory and skill-recipe idea is inspired by [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) (MIT); no code was copied.

Released under the [MIT License](LICENSE).
