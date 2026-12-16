import html
import streamlit as st
import pandas as pd
import plotly.express as px

def render_safe_dataframe(df: pd.DataFrame):
    """Render dataframe safely without crashing if pyarrow fails to import on Streamlit Cloud."""
    try:
        st.dataframe(df, hide_index=True, use_container_width=True)
        return
    except Exception:
        pass

    headers_html = "".join(
        f"<th style='padding:12px 14px;text-align:left;color:#7DD3FC;font-size:0.82rem;"
        f"text-transform:uppercase;letter-spacing:0.04em;border-bottom:1px solid rgba(56,189,248,0.28);'>"
        f"{html.escape(str(col))}</th>"
        for col in df.columns
    )

    rows_html = []
    for _, row in df.iterrows():
        cells = []
        for col in df.columns:
            val = row[col]
            if isinstance(val, list):
                tags = "".join(
                    f"<span style='display:inline-block;background:rgba(56,189,248,0.16);"
                    f"color:#E0F2FE;border:1px solid rgba(56,189,248,0.32);border-radius:999px;"
                    f"padding:2px 8px;margin:2px 4px 2px 0;font-size:0.75rem;'>"
                    f"{html.escape(str(item))}</span>"
                    for item in val
                )
                cell_content = tags or "—"
            else:
                cell_content = html.escape(str(val)) if pd.notna(val) else "—"
            cells.append(
                f"<td style='padding:11px 14px;color:#F8FAFC;font-size:0.88rem;"
                f"border-bottom:1px solid rgba(148,163,184,0.16);vertical-align:top;'>{cell_content}</td>"
            )
        rows_html.append(f"<tr>{''.join(cells)}</tr>")

    table_html = f"""
    <div style="overflow-x:auto;background:rgba(15,23,42,0.82);border:1px solid rgba(99,102,241,0.35);
                border-radius:14px;box-shadow:0 8px 24px rgba(2,6,23,0.45);margin:0.5rem 0 1rem 0;">
        <table style="width:100%;border-collapse:collapse;font-family:sans-serif;">
            <thead style="background:rgba(30,41,59,0.85);">
                <tr>{headers_html}</tr>
            </thead>
            <tbody>{''.join(rows_html)}</tbody>
        </table>
    </div>
    """
    st.markdown(table_html, unsafe_allow_html=True)


def render():
    st.title("Recruiter Analytics & Dashboard")

    results = st.session_state.get("matched_results", [])
    if not results:
        st.info(
            "No screening results in the current session yet. Upload resumes and run screening in the Upload Hub first."
        )
        return

    df = pd.DataFrame(results)
    if "candidate_id" in df.columns:
        df = df.drop_duplicates(subset=["candidate_id"])

    if "score" in df.columns:
        df = df.sort_values(by="score", ascending=False).reset_index(drop=True)
        df.insert(0, "rank", range(1, len(df) + 1))

    df = df.drop(columns=["candidate_id"], errors="ignore")

    # KPI Summary Metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Screened Candidates", len(df))
    with col2:
        avg_score = round(float(df["score"].mean()), 1) if "score" in df.columns else 0.0
        st.metric("Average Match Score", f"{avg_score}%")
    with col3:
        top_score = round(float(df["score"].max()), 1) if "score" in df.columns else 0.0
        st.metric("Top Candidate Score", f"{top_score}%")

    if "name" in df.columns and "score" in df.columns:
        st.markdown("---")
        st.subheader("Candidate Score Distribution")
        fig = px.bar(
            df,
            x="name",
            y="score",
            text="score",
            color="score",
            color_continuous_scale=["#EF4444", "#F59E0B", "#10B981"],
        )
        fig.update_traces(
            texttemplate="%{text}%",
            textposition="outside",
            textfont=dict(color="#F8FAFC"),
        )
        fig.update_layout(
            xaxis=dict(title="Candidate", color="#F8FAFC", showgrid=False),
            yaxis=dict(
                title="Match Score (%)",
                range=[0, 115],
                color="#F8FAFC",
                gridcolor="rgba(148, 163, 184, 0.2)",
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#F8FAFC"),
            coloraxis_showscale=False,
            height=360,
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Screened Candidates Database")
    render_safe_dataframe(df)

    st.markdown("---")
    st.subheader("Export Screening Reports")
    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download CSV Report",
        data=csv_data,
        file_name="ai_resume_screening_report.csv",
        mime="text/csv",
        use_container_width=True,
    )