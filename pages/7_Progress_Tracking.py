
import streamlit as st

from utils.ui import load_global_style, page_header
from utils.progress import get_all_progress


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Progress Tracking | careertech.ai",
    page_icon="📈",
    layout="wide"
)

load_global_style()

page_header(
    "Learning Progress Tracking",
    "Monitor your completed skills, remaining skills and learning activities.",
    "📈"
)


# ==========================================
# LOGIN VERIFICATION
# ==========================================

if not st.session_state.get("logged_in", False):
    st.warning("Please log in to view your learning progress.")
    st.stop()

user = st.session_state.get("user")

if not user:
    st.error("User information not found. Please log in again.")
    st.stop()

if isinstance(user, dict):
    user_id = user.get("user_id") or user.get("id")
else:
    user_id = (
        getattr(user, "user_id", None)
        or getattr(user, "id", None)
    )

if not user_id:
    st.error("Student ID not found. Please log in again.")
    st.stop()


# ==========================================
# LOAD PROGRESS FROM MYSQL
# ==========================================

try:
    progress_records = get_all_progress(user_id)

except Exception as error:
    st.error(f"Unable to retrieve learning progress: {error}")
    st.stop()


# ==========================================
# CHECK AVAILABLE RECORDS
# ==========================================

st.divider()

if not progress_records:

    st.info(
        "No learning progress records found yet."
    )

    st.write(
        "Open Learning Roadmap, select your career goal "
        "and start your learning activities. Your progress "
        "will appear here after it is saved."
    )

    st.caption(
        "Your learning activities will be stored in MySQL "
        "under your student account."
    )

    st.stop()


# ==========================================
# CALCULATE OVERALL PROGRESS
# ==========================================

total_skills = len(progress_records)

completed_skills = sum(
    1
    for record in progress_records
    if bool(record["is_completed"])
)

remaining_skills = total_skills - completed_skills

completion_percentage = (
    completed_skills / total_skills * 100
    if total_skills > 0 else 0
)


# ==========================================
# OVERALL LEARNING DASHBOARD
# ==========================================

st.subheader("📊 Overall Learning Progress")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Skills",
        total_skills
    )

with col2:
    st.metric(
        "Completed Skills",
        completed_skills
    )

with col3:
    st.metric(
        "Remaining Skills",
        remaining_skills
    )

with col4:
    st.metric(
        "Completion",
        f"{completion_percentage:.1f}%"
    )

st.progress(
    completion_percentage / 100,
    text=f"Overall Learning Completion: {completion_percentage:.1f}%"
)


# ==========================================
# GROUP PROGRESS BY CAREER
# ==========================================

career_progress = {}

for record in progress_records:

    career_name = record["career_name"]

    if career_name not in career_progress:
        career_progress[career_name] = []

    career_progress[career_name].append(record)


# ==========================================
# CAREER-WISE LEARNING PROGRESS
# ==========================================

st.divider()

st.subheader("🎯 Career-wise Progress")

for career_name, records in career_progress.items():

    career_total = len(records)

    career_completed = sum(
        1
        for record in records
        if bool(record["is_completed"])
    )

    career_remaining = career_total - career_completed

    career_percentage = (
        career_completed / career_total * 100
        if career_total > 0 else 0
    )

    with st.expander(
        f"{career_name} - {career_percentage:.1f}% completed",
        expanded=True
    ):

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Skills", career_total)

        with col2:
            st.metric("Completed", career_completed)

        with col3:
            st.metric("Remaining", career_remaining)

        st.progress(
            career_percentage / 100,
            text=f"Career Progress: {career_percentage:.1f}%"
        )

        st.divider()

        st.write("**Your Skill Activities**")

        for record in records:

            skill_name = record["skill_name"]
            is_completed = bool(record["is_completed"])

            if is_completed:
                st.markdown(
                    f"✅ **{skill_name}** — Completed"
                )
            else:
                st.markdown(
                    f"⏳ **{skill_name}** — Not Started / Pending"
                )

            updated_at = record.get("updated_at")

            if updated_at:
                st.caption(
                    f"Last updated: {updated_at}"
                )


# ==========================================
# LEARNING SUMMARY
# ==========================================

st.divider()

st.subheader("🏆 Learning Summary")

if completion_percentage == 100:

    st.balloons()

    st.success(
        "Excellent work! You have completed all recorded learning skills."
    )

elif completion_percentage > 0:

    st.success(
        f"You have completed {completed_skills} out of "
        f"{total_skills} recorded skills. Keep learning!"
    )

else:

    st.info(
        "Your learning journey has started. "
        "Complete a skill in Learning Roadmap to update your progress."
    )


# ==========================================
# WEEKLY GOALS
# ==========================================

st.divider()

st.subheader("📅 Weekly Learning Goals")

st.info(
    "Weekly goal tracking will be implemented in a future update. "
    "Currently, this dashboard tracks skill completion status "
    "and career-wise learning progress."
)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "careertech.ai | Personalized Career Development Platform"
)
