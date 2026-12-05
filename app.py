from datetime import datetime, timezone
from html import escape
from pathlib import Path
from uuid import uuid4

import streamlit as st
import streamlit.components.v1 as components

from backend.config import settings
from backend.graph import strategy_graph

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = BASE_DIR / "templates" / "index.html"
CSS_PATH = BASE_DIR / "static" / "style.css"

SECTIONS = [
    ("idea_validation", "01 Validation", "1. Startup Idea Validation"),
    ("market_research", "02 Market", "2. Market Research (TAM / SAM / SOM)"),
    ("competitor_analysis", "03 Competitors", "3. Competitor Analysis"),
    ("business_model", "04 Business Model", "4. Business Model & Monetization"),
    ("financial_planning", "05 Financials", "5. Financial Planning & Break-Even"),
    ("investor_pitch", "06 Investor Pitch", "6. Investor Pitch & Go-To-Market"),
]

SAMPLE_IDEA = (
    "An AI-assisted inventory and reorder planner for independent pharmacies and "
    "grocery stores that flags slow-moving stock and suggests restock quantities "
    "based on weekly sales trends."
)


def _format_label(key: str) -> str:
    return key.replace("_", " ").title()


def _on_sample_click() -> None:
    st.session_state["idea_draft"] = SAMPLE_IDEA
    st.session_state["idea_version"] = st.session_state.get("idea_version", 0) + 1


def _render_value_html(value) -> str:
    if isinstance(value, list):
        items_html = []
        for item in value:
            if isinstance(item, dict):
                parts = [
                    f"<strong>{escape(_format_label(str(k)))}:</strong> "
                    f"{escape(', '.join(map(str, v)) if isinstance(v, list) else str(v))}"
                    for k, v in item.items()
                ]
                items_html.append(f"<li>{' &middot; '.join(parts)}</li>")
            else:
                items_html.append(f"<li>{escape(str(item))}</li>")
        return f"<ul>{''.join(items_html)}</ul>"

    if isinstance(value, dict):
        rows = [
            f"<p><strong>{escape(_format_label(str(k)))}:</strong> "
            f"{escape(', '.join(map(str, v)) if isinstance(v, list) else str(v))}</p>"
            for k, v in value.items()
        ]
        return "".join(rows)

    return f"<p>{escape(str(value if value is not None else 'N/A'))}</p>"


def _build_downloadable_markdown(run_record: dict) -> str:
    lines = [
        "# AI Startup Strategy Advisor — Strategy Report",
        f"**Startup Idea:** {run_record['startup_idea']}",
        f"**Model:** {run_record['model']}",
        f"**Run ID:** {run_record['run_id']}",
        f"**Generated (UTC):** {run_record['timestamp']}",
        "",
    ]
    report = run_record.get("report", {})
    for sec_key, _, sec_title in SECTIONS:
        lines.append(f"## {sec_title}")
        sec_data = report.get(sec_key, {})
        if isinstance(sec_data, dict):
            for f_key, f_val in sec_data.items():
                lines.append(f"### {_format_label(str(f_key))}")
                if isinstance(f_val, list):
                    for item in f_val:
                        if isinstance(item, dict):
                            joined = " | ".join(f"{_format_label(str(k))}: {v}" for k, v in item.items())
                            lines.append(f"- {joined}")
                        else:
                            lines.append(f"- {item}")
                elif isinstance(f_val, dict):
                    for k, v in f_val.items():
                        lines.append(f"- **{_format_label(str(k))}:** {v}")
                else:
                    lines.append(str(f_val if f_val is not None else "N/A"))
                lines.append("")
    return "\n".join(lines)


