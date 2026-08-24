import io
import re
import time
import contextlib
import threading
import streamlit as st

from pipeline import run_research_pipeline

# Page config
st.set_page_config(
    page_title="Research Assistant",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Styling
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600;6..72,700&family=Inter:wght@400;500;600;700&display=swap');

:root{
  --bg:#F3F5FA;
  --surface:#FFFFFF;
  --navy:#16213E;
  --navy-light:#233258;
  --accent:#C7863B;
  --text:#181C28;
  --text-muted:#69708A;
  --border:#E4E8F1;
}

html, body, .stApp{
  background:var(--bg) !important;
  color:var(--text);
  font-family:'Inter', sans-serif;
}
.block-container{
  padding-top:3rem;
  padding-bottom:4rem;
  max-width:720px;
}
div[data-testid="stMain"] .block-container{
  max-width:980px;
  font-size:1.08rem;
}
#MainMenu, footer{visibility:hidden;}
header[data-testid="stHeader"]{
  background:transparent !important;
  box-shadow:none !important;
}
div[data-testid="stSidebarCollapsedControl"]{
  visibility:visible !important;
  display:flex !important;
  z-index:999999 !important;
}

/* ---------- Header (main area, kept minimal) ---------- */
.ra-eyebrow{
  font-size:0.75rem;
  font-weight:600;
  letter-spacing:0.14em;
  text-transform:uppercase;
  color:var(--accent);
  margin-bottom:0.5rem;
}
.ra-title{
  font-family:'Newsreader', serif;
  font-weight:600;
  font-size:2.6rem;
  line-height:1.1;
  color:var(--navy);
  margin:0 0 0.5rem 0;
}
.ra-subtitle{
  font-size:0.98rem;
  color:var(--text-muted);
  line-height:1.55;
  margin-bottom:2.2rem;
  max-width:34rem;
}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"]{
  background:var(--surface) !important;
  border-right:1px solid var(--border);
}
section[data-testid="stSidebar"] .block-container{
  padding-top:2.6rem;
  padding-right:1.4rem;
}
.sb-eyebrow{
  font-size:0.7rem;
  font-weight:700;
  letter-spacing:0.12em;
  text-transform:uppercase;
  color:var(--accent);
  margin-bottom:0.5rem;
}
.sb-title{
  font-family:'Newsreader', serif;
  font-weight:600;
  font-size:1.9rem;
  line-height:1.15;
  color:var(--navy);
  margin:0 0 1.6rem 0;
}
.sb-agent{
  padding:0.95rem 0;
  border-top:1px solid var(--border);
}
.sb-agent:first-of-type{ border-top:none; }
.sb-agent-num{
  font-size:0.68rem;
  font-weight:700;
  letter-spacing:0.08em;
  color:var(--accent);
  margin-bottom:0.15rem;
}
.sb-agent-name{
  font-family:'Newsreader', serif;
  font-weight:600;
  font-size:1.08rem;
  color:var(--navy);
  margin-bottom:0.2rem;
}
.sb-agent-desc{
  font-size:0.83rem;
  color:var(--text-muted);
  line-height:1.48;
}

/*  Navy search bar  */
div[data-testid="stForm"]{
  border:none;
  padding:0;
}
.search-shell div[data-testid="stTextInput"] input{
  background:var(--navy) !important;
  border:1px solid var(--navy) !important;
  color:#FFFFFF !important;
  border-radius:14px !important;
  padding:1.25rem 1.4rem !important;
  font-size:1.2rem !important;
  height:auto !important;
}
.search-shell div[data-testid="stTextInput"] input::placeholder{
  color:#AEB6CF !important;
}
.search-shell div[data-testid="stTextInput"] input:focus{
  border-color:var(--accent) !important;
  box-shadow:0 0 0 3px rgba(199,134,59,0.28) !important;
}
.search-shell div[data-testid="stTextInput"] label{
  display:none;
}
.search-shell div[data-testid="stTextInput"]{
  margin-bottom:0.7rem;
}

div.stButton > button{
  background:var(--navy) !important;
  color:#FFFFFF !important;
  border:1px solid var(--navy) !important;
  border-radius:12px !important;
  font-weight:600 !important;
  font-size:1.05rem !important;
  padding:0.85rem 1.8rem !important;
  width:100%;
  transition:background 0.15s ease;
}
div.stButton > button:hover{
  background:var(--navy-light) !important;
  border-color:var(--navy-light) !important;
  color:#FFFFFF !important;
}
div[data-testid="stDownloadButton"] > button{
  background:#FFFFFF !important;
  color:var(--navy) !important;
  border:1px solid var(--border) !important;
  border-radius:10px !important;
  font-weight:600 !important;
  font-size:0.85rem !important;
}
div[data-testid="stDownloadButton"] > button:hover{
  border-color:var(--navy) !important;
  color:var(--navy) !important;
}

