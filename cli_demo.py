#!/usr/bin/env python3
"""
Langfuse CLI Demo (no Docker required)

Usage:
  export LANGFUSE_PUBLIC_KEY=... 
  export LANGFUSE_SECRET_KEY=...
  # Optional, defaults to Langfuse Cloud
  export LANGFUSE_HOST=https://cloud.langfuse.com 

  source .venv/bin/activate
  python cli_demo.py
"""

import os
import uuid
from datetime import datetime
from langfuse import Langfuse


def get_client() -> Langfuse:
    host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")

    if not public_key or not secret_key:
        raise RuntimeError(
            "Missing credentials. Set LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY (and optionally LANGFUSE_HOST)."
        )

    return Langfuse(secret_key=secret_key, public_key=public_key, host=host)


def main() -> None:
    print("🚀 Running Langfuse CLI demo...")
    client = get_client()

    # Create a simple trace with an event and a score
    trace_id = str(uuid.uuid4())

    client.create_event(
        trace_id=trace_id,
        name="user_query",
        input="What is the capital of France?",
        metadata={"topic": "geography", "demo": "cli"}
    )

    client.create_event(
        trace_id=trace_id,
        name="ai_response",
        input="What is the capital of France?",
        output="Paris is the capital of France.",
        metadata={"model": "demo-llm", "demo": "cli"}
    )

    client.create_score(
        trace_id=trace_id,
        name="accuracy",
        value=1.0,
        comment="Factually correct",
        metadata={"eval_method": "fact_check", "timestamp": datetime.now().isoformat()}
    )

    client.flush()

    print("✅ CLI demo completed. Data sent to Langfuse.")
    print("If using Cloud, open your Langfuse project to view the trace.")


if __name__ == "__main__":
    main()


