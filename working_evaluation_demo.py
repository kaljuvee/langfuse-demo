#!/usr/bin/env python3
"""
Working Langfuse AI Evaluation Demo

This script demonstrates:
1. Scores (numeric 0-1) - Every trace/span can carry multiple score objects
2. Observations (string/JSON) - Raw LLM-as-a-judge prompt + response
3. Tags - Optional labels like eval_method="llm_judge" or dataset="golden_qa"
"""

from langfuse import Langfuse
import os
import json
import random
import time
from datetime import datetime

# Initialize Langfuse client from environment variables (Cloud by default)
LANGFUSE_HOST = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
LANGFUSE_PUBLIC_KEY = os.getenv("LANGFUSE_PUBLIC_KEY")
LANGFUSE_SECRET_KEY = os.getenv("LANGFUSE_SECRET_KEY")

if not LANGFUSE_PUBLIC_KEY or not LANGFUSE_SECRET_KEY:
    raise RuntimeError(
        "Missing Langfuse credentials. Set LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY (and optionally LANGFUSE_HOST)."
    )

langfuse = Langfuse(
    secret_key=LANGFUSE_SECRET_KEY,
    public_key=LANGFUSE_PUBLIC_KEY,
    host=LANGFUSE_HOST
)

def create_evaluation_demo():
    """Create a comprehensive evaluation demo showing scores, observations, and tags"""
    
    print("🚀 Creating Langfuse AI Evaluation Demo...")
    
    # Sample conversations for evaluation
    conversations = [
        {
            "query": "What is the capital of France?",
            "response": "The capital of France is Paris. It's located in the north-central part of the country and is known for landmarks like the Eiffel Tower and Louvre Museum.",
            "topic": "geography",
            "expected_quality": "high"
        },
        {
            "query": "How do I bake a chocolate cake?",
            "response": "To bake a chocolate cake: 1) Mix dry ingredients, 2) Add wet ingredients, 3) Bake at 350°F for 30-35 minutes.",
            "topic": "cooking", 
            "expected_quality": "high"
        },
        {
            "query": "Explain quantum computing",
            "response": "Quantum computing uses quantum bits that can be in multiple states simultaneously.",
            "topic": "technology",
            "expected_quality": "medium"
        },
        {
            "query": "How to fix computer?",
            "response": "Turn off and on again.",
            "topic": "technology",
            "expected_quality": "low"
        }
    ]
    
    for i, conv in enumerate(conversations):
        print(f"\n📝 Processing conversation {i+1}: {conv['query'][:40]}...")
        
        # 1. CREATE EVENTS (Basic conversation tracking)
        user_event = langfuse.create_event(
            name="user_query",
            input=conv["query"],
            metadata={
                "role": "user",
                "topic": conv["topic"],
                "conversation_id": f"conv_{i+1}"
            }
        )
        
        ai_event = langfuse.create_event(
            name="ai_response", 
            input=conv["query"],
            output=conv["response"],
            metadata={
                "role": "assistant",
                "model": "demo-llm-v1",
                "topic": conv["topic"],
                "expected_quality": conv["expected_quality"],
                "conversation_id": f"conv_{i+1}"
            }
        )
        
        # 2. CREATE SCORES (Numeric 0-1 evaluations)
        print("   📊 Creating evaluation scores...")
        
        # Quality Score (LLM-as-a-judge simulation)
        quality_score = simulate_quality_evaluation(conv)
        langfuse.create_score(
            name="response_quality",
            value=quality_score["score"],
            comment=quality_score["reasoning"],
            metadata={
                "eval_method": "llm_judge",
                "evaluator": "gpt-4-quality-judge",
                "conversation_id": f"conv_{i+1}",
                "timestamp": datetime.now().isoformat()
            }
        )
        
        # Helpfulness Score (Rule-based)
        helpfulness_score = simulate_helpfulness_evaluation(conv)
        langfuse.create_score(
            name="helpfulness",
            value=helpfulness_score["score"],
            comment=helpfulness_score["reasoning"],
            metadata={
                "eval_method": "rule_based",
                "evaluator": "helpfulness-analyzer-v1",
                "conversation_id": f"conv_{i+1}",
                "timestamp": datetime.now().isoformat()
            }
        )
        
        # Accuracy Score (Fact-checking simulation)
        accuracy_score = simulate_accuracy_evaluation(conv)
        langfuse.create_score(
            name="factual_accuracy",
            value=accuracy_score["score"],
            comment=accuracy_score["reasoning"],
            metadata={
                "eval_method": "fact_checking",
                "evaluator": "fact-checker-v2",
                "conversation_id": f"conv_{i+1}",
                "timestamp": datetime.now().isoformat()
            }
        )
        
        print(f"     ✅ Quality: {quality_score['score']:.3f}")
        print(f"     ✅ Helpfulness: {helpfulness_score['score']:.3f}")
        print(f"     ✅ Accuracy: {accuracy_score['score']:.3f}")
        
        # 3. CREATE OBSERVATIONS (LLM-as-a-judge prompt + response)
        print("   🔍 Creating evaluation observations...")
        
        # Observation 1: Quality evaluation process
        quality_observation = langfuse.start_observation(
            name="quality_evaluation",
            as_type="generation",
            input={
                "evaluation_prompt": f"Evaluate the quality of this AI response to the question '{conv['query']}'. Response: '{conv['response']}'. Rate from 0-1 and provide reasoning.",
                "conversation": conv
            },
            output={
                "score": quality_score["score"],
                "reasoning": quality_score["reasoning"],
                "evaluation_criteria": ["accuracy", "completeness", "clarity", "relevance"]
            },
            metadata={
                "evaluator_type": "llm_judge",
                "model": "gpt-4-evaluator",
                "eval_method": "llm_judge",
                "conversation_id": f"conv_{i+1}"
            }
        )
        
        # Observation 2: Multi-dimensional evaluation summary
        overall_score = (quality_score["score"] + helpfulness_score["score"] + accuracy_score["score"]) / 3
        evaluation_summary = langfuse.start_observation(
            name="evaluation_summary",
            as_type="span",
            input={
                "conversation_metadata": {
                    "topic": conv["topic"],
                    "expected_quality": conv["expected_quality"],
                    "query_length": len(conv["query"]),
                    "response_length": len(conv["response"])
                }
            },
            output={
                "overall_score": round(overall_score, 3),
                "individual_scores": {
                    "quality": quality_score["score"],
                    "helpfulness": helpfulness_score["score"],
                    "accuracy": accuracy_score["score"]
                },
                "evaluation_summary": f"Overall evaluation score: {overall_score:.3f}. " + 
                                    ("High quality response" if overall_score >= 0.7 else 
                                     "Medium quality response" if overall_score >= 0.5 else 
                                     "Needs improvement"),
                "tags_applied": [
                    "synthetic_data",
                    f"topic_{conv['topic']}",
                    f"quality_{conv['expected_quality']}",
                    "eval_method_multi_dimensional"
                ]
            },
            metadata={
                "evaluator_type": "multi_dimensional",
                "dataset": "synthetic_qa",
                "conversation_id": f"conv_{i+1}",
                "evaluation_timestamp": datetime.now().isoformat()
            }
        )
        
        print(f"     ✅ Overall Score: {overall_score:.3f}")
        
        time.sleep(0.3)  # Small delay
    
    # Flush all data
    print("\n🔄 Flushing data to Langfuse...")
    langfuse.flush()
    
    print("\n🎉 Evaluation demo completed!")
    print("\n📋 WHAT WAS DEMONSTRATED:")
    print("1. 📊 SCORES (numeric 0-1):")
    print("   • response_quality (LLM-as-a-judge)")
    print("   • helpfulness (rule-based)")
    print("   • factual_accuracy (fact-checking)")
    print("   • Each score includes reasoning and metadata")
    
    print("\n2. 🔍 OBSERVATIONS (string/JSON):")
    print("   • quality_evaluation: Raw LLM judge prompt + response")
    print("   • evaluation_summary: Multi-dimensional evaluation results")
    print("   • Both include detailed input/output and metadata")
    
    print("\n3. 🏷️ TAGS (via metadata):")
    print("   • eval_method: 'llm_judge', 'rule_based', 'fact_checking'")
    print("   • dataset: 'synthetic_qa'")
    print("   • topic: 'geography', 'cooking', 'technology'")
    print("   • quality_level: 'high', 'medium', 'low'")
    
    print(f"\n📊 View results at: http://localhost:3000")

