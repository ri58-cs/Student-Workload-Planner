from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta

from app.database.db import init_db
from app.auth.service import register_user, authenticate_user
from app.services.first_login_seed import seed_test1_account_once
from app.auth.security import decode_access_token
from app.repositories.course_repository import (
    add_course, get_courses, update_course, delete_course
)
from app.repositories.task_repository import (
    add_task, get_tasks, update_task,
    update_task_status, delete_task
)
from app.services.planner import (
    calculate_priority, get_workload_summary
)
from app.services.study_planner import (
    generate_weekly_plan, get_daily_plan
)

# Initialize database
init_db()

st.set_page_config(
    page_title="Student 📚 Workload Planner",
    page_icon="SP",
    layout="wide"
)

# ---------------- APP THEME ----------------
st.markdown("""

<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

    :root {
        --planner-bg: #f3f6fc;
        --planner-surface: #ffffff;
        --planner-ink: #182943;
        --planner-muted: #53647c;
        --planner-border: #d8e1ee;
        --planner-blue: #2456a6;
        --planner-blue-hover: #193f82;
        --planner-sidebar-top: #101d35;
        --planner-sidebar-bottom: #203f6c;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* Main application canvas */
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    .stApp {
        background: var(--planner-bg) !important;
    }

    [data-testid="stMain"] .block-container {
        max-width: 1480px !important;
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
    }

    /* Default text is dark only on the light main canvas */
    [data-testid="stMain"] p,
    [data-testid="stMain"] li,
    [data-testid="stMain"] label,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"],
    [data-testid="stMain"] [data-testid="stCaptionContainer"],
    [data-testid="stMain"] [data-testid="stText"],
    [data-testid="stMain"] small {
        color: var(--planner-ink) !important;
    }

    [data-testid="stMain"] h1,
    [data-testid="stMain"] h2,
    [data-testid="stMain"] h3,
    [data-testid="stMain"] h4 {
        color: #142746 !important;
        font-weight: 800 !important;
        letter-spacing: -0.02em;
    }

    [data-testid="stMain"] h1 { font-size: 2.1rem !important; }
    [data-testid="stMain"] h2 { font-size: 1.5rem !important; }
    [data-testid="stMain"] h3 { font-size: 1.15rem !important; }

    /* Sidebar: dark surface always uses light text */
    [data-testid="stSidebar"] {
        background: linear-gradient(165deg, var(--planner-sidebar-top), var(--planner-sidebar-bottom)) !important;
        border-right: 1px solid rgba(255,255,255,.12);
    }

    [data-testid="stSidebar"],
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] small,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: #f5f8ff !important;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: 8px 11px;
        border-radius: 10px;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: rgba(255,255,255,.12);
    }

    /* White cards and metric tiles: dark text */
    [data-testid="stMetric"],
    [data-testid="stExpander"],
    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        background: var(--planner-surface) !important;
        border: 1px solid var(--planner-border) !important;
        border-radius: 14px !important;
        box-shadow: 0 4px 15px rgba(24, 41, 67, .045);
    }

    [data-testid="stMetric"] {
        padding: 16px 18px !important;
        min-height: 105px;
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] *,
    [data-testid="stMetricDelta"] {
        color: var(--planner-muted) !important;
        -webkit-text-fill-color: var(--planner-muted) !important;
        font-weight: 650 !important;
    }

    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] * {
        color: #142746 !important;
        -webkit-text-fill-color: #142746 !important;
        font-weight: 800 !important;
    }

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary * {
        color: var(--planner-ink) !important;
        -webkit-text-fill-color: var(--planner-ink) !important;
    }

    /* Inputs: white background with dark typed text and placeholders */
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stNumberInput"] input,
    [data-testid="stDateInput"] input {
        background: #ffffff !important;
        color: #172b50 !important;
        -webkit-text-fill-color: #172b50 !important;
        border: 1px solid #cbd7e7 !important;
        border-radius: 9px !important;
        caret-color: #172b50 !important;
    }

    [data-testid="stTextInput"] input::placeholder,
    [data-testid="stTextArea"] textarea::placeholder {
        color: #718099 !important;
        -webkit-text-fill-color: #718099 !important;
        opacity: 1 !important;
    }

    /* Select boxes and dropdown options */
    [data-baseweb="select"] > div {
        background: #ffffff !important;
        border-color: #cbd7e7 !important;
    }

    [data-baseweb="select"] *,
    [role="combobox"] {
        color: #172b50 !important;
        -webkit-text-fill-color: #172b50 !important;
    }

    [data-baseweb="popover"],
    [data-baseweb="menu"],
    [role="listbox"],
    [role="option"] {
        background: #ffffff !important;
        color: #172b50 !important;
    }

    [role="option"] * {
        color: #172b50 !important;
    }

    /* Date picker calendar and slider labels */
    [data-testid="stDateInput"] *,
    [data-testid="stSlider"] label,
    [data-testid="stSlider"] [data-testid="stMarkdownContainer"] {
        color: var(--planner-ink) !important;
    }

    /* Buttons: blue surface always uses white text */
    [data-testid="stButton"] button,
    [data-testid="stFormSubmitButton"] button,
    button[kind="primary"] {
        background: var(--planner-blue) !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border: 1px solid var(--planner-blue) !important;
        border-radius: 10px !important;
        min-height: 41px;
        font-weight: 700 !important;
    }

    [data-testid="stButton"] button *,
    [data-testid="stFormSubmitButton"] button *,
    button[kind="primary"] * {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }

    [data-testid="stButton"] button:hover,
    [data-testid="stFormSubmitButton"] button:hover,
    button[kind="primary"]:hover {
        background: var(--planner-blue-hover) !important;
        border-color: var(--planner-blue-hover) !important;
    }

    /* Tabs */
    [data-testid="stTabs"] [role="tab"] {
        color: #43546e !important;
        -webkit-text-fill-color: #43546e !important;
        font-weight: 700 !important;
    }

    [data-testid="stTabs"] [role="tab"][aria-selected="true"] {
        color: var(--planner-blue) !important;
        -webkit-text-fill-color: var(--planner-blue) !important;
        border-bottom-color: var(--planner-blue) !important;
    }

    /* Feedback messages: distinct readable light surfaces */
    [data-testid="stAlert"] {
        border-radius: 11px !important;
        border: 1px solid #d6dfeb !important;
    }

    [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span {
        color: #182943 !important;
        -webkit-text-fill-color: #182943 !important;
    }

    /* Streamlit success / warning / error / info alert backgrounds */
    [data-testid="stAlert"]:has(svg[fill="#21c354"]),
    [data-testid="stAlert"][kind="success"] {
        background: #eaf8ef !important;
    }

    [data-testid="stAlert"]:has(svg[fill="#ff4b4b"]),
    [data-testid="stAlert"][kind="error"] {
        background: #fff0f0 !important;
        border-color: #f2caca !important;
    }

    [data-testid="stAlert"][kind="warning"] {
        background: #fff7e6 !important;
        border-color: #f0dfb5 !important;
    }

    [data-testid="stAlert"][kind="info"] {
        background: #edf5ff !important;
        border-color: #cbdcf4 !important;
    }

    /* Welcome banner: dark gradient with light text */
    .hero-card {
        background: linear-gradient(115deg, #142746 0%, #28538f 62%, #4c64b8 100%) !important;
        color: #ffffff !important;
        padding: 28px 32px !important;
        border-radius: 20px !important;
        margin: 4px 0 24px 0 !important;
        box-shadow: 0 12px 28px rgba(25,54,100,.15) !important;
    }

    .hero-card,
    .hero-card *,
    .hero-card h2 {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }

    .hero-card p { color: #e6efff !important; -webkit-text-fill-color: #e6efff !important; }

    .section-kicker {
        color: #536b8c !important;
        text-transform: uppercase;
        letter-spacing: .12em;
        font-size: .72rem;
        font-weight: 800;
        margin: 7px 0 5px 0;
    }

    .hero-card .section-kicker {
        color: #dbe7ff !important;
        -webkit-text-fill-color: #dbe7ff !important;
    }

    /* Charts, progress and separators */
    [data-testid="stProgress"] > div {
        background: #e1e8f2 !important;
        border-radius: 999px !important;
    }

    [data-testid="stProgress"] > div > div {
        background: linear-gradient(90deg, #315fbd, #6a69ce) !important;
        border-radius: 999px !important;
    }

    [data-testid="stDataFrame"] {
        overflow: hidden !important;
    }

    hr { border-color: #dce4ef !important; }

    @media (max-width: 768px) {
        [data-testid="stMain"] .block-container {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }
        .hero-card { padding: 21px !important; }
        [data-testid="stMetric"] { padding: 12px !important; }
    }

    /* ===== FINAL INPUT CONTRAST FIX ===== */
    [data-testid="stMain"] [data-testid="stTextInput"] [data-baseweb="input"],
    [data-testid="stMain"] [data-testid="stTextInput"] [data-baseweb="base-input"],
    [data-testid="stMain"] [data-testid="stNumberInput"] [data-baseweb="input"],
    [data-testid="stMain"] [data-testid="stNumberInput"] [data-baseweb="base-input"],
    [data-testid="stMain"] [data-testid="stDateInput"] [data-baseweb="input"],
    [data-testid="stMain"] [data-testid="stDateInput"] [data-baseweb="base-input"] {
        background: #ffffff !important;
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 10px !important;
        box-shadow: none !important;
    }

    [data-testid="stMain"] [data-testid="stTextInput"] input,
    [data-testid="stMain"] [data-testid="stNumberInput"] input,
    [data-testid="stMain"] [data-testid="stDateInput"] input,
    [data-testid="stMain"] [data-testid="stTextArea"] textarea {
        background: #ffffff !important;
        background-color: #ffffff !important;
        color: #172b50 !important;
        -webkit-text-fill-color: #172b50 !important;
        caret-color: #172b50 !important;
        opacity: 1 !important;
    }

    [data-testid="stMain"] [data-testid="stTextInput"] input::placeholder,
    [data-testid="stMain"] [data-testid="stTextArea"] textarea::placeholder {
        color: #8491a5 !important;
        -webkit-text-fill-color: #8491a5 !important;
        opacity: 1 !important;
    }

    [data-testid="stMain"] [data-testid="stTextInput"] label,
    [data-testid="stMain"] [data-testid="stNumberInput"] label,
    [data-testid="stMain"] [data-testid="stDateInput"] label,
    [data-testid="stMain"] [data-testid="stTextArea"] label {
        color: #172b50 !important;
    }

    [data-testid="stMain"] [data-testid="stTextInput"] [data-baseweb="input"]:focus-within,
    [data-testid="stMain"] [data-testid="stNumberInput"] [data-baseweb="input"]:focus-within {
        border: 2px solid #315fbd !important;
        box-shadow: 0 0 0 2px rgba(49,95,189,.12) !important;
    }

    [data-testid="stMain"] [data-testid="stTextInput"] input:-webkit-autofill {
        -webkit-box-shadow: 0 0 0 1000px #ffffff inset !important;
        -webkit-text-fill-color: #172b50 !important;
    }
    /* ===== END FINAL INPUT CONTRAST FIX ===== */

    


    /* ===== LIGHT CHART THEME ===== */
    [data-testid="stVegaLiteChart"],
    [data-testid="stArrowVegaLiteChart"],
    [data-testid="stVegaLiteChart"] > div {
        background: #ffffff !important;
        border: 1px solid #e3eaf4 !important;
        border-radius: 14px !important;
        padding: 10px !important;
    }
    [data-testid="stVegaLiteChart"] canvas {
        background: #ffffff !important;
    }
    [data-testid="stVegaLiteChart"] svg {
        background: #ffffff !important;
    }
    /* ===== END LIGHT CHART THEME ===== */


    /* ===== PREMIUM STREAMLIT ANIMATIONS ===== */

    @keyframes plannerFadeUp {
        from { opacity: 0; transform: translateY(13px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes plannerSlide {
        from { opacity: 0; transform: translateX(-10px); }
        to { opacity: 1; transform: translateX(0); }
    }

    [data-testid="stMain"] .block-container {
        animation: plannerFadeUp .55s ease-out;
    }

    [data-testid="stMetric"] {
        transition: transform .22s ease, box-shadow .22s ease;
        animation: plannerFadeUp .55s ease both;
    }

    [data-testid="stMetric"]:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 25px rgba(36,86,166,.12);
    }

    [data-testid="stExpander"] {
        transition: border-color .2s ease, box-shadow .2s ease;
        animation: plannerFadeUp .45s ease both;
    }

    [data-testid="stExpander"]:hover {
        border-color: #8eacd8 !important;
        box-shadow: 0 7px 20px rgba(24,41,67,.08);
    }

    [data-testid="stButton"] button,
    [data-testid="stFormSubmitButton"] button {
        transition: transform .18s ease, box-shadow .18s ease,
                    background .18s ease !important;
    }

    [data-testid="stButton"] button:hover,
    [data-testid="stFormSubmitButton"] button:hover {
        transform: translateY(-2px);
        box-shadow: 0 7px 15px rgba(36,86,166,.2);
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        transition: background .2s ease, transform .2s ease;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        transform: translateX(4px);
    }

    .section-kicker {
        animation: plannerSlide .45s ease-out;
    }

    .hero-card {
        animation: plannerFadeUp .65s ease-out;
        transition: box-shadow .25s ease, transform .25s ease;
    }

    .hero-card:hover {
        box-shadow: 0 17px 35px rgba(25,54,100,.23) !important;
        transform: translateY(-2px);
    }

    [data-testid="stProgress"] > div > div {
        transition: width .6s ease-in-out;
    }

    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation-duration: .01ms !important;
            transition-duration: .01ms !important;
        }
    }

    /* ===== END PREMIUM ANIMATIONS ===== */


/* WORKLOAD PLANNER ANIMATION PACK */

@keyframes wpFadeUp {
    from {
        opacity: 0;
        transform: translateY(18px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes wpFadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}

@keyframes wpSlideIn {
    from {
        opacity: 0;
        transform: translateX(-12px);
    }
    to {
        opacity: 1;
        transform: translateX(0);
    }
}

@keyframes wpSoftPop {
    0% {
        opacity: 0;
        transform: scale(.97);
    }
    100% {
        opacity: 1;
        transform: scale(1);
    }
}

/* Main page entrance */
.stMainBlockContainer {
    animation: wpFadeUp .65s ease both;
}

/* Headings and text */
.stMain h1,
.stMain h2,
.stMain h3 {
    animation: wpFadeUp .55s ease both;
}

/* Dashboard metric cards */
[data-testid="stMetric"] {
    animation: wpSoftPop .55s ease both;
    transition: transform .25s ease, box-shadow .25s ease;
    border-radius: 14px;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 9px 24px rgba(37, 99, 235, .12);
}

/* Buttons */
.stButton > button,
.stFormSubmitButton > button {
    transition: transform .2s ease,
                box-shadow .2s ease,
                background-color .2s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(37, 99, 235, .18);
}

.stButton > button:active,
.stFormSubmitButton > button:active {
    transform: scale(.98);
}

/* Sidebar navigation */
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    transition: background-color .2s ease,
                transform .2s ease;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    transform: translateX(4px);
}

/* Expanders */
[data-testid="stExpander"] {
    animation: wpFadeIn .5s ease both;
    transition: box-shadow .2s ease;
    border-radius: 12px;
}

[data-testid="stExpander"]:hover {
    box-shadow: 0 5px 16px rgba(37, 99, 235, .09);
}

/* Charts, tables and data containers */
[data-testid="stDataFrame"],
[data-testid="stTable"],
[data-testid="stPlotlyChart"] {
    animation: wpFadeUp .65s ease both;
}

/* Form fields */
.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stSelectbox [data-baseweb="select"] {
    transition: border-color .2s ease, box-shadow .2s ease;
}

/* Notifications */
[data-testid="stAlert"] {
    animation: wpSlideIn .45s ease both;
}

/* Accessibility: respect reduced-motion settings */
@media (prefers-reduced-motion: reduce) {
    *,
    *::before,
    *::after {
        animation-duration: .01ms !important;
        animation-iteration-count: 1 !important;
        scroll-behavior: auto !important;
        transition-duration: .01ms !important;
    }
}

</style>

""", unsafe_allow_html=True)


