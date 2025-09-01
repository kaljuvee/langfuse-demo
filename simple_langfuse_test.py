#!/usr/bin/env python3
"""Simple Langfuse test to verify basic functionality"""

from langfuse import Langfuse
import uuid
import time

# Initialize Langfuse client
langfuse = Langfuse(
    secret_key="sk-lf-7733bbe5-8491-4efb-b348-2cb721d127ef",
    public_key="pk-lf-d76ad5fc-231d-4a4b-a129-0fb12dd09826",
    host="http://localhost:3000"
)

print("Testing Langfuse connection...")

try:
    # Test 1: Simple event creation
    print("1. Testing create_event...")
    trace_id = str(uuid.uuid4())
    
    event = langfuse.create_event(
        trace_id=trace_id,
        name="test_event",
        input="Hello, this is a test",
        metadata={"test": True}
    )
    print("   ✅ Event created successfully")
    
    # Test 2: Score creation
    print("2. Testing create_score...")
    score = langfuse.create_score(
        trace_id=trace_id,
        name="test_score",
        value=0.85,
        comment="This is a test score"
    )
    print("   ✅ Score created successfully")
    
    # Test 3: Generation
    print("3. Testing start_generation...")
    generation = langfuse.start_generation(
        trace_id=trace_id,
        name="test_generation",
        input="Test input",
        output="Test output"
    )
    print("   ✅ Generation created successfully")
    
    # Flush data
    print("4. Flushing data...")
    langfuse.flush()
    print("   ✅ Data flushed successfully")
    
    print("\n🎉 All tests passed! Langfuse is working correctly.")
    print(f"📊 Check trace at: http://localhost:3000/project/cmf18z7nh000613gv1whrkyi0/traces/{trace_id}")
    
except Exception as e:
    print(f"❌ Test failed: {e}")
    import traceback
    traceback.print_exc()

