#!/usr/bin/env python3
"""Test script to understand Langfuse API"""

from langfuse import Langfuse
import inspect

# Initialize Langfuse client
langfuse = Langfuse(
    secret_key="sk-lf-7733bbe5-8491-4efb-b348-2cb721d127ef",
    public_key="pk-lf-d76ad5fc-231d-4a4b-a129-0fb12dd09826",
    host="http://localhost:3000"
)

print("Langfuse client methods:")
methods = [method for method in dir(langfuse) if not method.startswith('_')]
for method in methods:
    print(f"  - {method}")

print("\nTrying to create a simple trace...")

try:
    # Try different API patterns
    trace = langfuse.trace(name="test_trace")
    print("✅ trace() method works")
except Exception as e:
    print(f"❌ trace() failed: {e}")
    
    try:
        # Try alternative API
        generation = langfuse.generation(name="test_generation")
        print("✅ generation() method works")
    except Exception as e2:
        print(f"❌ generation() failed: {e2}")
        
        try:
            # Try event API
            event = langfuse.event(name="test_event")
            print("✅ event() method works")
        except Exception as e3:
            print(f"❌ event() failed: {e3}")

print("\nInspecting Langfuse class...")
print("Available methods:")
for name, method in inspect.getmembers(langfuse, predicate=inspect.ismethod):
    if not name.startswith('_'):
        print(f"  {name}: {method}")

