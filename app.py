import os
os.environ["CURL_CA_BUNDLE"] = ""
os.environ["PYTHONHTTPSVERIFY"] = "0"

import re
import streamlit as st
from agent import create_agent

st.set_page_config(page_title="NotebookLM Clone", page_icon="📓")
st.title("📓 NotebookLM Clone")

# --- Session state init ---
if "agent" not in st.session_state:
    st.session_state.agent = create_agent()
if "thread_id" not in st.session_state:
    st.session_state.thread_id = "session-1"
if "sources" not in st.session_state:
    st.session_state.sources = []
if "approved_sources" not in st.session_state:
    st.session_state.approved_sources = None
if "stage" not in st.session_state:
    st.session_state.stage = "input"  # input → review → summary


def parse_sources(text: str) -> list[dict]:
    """חילוץ מקורות מהתשובה של ה-Agent"""
    pattern = r"\[(\d+)\]\s+Title:\s*(.+?)\n\s+URL:\s*(.+?)\n\s+Summary:\s*(.+?)(?=\[\d+\]|\Z)"
    matches = re.findall(pattern, text, re.DOTALL)
    return [
        {"index": m[0], "title": m[1].strip(), "url": m[2].strip(), "summary": m[3].strip()}
        for m in matches
    ]


def _extract_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in content)
    return str(content)


def run_agent(topic: str) -> str:
    config = {"configurable": {"thread_id": st.session_state.thread_id}}
    result = st.session_state.agent.invoke(
        {"messages": [{"role": "user", "content": f"Research topic: {topic}"}]},
        config=config,
    )
    return _extract_text(result["messages"][-1].content)


def run_summary(approved: list[dict]) -> str:
    sources_text = "\n".join(
        [f"[{s['index']}] {s['title']}\n{s['summary']}" for s in approved]
    )
    config = {"configurable": {"thread_id": st.session_state.thread_id}}
    result = st.session_state.agent.invoke(
        {"messages": [{"role": "user", "content": (
            f"Based only on these approved sources, write a comprehensive summary of the topic:\n\n{sources_text}"
        )}]},
        config=config,
    )
    return _extract_text(result["messages"][-1].content)


# ── Stage 1: קלט נושא ──────────────────────────────────────────────────────
if st.session_state.stage == "input":
    topic = st.text_input("🔍 Enter a research topic:", placeholder="e.g. Quantum Computing")
    if st.button("Search", disabled=not topic):
        with st.spinner("Agent is searching the web..."):
            raw = run_agent(topic)
            st.session_state.sources = parse_sources(raw)
            st.session_state.raw_response = raw
            if not st.session_state.sources:
                st.warning("Could not parse sources. Raw response:")
                st.text(raw)
                st.stop()
            st.session_state.stage = "review"
            st.rerun()

# ── Stage 2: HITL — בחירת מקורות ───────────────────────────────────────────
elif st.session_state.stage == "review":
    st.subheader("📋 Review Sources — select the ones you want to keep")

    selected = []
    for src in st.session_state.sources:
        checked = st.checkbox(
            f"**{src['title']}**  \n🔗 {src['url']}  \n_{src['summary']}_",
            value=True,
            key=f"src_{src['index']}",
        )
        if checked:
            selected.append(src)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ Approve & Summarize", disabled=not selected):
            st.session_state.approved_sources = selected
            st.session_state.stage = "summary"
            st.rerun()
    with col2:
        if st.button("🔄 Start Over"):
            for key in ["sources", "approved_sources", "stage", "raw_response"]:
                del st.session_state[key]
            st.rerun()

# ── Stage 3: סיכום ─────────────────────────────────────────────────────────
elif st.session_state.stage == "summary":
    st.subheader("📝 Summary")
    with st.spinner("Generating summary from approved sources..."):
        summary = run_summary(st.session_state.approved_sources)

    st.markdown(summary)

    st.divider()
    st.caption(f"Based on {len(st.session_state.approved_sources)} approved sources")

    if st.button("🔄 Start New Research"):
        for key in ["sources", "approved_sources", "stage", "raw_response"]:
            del st.session_state[key]
        st.session_state.stage = "input"
        st.rerun()