/*  Stepper */
.stepper{
  display:flex;
  align-items:flex-start;
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:14px;
  padding:1.8rem 1.6rem 1.4rem 1.6rem;
  margin:1.8rem 0 2rem 0;
}
.step{
  flex:1;
  text-align:center;
  position:relative;
}
.step-line{
  flex:0 0 32px;
  height:2px;
  background:var(--border);
  margin-top:20px;
}
.step-line.done{ background:var(--navy); }
.step-circle{
  width:40px;
  height:40px;
  margin:0 auto 0.65rem auto;
  border-radius:50%;
  border:2px solid var(--border);
  background:var(--surface);
  display:flex;
  align-items:center;
  justify-content:center;
  font-size:1.05rem;
  font-weight:600;
  color:var(--text-muted);
}
.step.done .step-circle{
  background:var(--navy);
  border-color:var(--navy);
  color:#fff;
}
.step.active .step-circle{
  border-color:var(--accent);
  color:var(--accent);
  box-shadow:0 0 0 4px rgba(199,134,59,0.18);
}
.step-label{
  font-size:1.05rem;
  font-weight:600;
  color:var(--text);
}
.step-sub{
  font-size:0.9rem;
  color:var(--text-muted);
  margin-top:0.15rem;
}
.step.active .step-sub{ color:var(--accent); font-weight:600; }
.stepper-foot{
  display:flex;
  justify-content:space-between;
  font-size:0.9rem;
  color:var(--text-muted);
  margin-top:1.2rem;
  padding-top:0.9rem;
  border-top:1px solid var(--border);
}

/* Tabs */
div[data-testid="stTabs"] button[data-baseweb="tab"]{
  font-weight:600;
  font-size:1.02rem;
  color:var(--text-muted);
}
div[data-testid="stTabs"] button[aria-selected="true"]{
  color:var(--navy) !important;
}
div[data-testid="stTabs"] [data-baseweb="tab-highlight"]{
  background-color:var(--navy) !important;
}
div[data-testid="stTabs"] [data-baseweb="tab-border"]{
  background-color:var(--border) !important;
}

/*  Result cards  */
div[data-testid="stVerticalBlockBorderWrapper"]{
  background:var(--surface) !important;
  border:1px solid var(--border) !important;
  border-radius:14px !important;
  box-shadow:0 1px 2px rgba(22,33,62,0.04);
  font-size:1.08rem !important;
  line-height:1.6;
}
.card-tag{
  display:inline-block;
  font-size:0.82rem;
  font-weight:700;
  letter-spacing:0.04em;
  text-transform:uppercase;
  color:var(--navy);
  background:#EEF1F8;
  padding:0.3rem 0.7rem;
  border-radius:999px;
  margin-bottom:0.7rem;
}

