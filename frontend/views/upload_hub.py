import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
from frontend.utils.api_client import upload_resume, match_candidates

API_URL = "https://ai-resume-screener-saas.onrender.com"


def render():
    if "persisted_job_title" not in st.session_state:
        st.session_state["persisted_job_title"] = ""
    if "persisted_job_desc" not in st.session_state:
        st.session_state["persisted_job_desc"] = ""
    if "uploaded_batch_names" not in st.session_state:
        st.session_state["uploaded_batch_names"] = []

    st.title("Resume Screening Hub")

    st.subheader("Bulk Resume Upload & Batch Processing")
    uploaded_files = st.file_uploader(
        "Choose PDF or DOCX files", type=["pdf", "docx"], accept_multiple_files=True
    )

    if uploaded_files and st.button("Upload & Process Batch"):
        with st.spinner("Processing multiple candidate resumes..."):
            success_count = 0
            batch_ids = []
            batch_names = []
            for file in uploaded_files:
                res = upload_resume(file)
                if res.status_code == 200:
                    success_count += 1
                    data = res.json()
                    cid = data.get("candidate_id")
                    cname = data.get("name") or file.name
                    if cid is not None and cid not in batch_ids:
                        batch_ids.append(cid)
                        batch_names.append(f"{cname} ({file.name})")

            st.session_state["current_batch_ids"] = batch_ids
            st.session_state["uploaded_batch_names"] = batch_names
            st.session_state["matched_results"] = []
            st.success(
                f"Successfully processed {success_count} out of {len(uploaded_files)} candidate resumes!"
            )

    if st.session_state.get("uploaded_batch_names"):
        col_info, col_reset = st.columns([4.5, 1])
        with col_info:
            loaded_list = " • ".join(st.session_state["uploaded_batch_names"])
            st.info(
                f"**Active Session Batch ({len(st.session_state['uploaded_batch_names'])} resumes ready):** {loaded_list}"
            )
        with col_reset:
            if st.button("Clear Batch", use_container_width=True):
                st.session_state["current_batch_ids"] = []
                st.session_state["uploaded_batch_names"] = []
                st.session_state["matched_results"] = []
                st.session_state["persisted_job_title"] = ""
                st.session_state["persisted_job_desc"] = ""
                st.rerun()

    st.markdown("---")
    st.subheader("Match Candidates with Job Description")

    job_title = st.text_input("Job Title", value=st.session_state["persisted_job_title"])
    st.session_state["persisted_job_title"] = job_title

    job_desc = st.text_area(
        "Job Description", value=st.session_state["persisted_job_desc"], height=180
    )
    st.session_state["persisted_job_desc"] = job_desc

    if st.button("Run Screening"):
        batch_ids = st.session_state.get("current_batch_ids", [])
        if not batch_ids:
            st.warning(
                "Please upload and process resumes in this session first before running screening."
            )
        else:
            with st.spinner("Evaluating candidates against the job description..."):
                res = match_candidates(job_title, job_desc, candidate_ids=batch_ids)
                if res.status_code == 200:
                    try:
                        data = res.json()
                        if isinstance(data, list):
                            st.session_state["matched_results"] = data
                        elif isinstance(data, dict):
                            st.session_state["matched_results"] = data.get(
                                "matched_candidates",
                                data.get("results", data.get("data", [])),
                            )
                        else:
                            st.session_state["matched_results"] = []

                        if st.session_state["matched_results"]:
                            st.success(
                                f"Matching completed successfully! Found {len(st.session_state['matched_results'])} candidates."
                            )
                        else:
                            st.warning(
                                "Matching completed, but no candidates were returned for this batch."
                            )
                    except Exception as e:
                        st.error(f"Error parsing screening data: {e}")
                        st.session_state["matched_results"] = []
                else:
                    st.error(f"Screening failed: {res.text}")
                    st.session_state["matched_results"] = []

    if "matched_results" in st.session_state and st.session_state["matched_results"]:
        st.markdown("---")
        st.subheader("Live Screening Analytics & Results")

        results = st.session_state["matched_results"]
        df = pd.DataFrame(results)

        if not df.empty and "candidate_id" in df.columns:
            df = df.drop_duplicates(subset=["candidate_id"])

        if not df.empty and "score" in df.columns:
            df = df.sort_values(by="score", ascending=False).reset_index(drop=True)
            df.insert(0, "rank", range(1, len(df) + 1))

        display_df = df.drop(columns=["candidate_id"], errors="ignore")
        st.dataframe(display_df, hide_index=True, use_container_width=True)

        if not df.empty and "name" in df.columns and "score" in df.columns:
            if len(df) > 1:
                st.markdown("---")
                st.subheader("Multi-Candidate Section Comparison")

                sections = ["SKILLS", "PROJECTS", "EXPERIENCE", "SUMMARY"]
                fig_compare = go.Figure()

                for _, row in df.iterrows():
                    s_score = float(row.get("skills_score", row["score"]))
                    p_score = float(row.get("projects_score", row["score"]))
                    e_score = float(row.get("experience_score", row["score"]))
                    sum_score = float(row.get("summary_score", row["score"]))

                    fig_compare.add_trace(
                        go.Bar(
                            name=f"{row['name']} ({row['score']}%)",
                            x=sections,
                            y=[s_score, p_score, e_score, sum_score],
                            text=[
                                f"{s_score}%",
                                f"{p_score}%",
                                f"{e_score}%",
                                f"{sum_score}%",
                            ],
                            textposition="outside",
                        )
                    )

                fig_compare.update_layout(
                    barmode="group",
                    xaxis=dict(title="", showgrid=False, color="white"),
                    yaxis=dict(
                        title="Score (%)",
                        range=[0, 115],
                        showgrid=True,
                        gridcolor="#222",
                        color="white",
                    ),
                    height=380,
                    margin=dict(l=10, r=20, t=40, b=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="white"),
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.02,
                        xanchor="right",
                        x=1,
                    ),
                )
                st.plotly_chart(fig_compare, use_container_width=True)

            st.markdown("---")
            st.subheader("Individual Candidate Deep-Dive")

            candidate_options = {
                f"#{row.get('rank', idx + 1)} {row['name']} ({row.get('email', 'N/A')}) — {row['score']}%": idx
                for idx, row in df.iterrows()
            }
            selected_label = st.selectbox(
                "Select a candidate to inspect status & section breakdown",
                options=list(candidate_options.keys()),
            )
            selected_row = df.iloc[candidate_options[selected_label]]
            selected_score = float(selected_row["score"])

            st.markdown(
                f"#### Candidate Status Speedometers — {selected_row['name']}"
            )
            col_g1, col_g2, col_g3 = st.columns(3)

            with col_g1:
                fig_poor = go.Figure(
                    go.Indicator(
                        mode="gauge+number",
                        value=selected_score if selected_score < 40 else 0,
                        title={
                            "text": "Poor (<40%)",
                            "font": {"color": "#FF3B30", "size": 14},
                        },
                        number={
                            "font": {"color": "#FF3B30", "size": 28},
                            "suffix": "%",
                        },
                        gauge={
                            "axis": {"range": [0, 100]},
                            "bar": {"color": "#FF3B30"},
                            "bgcolor": "#1e1e1e",
                        },
                    )
                )
                fig_poor.update_layout(
                    height=220,
                    margin=dict(l=10, r=10, t=30, b=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig_poor, use_container_width=True)

            with col_g2:
                fig_avg = go.Figure(
                    go.Indicator(
                        mode="gauge+number",
                        value=selected_score if 40 <= selected_score < 70 else 0,
                        title={
                            "text": "Average (40-70%)",
                            "font": {"color": "#FF9500", "size": 14},
                        },
                        number={
                            "font": {"color": "#FF9500", "size": 28},
                            "suffix": "%",
                        },
                        gauge={
                            "axis": {"range": [0, 100]},
                            "bar": {"color": "#FF9500"},
                            "bgcolor": "#1e1e1e",
                        },
                    )
                )
                fig_avg.update_layout(
                    height=220,
                    margin=dict(l=10, r=10, t=30, b=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig_avg, use_container_width=True)

            with col_g3:
                fig_exc = go.Figure(
                    go.Indicator(
                        mode="gauge+number",
                        value=selected_score if selected_score >= 70 else 0,
                        title={
                            "text": "Excellent (>=70%)",
                            "font": {"color": "#34C759", "size": 14},
                        },
                        number={
                            "font": {"color": "#34C759", "size": 28},
                            "suffix": "%",
                        },
                        gauge={
                            "axis": {"range": [0, 100]},
                            "bar": {"color": "#34C759"},
                            "bgcolor": "#1e1e1e",
                        },
                    )
                )
                fig_exc.update_layout(
                    height=220,
                    margin=dict(l=10, r=10, t=30, b=10),
                    paper_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig_exc, use_container_width=True)

            st.markdown(
                f"#### Section-Wise Competency Breakdown — {selected_row['name']}"
            )

            skills_score = float(selected_row.get("skills_score", selected_score))
            projects_score = float(selected_row.get("projects_score", selected_score))
            exp_score = float(selected_row.get("experience_score", selected_score))
            summary_score = float(selected_row.get("summary_score", selected_score))

            sections_df = pd.DataFrame(
                {
                    "Section": ["SKILLS", "PROJECTS", "EXPERIENCE", "SUMMARY"],
                    "Score": [skills_score, projects_score, exp_score, summary_score],
                }
            )

            fig_bar = px.bar(
                sections_df,
                x="Score",
                y="Section",
                orientation="h",
                text="Score",
                color="Section",
                color_discrete_map={
                    "SKILLS": "#FF9500",
                    "PROJECTS": "#FF3B30",
                    "EXPERIENCE": "#AF52DE",
                    "SUMMARY": "#00C7BE",
                },
            )
            fig_bar.update_traces(
                texttemplate="%{text}%",
                textposition="outside",
                marker=dict(cornerradius=8),
            )
            fig_bar.update_layout(
                xaxis=dict(range=[0, 115], showgrid=False),
                yaxis=dict(showgrid=False, categoryorder="total ascending"),
                height=300,
                margin=dict(l=10, r=20, t=20, b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
            )
            st.plotly_chart(fig_bar, use_container_width=True)

            st.markdown("---")
            st.subheader("AI Resume Gap Analysis & Recommendations")

            for _, row in df.iterrows():
                with st.expander(
                    f"#{row.get('rank', '')} Improvement Tips for {row['name']} (Score: {row['score']}%)"
                ):
                    if "missing_keywords" in row and row["missing_keywords"]:
                        st.warning(
                            f"Missing Key Terms from Job Description: {', '.join(row['missing_keywords'])}"
                        )
                        st.info(
                            f"AI Recommendation: {row.get('recommendation', 'Include these keywords in your skills or projects section to bridge the gap.')}"
                        )
                    else:
                        st.success(
                            "Great job! No major keyword gaps found for this job description."
                        )

                    st.markdown("---")
                    st.markdown("#### 🤖 AI Interview Question Generator")

                    if st.button(
                        "Generate Interview Questions",
                        key=f"q_btn_{row['candidate_id']}",
                    ):
                        with st.spinner(
                            "Generating targeted interview questions using Gemini..."
                        ):
                            try:
                                active_job_id = st.session_state.get("current_job_id")

                                if not active_job_id:
                                    st.error(
                                        "Please select an active job from the sidebar first!"
                                    )
                                else:
                                    response = requests.post(
                                        f"{API_URL}/screening/generate-questions/{row['candidate_id']}",
                                        params={"job_id": active_job_id},
                                    )

                                    if response.status_code == 200:
                                        data = response.json()
                                        st.success("Questions Generated Successfully!")
                                        st.markdown(data["interview_questions"])
                                        st.session_state[
                                            f"questions_{row['candidate_id']}"
                                        ] = data["interview_questions"]
                                    else:
                                        st.error(
                                            f"Failed to generate questions: {response.text}"
                                        )
                            except Exception as e:
                                st.error(f"Error connecting to backend: {e}")

                    if f"questions_{row['candidate_id']}" in st.session_state:
                        st.markdown("---")
                        st.markdown("#### 📧 Email Questions to Recruiter/Manager")
                        recipient_email = st.text_input(
                            "Recipient Email",
                            key=f"email_input_{row['candidate_id']}",
                        )

                        if st.button(
                            "Send Questions via Email",
                            key=f"email_btn_{row['candidate_id']}_send",
                        ):
                            if not recipient_email:
                                st.error("Please enter a recipient email address!")
                            else:
                                with st.spinner("Sending email..."):
                                    try:
                                        active_job_id = st.session_state.get(
                                            "current_job_id"
                                        )
                                        email_res = requests.post(
                                            f"{API_URL}/screening/send-questions-email/{row['candidate_id']}",
                                            params={
                                                "job_id": active_job_id,
                                                "email": recipient_email,
                                            },
                                        )
                                        if email_res.status_code == 200:
                                            st.success("Email sent successfully!")
                                        else:
                                            st.error(
                                                f"Failed to send email: {email_res.text}"
                                            )
                                    except Exception as e:
                                        st.error(f"Error connecting to backend: {e}")