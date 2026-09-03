import os
import sys
import json
import datetime
import random

# .\venv\Scripts\activate
# streamlit run app.py
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.express as px

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

st.set_page_config(
    page_title="CampusIQ 智能校园助手",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
.stApp > header {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    z-index: 999;
    background: rgba(255,255,255,0.95);
    backdrop-filter: blur(10px);
}
.stApp {
    margin-top: 0px;
}
div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 1rem;
    border-radius: 12px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}
div[data-testid="stMetric"] label,
div[data-testid="stMetric"] div {
    color: white !important;
}
.card {
    background: white;
    border-radius: 12px;
    padding: 1.5rem;
    box-shadow: 0 2px 10px rgba(0,0,0,0.08);
    margin-bottom: 1rem;
    border: 1px solid #f0f0f0;
}
.weather-card {
    background: linear-gradient(135deg, #74b9ff 0%, #0984e3 100%);
    color: white;
    border-radius: 12px;
    padding: 1.5rem;
    box-shadow: 0 4px 15px rgba(9,132,227,0.3);
}
.weather-card h3, .weather-card p {
    color: white;
}
.today-highlight {
    background-color: #e8f4fd !important;
    font-weight: bold;
}
.sidebar-user-info {
    background: #f8f9fa;
    border-radius: 8px;
    padding: 10px;
    margin-top: 10px;
}
.stButton > button {
    border-radius: 8px;
    transition: all 0.3s;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}
.exam-card {
    background: white;
    border-radius: 10px;
    padding: 1.2rem;
    border-left: 4px solid #667eea;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    margin-bottom: 0.8rem;
}
.tool-call-card {
    background: #f0f7ff;
    border-radius: 8px;
    padding: 0.8rem 1rem;
    margin: 0.5rem 0;
    border-left: 3px solid #3498db;
    font-size: 0.9rem;
}
.top-right-time {
    position: fixed;
    top: 10px;
    right: 20px;
    z-index: 9999;
    background: rgba(255,255,255,0.95);
    backdrop-filter: blur(10px);
    padding: 8px 16px;
    border-radius: 8px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    font-size: 0.9rem;
    color: #333;
    text-align: center;
    line-height: 1.4;
}
.top-right-time .date {
    font-weight: bold;
    color: #667eea;
}
.top-right-time .clock {
    font-size: 1.1rem;
    font-weight: bold;
    color: #764ba2;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

components.html("""
<div style="position: fixed; top: 10px; right: 20px; z-index: 9999; background: rgba(255,255,255,0.95); backdrop-filter: blur(10px); padding: 8px 16px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); font-size: 0.9rem; color: #333; text-align: center; line-height: 1.4; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;">
    <div id="date-display" style="font-weight: bold; color: #667eea;">加载中...</div>
    <div id="clock-display" style="font-size: 1.1rem; font-weight: bold; color: #764ba2;">--:--:--</div>
</div>
<script>
function updateTime() {
    const now = new Date();
    const weekdays = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六'];
    const year = now.getFullYear();
    const month = String(now.getMonth() + 1).padStart(2, '0');
    const day = String(now.getDate()).padStart(2, '0');
    const weekday = weekdays[now.getDay()];
    const hours = String(now.getHours()).padStart(2, '0');
    const minutes = String(now.getMinutes()).padStart(2, '0');
    const seconds = String(now.getSeconds()).padStart(2, '0');
    
    document.getElementById('date-display').textContent = year + '年' + month + '月' + day + '日 ' + weekday;
    document.getElementById('clock-display').textContent = hours + ':' + minutes + ':' + seconds;
}
updateTime();
setInterval(updateTime, 1000);
</script>
""", height=80)

import session_manager
import kb_manager
import rag_engine
import agent_tools
from data.user_data import (
    authenticate,
    get_students,
    get_majors,
    get_grades,
    get_role_display,
    get_all_users,
    add_user,
    update_user,
    delete_user,
    reset_password,
    user_exists,
    submit_registration,
    get_pending_registrations,
    get_all_registrations,
    approve_registration,
    reject_registration,
    submit_password_change,
    get_pending_password_changes,
    get_all_password_changes,
    approve_password_change,
    reject_password_change,
    get_user_by_id,
)
from data.exam_data import exam_db, get_exams_by_major, get_all_courses
from data.schedule_data import schedule_db, get_schedule_dataframe

FAVORITES_FILE = "./user_favorites.json"
TOOL_STATS_FILE = "./tool_stats.json"


def load_favorites():
    if os.path.exists(FAVORITES_FILE):
        try:
            with open(FAVORITES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_favorites(favs):
    try:
        with open(FAVORITES_FILE, "w", encoding="utf-8") as f:
            json.dump(favs, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def load_tool_stats():
    if os.path.exists(TOOL_STATS_FILE):
        try:
            with open(TOOL_STATS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"weather": 0, "schedule": 0, "exam": 0, "rag": 0}
    return {"weather": 0, "schedule": 0, "exam": 0, "rag": 0}


def save_tool_stats(stats):
    try:
        with open(TOOL_STATS_FILE, "w", encoding="utf-8") as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def increment_tool_count(tool_name):
    tool_name_map = {
        "get_weather": "weather",
        "get_schedule": "schedule",
        "exam_reminder": "exam",
        "search_regulation": "rag",
        "weather": "weather",
        "schedule": "schedule",
        "exam": "exam",
        "rag": "rag",
    }
    stats = load_tool_stats()
    key = tool_name_map.get(tool_name, tool_name)
    if key in stats:
        stats[key] += 1
    else:
        stats[key] = 1
    save_tool_stats(stats)


def init_app_state():
    session_manager.init_session_state()
    if "user" not in st.session_state:
        st.session_state.user = None
    if "page" not in st.session_state:
        st.session_state.page = "🏠 首页仪表盘"
    if "tool_stats" not in st.session_state:
        st.session_state.tool_stats = load_tool_stats()
    if "_rebuild_confirm" not in st.session_state:
        st.session_state._rebuild_confirm = False


def get_role_pages(role):
    if role == "student":
        return [
            "🏠 首页仪表盘",
            "💬 智能问答",
            "📅 我的课表",
            "⏰ 备考中心",
            "👤 个人中心",
        ]
    elif role == "counselor":
        return [
            "🏠 首页仪表盘",
            "👥 学生概览",
            "💬 智能问答",
            "👤 个人中心",
        ]
    elif role == "admin":
        return [
            "🏠 首页仪表盘",
            "👥 用户管理",
            "📚 知识库管理",
            "📊 系统看板",
            "👤 个人中心",
        ]
    return ["🏠 首页仪表盘"]


def render_login_page():
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div style="text-align:center; padding:2rem 0;">
            <h1>🎓 CampusIQ</h1>
            <p style="color:#666; font-size:1.1rem;">智能校园助手</p>
        </div>
        """, unsafe_allow_html=True)

        tab_login, tab_register = st.tabs(["🔑 登录", "📝 学生注册"])

        with tab_login:
            with st.form("login_form", clear_on_submit=False):
                st.subheader("用户登录")
                user_id = st.text_input("学号 / 工号", placeholder="请输入学号或工号")
                password = st.text_input("密码", type="password", placeholder="请输入密码")

                col_submit, col_reset = st.columns(2)
                with col_submit:
                    submitted = st.form_submit_button("登 录", use_container_width=True, type="primary")
                with col_reset:
                    st.form_submit_button("重 置", use_container_width=True)

                if submitted:
                    if not user_id or not password:
                        st.error("请输入学号/工号和密码")
                    else:
                        user = authenticate(user_id, password)
                        if user:
                            st.session_state.user = user
                            st.session_state.sessions = {}
                            st.session_state.current_session = None
                            st.session_state.memories = {}
                            session_manager.init_session_state()
                            st.session_state.page = "🏠 首页仪表盘"
                            st.success(f"欢迎回来，{user['name']}！")
                            st.rerun()
                        else:
                            st.error("学号/工号或密码错误")

            with st.expander("📋 测试账号"):
                st.markdown("""
                **学生账号：**
                - 学号：`2024001`  密码：`123` （计算机科学与技术 2024级）
                - 学号：`2024003`  密码：`123` （计算机科学与技术 2024级）

                **辅导员账号：**
                - 工号：`T001`  密码：`123`

                **管理员账号：**
                - 工号：`admin`  密码：`admin123`
                """)

        with tab_register:
            st.subheader("学生自助注册")
            st.caption("注册后需等待管理员审核通过方可登录")

            reg_col1, reg_col2 = st.columns(2)
            with reg_col1:
                reg_id = st.text_input("学号", key="reg_student_id_login")
                reg_name = st.text_input("姓名", key="reg_student_name_login")
                reg_password = st.text_input("密码", type="password", key="reg_student_pwd_login")
                reg_password2 = st.text_input("确认密码", type="password", key="reg_student_pwd2_login")

            with reg_col2:
                available_majors = sorted(list(set(k[0] for k in schedule_db.keys())))
                reg_major = st.selectbox("专业", available_majors, key="reg_student_major_login")
                available_grades = sorted(list(set(k[1] for k in schedule_db.keys())))
                reg_grade = st.selectbox("年级", available_grades, key="reg_student_grade_login")

            if st.button("📝 提交注册申请", type="primary", key="reg_submit_login", use_container_width=True):
                if not reg_id or not reg_name or not reg_password:
                    st.error("请填写完整信息")
                elif reg_password != reg_password2:
                    st.error("两次密码不一致")
                else:
                    user_data = {
                        "id": reg_id,
                        "name": reg_name,
                        "password": reg_password,
                        "major": reg_major,
                        "grade": reg_grade,
                        "gpa": 0.0,
                    }
                    result = submit_registration(user_data)
                    if result["status"] == "success":
                        st.success(result["message"])
                        st.balloons()
                    else:
                        st.error(result["message"])


def render_sidebar():
    user = st.session_state.get("user")
    if not user:
        return

    role = user["role"]
    pages = get_role_pages(role)

    with st.sidebar:
        st.title("🎓 CampusIQ")
        st.caption("智能校园助手")
        st.divider()

        current_page = st.session_state.get("page", pages[0])
        if current_page not in pages:
            current_page = pages[0]

        selected = st.radio(
            "功能导航",
            pages,
            index=pages.index(current_page) if current_page in pages else 0,
            key="nav_radio",
        )
        st.session_state.page = selected

        if selected in ["💬 智能问答"]:
            st.divider()
            if st.button("➕ 新建对话", use_container_width=True):
                session_manager.create_session()
                st.rerun()

            st.subheader("对话列表")
            sessions = st.session_state.get("sessions", {})
            current = st.session_state.get("current_session")

            for sid in sorted(
                sessions.keys(),
                key=lambda x: sessions[x].get("created_at", ""),
                reverse=True,
            ):
                sess = sessions[sid]
                col1, col2 = st.columns([5, 1])
                with col1:
                    label = f"{'📌 ' if sid == current else ''}{sess.get('name', '新对话')}"
                    if st.button(label, key=f"session_{sid}", use_container_width=True):
                        session_manager.switch_session(sid)
                        st.rerun()
                with col2:
                    if st.button("🗑️", key=f"del_{sid}"):
                        session_manager.delete_session(sid)
                        st.rerun()

        st.divider()

        user_info_html = '<div class="sidebar-user-info">'
        user_info_html += f"<p><strong>👤 {user['name']}</strong></p>"
        user_info_html += f"<p style='font-size:0.85rem; color:#666; margin:0;'>{get_role_display(user.get('role', ''))}</p>"
        if user.get('major'):
            user_info_html += f"<p style='font-size:0.8rem; color:#888; margin:0;'>{user.get('major','')} {user.get('grade','')}</p>"
        if user.get('department'):
            user_info_html += f"<p style='font-size:0.8rem; color:#888; margin:0;'>{user.get('department','')}</p>"
        user_info_html += '</div>'

        st.markdown(user_info_html, unsafe_allow_html=True)

        if st.button("🚪 退出登录", use_container_width=True):
            st.session_state.user = None
            st.session_state.sessions = {}
            st.session_state.current_session = None
            st.session_state.memories = {}
            st.session_state.page = "🏠 首页仪表盘"
            st.rerun()


def get_current_week():
    return min(18, max(1, datetime.date.today().isocalendar()[1] - 34))


def get_today_weekday():
    return datetime.date.today().weekday()


def render_dashboard():
    user = st.session_state.get("user", {})
    user_role = user.get("role", "student")
    st.title(f"👋 你好，{user.get('name', '同学')}！")
    st.caption("欢迎使用 CampusIQ 智能校园助手")

    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.markdown('<div class="weather-card">', unsafe_allow_html=True)
        try:
            weather_result = agent_tools.get_weather.invoke({"city": "武汉"})
            st.subheader("🌤️ 今日天气")
            st.write(weather_result)
        except Exception:
            st.subheader("🌤️ 今日天气")
            st.write("武汉今天晴，温度32℃。天气炎热，注意防晒补水。")
        st.markdown('</div>', unsafe_allow_html=True)

        now = datetime.datetime.now()
        st.markdown(f"""
        <div class="card" style="margin-top:1rem;">
            <h3>📅 {now.strftime('%Y年%m月%d日')}</h3>
            <p>星期{'一二三四五六日'[now.weekday()]} | 第 {get_current_week()} 教学周</p>
        </div>
        """, unsafe_allow_html=True)

    with col_right:
        if user_role == "admin":
            all_users = get_all_users()
            student_count = len([u for u in all_users if u.get("role") == "student"])
            counselor_count = len([u for u in all_users if u.get("role") == "counselor"])
            stats = kb_manager.get_kb_stats(force_init=False)
            st.metric("👥 总用户数", len(all_users))
            st.metric("🎓 学生数", student_count)
            st.metric("👨‍🏫 辅导员数", counselor_count)
            st.metric("📚 知识库文档", stats.get("docs", 0))
        else:
            stats = kb_manager.get_kb_stats(force_init=False)
            st.metric("📚 知识库文档", stats.get("docs", 0))
            st.metric("📄 知识切片", stats.get("chunks", 0))

    st.divider()

    if user_role == "student" and user.get("major"):
        st.subheader("📚 今日课表")
        try:
            matched_key = _match_schedule_key(user["major"], user.get("grade", ""))
            if matched_key:
                week = get_current_week()
                weeks = schedule_db[matched_key]
                if week <= len(weeks):
                    week_data = weeks[week - 1]
                    weekday = get_today_weekday()
                    day_names = ["周一", "周二", "周三", "周四", "周五"]

                    if weekday < 5:
                        day_name = day_names[weekday]
                        st.caption(f"{day_name} · 第{week}周")

                        courses = week_data.get(day_name, [])
                        if courses:
                            schedule_rows = []
                            for c in courses:
                                schedule_rows.append({
                                    "节次": c["time_slot"],
                                    "课程": c["course_name"],
                                    "教师": c["teacher"],
                                    "地点": c["classroom"],
                                })
                            df = pd.DataFrame(schedule_rows)
                            st.table(df)
                        else:
                            st.info("今天没有课，好好休息吧！")
                    else:
                        st.info("今天是周末，没有课程安排。")
        except Exception as e:
            st.warning(f"加载课表失败：{e}")

    if user_role == "student":
        st.divider()
        st.subheader("⏰ 最近考试")

        today = datetime.date.today()
        user_major = user.get("major", "")
        if user_major:
            all_exams = get_exams_by_major(None)
            exam_list = {}
            for name, info in all_exams.items():
                for m in info.get("major", []):
                    if m in user_major:
                        exam_list[name] = info
                        break
        else:
            exam_list = exam_db

        upcoming = []
        for course, info in exam_list.items():
            exam_date = datetime.datetime.strptime(info["date"], "%Y-%m-%d").date()
            days_left = (exam_date - today).days
            if days_left >= 0:
                upcoming.append((course, days_left, info["date"], info["key_points"]))

        upcoming.sort(key=lambda x: x[1])

        if upcoming:
            cols = st.columns(min(3, len(upcoming)))
            for i, (course, days, date, _) in enumerate(upcoming[:3]):
                with cols[i]:
                    total_review_days = 30
                    progress = max(0, min(100, ((total_review_days - days) / total_review_days) * 100))
                    st.markdown(f"""
                    <div class="exam-card">
                        <h4>📖 {course}</h4>
                        <p style="color:#666; font-size:0.9rem;">考试日期：{date}</p>
                        <h2 style="color:#667eea; margin:0.5rem 0;">{days} 天</h2>
                    </div>
                    """, unsafe_allow_html=True)
                    st.progress(progress / 100)
        else:
            st.info("近期没有安排考试。")

    st.divider()
    st.subheader("⚡ 快捷功能")
    quick_pages = [p for p in get_role_pages(user_role) if p != "🏠 首页仪表盘"]
    cols = st.columns(min(len(quick_pages), 4))
    for i, page_name in enumerate(quick_pages[:4]):
        with cols[i]:
            if st.button(page_name, use_container_width=True, type="primary"):
                st.session_state.page = page_name
                st.rerun()


def render_qa_page():
    st.title("💬 智能问答")
    st.caption("校园助手 - 支持规章制度查询、课表、天气、考试等")

    if not st.session_state.get("current_session"):
        session_manager.create_session("新对话")

    messages = session_manager.get_messages()

    for msg in messages:
        with st.chat_message(msg["role"]):
            if "tool_steps" in msg and msg["tool_steps"]:
                for step in msg["tool_steps"]:
                    st.markdown(f"""
                    <div class="tool-call-card">
                        🔧 调用工具：<strong>{step['tool']}</strong>
                        <br>参数：{step['input']}
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown(msg["content"])

            if "sources" in msg and msg["sources"]:
                with st.expander("📖 查看引用"):
                    for src in msg["sources"]:
                        st.write(f"- 📄 {src}")

    if prompt := st.chat_input("请问我能帮你什么？"):
        _process_question(prompt)


def _stream_text(text, delay=0.008):
    import time
    for char in text:
        yield char
        time.sleep(delay)


def _process_question(prompt):
    import agent_tools
    with st.chat_message("user"):
        st.markdown(prompt)

    session_manager.add_message("user", prompt)

    with st.chat_message("assistant"):
        session_id = st.session_state.current_session

        tool_steps = []
        sources = []
        final_answer = ""

        answer_placeholder = st.empty()
        full_answer = ""

        answer_placeholder.markdown("🤔 思考中...")

        try:
            chat_history = []
            messages = session_manager.get_messages()
            for m in messages[-6:]:
                from langchain_core.messages import HumanMessage, AIMessage
                if m["role"] == "user":
                    chat_history.append(HumanMessage(content=m["content"]))
                else:
                    chat_history.append(AIMessage(content=m["content"]))

            answer_placeholder.markdown("📚 正在检索知识库...")
            kb_result = rag_engine.retrieve_knowledge(prompt)
            knowledge_context = kb_result.get("context", "")
            sources = kb_result.get("sources", [])
            increment_tool_count("rag")

            use_rag_fallback = False
            rag_error = None
            first_content = True

            try:
                agent_answer = ""
                answer_placeholder.markdown("🤔 思考中...")
                for event in agent_tools.run_agent_with_stream(prompt, chat_history, knowledge_context=knowledge_context):
                    if event["type"] == "tool_call":
                        tool_name = event["tool"]
                        increment_tool_count(tool_name)
                        tool_steps.append({"tool": tool_name, "input": event["input"]})
                        if first_content:
                            answer_placeholder.empty()
                            first_content = False
                        st.markdown(f"""
                        <div class="tool-call-card">
                            🔧 调用工具：<strong>{tool_name}</strong>
                            <br>参数：{event.get('input', {})}
                        </div>
                        """, unsafe_allow_html=True)

                    elif event["type"] == "answer":
                        agent_answer = event["content"]
                        if first_content:
                            answer_placeholder.empty()
                            first_content = False
                        for char in _stream_text(agent_answer):
                            full_answer += char
                            answer_placeholder.markdown(full_answer + "▌")

                    elif event["type"] == "end":
                        final_answer = event["answer"]
                        tool_logs = event.get("tool_logs", [])
                        fallback_keywords = ["无法回答", "暂无", "抱歉", "超出", "不在", "范围", "不能查询", "不支持", "不清楚", "没有相关", "无法查询"]
                        should_fallback = not final_answer or any(kw in final_answer for kw in fallback_keywords)
                        if should_fallback:
                            use_rag_fallback = True
                        else:
                            answer_placeholder.markdown(full_answer)

            except Exception as agent_err:
                use_rag_fallback = True
                rag_error = agent_err

            if use_rag_fallback:
                increment_tool_count("rag")
                full_answer = ""
                answer_placeholder.empty()
                answer_placeholder.markdown("📚 正在查询知识库...")

                first_rag_token = True
                for event in rag_engine.stream_rag_query(prompt, session_id):
                    if event["type"] == "token":
                        if first_rag_token:
                            answer_placeholder.empty()
                            first_rag_token = False
                        full_answer += event["content"]
                        answer_placeholder.markdown(full_answer + "▌")
                    elif event["type"] == "end":
                        final_answer = event["answer"]
                        sources = event.get("sources", [])
                        answer_placeholder.markdown(full_answer)

        except Exception as e:
            final_answer = f"抱歉，处理出错：{str(e)}"
            answer_placeholder.markdown(final_answer)

        if sources:
            with st.expander("📖 查看引用"):
                for src in sources:
                    st.write(f"- 📄 {src}")

    session_manager.add_message("assistant", final_answer, sources=sources if sources else [])
    if tool_steps:
        sid = st.session_state.current_session
        msgs = st.session_state.sessions[sid]["messages"]
        msgs[-1]["tool_steps"] = tool_steps
        session_manager.save_sessions()


def _match_schedule_key(user_major, user_grade):
    if not user_major:
        return None

    import re

    def _extract_grade(grade_str):
        if not grade_str:
            return None
        match = re.search(r'20\d{2}', grade_str)
        if match:
            return match.group() + "级"
        match = re.search(r'(\d{2})\d{1,2}', grade_str)
        if match:
            return "20" + match.group(1) + "级"
        return None

    if (user_major, user_grade) in schedule_db:
        return (user_major, user_grade)

    extracted_grade = _extract_grade(user_grade)

    for (major, grade) in schedule_db.keys():
        if grade == user_grade and major in user_major:
            return (major, grade)

    if extracted_grade:
        for (major, grade) in schedule_db.keys():
            if grade == extracted_grade and major in user_major:
                return (major, grade)

    for (major, grade) in schedule_db.keys():
        if major in user_major:
            return (major, grade)

    return None


def render_schedule_page():
    st.title("📅 我的课表")
    st.caption("查询并管理你的课程表")

    user = st.session_state.get("user", {})
    user_role = user.get("role", "")
    majors = sorted(list(set(k[0] for k in schedule_db.keys())))
    grades = sorted(list(set(k[1] for k in schedule_db.keys())))

    if user_role == "student":
        user_major = user.get("major", "")
        user_grade = user.get("grade", "")

        col_semester, col_week = st.columns(2)
        with col_semester:
            semester = st.selectbox("学期", ["2024-2025学年第一学期", "2024-2025学年第二学期"], index=0)
        with col_week:
            week = st.number_input("周次", min_value=1, max_value=18, value=get_current_week())

        matched_key = _match_schedule_key(user_major, user_grade)
        if matched_key:
            df = get_schedule_dataframe(matched_key[0], matched_key[1], week)
            if df is not None:
                st.success(f"📚 {user_major} {user_grade} 第{week}周课表")
                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "节次": st.column_config.TextColumn("节次", width="small"),
                    }
                )

                today_idx = get_today_weekday()
                day_names = ["周一", "周二", "周三", "周四", "周五"]
                if today_idx < 5:
                    st.info(f"📌 今天是{day_names[today_idx]}")
            else:
                st.warning("暂无你的课表数据")
        else:
            st.warning("未找到你的专业年级课表数据，请联系管理员")
    else:
        default_major = user.get("major", majors[0]) if user.get("major") in majors else majors[0]
        default_grade = user.get("grade", grades[0]) if user.get("grade") in grades else grades[0]

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            major = st.selectbox("专业", majors, index=majors.index(default_major) if default_major in majors else 0)
        with col2:
            grade = st.selectbox("年级", grades, index=grades.index(default_grade) if default_grade in grades else 0)
        with col3:
            semester = st.selectbox("学期", ["2024-2025学年第一学期", "2024-2025学年第二学期"], index=0)
        with col4:
            week = st.number_input("周次", min_value=1, max_value=18, value=get_current_week())

        if st.button("🔍 查询课表", type="primary"):
            df = get_schedule_dataframe(major, grade, week)
            if df is not None:
                st.success(f"已加载 {major} {grade} 第{week}周课表")
                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "节次": st.column_config.TextColumn("节次", width="small"),
                    }
                )

                today_idx = get_today_weekday()
                day_names = ["周一", "周二", "周三", "周四", "周五"]
                if today_idx < 5:
                    st.info(f"📌 今天是{day_names[today_idx]}")
            else:
                st.warning("暂无该专业年级的课表数据")