def simulate_quality_evaluation(conversation):
    """Simulate LLM-as-a-judge quality evaluation"""
    expected_quality = conversation["expected_quality"]
    
    # Map expected quality to score ranges
    quality_ranges = {
        "high": (0.8, 1.0),
        "medium": (0.5, 0.8), 
        "low": (0.0, 0.5)
    }
    
    score_range = quality_ranges[expected_quality]
    score = random.uniform(score_range[0], score_range[1])
    
    reasoning = f"LLM Judge Evaluation: Response demonstrates {expected_quality} quality. "
    if score >= 0.8:
        reasoning += "Clear, accurate, and comprehensive answer."
    elif score >= 0.6:
        reasoning += "Good response but could be more detailed."
    else:
        reasoning += "Response lacks clarity or completeness."
    
    return {
        "score": round(score, 3),
        "reasoning": reasoning
    }

def simulate_helpfulness_evaluation(conversation):
    """Simulate rule-based helpfulness evaluation"""
    response_length = len(conversation["response"])
    topic = conversation["topic"]
    
    base_score = 0.5
    
    # Longer responses often more helpful
    if response_length > 100:
        base_score += 0.2
    elif response_length < 50:
        base_score -= 0.2
    
    # Complex topics benefit from detailed responses
    if topic in ["technology", "science"] and response_length > 80:
        base_score += 0.1
    
    score = max(0.0, min(1.0, base_score + random.uniform(-0.1, 0.1)))
    
    reasoning = f"Rule-based Analysis: Response length {response_length} chars for {topic} topic. "
    reasoning += f"Helpfulness score: {score:.3f}"
    
    return {
        "score": round(score, 3),
        "reasoning": reasoning
    }

