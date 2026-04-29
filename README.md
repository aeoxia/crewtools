# crewtools

A reusable, global AI agent toolkit built on CrewAI and LangChain — designed to automate documentation, code review, and multi-platform engineering workflows.

---

## Mental Model

```
LangChain = what the agents can do and which LLM they think with
CrewAI    = who does what and in what order
```

They meet in `crew.py` — where you hand LangChain tools into CrewAI Agents via the `@CrewBase` pattern.

---

## LLM Backends

crewtools supports two backends, configurable without touching any code.
The active backend is set in **`.claude/crewtools.json`**.

### `claude-code` (default)

Delegates every LLM call to the local `claude` CLI via subprocess.

```
CrewAI agent → ClaudeCodeChatModel → subprocess: claude -p "..." → stdout
```

**How it works:**
Each time an agent needs to think, crewtools calls `claude --print --model <model> --tools ""`. The `--tools ""` flag disables Claude Code's own file/bash tools so it outputs only text — exactly what CrewAI's ReAct loop expects (Thought / Action / Action Input / Final Answer). The `--system-prompt` flag carries the agent's role, goal, and backstory as a proper system instruction.

**Trade-offs:**

| | |
|---|---|
| Cost | Covered by your Claude subscription — no per-token billing |
| Auth | Uses your existing `claude` login — no API key needed |
| Speed | Slightly slower per call due to subprocess startup overhead |
| Offline | Requires internet (same as using Claude normally) |
| Reliability | Depends on `claude` CLI being installed and authenticated |

### `anthropic-api`

Calls the Anthropic API directly via `langchain-anthropic`.

**Trade-offs:**

| | |
|---|---|
| Cost | Pay-per-token, billed separately from your subscription |
| Auth | Requires `ANTHROPIC_API_KEY` in `.env` |
| Speed | Faster — direct HTTP, no subprocess overhead |
| Reliability | More stable for long-running or high-volume workloads |

### Switching backends

Edit `.claude/crewtools.json`:

```json
{
  "llm_backend": "claude-code",
  "model": "claude-sonnet-4-6",
  "timeout_seconds": 300
}
```

Change `"llm_backend"` to `"anthropic-api"` and add your key to `.env`.
No code changes needed — the factory in `crewtools/llm.py` handles the rest.

**Available models (for `claude-code` backend):**

| Alias | Full ID |
|---|---|
| `sonnet` | `claude-sonnet-4-6` |
| `opus` | `claude-opus-4-6` |
| `haiku` | `claude-haiku-4-5-20251001` |

---

## Directory Structure

```
~/dev/crewtools/
├── .claude/
│   ├── crewtools.json          ← LLM backend config (edit this to switch backends)
│   └── settings.local.json     ← Claude Code local permissions (don't edit)
├── requirements.txt
├── .env                        ← ANTHROPIC_API_KEY (only needed for anthropic-api backend)
├── .env.example
└── crewtools/
    ├── __init__.py
    ├── crew.py                 ← agent and task wiring (@CrewBase)
    ├── main.py                 ← entry point / CLI
    ├── llm.py                  ← LLM factory — reads crewtools.json
    ├── config/
    │   ├── agents.yaml         ← agent roles, goals, backstories
    │   └── tasks.yaml          ← task descriptions and expected outputs
    ├── backends/
    │   ├── __init__.py
    │   └── claude_code_llm.py  ← subprocess wrapper (claude -p)
    └── tools/
        ├── __init__.py
        └── custom_tool.py      ← scaffold for custom tools
```

**Where things are defined:**

| Thing | File |
|---|---|
| Agent roles, goals, backstories | `config/agents.yaml` |
| Task descriptions, expected outputs | `config/tasks.yaml` |
| Agent + task wiring, tools | `crew.py` |
| LLM backend selection | `.claude/crewtools.json` → `llm.py` |
| Subprocess LLM wrapper | `backends/claude_code_llm.py` |
| Entry point / run logic | `main.py` |