/*  Expander / log  */
div[data-testid="stExpander"]{
  background:var(--surface) !important;
  border:1px solid var(--border) !important;
  border-radius:12px !important;
}
div[data-testid="stExpander"] summary{
  font-weight:600 !important;
  font-size:0.85rem;
  color:var(--navy) !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# Sidebar — title + what each agent does
AGENTS_INFO = [
    ("01", "Search", "Looks across the web for recent, reliable sources on your topic."),
    ("02", "Read", "Opens the most relevant source and pulls out the detailed content."),
    ("03", "Draft Report", "Combines the search results and scraped detail into a full report."),
    ("04", "Review", "Reads the report critically and flags gaps, errors, or weak claims."),
]

with st.sidebar:
    st.markdown('<div class="sb-eyebrow">Multi-agent research system</div>', unsafe_allow_html=True)
    st.markdown('<div class="sb-title">Research Assistant</div>', unsafe_allow_html=True)
    for num, name, desc in AGENTS_INFO:
        st.markdown(
            f'<div class="sb-agent">'
            f'<div class="sb-agent-num">{num}</div>'
            f'<div class="sb-agent-name">{name}</div>'
            f'<div class="sb-agent-desc">{desc}</div>'
            f"</div>",
            unsafe_allow_html=True,
        )

# Session state
if "state" not in st.session_state:
    st.session_state.state = None
if "logs" not in st.session_state:
    st.session_state.logs = ""
if "error" not in st.session_state:
    st.session_state.error = None
if "elapsed" not in st.session_state:
    st.session_state.elapsed = 0.0

STAGES = [
    ("1", "Search", "finding sources"),
    ("2", "Read", "scraping detail"),
    ("3", "Draft", "writing report"),
    ("4", "Review", "checking work"),
]


def render_stepper(running_stage, completed, elapsed=None):
    parts = ['<div class="stepper">']
    for i, (num, label, sub) in enumerate(STAGES, start=1):
        if completed:
            status = "done"
        elif running_stage is None:
            status = "pending"
        elif i < running_stage:
            status = "done"
        elif i == running_stage:
            status = "active"
        else:
            status = "pending"

        circle = "✓" if status == "done" else num
        sub_text = sub if status != "pending" else "queued"
        parts.append(
            f'<div class="step {status}">'
            f'<div class="step-circle">{circle}</div>'
            f'<div class="step-label">{label}</div>'
            f'<div class="step-sub">{sub_text}</div>'
            f"</div>"
        )
        if i < len(STAGES):
            line_done = "done" if (completed or (running_stage is not None and i < running_stage)) else ""
            parts.append(f'<div class="step-line {line_done}"></div>')
    parts.append("</div>")

    if completed:
        meta = "Report ready"
    elif running_stage is not None:
        meta = f"Running step {running_stage} of 4"
    else:
        meta = "Waiting for a topic"
    elapsed_txt = f"{elapsed:0.1f}s elapsed" if elapsed is not None else ""
    parts.append(f'<div class="stepper-foot"><span>{meta}</span><span>{elapsed_txt}</span></div>')
    return "".join(parts)


# Search bar
st.markdown('<div class="search-shell">', unsafe_allow_html=True)
topic = st.text_input(
    "Topic", placeholder="Search a topic to research…", label_visibility="collapsed"
)
run_clicked = st.button("Run pipeline", type="primary")
st.markdown("</div>", unsafe_allow_html=True)

stepper_placeholder = st.empty()

# Run pipeline in background thread, poll for progress
if run_clicked:
    if not topic.strip():
        st.warning("Enter a topic before running the pipeline.")
    else:
        log_buffer = io.StringIO()
        result_box = {}

        def _worker():
            try:
                with contextlib.redirect_stdout(log_buffer):
                    result_box["result"] = run_research_pipeline(topic)
            except Exception as exc:  # noqa: BLE001
                result_box["error"] = str(exc)

        thread = threading.Thread(target=_worker, daemon=True)
        start_time = time.time()
        thread.start()

        while thread.is_alive():
            logs_so_far = log_buffer.getvalue()
            found = re.findall(r"step\s*(\d)", logs_so_far, flags=re.IGNORECASE)
            running_stage = int(found[-1]) if found else 1
            stepper_placeholder.markdown(
                render_stepper(running_stage, completed=False, elapsed=time.time() - start_time),
                unsafe_allow_html=True,
            )
            time.sleep(0.35)

        thread.join()
        st.session_state.elapsed = time.time() - start_time
        st.session_state.logs = log_buffer.getvalue()

        if "error" in result_box:
            st.session_state.error = result_box["error"]
            st.session_state.state = None
        else:
            st.session_state.error = None
            st.session_state.state = result_box.get("result")

if st.session_state.state is not None:
    stepper_placeholder.markdown(
        render_stepper(None, completed=True, elapsed=st.session_state.elapsed), unsafe_allow_html=True
    )
elif not run_clicked:
    stepper_placeholder.markdown(render_stepper(None, completed=False), unsafe_allow_html=True)

if st.session_state.error:
    st.error(f"The pipeline hit an error: {st.session_state.error}")

# Results
state = st.session_state.state

if state:
    tab_report, tab_feedback, tab_search, tab_scraped = st.tabs(
        ["Report", "Critic notes", "Search results", "Scraped content"]
    )

    with tab_report:
        with st.container(border=True):
            st.markdown('<span class="card-tag">Writer agent</span>', unsafe_allow_html=True)
            st.markdown(state.get("report", "_No report generated._"))
        st.download_button(
            "Download report (.md)",
            data=str(state.get("report", "")),
            file_name="report.md",
            mime="text/markdown",
        )

    with tab_feedback:
        with st.container(border=True):
            st.markdown('<span class="card-tag">Critic agent</span>', unsafe_allow_html=True)
            st.markdown(state.get("feedback", "_No feedback generated._"))

    with tab_search:
        with st.container(border=True):
            st.markdown('<span class="card-tag">Search agent</span>', unsafe_allow_html=True)
            st.markdown(state.get("search_results", "_No search results._"))

    with tab_scraped:
        with st.container(border=True):
            st.markdown('<span class="card-tag">Reader agent</span>', unsafe_allow_html=True)
            st.markdown(state.get("scraped_content", "_No scraped content._"))

    with st.expander("Console log"):
        st.code(st.session_state.logs or "No logs captured.", language="text")
else:
    st.caption("Nothing researched yet — enter a topic above and run the pipeline.") 

    