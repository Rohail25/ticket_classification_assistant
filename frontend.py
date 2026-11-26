import os
import requests
import streamlit as st

st.set_page_config(page_title="University IT Ticket Assistant", page_icon="🎓", layout="centered")
st.title("🎓 University IT Ticket Assistant")
st.write("Enter a fictional or anonymized support ticket. The assistant suggests a category and factual summary for human review.")
api_url = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

with st.form("ticket_form"):
    ticket = st.text_area("Ticket description", height=160, placeholder="Example: I cannot connect to campus Wi-Fi...")
    prompt_version = st.selectbox("Prompt version", ["v2", "v1"], index=0)
    simulate_failure = st.checkbox("Simulate model failure (demo)")
    submitted = st.form_submit_button("Analyze ticket")

if submitted:
    if not ticket.strip():
        st.error("Please enter a ticket before submitting.")
    else:
        try:
            response = requests.post(
                f"{api_url}/analyze",
                json={"ticket": ticket, "prompt_version": prompt_version, "simulate_failure": simulate_failure},
                timeout=15,
            )
            if response.ok:
                result = response.json()
                st.success("Analysis completed — please review before taking action.")
                st.metric("Suggested category", result["category"])
                st.write("**Factual summary**")
                st.info(result["summary"])
                st.caption(f"Mode: {result['mode']} | Prompt: {result['prompt_version']} | Human review required")
            else:
                try:
                    detail = response.json().get("detail", response.text)
                except ValueError:
                    detail = response.text
                st.error(f"API error ({response.status_code}): {detail}")
        except requests.RequestException as exc:
            st.error(f"Backend unavailable: {exc}. Check that the FastAPI server is running.")
st.divider()
st.caption("Educational mock implementation. It does not contact an LLM or perform account changes.")
