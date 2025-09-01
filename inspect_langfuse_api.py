#!/usr/bin/env python3
"""Inspect Langfuse API method signatures"""

from langfuse import Langfuse
import inspect

# Initialize Langfuse client
langfuse = Langfuse(
    secret_key="sk-lf-7733bbe5-8491-4efb-b348-2cb721d127ef",
    public_key="pk-lf-d76ad5fc-231d-4a4b-a129-0fb12dd09826",
    host="http://localhost:3000"
)

print("Inspecting Langfuse API method signatures...")

methods_to_inspect = [
    'create_event',
    'create_score', 
    'start_generation',
    'start_observation',
    'start_span'
]

for method_name in methods_to_inspect:
    if hasattr(langfuse, method_name):
        method = getattr(langfuse, method_name)
        sig = inspect.signature(method)
        print(f"\n{method_name}{sig}")
        
        # Get docstring if available
        if method.__doc__:
            print(f"  Doc: {method.__doc__[:100]}...")
    else:
        print(f"\n{method_name}: Method not found")

# Try to call methods with minimal parameters
print("\n" + "="*50)
print("Testing method calls with minimal parameters...")

try:
    print("\n1. Testing create_event with minimal params...")
    event = langfuse.create_event(name="test_event")
    print("   ✅ create_event works with just name")
except Exception as e:
    print(f"   ❌ create_event failed: {e}")

try:
    print("\n2. Testing start_generation with minimal params...")
    gen = langfuse.start_generation(name="test_generation")
    print("   ✅ start_generation works with just name")
except Exception as e:
    print(f"   ❌ start_generation failed: {e}")

try:
    print("\n3. Testing create_score with minimal params...")
    score = langfuse.create_score(name="test_score", value=0.5)
    print("   ✅ create_score works with name and value")
except Exception as e:
    print(f"   ❌ create_score failed: {e}")

