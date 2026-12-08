"""Streamlit dashboard for the validated report.

streamlit run signal_board.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from harvest_signal.schema import schema_problems

DATA_DIR = Path(__file__).resolve().parent / "data"
DEFAULT_REPORT = DATA_DIR / "harvest_report.json"

st.set_page_config(page_title="Harvest Signal", page_icon="🪁", layout="wide")


@st.cache_data
def load_report(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def reliability_counts(sources: list[dict]) -> pd.DataFrame:
    order = ["High", "Medium", "Low", "Not Relevant"]
    counts = pd.Series([s.get("reliability", "Unknown") for s in sources]).value_counts()
    return counts.reindex(order, fill_value=0).rename("Sources").to_frame()


# ---------------------------------------------------------------- sidebar
st.sidebar.title("Harvest Signal")
uploaded = st.sidebar.file_uploader("Load another report (JSON)", type="json")

MAX_UPLOAD_BYTES = 5 * 1024 * 1024


def read_upload(file) -> dict | None:
    """Parse an uploaded report defensively; show a friendly error on failure."""
    if file.size > MAX_UPLOAD_BYTES:
        st.sidebar.error("File is larger than 5 MB.")
        return None
    try:
        data = json.loads(file.getvalue().decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        st.sidebar.error("That file is not valid UTF-8 JSON.")
        return None
    problems = schema_problems(data)
    if problems:
        st.sidebar.error("Not a Harvest Signal report: " + problems[0])
        return None
    return data


report = read_upload(uploaded) if uploaded is not None else None
if report is None:
    if not DEFAULT_REPORT.exists():
        st.error(f"No report found at {DEFAULT_REPORT}. Run `python harvest.py` first.")
        st.stop()
    report = load_report(str(DEFAULT_REPORT))

states = report.get("target_states", [])
state_filter = st.sidebar.multiselect("States", states, default=states)

# ---------------------------------------------------------------- header
st.title(f"{report.get('festival', 'Festival')} - evidence report")
st.caption(f"Analysis date: {report.get('analysis_date', 'unknown')}")

overall = report.get("overall_findings", {})
sent = report.get("sentiment_summary", {})
sources = report.get("source_quality_assessment", [])

c1, c2, c3, c4 = st.columns(4)
c1.metric("Overall sentiment", sent.get("overall_sentiment", "n/a"))
c2.metric("Overall confidence", overall.get("overall_confidence", "n/a"))
c3.metric("Sources assessed", len(sources))
c4.metric("Verified business regions", len(report.get("business_regions", [])))

st.info(overall.get("summary", "No summary available."))

tab_dates, tab_states, tab_sent, tab_find, tab_src = st.tabs(
    ["Festival dates", "State analysis", "Sentiment", "Findings", "Sources"]
)

# ---------------------------------------------------------------- dates
with tab_dates:
    rows = [r for r in report.get("festival_dates", []) if r.get("state") in state_filter]
    df = pd.DataFrame(rows)
    if df.empty:
        st.write("No dates for the selected states.")
    else:
        df["evidence_source_ids"] = df["evidence_source_ids"].apply(", ".join)
        st.dataframe(
            df[["state", "festival", "date", "verification_status", "evidence_source_ids"]],
            use_container_width=True,
            hide_index=True,
        )
        for r in rows:
            with st.expander(f"{r['state']} - why this date"):
                st.write(r.get("explanation", ""))

# ---------------------------------------------------------------- states
with tab_states:
    for entry in report.get("state_wise_analysis", []):
        if entry.get("state") not in state_filter:
            continue
        with st.expander(entry["state"], expanded=False):
            for key, label in [
                ("major_festival_traditions", "Traditions"),
                ("important_celebrations", "Celebrations"),
                ("traditional_foods", "Foods"),
                ("agricultural_connections", "Agriculture"),
                ("local_cultural_activities", "Cultural activities"),
            ]:
                st.markdown(f"**{label}:** {entry.get(key, '-')}")
            st.caption(
                "Sources: "
                + ", ".join(entry.get("relevant_source_ids", []))
                + "  |  Limitation: "
                + entry.get("evidence_limitations", "-")
            )

# ---------------------------------------------------------------- sentiment
with tab_sent:
    rows = [r for r in sent.get("state_wise_sentiment", []) if r.get("state") in state_filter]
    df = pd.DataFrame(rows)
    if not df.empty:
        df["supporting_source_ids"] = df["supporting_source_ids"].apply(", ".join)
        st.dataframe(
            df[["state", "sentiment", "confidence", "supporting_source_ids"]],
            use_container_width=True,
            hide_index=True,
        )
        for r in rows:
            with st.expander(f"{r['state']} - evidence and limits"):
                st.write(r.get("evidence_explanation", ""))
                st.caption(r.get("limitations", ""))

    if report.get("historical_comparison"):
        st.subheader("Historical comparison")
        for h in report["historical_comparison"]:
            st.markdown(f"- **{h.get('year')}** - {h.get('statistic')}")
            st.caption(h.get("distinctions", ""))

    if report.get("2027_outlook"):
        st.subheader("2027 outlook (projection, not outcome)")
        for o in report["2027_outlook"]:
            st.markdown(
                f"- **{o.get('state')} / {o.get('sector')}** "
                f"({o.get('confidence')} confidence): {o.get('observation')}"
            )
            st.caption(o.get("limitations", ""))

# ---------------------------------------------------------------- findings
with tab_find:
    left, right = st.columns(2)
    with left:
        st.subheader("Strongest verified findings")
        for item in overall.get("strongest_verified_findings", []):
            st.markdown(f"- {item}")
    with right:
        st.subheader("Insufficient evidence")
        for item in overall.get("insufficient_evidence_areas", []):
            st.markdown(f"- {item}")
    st.subheader("Limitations")
    for item in report.get("limitations", []):
        st.markdown(f"- {item}")

# ---------------------------------------------------------------- sources
with tab_src:
    st.bar_chart(reliability_counts(sources))
    df = pd.DataFrame(sources)
    if not df.empty:
        left, right = st.columns(2)
        reliab = left.multiselect(
            "Reliability",
            ["High", "Medium", "Low", "Not Relevant"],
            default=["High", "Medium", "Low", "Not Relevant"],
        )
        types = right.multiselect(
            "Source type",
            sorted(df["source_type"].dropna().unique()),
            default=sorted(df["source_type"].dropna().unique()),
        )
        view = df[df["reliability"].isin(reliab) & df["source_type"].isin(types)]
        st.dataframe(
            view[
                [
                    "source_id",
                    "title",
                    "publisher",
                    "source_type",
                    "relevant_state",
                    "reliability",
                    "limitations",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )
