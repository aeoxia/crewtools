# crewtools

A reusable, global AI agent toolkit built on CrewAI and LangChain — designed to automate documentation, code review, and multi-platform engineering workflows.

Mental Model

LangChain = what the agents can do and which LLM they think with
CrewAI = who does what and in what order

pip / venv
├── langchain ← LangChain framework (don't touch)
└── crewai ← CrewAI framework (don't touch)

~/dev/crewtools ← YOUR code that uses both lives here
They only meet in agents.py — where you hand a LangChain LLM and tools into a CrewAI Agent.

Where Things Are Defined
CrewAI — Orchestration Layer
ThingFileAgents (roles, goals, tools)agents.pyTasks (what each agent does)tasks.pyCrew (team assembly, process)crew.pyConfig (paths, formats, standards)config.yamlEntry point / CLImain.py
LangChain — Tooling Layer
ThingFileLLM connection (Claude, GPT, etc.)agents.py — passed into each AgentBuilt-in tools (search, APIs)tools.py — imported from langchain_communityCustom toolstools.py — decorated with @toolPrompt templates (optional)prompts.pyMemory (optional)inside agent definition

Directory Structure
~/dev/crewtools/
└── crewtools/
├── **init**.py
├── llm.py ← single LLM definition shared everywhere
├── agents/
│ ├── **init**.py
│ ├── analyst.py
│ ├── writer.py
│ └── reviewer.py
└── tools/
├── **init**.py
├── filesystem.py ← scan, read, write tools
├── git.py ← git-aware tools
└── search.py ← LangChain built-in tools
Per-project structure (minimal — just imports from crewtools):
my-project/
├── crewtools/ ← local copy for teammates (or omit if using global)
├── config.yaml ← project-specific config
├── main.py ← entry point
└── requirements.txt

Setup

1. Clone crewtools
   bashgit clone https://github.com/aeoxia/crewtools.git ~/dev/crewtools
2. Create and activate a virtual environment
   bashpython -m venv crewenv
   source crewenv/bin/activate
3. Install dependencies
   bashpip install crewai langchain langchain-community langchain-anthropic
4. Add path switcher functions to ~/.zshrc
   bashecho 'function crew-global() { export PYTHONPATH="$HOME/dev/crewtools:$PYTHONPATH"; echo "Using global crewtools"; }' >> ~/.zshrc && echo 'function crew-local() { export PYTHONPATH=""; echo "Using local crewtools"; }' >> ~/.zshrc
   source ~/.zshrc
5. Activate global crewtools
   bashcrew-global
   Setup is complete. You're ready to build and run crews.

Switching Between Global and Local crewtools
CommandWhich crewtools is usedcrew-global~/dev/crewtools — your personal versioncrew-local./crewtools — the project's local version
bashcrew-global # switch to your global version
crew-local # switch to project local version
No .env changes, no code changes — just run the command before running your project.
Verify which is active:
bashecho $PYTHONPATH

# has a path → global

# empty → local

Keeping crewtools Updated Across Machines
bash# push updates from current machine
cd ~/dev/crewtools && git add . && git commit -m "update" && git push

# pull on another machine

cd ~/dev/crewtools && git pull

Sharing with Teammates (Local Copy)
Teammates don't need global setup. Copy crewtools/ into the project root before committing:
bashcp -r ~/dev/crewtools/crewtools ./crewtools
Their onboarding is just:
bashgit clone your-repo
cd your-repo
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
Python finds crewtools automatically because it sits in the same directory as main.py.

config.yaml — Drive Per Project
yamlproject_name: "My Backend API"
source_path: "./src"
output_path: "./docs"
output_format: "markdown" # markdown | docx | confluence
file_extensions:

- .py
- .ts
- .js
- .java
- .go
  doc_standard: "Google Style" # or JSDoc, NumPy, custom
  Override via CLI without editing the file:
  bashpython main.py --source ./backend --output ./docs/backend
  python main.py --config configs/mobile.yaml

Running Across Platforms
bash# document a Python backend
python main.py --source ./backend --output ./docs/backend

# document a TypeScript frontend

python main.py --source ./frontend --output ./docs/frontend

# use a platform-specific config

python main.py --config configs/mobile.yaml

Quick Reference
bashsource crewenv/bin/activate # activate venv
deactivate # deactivate venv
crew-global # use global crewtools
crew-local # use local crewtools
echo $PYTHONPATH # verify which is active
cd ~/dev/crewtools && git pull # sync latest crewtools

NOTE:

- Use find ~ -name "activate" -path "_/crewenv/_" 2>/dev/null to get crewenv path
- Use Crew Local to configure this repo