def simulate_accuracy_evaluation(conversation):
    """Simulate fact-checking accuracy evaluation"""
    topic = conversation["topic"]
    expected_quality = conversation["expected_quality"]
    
    # Factual topics require higher accuracy
    factual_topics = ["geography", "science", "technology"]
    
    if topic in factual_topics:
        if expected_quality == "high":
            score = random.uniform(0.85, 1.0)
        elif expected_quality == "medium":
            score = random.uniform(0.6, 0.85)
        else:
            score = random.uniform(0.2, 0.6)
    else:
        # Non-factual topics (cooking, humor) - accuracy less critical
        score = random.uniform(0.7, 1.0)
    
    reasoning = f"Fact-checking Analysis: {topic} topic assessment. "
    reasoning += f"Response appears {'accurate' if score > 0.7 else 'potentially inaccurate'}."
    
    return {
        "score": round(score, 3),
        "reasoning": reasoning
    }

if __name__ == "__main__":
    print("=" * 60)
    print("🔬 LANGFUSE AI EVALUATION FEATURES DEMO")
    print("=" * 60)
    print("Demonstrating:")
    print("• Scores: Numeric evaluations (0-1) with reasoning")
    print("• Observations: LLM-as-a-judge prompts and responses")
    print("• Tags: Metadata labels for categorization")
    print("=" * 60)
    
    create_evaluation_demo()