def _build_html_page(
    latest_run: dict | None,
    history: list[dict],
    view_mode: str,
    active_tab_key: str,
) -> str:
    html_tpl = TEMPLATE_PATH.read_text(encoding="utf-8")
    css_text = CSS_PATH.read_text(encoding="utf-8")

    key_count = len(settings.get_available_keys())
    status_text = f"API Online · {key_count} Groq Key{'s' if key_count != 1 else ''}"

    if history:
        history_html = "".join(
            f"<li class='history-item'>{escape(item['startup_idea'])}</li>"
            for item in reversed(history[-5:])
        )
    else:
        history_html = "<li class='muted-item'>No strategy runs yet in this session.</li>"

    step_classes = [""] * 6

    if not latest_run:
        run_meta = "Submit an idea to generate structured insights across all 6 agents."
        keys_bar_html = ""
        summary_strip_html = ""
        report_body_html = (
            "<div class='empty-state'>"
            "<p class='empty-title'>Ready to shape your startup strategy</p>"
            "<p class='helper-text'>Enter a startup idea above or click <strong>Sample Idea</strong> to run all six agents.</p>"
            "</div>"
        )
    else:
        step_classes = ["done"] * 6
        report = latest_run.get("report", {})
        run_meta = (
            f"Model: {escape(latest_run['model'])} · "
            f"Run ID: {escape(latest_run['run_id'][:8])}"
        )

        chips = [
            f"<span class='key-chip'>{escape(_format_label(step))}: {escape(k_label)}</span>"
            for step, k_label in latest_run.get("active_keys_used", {}).items()
        ]
        keys_bar_html = f"<div class='keys-bar'>{''.join(chips)}</div>" if chips else ""

        model_val = report.get("business_model", {}).get("recommended_model") or "Strategy Ready"
        audience_list = report.get("idea_validation", {}).get("target_audience")
        audience_val = (
            ", ".join(map(str, audience_list[:2]))
            if isinstance(audience_list, list) and audience_list
            else "See Validation"
        )
        breakeven_val = (
            report.get("financial_planning", {}).get("break_even_analysis") or "See Financials"
        )

        summary_strip_html = (
            "<div class='summary-strip'>"
            f"<div class='summary-card'><div class='summary-label'>Recommended Model</div><div class='summary-value'>{escape(str(model_val))}</div></div>"
            f"<div class='summary-card'><div class='summary-label'>Target Segments</div><div class='summary-value'>{escape(str(audience_val))}</div></div>"
            f"<div class='summary-card'><div class='summary-label'>Break-Even Outlook</div><div class='summary-value'>{escape(str(breakeven_val))}</div></div>"
            "</div>"
        )

        cards_html = []
        for sec_key, _, sec_title in SECTIONS:
            if view_mode == "tabs" and sec_key != active_tab_key:
                continue
            sec_data = report.get(sec_key, {})
            fields_html = []
            if isinstance(sec_data, dict):
                for f_key, f_val in sec_data.items():
                    fields_html.append(
                        "<div class='field-block'>"
                        f"<span class='field-label'>{escape(_format_label(str(f_key)))}</span>"
                        f"{_render_value_html(f_val)}"
                        "</div>"
                    )
            cards_html.append(
                "<article class='agent-card'>"
                f"<h3>{escape(sec_title)}</h3>"
                f"<div class='field-grid'>{''.join(fields_html)}</div>"
                "</article>"
            )
        report_body_html = f"<div class='report-sections'>{''.join(cards_html)}</div>"

    extra_css = """
    .top-bar { margin-bottom: 14px; }
    .main-grid { grid-template-columns: 320px minmax(0, 1fr); }
    .history-item { white-space: normal; display: block; }
    """

    replacements = {
        "/* __INLINE_CSS__ */": css_text + "\n" + extra_css,
        "__STATUS_TEXT__": escape(status_text),
        "__HISTORY_ITEMS__": history_html,
        "__RUN_META__": run_meta,
        "__KEYS_BAR__": keys_bar_html,
        "__SUMMARY_STRIP__": summary_strip_html,
        "__REPORT_BODY__": report_body_html,
    }
    for idx, cls_name in enumerate(step_classes):
        replacements[f"__STEP_{idx}__"] = cls_name

    rendered = html_tpl
    for old, new in replacements.items():
        rendered = rendered.replace(old, new)
    return rendered


st.set_page_config(page_title="AI Startup Strategy Advisor", layout="wide")

if "history" not in st.session_state:
    st.session_state.history = []
if "selected_run_idx" not in st.session_state:
    st.session_state.selected_run_idx = None
if "idea_draft" not in st.session_state:
    st.session_state.idea_draft = ""
if "idea_version" not in st.session_state:
    st.session_state.idea_version = 0
if "view_mode" not in st.session_state:
    st.session_state.view_mode = "tabs"
