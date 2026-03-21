# 🧠 TaskMind AI
### AI-Powered Project Management System

> A Monday.com / Asana alternative built entirely in Python — with AI features that actually help you think.

🔗 **Live App:** [https://taskmind-ai.streamlit.app](https://taskmind-ai.streamlit.app)

---

## 🚀 What is TaskMind AI?

Most project management tools just store tasks. They don't help you think. TaskMind AI fixes that by combining standard project management with a powerful AI layer on top — so you can plan faster, stay on track, and never miss a deadline.

Built with Python, Streamlit, and OpenAI's GPT-4o-mini.

---

## ✨ Features   

### 📋 Core Project Management
- Create and manage multiple projects
- Add tasks with title, priority, assignee, due date, and description
- Edit and delete tasks inline
- Filter tasks by status, priority, or assignee
- Track progress with a live progress bar

### 🤖 AI-Powered Features
| Feature | Description |
|---|---|
| 🎯 AI Task Breakdown | Describe a goal in plain English — AI breaks it into actionable tasks |
| 🔢 AI Priority Suggester | AI reviews all your tasks and recommends optimal priorities |
| 📊 AI Health Report | Get a Green/Yellow/Red project health check with risks and recommendations |
| 📢 AI Standup Generator | Auto-generates your daily standup based on current task status |
| 📜 Meeting Transcript Parser | Paste messy meeting notes — AI extracts tasks, assigns owners, maps dependencies |

### 📊 Kanban Board
- Visual 3-column board — To Do / In Progress / Done
- Tasks automatically appear in the right column

### 📈 Reports
- Bar charts by status, priority, and assignee
- Export all tasks as CSV

---

## 🛠️ Tech Stack

| Technology | Usage |
|---|---|
| Python | Core programming language |
| Streamlit | Frontend and UI |
| OpenAI GPT-4o-mini | All AI features |
| Pandas | Data handling and charts |

---

## 📦 Installation & Running Locally

**1. Clone the repository**
```bash
git clone https://github.com/Pulkitgarg30/taskmind-ai.git
cd taskmind-ai
```

**2. Install dependencies**
```bash
pip install streamlit openai pandas
```

**3. Add your OpenAI API key**

Create a file `.streamlit/secrets.toml` and add:
```toml
OPENAI_API_KEY = "sk-your-key-here"
```

**4. Run the app**
```bash
streamlit run app.py
```

App opens at `http://localhost:8501` 🎉

---

## 🌐 Live Demo

The app is deployed and live at:

**🔗 [https://taskmind-ai.streamlit.app](https://taskmind-ai.streamlit.app)**

---

## 📁 Project Structure

```
taskmind-ai/
├── app.py              ← Main Streamlit app (entire codebase)
├── requirements.txt    ← Python dependencies
└── README.md           ← You are here
```

---

## 💡 How to Use

1. **Open the app** at the live link above
2. **Select a project** from the sidebar or create a new one
3. **Add tasks** manually via the Add Task tab
4. **Use AI features** in the AI Features tab — no setup needed
5. **Paste meeting notes** in the Transcript Parser to auto-extract tasks
6. **Track progress** on the Kanban Board and Reports tab

---

## 🧑‍💻 Built By

**Pulkit Garg**
B.Tech + M.Tech — Mathematics and Computing
Indian Institute of Technology (BHU) Varanasi
