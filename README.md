# AURORA - Sentient Desktop OS-Layer

> **A Self-Improving, Multi-Agent, Offline AI System That Automates Your Entire Laptop**

AURORA is a local operating-system intelligence layer that understands natural-language commands, observes your laptop, plans tasks step-by-step, safely executes them, learns from success/failure, and improves over time.

![AURORA Banner](https://img.shields.io/badge/AURORA-Sentient%20OS-00d9ff?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.9+-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688?style=for-the-badge&logo=fastapi)
![React](https://img.shields.io/badge/React-18.2-61DAFB?style=for-the-badge&logo=react)
![Electron](https://img.shields.io/badge/Electron-28.1-47848F?style=for-the-badge&logo=electron)

## 🚀 Features

- **🧠 Multi-Agent Architecture**: Five specialized agents working together
  - **Perception Agent**: Understands commands and classifies intents
  - **Planner Agent**: Breaks tasks into executable steps
  - **Executor Agent**: Safely executes tasks in sandbox
  - **Evaluator Agent**: Judges success and calculates rewards
  - **Trainer Agent**: Learns from past executions

- **🔒 Privacy-First**: Runs completely offline, no external APIs required
- **🎯 Intelligent Task Automation**: Organize files, search, backup, and more
- **📊 Real-Time Monitoring**: Live system metrics and agent status
- **🔄 Self-Improving**: Learns from every task execution
- **🎨 Modern UI**: Beautiful Electron + React interface with real-time updates

## 📋 Prerequisites

- **Python 3.9+**
- **Node.js 18+**
- **MongoDB** (local instance)

## 🛠️ Installation

### Backend Setup

1. **Clone the repository**
   ```bash
   cd "d:/Major Project/AURORA"
   ```

2. **Create Python virtual environment**
   ```bash
   cd backend
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   copy .env.example .env
   # Edit .env with your MongoDB connection details
   ```

5. **Start MongoDB**
   ```bash
   # Make sure MongoDB is running on localhost:27017
   mongod
   ```

6. **Run the backend**
   ```bash
   python -m app.main
   # Or use uvicorn directly:
   uvicorn app.main:app --reload
   ```

   Backend will be available at `http://localhost:8000`

### Frontend Setup

1. **Install dependencies**
   ```bash
   cd ../ui
   npm install
   ```

2. **Run development server**
   ```bash
   npm run dev
   ```

   This will start both Vite dev server and Electron app.

## 🎮 Usage

### Basic Commands

Try these example commands in the AURORA dashboard:

- `"Organize my downloads folder by type"`
- `"Find all PDF files from last month"`
- `"Show system information"`
- `"Clean my desktop"`

### API Endpoints

- **Tasks**: `POST /tasks` - Create new task
- **Agent Status**: `GET /agents/status` - Get all agent statuses
- **System Metrics**: `GET /system/metrics` - Get system performance
- **WebSocket**: `ws://localhost:8000/ws` - Real-time updates

## 📁 Project Structure

```
AURORA/
├── backend/
│   ├── app/
│   │   ├── agents/          # All 5 agents
│   │   │   ├── perception_agent.py
│   │   │   ├── planner_agent.py
│   │   │   ├── executor_agent.py
│   │   │   ├── evaluator_agent.py
│   │   │   └── trainer_agent.py
│   │   ├── api/             # API routes
│   │   ├── core/            # Config, message bus
│   │   ├── db/              # Database models
│   │   └── main.py          # FastAPI app
│   └── requirements.txt
├── ui/
│   ├── electron/            # Electron main process
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── services/        # API client
│   │   └── App.tsx
│   └── package.json
└── README.md
```

## 🏗️ Architecture

### Agent Flow

```
User Command
    ↓
Perception Agent (Intent Classification)
    ↓
Planner Agent (Task Decomposition)
    ↓
Executor Agent (Safe Execution)
    ↓
Evaluator Agent (Success Evaluation)
    ↓
Trainer Agent (Learning)
```

### Technology Stack

- **Backend**: Python, FastAPI, Motor (async MongoDB)
- **Frontend**: Electron, React, TypeScript, TailwindCSS
- **Database**: MongoDB
- **Communication**: WebSockets for real-time updates
- **ML/NLP**: spaCy, scikit-learn (local models)

## 🔐 Safety Features

- **Sandboxed Execution**: All tasks run in isolated environment
- **Dry-Run Mode**: Test commands without actual execution
- **User Confirmation**: Required for destructive operations
- **Complete Audit Logs**: Every action is logged
- **Rollback Capability**: Undo changes if needed

## 📊 MongoDB Collections

- `users` - User profiles and preferences
- `events` - System events and observations
- `tasks` - Task definitions and execution tracking
- `agent_logs` - Individual agent execution logs
- `audit_trail` - Complete audit history
- `scripts` - Proposed and executed scripts
- `models_meta` - ML model versioning
- `metrics` - Performance and learning metrics

## 🎯 Roadmap

### Phase 1 - Foundation ✅
- [x] FastAPI backend
- [x] MongoDB integration
- [x] All 5 agents
- [x] Message bus
- [x] Electron + React UI

### Phase 2 - Perception (Next)
- [ ] ML-based intent classification
- [ ] Advanced slot extraction
- [ ] System event observation

### Phase 3 - Planning
- [ ] Advanced task decomposition
- [ ] Script generation
- [ ] Resource estimation

### Phase 4 - Execution
- [ ] Enhanced sandbox
- [ ] More automation capabilities
- [ ] Better error handling

### Phase 5 - Evaluation
- [ ] Advanced reward calculation
- [ ] Quality metrics
- [ ] Performance optimization

### Phase 6 - Learning
- [ ] ML model training
- [ ] Pattern recognition
- [ ] Behavioral learning

### Phase 7 - UI Polish
- [ ] Forensics panel
- [ ] Sandbox inspector
- [ ] Advanced visualizations

## 🤝 Contributing

This is a final-year project. Contributions, suggestions, and feedback are welcome!

## 📄 License

MIT License - See LICENSE file for details

## 👨‍💻 Author

**AURORA Team**

---

**Built with ❤️ for intelligent desktop automation**
