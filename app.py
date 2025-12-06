import streamlit as st
import pandas as pd
import sqlite3
import re
import json
from datetime import datetime, timedelta
import dateparser
from ics import Calendar, Event as IcsEvent

# --- CẤU HÌNH TRANG ---
st.set_page_config(page_title="Smart Event Manager", layout="wide", page_icon="📅")


# --- 1. DATABASE LAYER (SQLITE) ---
def init_db():
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            start_time TEXT NOT NULL,
            location TEXT,
            reminder_minutes INTEGER DEFAULT 0,
            tag TEXT,
            status TEXT DEFAULT 'Upcoming'
        )
    ''')
    conn.commit()
    conn.close()


def db_add_event(name, start_time, location, reminder, tag):
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    c.execute('INSERT INTO events (name, start_time, location, reminder_minutes, tag) VALUES (?, ?, ?, ?, ?)',
              (name, start_time.isoformat(), location, reminder, tag))
    conn.commit()
    conn.close()


def db_get_events(search_query=None, filter_type='All'):
    conn = sqlite3.connect('events.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    query = "SELECT * FROM events WHERE 1=1"
    params = []

    if search_query:
        query += " AND name LIKE ?"
        params.append(f"%{search_query}%")

    now = datetime.now()
    if filter_type == 'Hôm nay':
        start = now.replace(hour=0, minute=0, second=0).isoformat()
        end = now.replace(hour=23, minute=59, second=59).isoformat()
        query += " AND start_time BETWEEN ? AND ?"
        params.extend([start, end])
    elif filter_type == 'Tuần này':
        start = (now - timedelta(days=now.weekday())).isoformat()
        end = (now + timedelta(days=6 - now.weekday())).isoformat()
        query += " AND start_time BETWEEN ? AND ?"
        params.extend([start, end])
    elif filter_type == 'Tháng này':
        query += " AND strftime('%Y-%m', start_time) = ?"
        params.append(now.strftime('%Y-%m'))

    query += " ORDER BY start_time ASC"

    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def db_delete_event(event_id):
    conn = sqlite3.connect('events.db')
    c = conn.cursor()
    c.execute("DELETE FROM events WHERE id=?", (event_id,))
    conn.commit()
    conn.close()


init_db()


# --- 2. NLP ENGINE ---
def smart_parse_event(text):
    text_lower = text.lower()

    # A. Trích xuất Địa điểm
    loc_pattern = r"(?:tại|ở|phòng)\s+([^,]+)"
    loc_match = re.search(loc_pattern, text, re.IGNORECASE)
    location = loc_match.group(1).strip() if loc_match else ""

    # B. Trích xuất Nhắc nhở
    rem_pattern = r"nhắc\s+(?:trước|lại)?\s+(\d+)\s+(phút|giờ)"
    rem_match = re.search(rem_pattern, text_lower)
    reminder_minutes = 0
    if rem_match:
        val = int(rem_match.group(1))
        unit = rem_match.group(2)
        reminder_minutes = val if unit == 'phút' else val * 60

    # C. Trích xuất Thời gian (Xử lý tiếng Việt & Clean Text)
    clean_text = re.sub(loc_pattern, "", text, flags=re.IGNORECASE)
    clean_text = re.sub(rem_pattern, "", clean_text, flags=re.IGNORECASE)
    clean_text = clean_text.replace("nhắc tôi", "").replace("nhắc", "")

    replacements = {
        r"\bmai\b": "ngày mai",
        r"\bmốt\b": "ngày kia",
        r"\bvào\b": "",
        r"\blúc\b": ""
    }
    for pattern, replacement in replacements.items():
        clean_text = re.sub(pattern, replacement, clean_text)

    parsed_date = dateparser.parse(clean_text, languages=['vi'], settings={'PREFER_DATES_FROM': 'future'})
    if not parsed_date:
        parsed_date = datetime.now() + timedelta(hours=1)

    # D. Tên sự kiện
    event_name = clean_text.strip().capitalize()
    if len(event_name) > 50: event_name = event_name[:50] + "..."
    if not event_name: event_name = "Sự kiện mới"

    return event_name, parsed_date, location, reminder_minutes


# --- 3. EXPORT UTILS ---
def export_ics(events):
    c = Calendar()
    for e in events:
        event = IcsEvent()
        event.name = e['name']
        event.begin = e['start_time']
        event.location = e['location']
        c.events.add(event)
    return str(c)


def export_json(events):
    return json.dumps(events, default=str, ensure_ascii=False, indent=2)


# --- 4. NOTIFICATION CHECK ---
def check_notifications(events):
    now = datetime.now()
    alerts = []
    for e in events:
        start = datetime.fromisoformat(e['start_time'])
        rem_min = e['reminder_minutes']
        if rem_min > 0:
            notify_time = start - timedelta(minutes=rem_min)
            # Check trong khoảng 5 phút
            if notify_time <= now <= notify_time + timedelta(minutes=5):
                alerts.append(f"🔔 Nhắc nhở: **{e['name']}** diễn ra lúc {start.strftime('%H:%M')} tại {e['location']}")
    return alerts


# --- 5. UI & LOGIC (PERMANENT LIGHT MODE) ---

# Tiêm CSS Light Mode vĩnh viễn
st.markdown("""
<style>
    /* Nền Chính: Trắng */
    .stApp { background-color: #ffffff; color: #31333F; }

    /* Sidebar: Xám rất nhạt */
    [data-testid="stSidebar"] { 
        background-color: #f8f9fa; 
        border-right: 1px solid #dee2e6; 
    }

    /* Input Fields: Nền trắng, chữ đen, viền xám */
    .stTextInput > div > div > input, .stTextArea textarea, .stSelectbox > div > div {
        color: #31333F;
        background-color: #ffffff;
        border: 1px solid #d6d6d6;
    }
    /* Hiệu ứng Focus màu xanh lá */
    .stTextArea textarea:focus, .stTextInput > div > div > input:focus { 
        border-color: #00d26a !important; 
        box-shadow: 0 0 0 1px #00d26a; 
    }

    /* Expander / Card: Nền trắng, đổ bóng nhẹ */
    div[data-testid="stExpander"] { 
        background-color: #ffffff; 
        border: 1px solid #e0e0e0; 
        border-radius: 8px; 
        box-shadow: 0 4px 6px rgba(0,0,0,0.05); /* Bóng mờ nhẹ */
    }
    div[data-testid="stExpander"] p { color: #555; }

    /* Tiêu đề: Màu đen đậm */
    h1, h2, h3, .stMetricLabel { color: #31333F !important; }

    /* Nút bấm: Màu tối nhẹ để tương phản */
    .stButton > button {
        border-radius: 6px;
        background-color: #f0f2f6;
        color: #31333F;
        border: 1px solid #d6d6d6;
    }
    .stButton > button:hover { 
        background-color: #e0e0e0; 
        border-color: #b0b0b0;
    }
</style>
""", unsafe_allow_html=True)

# SIDEBAR
with st.sidebar:
    st.title("🤖 AI Calendar")
    st.caption("Trợ lý lịch trình thông minh")

    st.markdown("---")

    st.subheader("💬 Nhập liệu nhanh")
    with st.form("nlp_form", clear_on_submit=True):
        raw_text = st.text_area("Gõ lệnh...",
                                placeholder="VD: Họp team lúc 9h sáng mai ở phòng 302, nhắc trước 15 phút",
                                height=100, label_visibility="collapsed")
        submitted = st.form_submit_button("✨ Thêm Sự Kiện", use_container_width=True)

        if submitted and raw_text:
            name, date, loc, rem = smart_parse_event(raw_text)
            db_add_event(name, date, loc, rem, "Công việc")
            date_str = date.strftime("%H:%M %d/%m")
            st.toast(f"✅ Đã thêm: {name} ({date_str})", icon="📅")
            st.rerun()

    st.markdown("---")

    with st.expander("📂 Xuất dữ liệu"):
        all_events = db_get_events()
        if all_events:
            ics_data = export_ics(all_events)
            st.download_button("📥 Tải file .ics", ics_data, "cal.ics", "text/calendar", use_container_width=True)

            json_data = export_json(all_events)
            st.download_button("📥 Tải file .json", json_data, "data.json", "application/json", use_container_width=True)

# MAIN CONTENT
st.title("📅 Quản Lý Sự Kiện")

alerts = check_notifications(all_events)
for alert in alerts:
    st.warning(alert, icon="⏰")

tab1, tab2 = st.tabs(["📋 Danh Sách", "📊 Thống Kê"])

with tab1:
    c1, c2 = st.columns([1, 2])
    with c1:
        filter_mode = st.selectbox("📅 Thời gian:", ["Tất cả", "Hôm nay", "Tuần này", "Tháng này"])
    with c2:
        search_txt = st.text_input("🔍 Tìm kiếm:", placeholder="Nhập tên sự kiện...")

    events = db_get_events(search_txt, filter_mode)

    if events:
        df = pd.DataFrame(events)
        df['start_time'] = pd.to_datetime(df['start_time'])
        df = df.sort_values(by='start_time')

        for _, row in df.iterrows():
            time_display = row['start_time'].strftime('%H:%M - %d/%m/%Y')

            with st.expander(f"📌 {time_display} | {row['name']}"):
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    if row['location']:
                        st.markdown(f"📍 **Tại:** {row['location']}")
                    if row['reminder_minutes'] > 0:
                        st.markdown(f"🔔 **Nhắc trước:** {row['reminder_minutes']} phút")
                    else:
                        st.markdown(f"🔕 *Không nhắc nhở*")

                with col_b:
                    st.write("")
                    if st.button("🗑 Xóa", key=f"del_{row['id']}", use_container_width=True):
                        db_delete_event(row['id'])
                        st.rerun()
    else:
        st.info("Chưa có sự kiện nào. Hãy nhập ở Sidebar bên trái!")

with tab2:
    if all_events:
        df_all = pd.DataFrame(all_events)
        c1, c2, c3 = st.columns(3)
        c1.metric("Tổng sự kiện", len(df_all))

        upcoming = df_all[pd.to_datetime(df_all['start_time']) > datetime.now()]
        c2.metric("Sắp diễn ra", len(upcoming))

        if not upcoming.empty:
            next_ev = upcoming.sort_values('start_time').iloc[0]
            t_next = pd.to_datetime(next_ev['start_time'])
            time_diff = t_next - datetime.now()

            hours_left = int(time_diff.total_seconds() // 3600)
            c3.metric("Tiếp theo", next_ev['name'], delta=f"Còn {hours_left} giờ")

    else:
        st.write("Chưa có dữ liệu thống kê.")