---

## Setup

### 1. Clone crewtools

```bash
git clone https://github.com/aeoxia/crewtools.git ~/dev/crewtools
```

### 2. Create and activate the virtualenv

```bash
python -m venv ~/crewenv
source ~/crewenv/bin/activate
```

> To find it later: `find ~ -name "activate" -path "*/crewenv/*" 2>/dev/null`

### 3. Install dependencies

```bash
pip install -r ~/dev/crewtools/requirements.txt
```

### 4. Configure the LLM backend

The default backend is `claude-code` — no API key needed.

**If using `claude-code` (default):** just make sure you're logged in:

```bash
claude --version   # should print a version, confirming it's installed and auth'd
```

**If using `anthropic-api`:** add your key to `.env`:

```bash
cp ~/dev/crewtools/.env.example ~/dev/crewtools/.env
# then edit .env and set ANTHROPIC_API_KEY=sk-ant-...
```

Then change `"llm_backend"` to `"anthropic-api"` in `.claude/crewtools.json`.

### 5. Add PYTHONPATH helpers to `~/.zshrc`

```bash
echo 'function crew-global() { export PYTHONPATH="$HOME/dev/crewtools:$PYTHONPATH"; echo "Using global crewtools"; }' >> ~/.zshrc
echo 'function crew-local() { export PYTHONPATH=""; echo "Using local crewtools"; }' >> ~/.zshrc
source ~/.zshrc
```

### 6. Activate global crewtools

```bash
crew-global
```

Setup is complete.

---

## Running the Frontend Documentation Crew

The current crew analyses a React/Next.js project and writes structured Markdown docs into `{project_path}/ai/docs/`.

```bash
source ~/crewenv/bin/activate
crew-global
cd ~/dev/crewtools
python -m crewtools.main /absolute/path/to/your-nextjs-app
```

**What gets generated:**

```
{project_path}/ai/docs/
├── overview.md
├── directory-structure.md
├── routing.md
├── components.md
├── hooks.md
├── state-management.md
├── data-fetching.md
├── environment-variables.md
└── getting-started.md
```

---

## Switching Between Global and Local crewtools

| Command | Which crewtools is used |
|---|---|
| `crew-global` | `~/dev/crewtools` — your personal version |
| `crew-local` | `./crewtools` — the project's local copy |

Verify which is active:

```bash
echo $PYTHONPATH
# has a path → global
# empty → local
```

---

## Keeping crewtools Updated Across Machines

```bash
# push updates from current machine
cd ~/dev/crewtools && git add . && git commit -m "update" && git push

# pull on another machine
cd ~/dev/crewtools && git pull
```

---

## Sharing with Teammates (Local Copy)

Teammates don't need global setup. Copy `crewtools/` into the project root before committing:

```bash
cp -r ~/dev/crewtools/crewtools ./crewtools
```

Their onboarding:

```bash
git clone your-repo
cd your-repo
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python -m crewtools.main .
```

> Teammates using the `claude-code` backend need `claude` installed and authenticated.
> Teammates without Claude access should switch to `anthropic-api` in `.claude/crewtools.json`.

---

## Adding a New Crew (Backend, Mobile, etc.)

1. Add agent definitions to `config/agents.yaml`
2. Add task definitions to `config/tasks.yaml`
3. Add `@agent` and `@task` methods in `crew.py`
4. Update the `inputs` dict in `main.py` if new variables are needed

The LLM backend is shared — all agents use the same backend configured in `.claude/crewtools.json`.

---

## Quick Reference

```bash
source ~/crewenv/bin/activate          # activate venv
deactivate                             # deactivate venv
crew-global                            # use global crewtools
crew-local                             # use local crewtools
echo $PYTHONPATH                       # verify which is active
cd ~/dev/crewtools && git pull         # sync latest crewtools
python -m crewtools.main /path/to/app  # run the crew

# check / change backend:
cat .claude/crewtools.json
```