def render_exam_page():
    st.title("⏰ 备考中心")
    st.caption("考试倒计时与复习重点")

    user = st.session_state.get("user", {})
    user_id = user.get("id", "guest")
    user_role = user.get("role", "")
    user_major = user.get("major", "")
    favorites = load_favorites()
    user_favs = favorites.get(user_id, [])

    today = datetime.date.today()

    if user_role == "student" and user_major:
        major_exams = get_exams_by_major(user_major)
    else:
        major_exams = exam_db

    all_courses = list(major_exams.keys())

    col_filter, col_sort = st.columns([2, 1])
    with col_filter:
        selected_course = st.selectbox(
            "选择考试科目",
            options=["全部考试"] + all_courses,
            index=0,
            help="选择查看特定科目的考试信息"
        )
    with col_sort:
        sort_by = st.selectbox(
            "排序方式",
            options=["按考试时间（最近优先）", "按考试时间（最远优先）", "按课程名称"],
            index=0
        )

    st.divider()

    exam_list = []
    if selected_course == "全部考试":
        for course, info in major_exams.items():
            exam_date = datetime.datetime.strptime(info["date"], "%Y-%m-%d").date()
            days_left = (exam_date - today).days
            exam_list.append((course, days_left, info["date"], info["key_points"]))
    else:
        info = major_exams[selected_course]
        exam_date = datetime.datetime.strptime(info["date"], "%Y-%m-%d").date()
        days_left = (exam_date - today).days
        exam_list.append((selected_course, days_left, info["date"], info["key_points"]))

    if sort_by == "按考试时间（最近优先）":
        exam_list.sort(key=lambda x: x[1])
    elif sort_by == "按考试时间（最远优先）":
        exam_list.sort(key=lambda x: x[1], reverse=True)
    else:
        exam_list.sort(key=lambda x: x[0])

    if selected_course == "全部考试":
        upcoming = [e for e in exam_list if e[1] >= 0]
        if upcoming:
            nearest = upcoming[0]
            st.success(f"""
            ⏰ **最近考试提醒**
            
            📖 **{nearest[0]}** - 距离考试还有 **{nearest[1]}** 天
            📅 考试日期：{nearest[2]}
            """)
            st.divider()

    tab1, tab2 = st.tabs(["📋 全部考试", "⭐ 我的收藏"])

    with tab1:
        if not exam_list:
            st.info("暂无考试信息")
        else:
            for course, days, date, key_points in exam_list:
                is_fav = course in user_favs

                with st.container():
                    st.markdown('<div class="exam-card">', unsafe_allow_html=True)
                    col1, col2, col3 = st.columns([3, 2, 1])

                    with col1:
                        st.subheader(f"📖 {course}")
                        st.caption(f"考试日期：{date}")
                        if days > 0:
                            st.info(f"⏳ 距离考试还有 **{days}** 天")
                        elif days == 0:
                            st.error("🎯 今天考试！加油！")
                        else:
                            st.success(f"✅ 已结束 {-days} 天")

                    with col2:
                        total_review_days = 30
                        if days >= 0:
                            progress = max(0, min(100, ((total_review_days - days) / total_review_days) * 100))
                            st.metric("复习进度", f"{int(progress)}%")
                            st.progress(progress / 100)
                        else:
                            st.metric("状态", "已结束")

                    with col3:
                        fav_label = "⭐ 已收藏" if is_fav else "☆ 收藏"
                        if st.button(fav_label, key=f"fav_{course}", use_container_width=True):
                            if is_fav:
                                user_favs.remove(course)
                            else:
                                user_favs.append(course)
                            favorites[user_id] = user_favs
                            save_favorites(favorites)
                            st.rerun()

                    with st.expander("📚 复习重点"):
                        for kp in key_points:
                            st.write(f"- {kp}")

                    st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        fav_exams = [e for e in exam_list if e[0] in user_favs]
        if fav_exams:
            for course, days, date, key_points in fav_exams:
                with st.container():
                    st.markdown('<div class="exam-card">', unsafe_allow_html=True)
                    st.subheader(f"⭐ {course}")
                    st.caption(f"考试日期：{date}")
                    if days > 0:
                        st.info(f"⏳ 距离考试还有 **{days}** 天")
                    elif days == 0:
                        st.error("🎯 今天考试！")
                    else:
                        st.success(f"✅ 已结束 {-days} 天")

                    with st.expander("📚 复习重点"):
                        for kp in key_points:
                            st.write(f"- {kp}")
                    st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("还没有收藏的考试。在「全部考试」中点击收藏按钮添加。")


