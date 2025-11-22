import streamlit as st
import requests
import time
import json
from io import BytesIO

API_BASE = "http://127.0.0.1:8000"  # FastAPI backend URL

st.set_page_config(page_title="AI Automation Dashboard", layout="wide")
st.title("AI Automation Dashboard")

st.markdown("""
Enter your task query and your email to receive a PDF report.
You can watch the task progress in real-time below.
""")

# ----------------------------
# User Input
# ----------------------------
query = st.text_area("Enter your query:", height=100)
email = st.text_input("Enter your email:")

run_button = st.button("Run Task")

if run_button:
    if not query.strip():
        st.error("Please enter a query.")
    elif not email.strip():
        st.error("Please enter an email.")
    else:
        # ----------------------------
        # Submit Task to FastAPI
        # ----------------------------
        with st.spinner("Submitting task..."):
            try:
                response = requests.post(f"{API_BASE}/api/run-task", json={
                    "query": query,
                    "email": email
                })
                task_data = response.json()
                task_id = task_data.get("task_id")
                st.success(f"Task submitted! Task ID: {task_id}")
            except Exception as e:
                st.error(f"Failed to submit task: {e}")
                st.stop()

        # ----------------------------
        # Poll Task Status
        # ----------------------------
        status_placeholder = st.empty()
        result_placeholder = st.empty()
        pdf_bytes = None

        while True:
            try:
                status_res = requests.get(f"{API_BASE}/api/status/{task_id}").json()
                status = status_res.get("status")
                result = status_res.get("result", {})
                error = status_res.get("error")
                pdf_path = result.get("5", {}).get("pdf_path")  # Step 5 is PDF generation

                # Display status
                status_placeholder.info(f"Current Status: {status}")

                # Display step-by-step logs if available
                if result:
                    for step_id, step_result in result.items():
                        st.text(f"Step {step_id}: {json.dumps(step_result)}")

                # Completed
                if status == "completed":
                    st.success("Task completed!")
                    result_placeholder.json(result)

                    # Read PDF bytes
                    if pdf_path:
                        with open(pdf_path, "rb") as f:
                            pdf_bytes = f.read()

                        # Buttons for PDF download and resend to email
                        col1, col2 = st.columns(2)

                        with col1:
                            st.download_button(
                                label="📥 Download PDF",
                                data=pdf_bytes,
                                file_name="research_report.pdf",
                                mime="application/pdf"
                            )

                        with col2:
                            if st.button("✉️ Send PDF to Email"):
                                try:
                                    email_res = requests.post(f"{API_BASE}/api/send-email", json={
                                        "email": email,
                                        "pdf_path": pdf_path
                                    })
                                    if email_res.status_code == 200:
                                        st.success("PDF sent to your email successfully!")
                                    else:
                                        st.error("Failed to send email. Try again.")
                                except Exception as e:
                                    st.error(f"Error sending email: {e}")

                    break

                # Failed
                if status == "failed":
                    st.error(f"Task failed: {error}")
                    break

                time.sleep(2)  # Poll every 2 seconds

            except Exception as e:
                st.error(f"Error fetching status: {e}")
                break