# ---------------- SESSION MANAGEMENT ----------------

if "token" not in st.session_state:
    st.session_state.token = None

if "user" not in st.session_state:
    st.session_state.user = None


def logout():
    st.session_state.token = None
    st.session_state.user = None
    st.rerun()


def get_current_user():
    token = st.session_state.token

    if not token:
        return None

    payload = decode_access_token(token)

    if not payload:
        logout()
        return None

    return st.session_state.user


# ---------------- AUTHENTICATION SCREEN ----------------

user = get_current_user()

if user is None:

    st.markdown("""
    <style>
    [data-testid="stSidebar"] {display:none;}
    [data-testid="stHeader"] {background:transparent;}
    [data-testid="stMain"] .block-container {
        max-width: 1120px !important;
        padding-top: 3rem !important;
        padding-bottom: 3rem !important;
    }
    .auth-brand {
        background: linear-gradient(145deg,#10284d,#2456a6 65%,#4778c9);
        border-radius: 24px;
        padding: 42px 35px;
        min-height: 490px;
        color: white;
        display: flex;
        flex-direction: column;
        justify-content: center;
        box-shadow: 0 18px 45px rgba(25,65,130,.16);
    }
    .auth-brand h1 {
        color: white !important;
        font-size: 2.35rem !important;
        line-height: 1.2;
        margin: 22px 0 14px;
    }
    .auth-brand p {
        color: #e0eaff !important;
        font-size: 1rem;
        line-height: 1.8;
    }
    .auth-logo {
        width: 58px;
        height: 58px;
        border-radius: 16px;
        background: rgba(255,255,255,.16);
        border: 1px solid rgba(255,255,255,.25);
        display:flex;
        align-items:center;
        justify-content:center;
        color:white;
        font-size:23px;
        font-weight:800;
    }
    .auth-feature {
        color:#edf3ff !important;
        padding:10px 0;
        border-top:1px solid rgba(255,255,255,.17);
        font-size:.91rem;
    }
    .auth-heading {
        font-size:1.85rem;
        font-weight:800;
        color:#172b4d;
        letter-spacing:-.7px;
        margin-bottom:5px;
    }
    .auth-subtitle {
        color:#718099;
        font-size:.94rem;
        margin-bottom:23px;
    }
    [data-testid="stForm"] {
        background:#ffffff;
        border:1px solid #e2e9f2;
        border-radius:15px;
        padding:20px;
    }
    [data-testid="stTextInput"] label {
        color:#263b5b !important;
        font-weight:650 !important;
    }
    [data-testid="stTextInput"] input {
        min-height:46px !important;
        border-radius:10px !important;
        background:#f9fbfe !important;
        border:1px solid #d9e2ef !important;
    }
    [data-testid="stTextInput"] input:focus {
        border-color:#3268bd !important;
        box-shadow:0 0 0 2px rgba(50,104,189,.12) !important;
    }
    [data-testid="stFormSubmitButton"] button {
        width:100%;
        min-height:47px;
        border-radius:10px;
        font-weight:750;
        background:#2456a6 !important;
        border:1px solid #2456a6 !important;
        color:white !important;
    }
    [data-testid="stTabs"] [role="tab"] {
        font-weight:700;
        color:#64748b;
    }
    [data-testid="stTabs"] [aria-selected="true"] {
        color:#2456a6 !important;
    }
    .auth-footer {
        color:#8996a9;
        font-size:.78rem;
        text-align:center;
        margin-top:22px;
    }
    @media(max-width:768px) {
        .auth-brand {min-height:auto;padding:28px 24px;}
        .auth-brand h1 {font-size:1.8rem !important;}
    }
    </style>
    """, unsafe_allow_html=True)

    left, right = st.columns([1.05, 0.95], gap="large")

    with left:
        st.markdown("""
        <div class="auth-brand">
            <div class="auth-logo">SP</div>
            <div style="margin-top:35px;color:#c8dcff;
                font-size:12px;font-weight:800;letter-spacing:2px;">
                STUDENT PRODUCTIVITY PLATFORM
            </div>
            <h1>Plan smarter.<br>Study better.</h1>
            <p>
                Take control of your academic workload.
                Organize courses, manage assignments and
                build a study routine that works for you.
            </p>
            <div style="margin-top:25px;">
                <div class="auth-feature">01 &nbsp; Organize all your courses</div>
                <div class="auth-feature">02 &nbsp; Track assignments and deadlines</div>
                <div class="auth-feature">03 &nbsp; Generate a weekly study plan</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
        st.markdown('<div class="auth-heading">Welcome to your workspace</div>',
                    unsafe_allow_html=True)
        st.markdown(
            '<div class="auth-subtitle">Sign in or create an account to continue.</div>',
            unsafe_allow_html=True
        )

        login_tab, register_tab = st.tabs(["🔑 Sign In", "📝 Create Account"])

        with login_tab:
            st.markdown("#### Welcome back")
            st.caption("🔐 Enter your account details to access your planner.")

            with st.form("login_form"):
                email = st.text_input("Email Address", placeholder="name@example.com")
                password = st.text_input(
                    "Password", type="password",
                    placeholder="Enter your password"
                )
                login_button = st.form_submit_button("🔑 Sign In")

            if login_button:
                if not email.strip() or not password:
                    st.error("Please enter your email and password.")
                else:
                    account = authenticate_user(email.strip(), password)

                    if account:
                        try:
                            seeded = seed_test1_account_once(account["id"])
                            if seeded:
                                st.session_state["flash_message"] = (
                                    "Your 10 courses and 10 tasks have been added successfully!"
                                )
                        except Exception as exc:
                            st.session_state["seed_error"] = (
                                f"Starter data could not be added: {exc}"
                            )

                        st.session_state.user = account
                        st.session_state.token = account["token"]
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error("Invalid email or password.")

        with register_tab:
            st.markdown("#### Create your account")
            st.caption("🚀 Get started with your personal academic planner.")

            with st.form("register_form"):
                name = st.text_input("Full Name", placeholder="Your full name")
                new_email = st.text_input(
                    "Email Address", placeholder="name@example.com"
                )
                new_password = st.text_input(
                    "Password", type="password",
                    placeholder="Minimum 8 characters"
                )
                confirm_password = st.text_input(
                    "Confirm Password", type="password",
                    placeholder="Re-enter your password"
                )
                register_button = st.form_submit_button("📝 Create Account")

            if register_button:
                if not name.strip() or not new_email.strip():
                    st.error("Please enter your name and email.")
                elif new_password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    success, message = register_user(
                        name.strip(), new_email.strip(), new_password
                    )
                    if success:
                        st.success(message + " You can now sign in.")
                    else:
                        st.error(message)

        st.markdown(
            '<div class="auth-footer">STUDENT ACADEMIC WORKLOAD PLANNER'
            ' &nbsp; | &nbsp; VERSION 1.0</div>',
            unsafe_allow_html=True
        )

    st.stop()



# ---------------- MAIN APPLICATION ----------------

user_id = user["id"]

if "seed_error" in st.session_state:
    st.warning(st.session_state.pop("seed_error"))

st.sidebar.image(
    str(Path(__file__).parent / "assets" / "workload_planner_logo.png"),
    use_container_width=True
)
st.sidebar.write(f"Welcome, **{user['name']}**")

page = st.sidebar.radio(
    "Navigation",
    [
        "📊 Dashboard",
        "📚 📚 My Courses",
        "📝 📝 My Tasks",
        "➕ Add Task",
        "📅 Study Planner",
        "🧠 Workload Analyzer"
    ]
)

if st.sidebar.button("Logout"):
    logout()


courses = get_courses(user_id)
tasks = get_tasks(user_id)

# ---------------- DASHBOARD ----------------

if page == "📊 Dashboard":
    today = date.today()
    summary = get_workload_summary(tasks)
    completed = summary["completed_tasks"]
    total = summary["total_tasks"]
    pending = summary["pending_tasks"]
    progress = completed / total if total else 0

    st.markdown(f"""
    <div class="hero-card">
        <div class="section-kicker" style="color:#d8e4ff">STUDENT WORKSPACE</div>
        <h2>Good to see you, {user["name"]}!</h2>
        <p>Your academic progress, workload and upcoming deadlines - all in one place.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-kicker">YOUR OVERVIEW</div>', unsafe_allow_html=True)
    metric1, metric2, metric3, metric4 = st.columns(4)
    metric1.metric("Enrolled Courses", len(courses))
    metric2.metric("Total Tasks", total)
    metric3.metric("Tasks To Do", pending)
    metric4.metric("Pending Study Hours", f"{summary['total_pending_hours']} h")

    st.write("")
    left, right = st.columns([1.15, 1])
    with left:
        st.markdown('<div class="section-kicker">COMPLETION TRACKER</div>', unsafe_allow_html=True)
        st.subheader("📈 Academic Progress")
        st.progress(progress)
        p1, p2, p3 = st.columns(3)
        p1.metric("Completed", completed)
        p2.metric("Remaining", pending)
        p3.metric("Completion", f"{progress:.0%}")
        st.caption("Progress is calculated from tasks marked as Completed.")

    with right:
        st.markdown('<div class="section-kicker">TASK BREAKDOWN</div>', unsafe_allow_html=True)
        st.subheader("📋 Task Status")
        if tasks:
            status_order = ["Pending", "In Progress", "Completed"]
            status_counts = pd.Series([t["status"] for t in tasks]).value_counts()
            status_chart = pd.DataFrame({"Tasks": [int(status_counts.get(s, 0)) for s in status_order]}, index=status_order)
            fig = px.pie(
                status_chart.reset_index(names="Status"),
                names="Status",
                values="Tasks",
                hole=0.58,
                color_discrete_sequence=["#5578d8", "#8b7cf6", "#22c7a5"]
            )
            fig.update_traces(
                textposition="inside",
                textinfo="percent+label",
                hole=0.58
            )
            fig.update_layout(
                height=270,
                margin=dict(t=15, b=15, l=10, r=10),
                legend_title_text="Task Status"
            )
            st.plotly_chart(fig, use_container_width=True,
                            config={"displayModeBar": False})
        else:
            st.info("Add your first task to see your task breakdown.")

    st.write("")
    st.markdown('<div class="section-kicker">STUDY ANALYTICS</div>', unsafe_allow_html=True)
    st.subheader("📚 Workload by Course")
    if tasks:
        pending_tasks = [t for t in tasks if t["status"] != "Completed"]
        if pending_tasks:
            course_hours = {}
            for task in pending_tasks:
                course = task.get("course_name") or "Unassigned"
                course_hours[course] = course_hours.get(course, 0) + float(task.get("estimated_hours") or 0)
            course_df = pd.DataFrame({"Estimated hours": course_hours}).sort_values("Estimated hours", ascending=False)
            fig = px.bar(
                course_df.reset_index(names="Course"),
                x="Estimated hours",
                y="Course",
                orientation="h",
                color="Estimated hours",
                color_continuous_scale=["#c4b5fd", "#5578d8"],
                text_auto=".1f"
            )
            fig.update_layout(
                height=320,
                margin=dict(t=20, b=20, l=10, r=15),
                xaxis_title="Estimated Study Hours",
                yaxis_title="",
                coloraxis_showscale=False
            )
            st.plotly_chart(fig, use_container_width=True,
                            config={"displayModeBar": False})
            st.caption("Shows estimated remaining study hours by course, based on your pending and in-progress tasks.")
        else:
            st.success("🎉 Excellent! You have no pending study workload.")

        # Deadlines in the next seven days
        next_week = today + timedelta(days=7)
        upcoming = [
            task for task in tasks
            if task["status"] != "Completed"
            and today.isoformat() <= task["due_date"] <= next_week.isoformat()
        ]
        st.write("")
        deadline_col, insight_col = st.columns([1.35, 1])
        with deadline_col:
            st.markdown('<div class="section-kicker">NEXT 7 DAYS</div>', unsafe_allow_html=True)
            st.subheader("⏰ Upcoming Deadlines")
            if upcoming:
                upcoming = sorted(upcoming, key=lambda item: item["due_date"])
                st.dataframe(
                    pd.DataFrame(upcoming)[["title", "course_name", "due_date", "priority", "status"]],
                    use_container_width=True, hide_index=True
                )
            else:
                st.success("No deadlines due in the next seven days.")
        with insight_col:
            st.markdown('<div class="section-kicker">QUICK INSIGHTS</div>', unsafe_allow_html=True)
            st.subheader("📊 Your Workload")
            overdue = [t for t in tasks if t["status"] != "Completed" and t["due_date"] < today.isoformat()]
            high_priority = [t for t in pending_tasks if t.get("priority") == "High"]
            st.metric("🔴 Overdue Tasks", len(overdue))
            st.metric("🔥 High-Priority Tasks", len(high_priority))
            if overdue:
                st.warning("You have overdue tasks. Review them in 📝 My Tasks and update their status.")
            elif high_priority:
                st.info("Focus on your high-priority tasks first.")
            else:
                st.success("📊 Your Workload looks manageable. Keep it up!")

        st.write("")
        st.markdown('<div class="section-kicker">DEADLINE CHECK</div>', unsafe_allow_html=True)
        st.subheader("⚠ Deadline Conflicts")
        deadline_groups = {}
        for task in pending_tasks:
            deadline_groups.setdefault(task["due_date"], []).append(task)
        conflicts = {deadline: items for deadline, items in deadline_groups.items() if len(items) > 1}
        if conflicts:
            for deadline, items in sorted(conflicts.items()):
                with st.expander(f"{deadline} - {len(items)} tasks due"):
                    for item in items:
                        st.write(f"- {item['title']} - {item['course_name']}")
        else:
            st.success("✅ No deadline conflicts detected.")
    else:
        st.info("You have not added any tasks yet. Add courses and tasks to unlock your study analytics.")

# ---------------- COURSES ----------------

elif page == "📚 📚 My Courses":
    st.title("📚 📚 My Courses")

    st.subheader("➕ Add a New Course")

    with st.form("course_form"):
        course_name = st.text_input("Course Name")
        course_code = st.text_input("Course Code")
        instructor = st.text_input("Instructor Name")
        submit_course = st.form_submit_button("➕ Add Course")

    if submit_course:
        if not course_name.strip():
            st.error("Course name is required.")
        else:
            add_course(
                user_id, course_name, course_code, instructor
            )
            st.success("Course added successfully!")
            st.rerun()

    st.divider()
    st.subheader("📚 Your Courses")

    if courses:
        for course in courses:
            with st.expander(course["course_name"]):
                st.write("Course Code:", course["course_code"] or "N/A")
                st.write("Instructor:", course["instructor"] or "N/A")

                with st.form(f"edit_course_{course['id']}"):
                    edited_name = st.text_input(
                        "Course Name",
                        value=course["course_name"]
                    )
                    edited_code = st.text_input(
                        "Course Code",
                        value=course["course_code"] or ""
                    )
                    edited_instructor = st.text_input(
                        "Instructor",
                        value=course["instructor"] or ""
                    )

                    save = st.form_submit_button("💾 Save Changes")

                if save:
                    update_course(
                        user_id,
                        course["id"],
                        edited_name,
                        edited_code,
                        edited_instructor
                    )
                    st.success("Course updated.")
                    st.rerun()

                if st.button(
                    "Delete Course",
                    key=f"delete_course_{course['id']}"
                ):
                    delete_course(user_id, course["id"])
                    st.success("Course deleted.")
                    st.rerun()
    else:
        st.info("No courses added yet. Add your first course above.")

# ---------------- TASKS ----------------

elif page == "📝 📝 My Tasks":
    st.title("📝 📝 My Tasks")

    if tasks:
        for task in tasks:
            with st.expander(
                f"{task['title']} | {task['course_name']}"
            ):
                st.write("Description:", task["description"] or "N/A")
                st.write("Type:", task["task_type"])
                st.write("Due Date:", task["due_date"])
                st.write("Estimated Hours:", task["estimated_hours"])
                st.write("Priority:", task["priority"])

                current_status = task["status"]

                new_status = st.selectbox(
                    "Task Status",
                    ["Pending", "In Progress", "Completed"],
                    index=[
                        "Pending", "In Progress", "Completed"
                    ].index(current_status),
                    key=f"status_{task['id']}"
                )

                if st.button(
                    "Update Status",
                    key=f"update_{task['id']}"
                ):
                    update_task_status(
                        user_id, task["id"], new_status
                    )
                    st.success("📋 Task Status updated.")
                    st.rerun()

                if st.button(
                    "Delete Task",
                    key=f"delete_task_{task['id']}"
                ):
                    delete_task(user_id, task["id"])
                    st.success("Task deleted.")
                    st.rerun()

        st.subheader("📋 All Tasks Table")
        st.dataframe(
            pd.DataFrame(tasks)[
                ["title", "course_name", "task_type",
                 "due_date", "estimated_hours",
                 "priority", "status"]
            ],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No tasks available. Add your first task.")

# ---------------- ADD TASK ----------------

elif page == "➕ Add Task":
    st.title("➕ Add New Academic Task")

    if not courses:
        st.warning("Please add a course before creating a task.")
    else:
        course_options = {
            course["course_name"]: course["id"]
            for course in courses
        }

        with st.form("task_form"):
            selected_course = st.selectbox(
                "Select Course",
                list(course_options.keys())
            )

            title = st.text_input("Task Title")
            description = st.text_area("Description")

            task_type = st.selectbox(
                "Task Type",
                ["Assignment", "Quiz", "Exam", "Project", "Other"]
            )

            due_date = st.date_input(
                "Deadline",
                value=date.today() + timedelta(days=7),
                min_value=date.today()
            )

            estimated_hours = st.number_input(
                "Estimated Study Hours",
                min_value=0.5,
                max_value=100.0,
                value=2.0,
                step=0.5
            )

            submit_task = st.form_submit_button("➕ Create Task")

        if submit_task:
            if not title.strip():
                st.error("Task title is required.")
            else:
                priority = calculate_priority(
                    due_date.isoformat(),
                    estimated_hours
                )

                add_task(
                    user_id=user_id,
                    course_id=course_options[selected_course],
                    title=title,
                    due_date=due_date.isoformat(),
                    description=description,
                    task_type=task_type,
                    estimated_hours=estimated_hours,
                    priority=priority
                )

                st.success(
                    f"Task created successfully! Priority: {priority}"
                )
                st.rerun()


# ---------------- DAILY AND WEEKLY STUDY PLANNER ----------------

elif page == "📅 Study Planner":
    st.title("📅 Daily & Weekly Study Planner")
    st.write("Your automatic seven-day academic study schedule.")

    daily_capacity = st.slider(
        "Maximum study hours per day",
        min_value=1,
        max_value=12,
        value=4,
        step=1
    )

    weekly_plan = generate_weekly_plan(
        tasks,
        daily_capacity=daily_capacity
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Pending Tasks",
        weekly_plan["total_pending_tasks"]
    )

    col2.metric(
        "Planned Study Hours",
        weekly_plan["total_planned_hours"]
    )

    col3.metric(
        "Unscheduled Tasks",
        len(weekly_plan["unscheduled"])
    )

    st.subheader("📖 Daily Study Schedule")

    selected_day = st.date_input(
        "Choose a day",
        value=date.today(),
        min_value=date.today(),
        max_value=date.today() + timedelta(days=6)
    )

    daily_plan = get_daily_plan(weekly_plan, selected_day)

    if daily_plan:
        st.write(
            f"**Date:** {daily_plan['date']}"
        )
        st.write(
            f"**Study hours:** {daily_plan['total_hours']} / "
            f"{daily_capacity}"
        )

        st.progress(
            min(daily_plan["total_hours"] / daily_capacity, 1.0)
        )

        if daily_plan["tasks"]:
            st.dataframe(
                pd.DataFrame(daily_plan["tasks"]),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No tasks scheduled for this day.")

        if daily_plan["remaining_hours"] == 0:
            st.warning("This day has reached its study-hour limit.")
        else:
            st.success(
                f"{daily_plan['remaining_hours']} study hours available."
            )

    st.divider()
    st.subheader("📅 Complete Weekly Overview")

    for day in weekly_plan["days"]:
        with st.expander(
            f"{day['date']} - {day['total_hours']} study hours"
        ):
            if day["tasks"]:
                st.dataframe(
                    pd.DataFrame(day["tasks"]),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No tasks scheduled.")

    st.divider()
    st.subheader("⚠ Overloaded / Unscheduled Tasks")

    if weekly_plan["unscheduled"]:
        st.warning(
            "Some task hours could not fit before their deadlines "
            "within your daily study limit."
        )

        st.dataframe(
            pd.DataFrame(weekly_plan["unscheduled"]),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success("All pending task hours fit in the weekly schedule!")


# ---------------- WORKLOAD ANALYZER ----------------

elif page == "🧠 Workload Analyzer":

    today = date.today()
    pending = [t for t in tasks if t.get("status") != "Completed"]
    completed_items = [t for t in tasks if t.get("status") == "Completed"]

    overdue = [
        t for t in pending
        if t.get("due_date") and t["due_date"] < today.isoformat()
    ]

    high_priority = [t for t in pending if t.get("priority") == "High"]
    medium_priority = [t for t in pending if t.get("priority") == "Medium"]
    low_priority = [t for t in pending if t.get("priority") == "Low"]

    pending_hours = sum(float(t.get("estimated_hours") or 0) for t in pending)

    st.markdown("""
    <div class="hero-card">
        <div class="section-kicker">ACADEMIC INTELLIGENCE</div>
        <h2>📚 Workload Planner Analyzer</h2>
        <p>Understand your academic workload, identify deadline pressure
        and monitor your study priorities.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-kicker">WORKLOAD SUMMARY</div>',
        unsafe_allow_html=True
    )

    a, b, c, d = st.columns(4)
    a.metric("Pending Tasks", len(pending))
    b.metric("Overdue Tasks", len(overdue))
    c.metric("Pending Study Hours", f"{pending_hours:.1f} h")
    d.metric("Completed Tasks", len(completed_items))

    st.divider()

    # Priority analysis
    st.markdown(
        '<div class="section-kicker">PRIORITY INTELLIGENCE</div>',
        unsafe_allow_html=True
    )
    st.subheader("🎯 Task Priority Distribution")

    p1, p2 = st.columns([1, 1.3])

    with p1:
        st.metric("🔴 High Priority", len(high_priority))
        st.metric("🟡 Medium Priority", len(medium_priority))
        st.metric("🟢 Low Priority", len(low_priority))

    with p2:
        priority_df = pd.DataFrame({
            "Tasks": [
                len(high_priority),
                len(medium_priority),
                len(low_priority)
            ]
        }, index=["High", "Medium", "Low"])

        if pending:
            fig = px.pie(
                priority_df.reset_index(names="Priority"),
                names="Priority",
                values="Tasks",
                hole=0.60,
                color="Priority",
                color_discrete_map={
                    "High": "#ef4444",
                    "Medium": "#f59e0b",
                    "Low": "#22c55e"
                }
            )
            fig.update_traces(
                textposition="inside",
                textinfo="percent+label"
            )
            fig.update_layout(
                height=310,
                margin=dict(t=20, b=15, l=10, r=10),
                legend_title_text="Priority"
            )
            st.plotly_chart(fig, use_container_width=True,
                            config={"displayModeBar": False})
        else:
            st.info("Add pending tasks to view priority analysis.")

    st.divider()

    # Course-wise workload
    st.markdown(
        '<div class="section-kicker">COURSE PERFORMANCE</div>',
        unsafe_allow_html=True
    )
    st.subheader("📚 Estimated Workload by Course")

    course_hours = {}

    for task in pending:
        course_name = task.get("course_name") or "Unassigned"
        hours = float(task.get("estimated_hours") or 0)
        course_hours[course_name] = course_hours.get(course_name, 0) + hours

    if course_hours:
        course_df = pd.DataFrame(
            {"Estimated Hours": course_hours}
        ).sort_values("Estimated Hours", ascending=False)

        fig = px.bar(
            course_df.reset_index(names="Course"),
            x="Estimated Hours",
            y="Course",
            orientation="h",
            color="Estimated Hours",
            color_continuous_scale=["#c4b5fd", "#5578d8"],
            text_auto=".1f"
        )
        fig.update_layout(
            height=340,
            margin=dict(t=20, b=20, l=10, r=15),
            xaxis_title="Estimated Study Hours",
            yaxis_title="",
            coloraxis_showscale=False
        )
        st.plotly_chart(fig, use_container_width=True,
                        config={"displayModeBar": False})
        st.dataframe(
            course_df.reset_index(names="Course"),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No pending course workload available.")

    st.divider()

    # Deadline pressure
    st.markdown(
        '<div class="section-kicker">DEADLINE INTELLIGENCE</div>',
        unsafe_allow_html=True
    )
    st.subheader("🚨 Deadline Risk Analysis")

    deadline_col, conflict_col = st.columns(2)

    deadline_groups = {}
    for task in pending:
        due = task.get("due_date")
        if due:
            deadline_groups.setdefault(due, []).append(task)

    conflicts = {
        due: items for due, items in deadline_groups.items()
        if len(items) > 1
    }

    with deadline_col:
        st.metric("Overdue Tasks", len(overdue))

        if overdue:
            st.warning("These tasks have passed their deadlines.")
            overdue_df = pd.DataFrame(overdue)
            display_cols = [
                col for col in [
                    "title", "course_name", "due_date",
                    "priority", "status"
                ] if col in overdue_df.columns
            ]
            st.dataframe(
                overdue_df[display_cols],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success("✅ No overdue tasks detected.")

    with conflict_col:
        st.metric("Deadline Conflict Dates", len(conflicts))

        if conflicts:
            for due, items in sorted(conflicts.items()):
                with st.expander(f"{due} - {len(items)} tasks"):
                    for item in items:
                        st.write(
                            f"- {item.get('title', 'Untitled')} "
                            f"({item.get('course_name') or 'Unassigned'})"
                        )
        else:
            st.success("No shared deadline conflicts detected.")

    st.divider()

    # Upcoming workload
    st.markdown(
        '<div class="section-kicker">UPCOMING ACADEMIC LOAD</div>',
        unsafe_allow_html=True
    )
    st.subheader("📆 Upcoming Seven-Day Workload")

    next_week = today + timedelta(days=7)

    upcoming = [
        t for t in pending
        if t.get("due_date")
        and today.isoformat() <= t["due_date"] <= next_week.isoformat()
    ]

    if upcoming:
        upcoming_counts = {}
        for task in upcoming:
            due = task["due_date"]
            upcoming_counts[due] = upcoming_counts.get(due, 0) + 1

        upcoming_df = pd.DataFrame(
            {"Tasks Due": upcoming_counts}
        ).sort_index()

        fig = px.bar(
            upcoming_df.reset_index(names="Due Date"),
            x="Due Date",
            y="Tasks Due",
            color="Tasks Due",
            color_continuous_scale=["#93c5fd", "#315fbd"],
            text_auto=True
        )
        fig.update_layout(
            height=300,
            margin=dict(t=20, b=35, l=10, r=10),
            xaxis_title="Deadline",
            yaxis_title="Number of Tasks",
            coloraxis_showscale=False
        )
        st.plotly_chart(fig, use_container_width=True,
                        config={"displayModeBar": False})

        st.dataframe(
            pd.DataFrame(upcoming)[
                ["title", "course_name", "due_date", "priority", "estimated_hours"]
            ],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success("No pending deadlines in the next seven days.")

    st.divider()

    # Actionable insights
    st.markdown(
        '<div class="section-kicker">PLANNER INSIGHTS</div>',
        unsafe_allow_html=True
    )
    st.subheader("💡 Workload Recommendations")

    if not tasks:
        st.info("Add courses and tasks to generate workload recommendations.")
    else:
        if overdue:
            st.warning(
                f"You have {len(overdue)} overdue task(s). "
                "Review their deadlines and update their status."
            )

        if high_priority:
            st.warning(
                f"{len(high_priority)} high-priority task(s) need attention."
            )

        if conflicts:
            st.info(
                "Multiple tasks share deadline dates. "
                "Consider distributing your study sessions earlier."
            )

        if not overdue and not high_priority and not conflicts:
            st.success(
                "No major workload warning detected from your current tasks."
            )

        st.caption(
            "Recommendations are based on your saved task priorities, "
            "deadlines and estimated study hours. They are planning "
            "indicators, not predictions."
        )


st.sidebar.divider()
st.sidebar.caption("Student Academic 📚 Workload Planner")
st.sidebar.caption("Version 1.0")