def render_kb_page():
    st.title("📚 知识库管理")
    st.caption("管理校园规章制度知识库文档")

    stats = kb_manager.get_kb_stats(force_init=True)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📄 文档数量", stats.get("docs", 0))
    with col2:
        st.metric("📝 知识切片", stats.get("chunks", 0))
    with col3:
        emb_status = stats.get("embeddings_status", "not_loaded")
        if emb_status == "ready":
            st.metric("🔍 检索模型", "已就绪")
        elif "error" in emb_status:
            st.metric("🔍 检索模型", "加载失败")
        else:
            st.metric("🔍 检索模型", "qwen3.7-plus")
    with col4:
        st.metric("💾 存储位置", "ChromaDB")

    st.divider()
    st.subheader("📤 上传文档")

    uploaded_file = st.file_uploader(
        "选择规章制度文档",
        type=["pdf", "txt", "md"],
        accept_multiple_files=False,
        help="支持 PDF、TXT、Markdown 格式",
    )

    if uploaded_file:
        if st.button("上传到知识库", type="primary"):
            with st.spinner("正在处理文档并生成向量..."):
                result = kb_manager.add_document(uploaded_file)

            if result.get("status") == "success":
                st.success(f"✅ 上传成功！添加了 {result['chunk_count']} 个知识切片")
                st.balloons()
                st.rerun()
            else:
                st.error(f"❌ 上传失败：{result.get('message', '未知错误')}")

    st.divider()
    st.subheader("📁 已有文档")

    files_info = kb_manager.get_uploaded_files()

    if files_info:
        file_data = []
        for i, f in enumerate(files_info):
            file_data.append({
                "序号": i + 1,
                "文件名": f["name"],
                "切片数": f.get("chunk_count", "-"),
                "上传时间": f.get("upload_time", "-"),
                "状态": f.get("status", "已索引"),
            })

        df = pd.DataFrame(file_data)
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.subheader("⚠️ 危险操作")
        col1, col2 = st.columns(2)
        with col1:
            file_names = [f["name"] for f in files_info]
            selected_file = st.selectbox("选择要删除的文档", file_names)
            if st.button("🗑️ 删除选中文档"):
                if kb_manager.remove_document(selected_file):
                    st.success(f"已删除 {selected_file}")
                    st.rerun()
                else:
                    st.error("删除失败")
        with col2:
            st.warning("重建向量库将清空所有已索引的文档切片，请谨慎操作！")
            if st.button("🔄 重建向量库"):
                st.session_state._rebuild_confirm = True

        if st.session_state.get("_rebuild_confirm"):
            st.warning("确定要重建整个向量库吗？此操作不可恢复！")
            col_yes, col_no = st.columns(2)
            with col_yes:
                if st.button("✅ 确认重建", type="primary"):
                    if kb_manager.rebuild_knowledge_base():
                        st.success("向量库已重建")
                        st.session_state._rebuild_confirm = False
                        st.rerun()
                    else:
                        st.error("重建失败")
            with col_no:
                if st.button("❌ 取消"):
                    st.session_state._rebuild_confirm = False
                    st.rerun()
    else:
        st.info("暂无已上传的文档。请上传校园规章制度文档。")

    st.divider()
    with st.expander("📊 详细状态"):
        st.json(stats)


