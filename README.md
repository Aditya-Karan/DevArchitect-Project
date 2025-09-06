# 🏗️ DevArchitect: Intelligent Multi-Agent Coding and Project Orchestration

**DevArchitect** is a multi-agent system that leverages large language models (LLMs) to **plan, architect, and implement full software projects** from natural language prompts. The system orchestrates a pipeline of AI agents to generate structured project plans, break them into tasks, and iteratively create code in a safe sandbox environment.

---

## ✨ Features

* 🤖 **Planner Agent**: Converts user prompts into detailed project plans.
* 🏛️ **Architect Agent**: Breaks the plan into explicit implementation tasks with dependencies and integration details.
* 💻 **Coder Agent**: Iteratively implements tasks using tools for file management, project exploration, and shell command execution.
* 🛡️ **Safe Sandbox Execution**: All generated code is written within `example-generated_project` to prevent accidental system changes.
* 🖥️ **CLI Interface**: Run projects from the command line with a customizable recursion limit.

---

## 🛠️ Tech Stack

* 🐍 **Python 3.11+**
* 🔗 **LangChain** for LLM orchestration
* 🧩 **LangGraph** for multi-agent workflow and state management
* 🌐 **Google Gemini / LangChain-Groq API** for AI-driven reasoning
* 📦 **Pydantic** for structured output and data validation

---

## ⚙️ Installation

1. 📂 Clone the repository:

   ```bash
   git clone <repo_url>
   cd <repo_folder>
   ```

2. 🧪 Create a Python virtual environment:

   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   venv\Scripts\activate     # Windows
   ```

3. 📥 Install dependencies using `pyproject.toml` (lock file `uv.lock` ensures reproducibility):

   ```bash
   pip install --upgrade pip
   pip install .           # Install main dependencies
   pip install '.[dev]'    # Optional, if development extras are defined
   ```

4. 🔑 Set up environment variables:

   ```bash
   cp .env.example .env
   # Add your GOOGLE_API_KEY in the .env file
   ```

---

## 🚀 Usage

Run the AI software engineer CLI:

```bash
python main.py --recursion-limit 100
```

* Enter your project prompt when prompted, e.g.:

  ```
  Build a colorful modern todo app in HTML, CSS, and JavaScript
  ```
* Generated files will appear in `example-generated_project/`.

---

## 📂 Project Structure

```
agent/
├─ graph.py         # Agent orchestration and state graph
├─ prompts.py       # LLM prompts for Planner, Architect, and Coder agents
├─ states.py        # Structured Pydantic models for Plan, TaskPlan, CoderState
├─ tools.py         # Safe file and project management utilities
main.py             # CLI entry point
generated_project/  # Sandbox for generated code
```

---

## 🌟 Key Highlights

* 🤝 DevArchitect is capable of end-to-end project generation.
* 📐 Structured workflow ensures tasks are implemented in correct order with dependencies maintained.
* 🛡️ Safe sandbox prevents accidental modification of the host system.
* 🔧 Easily extensible for additional tools, languages, or AI models.

---