if "active_tab_key" not in st.session_state:
    st.session_state.active_tab_key = "idea_validation"

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.2rem; padding-bottom: 1.5rem; max-width: 1340px; }
    div[data-testid="stTextArea"] textarea {
        border-radius: 10px;
        border: 1px solid #cbd5e1;
        font-size: 0.94rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

top_left, top_right = st.columns([2.2, 1])

with top_left:
    idea_input = st.text_area(
        "Your Startup Idea",
        value=st.session_state["idea_draft"],
        key=f"idea_area_{st.session_state['idea_version']}",
        height=105,
        placeholder="Describe the problem, target users, product idea, and value you deliver...",
    )
    st.session_state["idea_draft"] = idea_input

    b1, b2 = st.columns([1.4, 1])
    with b1:
        run_clicked = st.button("Run 6-Agent Strategy", type="primary", use_container_width=True)
    with b2:
        st.button("Sample Idea", use_container_width=True, on_click=_on_sample_click)

with top_right:
    st.markdown("**View & Session Controls**")
    m1, m2 = st.columns(2)
    with m1:
        if st.button(
            "Tab View",
            use_container_width=True,
            type="primary" if st.session_state.view_mode == "tabs" else "secondary",
        ):
            st.session_state.view_mode = "tabs"
            st.rerun()
    with m2:
        if st.button(
            "All Sections",
            use_container_width=True,
            type="primary" if st.session_state.view_mode == "all" else "secondary",
        ):
            st.session_state.view_mode = "all"
            st.rerun()

    if st.session_state.history:
        run_options = list(range(len(st.session_state.history) - 1, -1, -1))
        chosen_idx = st.selectbox(
            "Recent Session Runs",
            options=run_options,
            index=0,
            format_func=lambda i: f"Run #{i + 1}: {st.session_state.history[i]['startup_idea'][:45]}...",
        )
        st.session_state.selected_run_idx = chosen_idx
        active_for_dl = st.session_state.history[chosen_idx]

        d1, d2 = st.columns(2)
        with d1:
            st.download_button(
                label="Download .MD",
                data=_build_downloadable_markdown(active_for_dl),
                file_name=f"startup_strategy_{active_for_dl['run_id'][:8]}.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with d2:
            components.html(
                """
                <button
                    onclick="window.parent.print()"
                    style="
                        width:100%;
                        padding:7px 10px;
                        border-radius:8px;
                        border:1px solid #cbd5e1;
                        background:#ffffff;
                        color:#0f172a;
                        font-weight:600;
                        font-size:0.84rem;
                        cursor:pointer;
                    "
                >
                    Print / PDF
                </button>
                """,
                height=42,
            )

if run_clicked:
    if not settings.get_available_keys():
        st.error("No Groq API keys configured. Set GROQ_API_KEY_1 in environment or Streamlit Secrets.")
    elif len(idea_input.strip()) < 10:
        st.warning("Please enter at least 10 characters describing your startup idea.")
    else:
        run_id = str(uuid4())
        with st.spinner("Running all 6 strategy agents..."):
            final_state = strategy_graph.invoke(
                {
                    "startup_idea": idea_input.strip(),
                    "active_keys_used": {},
                    "errors": [],
                },
                config={"configurable": {"thread_id": run_id}},
            )

        record = {
            "run_id": run_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "startup_idea": idea_input.strip(),
            "model": settings.groq_model,
            "active_keys_used": final_state.get("active_keys_used", {}),
            "errors": final_state.get("errors", []),
            "report": {
                "idea_validation": final_state.get("idea_validation", {}),
                "market_research": final_state.get("market_research", {}),
                "competitor_analysis": final_state.get("competitor_analysis", {}),
                "business_model": final_state.get("business_model", {}),
                "financial_planning": final_state.get("financial_planning", {}),
                "investor_pitch": final_state.get("investor_pitch", {}),
            },
        }
        st.session_state.history.append(record)
        st.session_state.selected_run_idx = len(st.session_state.history) - 1
        st.rerun()

active_run = None
if st.session_state.history:
    idx = st.session_state.selected_run_idx
    if idx is None or idx >= len(st.session_state.history):
        idx = len(st.session_state.history) - 1
    active_run = st.session_state.history[idx]

    if st.session_state.view_mode == "tabs":
        tab_cols = st.columns(len(SECTIONS))
        for col, (sec_key, tab_label, _) in zip(tab_cols, SECTIONS):
            with col:
                if st.button(
                    tab_label,
                    key=f"tab_{sec_key}",
                    use_container_width=True,
                    type="primary" if st.session_state.active_tab_key == sec_key else "secondary",
                ):
                    st.session_state.active_tab_key = sec_key
                    st.rerun()

final_html = _build_html_page(
    latest_run=active_run,
    history=st.session_state.history,
    view_mode=st.session_state.view_mode,
    active_tab_key=st.session_state.active_tab_key,
)
components.html(final_html, height=1250, scrolling=True)