def render_profile_page():
    st.title("👤 个人中心")
    st.caption("管理你的个人信息和密码")

    user = st.session_state.get("user", {})
    user_id = user.get("id", "")

    col_info, col_pwd = st.columns([1, 1])

    with col_info:
        st.subheader("📋 个人信息")
        st.info(f"**学号/工号**: {user.get('id', '-')}")
        st.info(f"**姓名**: {user.get('name', '-')}")
        st.info(f"**角色**: {get_role_display(user.get('role', ''))}")
        if user.get("role") == "student":
            st.info(f"**专业**: {user.get('major', '-')}")
            st.info(f"**年级**: {user.get('grade', '-')}")
            st.info(f"**GPA**: {user.get('gpa', '-')}")
        elif user.get("role") == "counselor":
            st.info(f"**部门**: {user.get('department', '-')}")

    with col_pwd:
        st.subheader("🔑 修改密码")
        st.caption("密码修改需经管理员审核后生效")

        with st.form("change_password_form"):
            old_pwd = st.text_input("原密码", type="password")
            new_pwd = st.text_input("新密码", type="password")
            confirm_pwd = st.text_input("确认新密码", type="password")

            submitted = st.form_submit_button("提交修改申请", type="primary", use_container_width=True)

            if submitted:
                if not old_pwd or not new_pwd:
                    st.error("请填写完整信息")
                elif new_pwd != confirm_pwd:
                    st.error("两次输入的新密码不一致")
                else:
                    result = submit_password_change(user_id, old_pwd, new_pwd)
                    if result["status"] == "success":
                        st.success(result["message"])
                    else:
                        st.error(result["message"])

    st.divider()
    st.subheader("📝 我的申请记录")

    all_regs = get_all_registrations()
    my_regs = [r for r in all_regs if r["id"] == user_id]
    all_pwd_changes = get_all_password_changes()
    my_pwd_changes = [c for c in all_pwd_changes if c["user_id"] == user_id]

    if my_regs or my_pwd_changes:
        if my_regs:
            st.markdown("**注册申请：**")
            for r in my_regs:
                status_text = {
                    "pending": "⏳ 待审核",
                    "approved": "✅ 已通过",
                    "rejected": "❌ 已拒绝",
                }.get(r["status"], r["status"])
                st.write(f"- 提交时间：{r.get('submit_time', '-')} | 状态：{status_text}")
                if r.get("reject_reason"):
                    st.caption(f"  拒绝原因：{r['reject_reason']}")

        if my_pwd_changes:
            st.markdown("**密码修改申请：**")
            for c in my_pwd_changes:
                status_text = {
                    "pending": "⏳ 待审核",
                    "approved": "✅ 已通过",
                    "rejected": "❌ 已拒绝",
                }.get(c["status"], c["status"])
                st.write(f"- 提交时间：{c.get('submit_time', '-')} | 状态：{status_text}")
                if c.get("reject_reason"):
                    st.caption(f"  拒绝原因：{c['reject_reason']}")
    else:
        st.info("暂无申请记录")


