import json
from datetime import datetime, timezone
from io import BytesIO
import pandas as pd
import streamlit as st
import plotly.express as px
from src.risk_engine import checklist_frame, assess, category_summary, recommendations, OPTIONS

st.set_page_config(page_title="AI Risk Assessment Toolkit", page_icon="🛡️", layout="wide")
st.title("🛡️ AI Risk Assessment Toolkit")
st.caption("A transparent, checklist-based screening tool for AI chatbot application risks.")

st.warning("This prototype is an educational screening aid. It does not certify compliance with OWASP, NIST, or any law. Scores depend on the accuracy of the answers.")

with st.sidebar:
    st.header("Assessment details")
    system_name = st.text_input("AI application name", "Example College Helpdesk Chatbot")
    assessor = st.text_input("Assessor", "Student researcher")
    context = st.text_area("Purpose / context", "A chatbot that answers common student queries.")
    st.markdown("---")
    st.write("Answer each control based on evidence, not assumptions.")

controls = checklist_frame()
st.subheader("Security control checklist")
st.write("Select **Yes**, **Partially**, **No**, or **Not applicable** for each question.")
answers = []
for category, group in controls.groupby("category", sort=False):
    with st.expander(category, expanded=True):
        for _, row in group.iterrows():
            response = st.radio(
                f"{row['control_id']} — {row['question']}",
                OPTIONS,
                index=1,
                horizontal=True,
                key=row["control_id"],
            )
            answers.append({
                "control_id": row["control_id"],
                "category": row["category"],
                "question": row["question"],
                "framework_mapping": row["framework_mapping"],
                "response": response,
            })

if st.button("Generate risk assessment", type="primary", use_container_width=True):
    try:
        result = assess(answers)
        summary = category_summary(answers)
        recs = recommendations(answers)
        st.session_state["assessment"] = {
            "details": {
                "system_name": system_name,
                "assessor": assessor,
                "context": context,
                "created_utc": datetime.now(timezone.utc).isoformat(),
            },
            "result": result,
            "summary": summary.to_dict(orient="records"),
            "responses": answers,
            "recommendations": recs,
        }
    except ValueError as exc:
        st.error(str(exc))

assessment = st.session_state.get("assessment")
if assessment:
    st.divider()
    st.subheader("Assessment results")
    a, b, c = st.columns(3)
    a.metric("Overall risk score", f"{assessment['result']['risk_score']} / 100")
    b.metric("Risk level", assessment["result"]["risk_level"])
    c.metric("Controls assessed", assessment["result"]["applicable_controls"])
    st.caption("Higher scores indicate more unanswered or partially implemented security controls under this prototype's scoring rule.")
    summary = pd.DataFrame(assessment["summary"])
    if not summary.empty:
        st.plotly_chart(px.bar(summary, x="category", y="risk_score", color="risk_score",
                               range_y=[0, 100], title="Risk score by category",
                               labels={"risk_score": "Risk score (0–100)", "category": "Control category"}),
                       use_container_width=True)
    st.markdown("### Recommended actions")
    for item in assessment["recommendations"]:
        st.write(f"- {item}")
    st.markdown("### Control-level results")
    st.dataframe(pd.DataFrame(assessment["responses"]), use_container_width=True, hide_index=True)

    report = {
        **assessment,
        "method": "Yes=0 risk points; Partially=1; No=2; Not applicable excluded. Normalized to 0–100.",
        "limitations": [
            "Checklist answers are self-reported and are not independently verified.",
            "The score is a prioritization aid, not a probability of breach.",
            "Framework mappings are indicative and do not establish formal compliance.",
        ],
    }
    payload = json.dumps(report, indent=2).encode("utf-8")
    st.download_button("Download assessment report (JSON)", payload,
                       file_name="ai_risk_assessment_report.json", mime="application/json")
    csv_bytes = pd.DataFrame(assessment["responses"]).to_csv(index=False).encode("utf-8")
    st.download_button("Download checklist results (CSV)", csv_bytes,
                       file_name="ai_risk_checklist_results.csv", mime="text/csv")
