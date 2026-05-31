# 🤖 AgentIO

**Multi-Agent Ecosystem Platform** - Run 6 specialized AI agents simultaneously in your browser.

## Agents

| # | Agent | Role | Tools |
|---|-------|------|-------|
| 1 | 📚 Book Writer | Writes textbooks and full-length books | Chapter management, outline generation |
| 2 | 🎓 eCourse Builder | Builds online courses with modules | Module/lesson creation, assessment builder |
| 3 | 📰 Magazine Writer | Creates magazines with articles | Issue planning, article management |
| 4 | 🏗️ Agent Architect | Designs agent architectures & platforms | Blueprint generation, workflow design |
| 5 | 🤖 Agent Builder | Builds and deploys other agents | Code scaffolding, tool registration |
| 6 | 💻 Coding Agent | Full-stack code project development | Project scaffolding, dependency management |

## Architecture

```
agentio/
├── backend/           # Python FastAPI server
│   ├── agents/        # 6 agent implementations
│   ├── tools/         # Ollama, workspace, web search, image gen
│   ├── main.py        # API server
│   └── orchestrator.py # Agent lifecycle manager
├── frontend/          # Browser-based UI
│   ├── index.html     # Dashboard
│   ├── style.css      # Styling
│   └── dashboard.js   # UI logic
└── workspaces/        # Agent data (auto-created)
```

## Quick Start

```bash
# 1. Install dependencies
cd backend
pip install -r requirements.txt

# 2. Make sure Ollama is running (http://127.0.0.1:11434)
# 3. Start the server
python main.py

# 4. Open browser to http://localhost:8080
```

## Requirements

- Python 3.10+
- Ollama (running locally)
- Modern web browser

## License

MIT