def render_user_management():
    st.title("👥 用户管理")
    st.caption("管理系统用户账号")

    tab_add, tab_list, tab_pending = st.tabs(["➕ 添加用户", "📋 用户列表", "⏳ 待审核"])

    with tab_add:
        st.subheader("添加新用户")

        col1, col2 = st.columns(2)
        with col1:
            new_id = st.text_input("学号/工号", key="new_user_id")
            new_name = st.text_input("姓名", key="new_user_name")
            new_role = st.selectbox("角色", ["student", "counselor"], format_func=lambda x: get_role_display(x), key="new_user_role")
            new_password = st.text_input("初始密码", value="123456", key="new_user_pwd")

        with col2:
            if new_role == "student":
                available_majors = sorted(list(set(k[0] for k in schedule_db.keys())))
                available_grades = sorted(list(set(k[1] for k in schedule_db.keys())))
                new_major = st.selectbox("专业", available_majors, key="new_user_major")
                new_grade = st.selectbox("年级", available_grades, key="new_user_grade")
                new_gpa = st.number_input("GPA", min_value=0.0, max_value=4.0, value=3.0, step=0.1, key="new_user_gpa")
            else:
                new_department = st.text_input("学院/部门", key="new_user_dept")

        if st.button("✅ 添加用户", type="primary"):
            if not new_id or not new_name:
                st.error("请填写学号/工号和姓名")
            else:
                user_data = {
                    "id": new_id,
                    "name": new_name,
                    "role": new_role,
                    "password": new_password,
                }
                if new_role == "student":
                    user_data["major"] = new_major
                    user_data["grade"] = new_grade
                    user_data["gpa"] = float(new_gpa)
                else:
                    user_data["department"] = new_department

                result = add_user(user_data)
                if result["status"] == "success":
                    st.success(result["message"])
                    st.rerun()
                else:
                    st.error(result["message"])

    with tab_list:
        st.subheader("用户列表")

        users = get_all_users()

        filter_role = st.multiselect(
            "筛选角色",
            ["student", "counselor", "admin"],
            default=["student", "counselor", "admin"],
            format_func=lambda x: get_role_display(x),
            key="user_filter_role",
        )

        filtered_users = [u for u in users if u["role"] in filter_role]

        st.info(f"共 {len(filtered_users)} 名用户")

        for i, user in enumerate(filtered_users):
            editing_key = f"editing_{user['id']}"
            is_editing = st.session_state.get(editing_key, False)

            with st.expander(
                f"{'🎓' if user['role'] == 'student' else '👨‍🏫' if user['role'] == 'counselor' else '🔐'} "
                f"{user['name']} ({user['id']}) - {get_role_display(user['role'])}"
                f"{' (编辑中)' if is_editing else ''}"
            ):
                if is_editing:
                    st.subheader("✏️ 编辑用户信息")
                    edit_col1, edit_col2 = st.columns(2)
                    with edit_col1:
                        edit_name = st.text_input("姓名", value=user["name"], key=f"edit_name_{user['id']}")
                        edit_role = st.selectbox(
                            "角色",
                            ["student", "counselor", "admin"] if user["id"] != "admin" else ["admin"],
                            index=["student", "counselor", "admin"].index(user["role"]) if user["role"] in ["student", "counselor", "admin"] else 0,
                            format_func=lambda x: get_role_display(x),
                            key=f"edit_role_{user['id']}",
                            disabled=(user["id"] == "admin"),
                        )
                    with edit_col2:
                        if edit_role == "student":
                            available_majors = sorted(list(set(k[0] for k in schedule_db.keys())))
                            available_grades = sorted(list(set(k[1] for k in schedule_db.keys())))
                            edit_major = st.selectbox(
                                "专业",
                                available_majors,
                                index=available_majors.index(user.get("major", available_majors[0])) if user.get("major") in available_majors else 0,
                                key=f"edit_major_{user['id']}",
                            )
                            edit_grade = st.selectbox(
                                "年级",
                                available_grades,
                                index=available_grades.index(user.get("grade", available_grades[0])) if user.get("grade") in available_grades else 0,
                                key=f"edit_grade_{user['id']}",
                            )
                            edit_gpa = st.number_input(
                                "GPA",
                                min_value=0.0,
                                max_value=4.0,
                                value=float(user.get("gpa", 3.0)),
                                step=0.1,
                                key=f"edit_gpa_{user['id']}",
                            )
                        else:
                            edit_department = st.text_input(
                                "学院/部门",
                                value=user.get("department", ""),
                                key=f"edit_dept_{user['id']}",
                            )

                    btn_col1, btn_col2 = st.columns(2)
                    with btn_col1:
                        if st.button("✅ 保存修改", type="primary", key=f"save_edit_{user['id']}"):
                            update_data = {
                                "name": edit_name,
                                "role": edit_role,
                            }
                            if edit_role == "student":
                                update_data["major"] = edit_major
                                update_data["grade"] = edit_grade
                                update_data["gpa"] = float(edit_gpa)
                            else:
                                update_data["department"] = edit_department
                                update_data["major"] = None
                                update_data["grade"] = None
                                update_data["gpa"] = None

                            result = update_user(user["id"], update_data)
                            if result["status"] == "success":
                                st.success("用户信息更新成功")
                                st.session_state[editing_key] = False
                                st.rerun()
                            else:
                                st.error(result["message"])
                    with btn_col2:
                        if st.button("❌ 取消", key=f"cancel_edit_{user['id']}"):
                            st.session_state[editing_key] = False
                            st.rerun()
                else:
                    col1, col2, col3, col4 = st.columns([3, 1, 1, 1])

                    with col1:
                        st.write(f"**学号/工号**: {user['id']}")
                        st.write(f"**姓名**: {user['name']}")
                        st.write(f"**角色**: {get_role_display(user['role'])}")
                        if user["role"] == "student":
                            st.write(f"**专业**: {user.get('major', '-')}")
                            st.write(f"**年级**: {user.get('grade', '-')}")
                            st.write(f"**GPA**: {user.get('gpa', '-')}")
                        else:
                            st.write(f"**部门**: {user.get('department', '-')}")

                    with col2:
                        if user["id"] != "admin":
                            if st.button("✏️ 编辑", key=f"edit_user_{i}"):
                                st.session_state[editing_key] = True
                                st.rerun()
                        else:
                            st.caption("管理员账号")

                    with col3:
                        if st.button("🔑 重置密码", key=f"reset_pwd_{i}"):
                            result = reset_password(user["id"])
                            if result["status"] == "success":
                                st.success("密码已重置为 123456")
                            else:
                                st.error(result["message"])

                    with col4:
                        if user["id"] != "admin":
                            if st.button("🗑️ 删除", key=f"del_user_{i}"):
                                result = delete_user(user["id"])
                                if result["status"] == "success":
                                    st.success(result["message"])
                                    st.rerun()
                                else:
                                    st.error(result["message"])
                        else:
                            st.caption("不可删除")

    with tab_pending:
        st.subheader("待审核申请")

        pending_regs = get_pending_registrations()
        pending_pwds = get_pending_password_changes()

        st.info(f"待审核注册申请：{len(pending_regs)} 份 | 待审核密码修改：{len(pending_pwds)} 份")

        if pending_regs:
            st.markdown("### 📝 注册申请")
            for i, reg in enumerate(pending_regs):
                with st.container():
                    st.markdown('<div class="exam-card">', unsafe_allow_html=True)
                    col_info, col_actions = st.columns([3, 1])
                    with col_info:
                        st.write(f"**学号**: {reg['id']}")
                        st.write(f"**姓名**: {reg['name']}")
                        st.write(f"**专业**: {reg.get('major', '-')}")
                        st.write(f"**年级**: {reg.get('grade', '-')}")
                        st.caption(f"提交时间：{reg.get('submit_time', '-')}")
                    with col_actions:
                        if st.button("✅ 通过", key=f"approve_reg_{i}", type="primary"):
                            result = approve_registration(reg["id"])
                            if result["status"] == "success":
                                st.success(result["message"])
                                st.rerun()
                            else:
                                st.error(result["message"])
                        if st.button("❌ 拒绝", key=f"reject_reg_{i}"):
                            result = reject_registration(reg["id"], "不符合要求")
                            if result["status"] == "success":
                                st.success(result["message"])
                                st.rerun()
                            else:
                                st.error(result["message"])
                    st.markdown('</div>', unsafe_allow_html=True)
                    st.divider()
        else:
            st.info("暂无待审核的注册申请")

        if pending_pwds:
            st.markdown("### 🔑 密码修改申请")
            for i, pwd in enumerate(pending_pwds):
                with st.container():
                    st.markdown('<div class="exam-card">', unsafe_allow_html=True)
                    col_info, col_actions = st.columns([3, 1])
                    with col_info:
                        st.write(f"**学号/工号**: {pwd['user_id']}")
                        st.write(f"**姓名**: {pwd['user_name']}")
                        st.caption(f"提交时间：{pwd.get('submit_time', '-')}")
                    with col_actions:
                        if st.button("✅ 通过", key=f"approve_pwd_{i}", type="primary"):
                            result = approve_password_change(pwd["user_id"])
                            if result["status"] == "success":
                                st.success(result["message"])
                                st.rerun()
                            else:
                                st.error(result["message"])
                        if st.button("❌ 拒绝", key=f"reject_pwd_{i}"):
                            result = reject_password_change(pwd["user_id"], "不符合要求")
                            if result["status"] == "success":
                                st.success(result["message"])
                                st.rerun()
                            else:
                                st.error(result["message"])
                    st.markdown('</div>', unsafe_allow_html=True)
                    st.divider()
        else:
            st.info("暂无待审核的密码修改申请")


