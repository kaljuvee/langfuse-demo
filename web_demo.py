#!/usr/bin/env python3
"""
Streamlit Web Demo for Langfuse (no Docker required)

Run:
  export LANGFUSE_PUBLIC_KEY=...
  export LANGFUSE_SECRET_KEY=...
  export LANGFUSE_HOST=https://cloud.langfuse.com  # optional
  source .venv/bin/activate
  streamlit run web_demo.py
"""

import os
import uuid
from datetime import datetime
import streamlit as st
from langfuse import Langfuse


def get_client() -> Langfuse:
    host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")

    # Allow override via UI if env not set
    if not public_key or not secret_key:
        st.info("Enter Langfuse credentials (not stored)")
        host = st.text_input("Langfuse Host", host)
        public_key = st.text_input("Public Key", value=public_key or "", type="password")
        secret_key = st.text_input("Secret Key", value=secret_key or "", type="password")

    if not public_key or not secret_key:
        raise RuntimeError("Langfuse credentials required.")

    return Langfuse(secret_key=secret_key, public_key=public_key, host=host)


def main() -> None:
    st.set_page_config(page_title="Langfuse Web Demo", page_icon="🧪", layout="centered")
    st.title("Langfuse Web Demo")
    st.caption("No Docker required. Sends events/scores to Langfuse Cloud by default.")

    with st.sidebar:
        st.markdown("**Instructions**")
        st.write("1. Set LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY in your shell, or enter them here.")
        st.write("2. Enter a question and response.")
        st.write("3. Submit to send to Langfuse.")

    try:
        client = get_client()
    except Exception as e:
        st.warning(str(e))
        st.stop()

    with st.form("demo_form", clear_on_submit=False):
        query = st.text_input("User question", "What is the capital of France?")
        response = st.text_area("AI response", "Paris is the capital of France.")
        submitted = st.form_submit_button("Send to Langfuse")

    if submitted:
        trace_id = str(uuid.uuid4())
        try:
            client.create_event(
                trace_id=trace_id,
                name="user_query",
                input=query,
                metadata={"demo": "web", "topic": "demo"}
            )
            client.create_event(
                trace_id=trace_id,
                name="ai_response",
                input=query,
                output=response,
                metadata={"demo": "web", "model": "demo-llm"}
            )
            client.create_score(
                trace_id=trace_id,
                name="helpfulness",
                value=0.9 if "paris" in response.lower() else 0.5,
                comment="Simple heuristic score",
                metadata={"eval_method": "heuristic", "timestamp": datetime.now().isoformat()}
            )
            client.flush()
            st.success("Sent to Langfuse! Check your project dashboard.")
        except Exception as e:
            st.error(f"Error: {e}")


if __name__ == "__main__":
    main()


