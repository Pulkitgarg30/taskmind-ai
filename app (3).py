import streamlit as st
import json
import datetime
from openai import OpenAI

# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="TaskMind AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * { font-family: 'Inter', sans-serif; }

    /* ── Animated background ── */
    .stApp {
        color: #e0e0e0;
        background: linear-gradient(-45deg, #0d0f1a, #0f1525, #0a1628, #111827, #0d1320);
        background-size: 400% 400%;
        animation: gradientShift 12s ease infinite;
    }

    @keyframes gradientShift {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* Floating orbs */
    .stApp::before {
        content: '';
        position: fixed;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background:
            radial-gradient(ellipse at 20% 20%, rgba(124, 131, 255, 0.07) 0%, transparent 50%),
            radial-gradient(ellipse at 80% 80%, rgba(99, 179, 237, 0.05) 0%, transparent 50%),
            radial-gradient(ellipse at 50% 50%, rgba(167, 139, 250, 0.04) 0%, transparent 60%);
        animation: orbFloat 20s ease-in-out infinite alternate;
        pointer-events: none;
        z-index: 0;
    }

    @keyframes orbFloat {
        0%   { transform: translate(0px, 0px) rotate(0deg); }
        33%  { transform: translate(20px, -20px) rotate(2deg); }
        66%  { transform: translate(-15px, 15px) rotate(-1deg); }
        100% { transform: translate(10px, -10px) rotate(1deg); }
    }

    .main { background: transparent; }
    
    .metric-card {
        background: linear-gradient(135deg, #1e2130, #252840);
        border: 1px solid #2e3250;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        margin: 5px 0;
    }
    .metric-card h2 { color: #7c83ff; font-size: 2rem; margin: 0; }
    .metric-card p  { color: #8888aa; font-size: 0.85rem; margin: 4px 0 0 0; }

    .task-card {
        background: #1a1d2e;
        border-left: 4px solid #7c83ff;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0;
    }
    .task-card.high   { border-left-color: #ff6b6b; }
    .task-card.medium { border-left-color: #ffd93d; }
    .task-card.low    { border-left-color: #6bcb77; }

    .ai-output {
        background: linear-gradient(135deg, #1a1f35, #1e2540);
        border: 1px solid #3a4080;
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
        color: #c8d0ff;
        line-height: 1.7;
    }

    .badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        margin: 2px;
    }
    .badge-todo     { background: #2e3250; color: #9999cc; }
    .badge-progress { background: #2a3060; color: #7c83ff; }
    .badge-done     { background: #1e3a2a; color: #6bcb77; }
    .badge-high     { background: #3a1e1e; color: #ff6b6b; }
    .badge-medium   { background: #3a3010; color: #ffd93d; }
    .badge-low      { background: #1e3020; color: #6bcb77; }

    .section-header {
        color: #7c83ff;
        font-size: 1.1rem;
        font-weight: 600;
        margin: 20px 0 10px 0;
        padding-bottom: 6px;
        border-bottom: 1px solid #2e3250;
    }

    div[data-testid="stSidebarContent"] {
        background-color: #13151f;
    }

    .stButton > button {
        background: linear-gradient(135deg, #7c83ff, #5c63dd);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1.2rem;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #9099ff, #7c83ff);
        transform: translateY(-1px);
    }

    .stSelectbox label, .stTextInput label, .stTextArea label, .stDateInput label {
        color: #8888aa !important;
        font-size: 0.85rem !important;
    }

    /* ── Nuke ALL red borders everywhere ── */
    input, textarea, [data-baseweb="input"], [data-baseweb="textarea"],
    [data-baseweb="base-input"], div[data-baseweb="input"] > div,
    .stTextInput > div > div, .stTextArea > div > div {
        border-color: #2e3250 !important;
        background-color: #1a1d2e !important;
        color: #e0e0ff !important;
        border-radius: 8px !important;
        transition: border-color 0.2s, box-shadow 0.2s !important;
    }

    input:focus, textarea:focus,
    input:focus-visible, textarea:focus-visible,
    [data-baseweb="input"]:focus-within,
    [data-baseweb="base-input"]:focus-within,
    .stTextInput > div > div:focus-within,
    .stTextArea > div > div:focus-within,
    div[data-baseweb="input"]:focus-within > div {
        border-color: #6bcb77 !important;
        box-shadow: 0 0 0 2px rgba(107, 203, 119, 0.3) !important;
        outline: none !important;
    }

    /* Kill Streamlit's red focus-visible outline globally */
    *:focus        { outline: none !important; }
    *:focus-visible { outline: 2px solid #6bcb77 !important; outline-offset: 2px !important; }

    /* Dropdowns */
    div[data-baseweb="select"] > div {
        border-color: #2e3250 !important;
        background-color: #1a1d2e !important;
        transition: border-color 0.2s, box-shadow 0.2s !important;
    }
    div[data-baseweb="select"]:focus-within > div,
    div[data-baseweb="select"] > div:hover {
        border-color: #6bcb77 !important;
        box-shadow: 0 0 0 2px rgba(107, 203, 119, 0.2) !important;
    }

    /* ── Hover animations on interactive elements ── */
    .stButton > button {
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) scale(1.02) !important;
        box-shadow: 0 8px 20px rgba(124, 131, 255, 0.35) !important;
    }
    .stButton > button:active {
        transform: translateY(0px) scale(0.98) !important;
    }

    /* Hover on selectbox */
    div[data-baseweb="select"] > div {
        transition: border-color 0.2s, box-shadow 0.2s, transform 0.2s !important;
    }
    div[data-baseweb="select"] > div:hover {
        border-color: #6bcb77 !important;
        box-shadow: 0 0 0 1px rgba(107, 203, 119, 0.2) !important;
    }

    /* Hover on task cards */
    .task-card {
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
    }
    .task-card:hover {
        transform: translateX(4px) !important;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3) !important;
    }

    /* Hover on metric cards */
    .metric-card {
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
        cursor: default;
    }
    .metric-card:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 25px rgba(124, 131, 255, 0.2) !important;
    }

    /* Hover on tab headers */
    .stTabs [data-baseweb="tab"] {
        transition: color 0.2s, background 0.2s !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #6bcb77 !important;
        background: rgba(107, 203, 119, 0.08) !important;
        border-radius: 6px !important;
    }
</style>
""", unsafe_allow_html=True)

# ─── Session State Init ────────────────────────────────────────────────────────
if "projects" not in st.session_state:
    st.session_state.projects = {
        "Website Redesign": {
            "description": "Redesign company website with modern UI",
            "created": "2025-01-10",
            "tasks": [
                {"id": 1, "title": "Wireframe homepage", "status": "Done", "priority": "High", "assignee": "Alice", "due": "2025-01-20", "desc": "Create wireframes for all sections"},
                {"id": 2, "title": "Design system setup", "status": "In Progress", "priority": "High", "assignee": "Bob", "due": "2025-02-01", "desc": "Colors, fonts, components"},
                {"id": 3, "title": "Mobile responsiveness", "status": "To Do", "priority": "Medium", "assignee": "Alice", "due": "2025-02-15", "desc": "Ensure all pages are mobile-friendly"},
                {"id": 4, "title": "SEO optimisation", "status": "To Do", "priority": "Low", "assignee": "Charlie", "due": "2025-02-20", "desc": "Meta tags, sitemap, page speed"},
            ]
        },
        "ML Pipeline": {
            "description": "Build end-to-end machine learning pipeline",
            "created": "2025-01-15",
            "tasks": [
                {"id": 1, "title": "Data collection", "status": "Done", "priority": "High", "assignee": "Dave", "due": "2025-01-25", "desc": "Scrape and clean raw data"},
                {"id": 2, "title": "Feature engineering", "status": "In Progress", "priority": "High", "assignee": "Eve", "due": "2025-02-05", "desc": "Transform features for model"},
                {"id": 3, "title": "Model training", "status": "To Do", "priority": "High", "assignee": "Dave", "due": "2025-02-18", "desc": "Train baseline and fine-tuned models"},
            ]
        }
    }

if "next_task_id" not in st.session_state:
    st.session_state.next_task_id = 100

if "transcript_tasks" not in st.session_state:
    st.session_state["transcript_tasks"] = []

# ─── Hardcoded API Key ─────────────────────────────────────────────────────────
OPENAI_API_KEY = st.secrets["OPENAI_API_KEY"]  # ← Paste your key here

# ─── Helpers ───────────────────────────────────────────────────────────────────
def get_client():
    return OpenAI(api_key=OPENAI_API_KEY)

def call_ai(prompt: str, system: str = "You are a helpful project management AI assistant.") -> str:
    client = get_client()
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": system},
                      {"role": "user",   "content": prompt}],
            temperature=0.7,
            max_tokens=800,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"❌ AI Error: {e}"

def status_badge(s):
    cls = {"To Do": "badge-todo", "In Progress": "badge-progress", "Done": "badge-done"}.get(s, "badge-todo")
    return f'<span class="badge {cls}">{s}</span>'

def priority_badge(p):
    cls = {"High": "badge-high", "Medium": "badge-medium", "Low": "badge-low"}.get(p, "badge-low")
    return f'<span class="badge {cls}">{p}</span>'

def project_stats(tasks):
    total    = len(tasks)
    done     = sum(1 for t in tasks if t["status"] == "Done")
    progress = sum(1 for t in tasks if t["status"] == "In Progress")
    todo     = sum(1 for t in tasks if t["status"] == "To Do")
    pct      = int((done / total) * 100) if total else 0
    return total, done, progress, todo, pct

# ─── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🧠 TaskMind AI")
    st.markdown("*AI-Powered Project Manager*")
    st.divider()
    st.markdown("### 📁 Projects")
    project_names = list(st.session_state.projects.keys())
    selected_project = st.selectbox("Select Project", project_names, label_visibility="collapsed")

    st.divider()
    st.markdown("### ➕ New Project")
    new_proj_name = st.text_input("Project Name", placeholder="e.g. App Launch")
    new_proj_desc = st.text_input("Description",  placeholder="Brief description...")
    if st.button("Create Project", use_container_width=True):
        if new_proj_name and new_proj_name not in st.session_state.projects:
            st.session_state.projects[new_proj_name] = {
                "description": new_proj_desc,
                "created": str(datetime.date.today()),
                "tasks": []
            }
            st.success(f"'{new_proj_name}' created!")
            st.rerun()
        elif new_proj_name in st.session_state.projects:
            st.error("Project already exists.")

    st.divider()
    st.markdown("### 🗑️ Delete Project")
    if st.button("Delete Selected Project", use_container_width=True):
        if selected_project in st.session_state.projects:
            del st.session_state.projects[selected_project]
            st.success("Project deleted.")
            st.rerun()

# ─── Main Area ─────────────────────────────────────────────────────────────────
tasks = st.session_state.projects[selected_project]["tasks"]
total, done, in_prog, todo, pct = project_stats(tasks)

st.markdown(f"# 🧠 TaskMind AI")
st.markdown(f"**{selected_project}** — {st.session_state.projects[selected_project]['description']}")
st.divider()

# Metrics row
c1, c2, c3, c4, c5 = st.columns(5)
for col, val, label in zip(
    [c1, c2, c3, c4, c5],
    [total, done, in_prog, todo, f"{pct}%"],
    ["Total Tasks", "✅ Done", "🔄 In Progress", "📋 To Do", "🎯 Complete"]
):
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <h2>{val}</h2>
            <p>{label}</p>
        </div>""", unsafe_allow_html=True)

st.progress(pct / 100)

# ─── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📋 Tasks", "➕ Add Task", "🤖 AI Features", "📊 Kanban Board", "📈 Reports"
])

# ══════════════════════════════════════════════════════════════════════
# TAB 1 — TASK LIST
# ══════════════════════════════════════════════════════════════════════
with tab1:
    st.markdown('<div class="section-header">All Tasks</div>', unsafe_allow_html=True)

    # Filters
    fc1, fc2, fc3 = st.columns(3)
    with fc1:
        f_status   = st.selectbox("Filter Status",   ["All", "To Do", "In Progress", "Done"])
    with fc2:
        f_priority = st.selectbox("Filter Priority", ["All", "High", "Medium", "Low"])
    with fc3:
        f_assignee = st.text_input("Filter Assignee", placeholder="Name...")

    filtered = tasks
    if f_status   != "All": filtered = [t for t in filtered if t["status"]   == f_status]
    if f_priority != "All": filtered = [t for t in filtered if t["priority"] == f_priority]
    if f_assignee:          filtered = [t for t in filtered if f_assignee.lower() in t["assignee"].lower()]

    if not filtered:
        st.info("No tasks match the filters.")
    else:
        for task in filtered:
            prio_cls = task["priority"].lower()
            with st.container():
                st.markdown(f"""
                <div class="task-card {prio_cls}">
                    <strong style="color:#e0e0ff;">{task['title']}</strong>
                    {status_badge(task['status'])} {priority_badge(task['priority'])}
                    <br><small style="color:#666;">👤 {task['assignee']} &nbsp;|&nbsp; 📅 {task['due']}</small>
                    <br><small style="color:#888;">{task.get('desc','')}</small>
                </div>""", unsafe_allow_html=True)

                ec1, ec2, ec3, ec4 = st.columns([2, 2, 2, 1])
                with ec1:
                    new_status = st.selectbox("Status", ["To Do", "In Progress", "Done"],
                                              index=["To Do","In Progress","Done"].index(task["status"]),
                                              key=f"status_{task['id']}")
                with ec2:
                    new_priority = st.selectbox("Priority", ["High", "Medium", "Low"],
                                                index=["High","Medium","Low"].index(task["priority"]),
                                                key=f"prio_{task['id']}")
                with ec3:
                    new_assignee = st.text_input("Assignee", value=task["assignee"], key=f"assign_{task['id']}")
                with ec4:
                    st.write("")
                    st.write("")
                    if st.button("💾 Save", key=f"save_{task['id']}"):
                        task["status"]   = new_status
                        task["priority"] = new_priority
                        task["assignee"] = new_assignee
                        st.success("Saved!")
                        st.rerun()

                if st.button(f"🗑️ Delete Task", key=f"del_{task['id']}"):
                    st.session_state.projects[selected_project]["tasks"] = [
                        t for t in tasks if t["id"] != task["id"]
                    ]
                    st.success("Task deleted.")
                    st.rerun()

                st.markdown("---")

# ══════════════════════════════════════════════════════════════════════
# TAB 2 — ADD TASK
# ══════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-header">Add New Task</div>', unsafe_allow_html=True)

    at1, at2 = st.columns(2)
    with at1:
        t_title    = st.text_input("Task Title *", placeholder="e.g. Build login page")
        t_assignee = st.text_input("Assignee",     placeholder="Team member name")
        t_priority = st.selectbox("Priority", ["High", "Medium", "Low"])
    with at2:
        t_status   = st.selectbox("Status", ["To Do", "In Progress", "Done"])
        t_due      = st.date_input("Due Date", value=datetime.date.today() + datetime.timedelta(days=7))
        t_desc     = st.text_area("Description", placeholder="What needs to be done?", height=100)

    if st.button("➕ Add Task", use_container_width=True):
        if t_title.strip():
            new_task = {
                "id":       st.session_state.next_task_id,
                "title":    t_title.strip(),
                "status":   t_status,
                "priority": t_priority,
                "assignee": t_assignee or "Unassigned",
                "due":      str(t_due),
                "desc":     t_desc.strip()
            }
            st.session_state.projects[selected_project]["tasks"].append(new_task)
            st.session_state.next_task_id += 1
            st.success(f"✅ Task '{t_title}' added!")
            st.rerun()
        else:
            st.error("Task title is required.")

# ══════════════════════════════════════════════════════════════════════
# TAB 3 — AI FEATURES
# ══════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-header">🤖 AI-Powered Features</div>', unsafe_allow_html=True)

    ai1, ai2 = st.columns(2)

    # ── AI Task Breakdown ──────────────────────────────────────────────
    with ai1:
        st.markdown("#### 🎯 AI Task Breakdown")
        st.caption("Describe a goal — AI breaks it into actionable tasks")
        goal_input = st.text_area("Your Goal", placeholder="e.g. Launch a mobile app for food delivery", height=100, key="goal_input")
        if st.button("⚡ Generate Tasks", use_container_width=True):
            if goal_input.strip():
                with st.spinner("AI is thinking..."):
                    prompt = f"""Break down this project goal into 5-8 specific, actionable tasks.
Goal: {goal_input}

For each task provide:
- Task title (concise)
- Priority: High / Medium / Low
- Estimated duration
- Brief description

Format as a numbered list. Be practical and specific."""
                    result = call_ai(prompt)
                st.markdown(f'<div class="ai-output">{result}</div>', unsafe_allow_html=True)

                # Option to auto-add tasks
                if st.button("📥 Import these as tasks (coming soon)", disabled=True):
                    pass
            else:
                st.warning("Please describe your goal first.")

    # ── AI Priority Suggester ──────────────────────────────────────────
    with ai2:
        st.markdown("#### 🔢 AI Priority Suggester")
        st.caption("AI reviews your tasks and suggests optimal priorities")
        if st.button("🔍 Analyse & Suggest Priorities", use_container_width=True):
            if tasks:
                with st.spinner("Analysing your tasks..."):
                    task_list = "\n".join([
                        f"- {t['title']} | Current Priority: {t['priority']} | Due: {t['due']} | Status: {t['status']}"
                        for t in tasks
                    ])
                    prompt = f"""You are a project management expert. Analyse these tasks and suggest optimal priorities.

Project: {selected_project}
Tasks:
{task_list}

For each task, suggest:
1. Recommended priority (High/Medium/Low) with reasoning
2. Flag any tasks that seem misaligned or at risk

Be specific and actionable."""
                    result = call_ai(prompt)
                st.markdown(f'<div class="ai-output">{result}</div>', unsafe_allow_html=True)
            else:
                st.info("No tasks yet. Add some tasks first!")

    st.divider()

    # ── Meeting Transcript Parser ──────────────────────────────────────
    st.markdown("#### 📜 Meeting Transcript Parser")
    st.caption("Paste messy meeting notes — AI extracts structured tasks with dependencies")

    transcript_input = st.text_area(
        "Meeting Transcript / Notes",
        placeholder="""e.g.
John: We need Alice to fix the login bug before we can deploy. That's critical.
Sarah: I'll handle the deployment once login is done. Medium priority.
John: Bob, can you update the docs after deployment? Low priority but important.""",
        height=160,
        key="transcript_input"
    )

    if st.button("✨ Extract Action Items", use_container_width=True):
        if transcript_input.strip():
            with st.spinner("AI is reading the transcript..."):
                system_prompt = """You are an expert project coordinator. Analyze the following transcript and extract actionable tasks.
1. Identify clearly defined 'To-Do' items.
2. Assign a priority based on the tone of the meeting (urgent/critical = High, normal = Medium, minor = Low).
3. Map dependencies (if Task 1 must happen before Task 2, note that).
RETURN ONLY A VALID JSON ARRAY with no explanation, no markdown, no code fences.
Example format: [{"title": "Update UI", "assignee": "Alice", "priority": "High", "desc": "Fix the landing page buttons", "depends_on": null}]"""

                raw = call_ai(transcript_input, system=system_prompt)

            # Parse JSON safely
            try:
                # Strip accidental markdown fences if any
                cleaned = raw.strip().strip("```json").strip("```").strip()
                extracted_tasks = json.loads(cleaned)

                if not isinstance(extracted_tasks, list) or len(extracted_tasks) == 0:
                    st.warning("AI returned no tasks. Try a more detailed transcript.")
                else:
                    st.success(f"✅ Found **{len(extracted_tasks)}** action items!")
                    st.session_state["transcript_tasks"] = extracted_tasks

            except (json.JSONDecodeError, ValueError):
                st.error("⚠️ Could not parse AI response as JSON. Try again or simplify your transcript.")
                st.markdown(f'<div class="ai-output"><strong>Raw AI output:</strong><br>{raw}</div>', unsafe_allow_html=True)
                st.session_state["transcript_tasks"] = []
        else:
            st.warning("Please paste a meeting transcript first.")

    # Preview extracted tasks
    if st.session_state.get("transcript_tasks"):
        extracted = st.session_state["transcript_tasks"]
        st.markdown('<div class="section-header">📋 Extracted Tasks Preview</div>', unsafe_allow_html=True)

        for i, t in enumerate(extracted):
            priority   = t.get("priority", "Medium")
            assignee   = t.get("assignee", "Unassigned")
            desc       = t.get("desc", "")
            depends_on = t.get("depends_on")
            prio_color = {"High": "#ff6b6b", "Medium": "#ffd93d", "Low": "#6bcb77"}.get(priority, "#aaa")

            dep_html = ""
            if depends_on:
                dep_html = f'<br><small style="color:#7c83ff;">🔗 Depends on: {depends_on}</small>'

            st.markdown(f"""
            <div style="background:#1a1d2e; border-left: 4px solid {prio_color};
                        border-radius:8px; padding:12px 16px; margin:6px 0;">
                <strong style="color:#e0e0ff;">#{i+1} {t.get('title','Untitled')}</strong>
                &nbsp;<span class="badge" style="background:#2e3250;color:{prio_color};">{priority}</span>
                <br><small style="color:#888;">👤 {assignee}</small>
                <br><small style="color:#888;">{desc}</small>
                {dep_html}
            </div>""", unsafe_allow_html=True)

        st.write("")
        if st.button("✅ Add All to Project", use_container_width=True, key="add_transcript_tasks"):
            added = 0
            for t in extracted:
                priority = t.get("priority", "Medium")
                if priority not in ["High", "Medium", "Low"]:
                    priority = "Medium"
                new_task = {
                    "id":       st.session_state.next_task_id,
                    "title":    t.get("title", "Untitled Task"),
                    "status":   "To Do",
                    "priority": priority,
                    "assignee": t.get("assignee", "Unassigned"),
                    "due":      str(datetime.date.today() + datetime.timedelta(days=7)),
                    "desc":     t.get("desc", "") + (f" | Depends on: {t['depends_on']}" if t.get("depends_on") else "")
                }
                st.session_state.projects[selected_project]["tasks"].append(new_task)
                st.session_state.next_task_id += 1
                added += 1

            st.session_state["transcript_tasks"] = []
            st.success(f"🎉 {added} tasks added to '{selected_project}'!")
            st.rerun()

    st.divider()
    ai3, ai4 = st.columns(2)

    # ── AI Progress & Risk Summary ─────────────────────────────────────
    with ai3:
        st.markdown("#### 📊 AI Progress & Risk Summary")
        st.caption("Get an intelligent health check of your project")
        if st.button("🩺 Generate Project Health Report", use_container_width=True):
            if tasks:
                with st.spinner("Generating health report..."):
                    task_list = "\n".join([
                        f"- {t['title']} | {t['status']} | Priority: {t['priority']} | Due: {t['due']} | Assignee: {t['assignee']}"
                        for t in tasks
                    ])
                    prompt = f"""Analyse this project and provide a comprehensive health report.

Project: {selected_project}
Progress: {pct}% complete ({done}/{total} tasks done)
Tasks:
{task_list}
Today's date: {datetime.date.today()}

Provide:
1. 🟢 Overall project health (Green/Yellow/Red) with reason
2. ⚠️ Key risks and blockers
3. 🏃 Tasks at risk of missing deadline
4. 💡 Top 3 recommendations to get back on track
5. 🎯 Focus areas for this week

Be concise and actionable."""
                    result = call_ai(prompt)
                st.markdown(f'<div class="ai-output">{result}</div>', unsafe_allow_html=True)
            else:
                st.info("No tasks yet. Add some tasks first!")

    # ── AI Standup Generator ───────────────────────────────────────────
    with ai4:
        st.markdown("#### 📢 AI Standup Report Generator")
        st.caption("Auto-generate your daily standup from task status")
        standup_name = st.text_input("Your name", placeholder="e.g. Pulkit", key="standup_name")
        if st.button("📝 Generate Standup Report", use_container_width=True):
            if tasks:
                with st.spinner("Writing your standup..."):
                    my_tasks = [t for t in tasks if standup_name.lower() in t["assignee"].lower()] if standup_name else tasks
                    if not my_tasks:
                        my_tasks = tasks

                    task_list = "\n".join([
                        f"- {t['title']} | {t['status']} | Priority: {t['priority']} | Due: {t['due']}"
                        for t in my_tasks
                    ])
                    prompt = f"""Generate a professional daily standup update for {standup_name or 'the team'}.

Project: {selected_project}
Their tasks:
{task_list}
Today: {datetime.date.today()}

Write in first person. Format:
✅ DONE (yesterday): what was completed
🔄 TODAY: what they're working on
🚧 BLOCKERS: any blockers (or "None")
📅 UPCOMING: what's next

Keep it concise — max 150 words. Professional but conversational tone."""
                    result = call_ai(prompt)
                st.markdown(f'<div class="ai-output">{result}</div>', unsafe_allow_html=True)
            else:
                st.info("No tasks yet. Add some tasks first!")

# ══════════════════════════════════════════════════════════════════════
# TAB 4 — KANBAN BOARD
# ══════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-header">Kanban Board</div>', unsafe_allow_html=True)

    k1, k2, k3 = st.columns(3)
    cols_map = {"To Do": k1, "In Progress": k2, "Done": k3}
    headers  = {"To Do": "📋 To Do", "In Progress": "🔄 In Progress", "Done": "✅ Done"}
    colors   = {"To Do": "#9999cc",   "In Progress": "#7c83ff",       "Done": "#6bcb77"}

    for status, col in cols_map.items():
        col_tasks = [t for t in tasks if t["status"] == status]
        with col:
            st.markdown(f"<h4 style='color:{colors[status]};'>{headers[status]} ({len(col_tasks)})</h4>", unsafe_allow_html=True)
            if not col_tasks:
                st.markdown("<p style='color:#555; font-size:0.85rem;'>No tasks here</p>", unsafe_allow_html=True)
            for t in col_tasks:
                prio_color = {"High": "#ff6b6b", "Medium": "#ffd93d", "Low": "#6bcb77"}.get(t["priority"], "#aaa")
                st.markdown(f"""
                <div style="background:#1a1d2e; border-radius:8px; padding:12px; margin:8px 0;
                            border-left: 3px solid {prio_color};">
                    <strong style="color:#e0e0ff; font-size:0.9rem;">{t['title']}</strong><br>
                    <small style="color:#888;">👤 {t['assignee']}</small><br>
                    <small style="color:#888;">📅 {t['due']}</small><br>
                    {priority_badge(t['priority'])}
                </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════
# TAB 5 — REPORTS
# ══════════════════════════════════════════════════════════════════════
with tab5:
    st.markdown('<div class="section-header">Project Reports</div>', unsafe_allow_html=True)

    if tasks:
        import pandas as pd

        df = pd.DataFrame(tasks)

        r1, r2 = st.columns(2)
        with r1:
            st.markdown("#### Tasks by Status")
            status_counts = df["status"].value_counts()
            st.bar_chart(status_counts)

        with r2:
            st.markdown("#### Tasks by Priority")
            priority_counts = df["priority"].value_counts()
            st.bar_chart(priority_counts)

        st.markdown("#### Tasks by Assignee")
        assignee_counts = df["assignee"].value_counts()
        st.bar_chart(assignee_counts)

        st.markdown("#### 📋 Full Task Table")
        display_df = df[["title", "status", "priority", "assignee", "due"]].copy()
        display_df.columns = ["Title", "Status", "Priority", "Assignee", "Due Date"]
        st.dataframe(display_df, use_container_width=True)

        # Export
        csv = df.to_csv(index=False)
        st.download_button("📥 Export Tasks as CSV", data=csv,
                           file_name=f"{selected_project}_tasks.csv",
                           mime="text/csv")
    else:
        st.info("Add some tasks to see reports!")

# ─── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.markdown(
    "<p style='text-align:center; color:#444; font-size:0.8rem;'>🧠 TaskMind AI — Built with Streamlit & OpenAI</p>",
    unsafe_allow_html=True
)