def render_dashboard_admin():
    st.title("📊 系统看板")
    st.caption("系统运行数据与统计")

    tool_stats = load_tool_stats()
    sessions = session_manager.load_all_sessions()

    total_messages = 0
    for sid, sess in sessions.items():
        total_messages += len(sess.get("messages", []))

    total_tool_calls = sum(tool_stats.values())

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("💬 总对话次数", total_messages)
    with col2:
        st.metric("🔧 工具调用次数", total_tool_calls)
    with col3:
        st.metric("👥 活跃用户", "1")
    with col4:
        st.metric("📁 会话数", len(sessions))

    st.divider()
    st.subheader("📈 工具调用分布")

    tool_names = {
        "weather": "天气查询",
        "schedule": "课表查询",
        "exam": "考试查询",
        "rag": "知识库问答",
    }

    chart_data = []
    for key, name in tool_names.items():
        chart_data.append({
            "工具": name,
            "调用次数": tool_stats.get(key, 0),
        })

    df = pd.DataFrame(chart_data)
    fig = px.bar(
        df,
        x="工具",
        y="调用次数",
        color="工具",
        title="各功能调用次数统计",
        text_auto=True,
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("📝 会话列表")

    session_list = []
    for sid, sess in sessions.items():
        user_id = sess.get("user_id", "未知")
        role = sess.get("role", "未知")
        role_display = get_role_display(role)
        msg_count = len(sess.get("messages", []))
        session_list.append({
            "id": sid,
            "name": sess.get("name", "新对话"),
            "user_id": user_id,
            "role": role_display,
            "messages": msg_count,
            "created_at": sess.get("created_at", ""),
        })

    session_list.sort(key=lambda x: x["created_at"], reverse=True)

    if session_list:
        for i, sess in enumerate(session_list[:20]):
            with st.expander(f"💬 {sess['name']} | 👤 {sess['user_id']} ({sess['role']}) | 📅 {sess['created_at']} | 💬 {sess['messages']}条消息"):
                full_sess = sessions.get(sess["id"], {})
                messages = full_sess.get("messages", [])
                for msg in messages:
                    role_label = "🧑 用户" if msg["role"] == "user" else "🤖 助手"
                    st.markdown(f"**{role_label}**: {msg['content']}")
                    if "tool_steps" in msg and msg["tool_steps"]:
                        for step in msg["tool_steps"]:
                            st.caption(f"🔧 调用工具: {step['tool']}")
                    if "sources" in msg and msg["sources"]:
                        st.caption(f"📖 引用来源: {', '.join(msg['sources'])}")
                    st.caption("---")
    else:
        st.info("暂无会话记录。")


def render_student_overview():
    st.title("👥 学生概览")
    st.caption("学生信息与成绩统计")

    majors = get_majors()
    grades = get_grades()

    col1, col2 = st.columns(2)
    with col1:
        filter_major = st.selectbox("筛选专业", ["全部"] + majors)
    with col2:
        filter_grade = st.selectbox("筛选年级", ["全部"] + grades)

    major_param = None if filter_major == "全部" else filter_major
    grade_param = None if filter_grade == "全部" else filter_grade

    students = get_students(major_param, grade_param)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("👨‍🎓 学生总数", len(students))
    with col2:
        if students:
            avg_gpa = sum(s.get("gpa", 0) for s in students) / len(students)
            st.metric("📊 平均 GPA", f"{avg_gpa:.2f}")
        else:
            st.metric("📊 平均 GPA", "-")
    with col3:
        if students:
            max_gpa = max(s.get("gpa", 0) for s in students)
            st.metric("🏆 最高 GPA", f"{max_gpa:.2f}")
        else:
            st.metric("🏆 最高 GPA", "-")

    st.divider()
    st.subheader("📋 学生列表")

    if students:
        student_data = []
        for s in students:
            student_data.append({
                "学号": s["id"],
                "姓名": s["name"],
                "专业": s["major"],
                "年级": s["grade"],
                "GPA": s.get("gpa", "-"),
            })

        df = pd.DataFrame(student_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("没有找到符合条件的学生。")

    st.divider()
    st.subheader("📊 GPA 分布")

    if students:
        gpas = [s.get("gpa", 0) for s in students]
        df_gpa = pd.DataFrame({"GPA": gpas})
        fig = px.histogram(
            df_gpa,
            x="GPA",
            nbins=10,
            title="GPA 分布直方图",
            color_discrete_sequence=["#667eea"],
        )
        fig.update_layout(bargap=0.1)
        st.plotly_chart(fig, use_container_width=True)


def main():
    init_app_state()

    user = st.session_state.get("user")

    if not user:
        render_login_page()
        return

    render_sidebar()

    page = st.session_state.get("page", "🏠 首页仪表盘")

    if page == "🏠 首页仪表盘":
        render_dashboard()
    elif page == "💬 智能问答":
        render_qa_page()
    elif page == "📅 我的课表":
        render_schedule_page()
    elif page == "⏰ 备考中心":
        render_exam_page()
    elif page == "📚 知识库管理":
        render_kb_page()
    elif page == "📊 系统看板":
        render_dashboard_admin()
    elif page == "👥 学生概览":
        render_student_overview()
    elif page == "👥 用户管理":
        render_user_management()
    elif page == "👤 个人中心":
        render_profile_page()


if __name__ == "__main__":
    main()
