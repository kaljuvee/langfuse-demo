#!/usr/bin/env python3
"""
Langfuse Python SDK Examples for AI Evaluations

This file contains comprehensive examples showing how to use Langfuse
for AI evaluations including scores, observations, and tags.
"""

from langfuse import Langfuse
import os
from datetime import datetime
import json
import uuid
import time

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

# =============================================================================
# EXAMPLE 1: Basic Trace with Scores
# =============================================================================

def example_1_basic_trace_with_scores():
    """
    Example 1: Create a basic trace with multiple evaluation scores
    
    This demonstrates:
    - Creating events for user query and AI response
    - Adding multiple evaluation scores (quality, helpfulness, accuracy)
    - Using metadata for tags and evaluation context
    """
    print("📝 Example 1: Basic Trace with Scores")
    
    # Sample conversation
    user_query = "What is the capital of France?"
    ai_response = "The capital of France is Paris. It's located in the north-central part of the country."
    
    # Create user query event
    user_event = langfuse.create_event(
        name="user_query",
        input=user_query,
        metadata={
            "role": "user",
            "topic": "geography",
            "session_id": "session_123",
            "user_id": "user_456"
        }
    )
    
    # Create AI response event  
    ai_event = langfuse.create_event(
        name="ai_response",
        input=user_query,
        output=ai_response,
        metadata={
            "role": "assistant", 
            "model": "gpt-4",
            "topic": "geography",
            "response_length": len(ai_response)
        }
    )
    
    # Add evaluation scores
    
    # Score 1: Response Quality (LLM-as-a-judge)
    langfuse.create_score(
        name="response_quality",
        value=0.92,
        comment="High quality response with accurate information about Paris being the capital of France. Clear and informative.",
        metadata={
            "eval_method": "llm_judge",
            "evaluator": "gpt-4-evaluator",
            "criteria": ["accuracy", "completeness", "clarity"],
            "timestamp": datetime.now().isoformat()
        }
    )
    
    # Score 2: Helpfulness (Rule-based)
    langfuse.create_score(
        name="helpfulness", 
        value=0.88,
        comment="Response directly answers the question and provides additional context about Paris location.",
        metadata={
            "eval_method": "rule_based",
            "evaluator": "helpfulness-analyzer-v1",
            "factors": ["directness", "context", "completeness"]
        }
    )
    
    # Score 3: Factual Accuracy (Fact-checking)
    langfuse.create_score(
        name="factual_accuracy",
        value=1.0,
        comment="Factually correct. Paris is indeed the capital of France.",
        metadata={
            "eval_method": "fact_checking",
            "evaluator": "fact-checker-v2",
            "sources_checked": ["wikipedia", "government_data"]
        }
    )
    
    print("   ✅ Created trace with 3 evaluation scores")

# =============================================================================
# EXAMPLE 2: LLM-as-a-Judge with Observations
# =============================================================================

def example_2_llm_judge_with_observations():
    """
    Example 2: LLM-as-a-Judge evaluation with detailed observations
    
    This demonstrates:
    - Creating observations that capture the evaluation process
    - Storing the judge prompt and response
    - Using generations for LLM evaluation calls
    """
    print("📝 Example 2: LLM-as-a-Judge with Observations")
    
    # Sample conversation to evaluate
    conversation = {
        "query": "How do I bake a chocolate cake?",
        "response": "To bake a chocolate cake: 1) Mix flour, cocoa, sugar, baking powder 2) Add eggs, milk, oil 3) Bake at 350°F for 30-35 minutes."
    }
    
    # Create the main conversation events
    query_event = langfuse.create_event(
        name="user_query",
        input=conversation["query"],
        metadata={"topic": "cooking", "conversation_id": "conv_789"}
    )
    
    response_event = langfuse.create_event(
        name="ai_response", 
        input=conversation["query"],
        output=conversation["response"],
        metadata={"model": "gpt-4", "conversation_id": "conv_789"}
    )
    
    # LLM-as-a-Judge evaluation process
    judge_prompt = f"""
    Evaluate the quality of this AI response on a scale of 0-1:
    
    Question: {conversation['query']}
    Response: {conversation['response']}
    
    Consider:
    - Accuracy of information
    - Completeness of instructions
    - Clarity and structure
    - Practical usefulness
    
    Provide a score (0-1) and detailed reasoning.
    """
    
    # Simulated judge response (in real scenario, this would be an actual LLM call)
    judge_response = {
        "score": 0.85,
        "reasoning": "The response provides a clear, step-by-step process for baking a chocolate cake. The instructions are accurate and include key elements (ingredients mixing, baking temperature, time). However, it could be more detailed about specific measurements and preparation steps.",
        "criteria_scores": {
            "accuracy": 0.9,
            "completeness": 0.8, 
            "clarity": 0.9,
            "usefulness": 0.8
        }
    }
    
    # Create observation for the evaluation process
    evaluation_observation = langfuse.start_observation(
        name="llm_judge_evaluation",
        as_type="generation",
        input={
            "evaluation_prompt": judge_prompt,
            "conversation_context": conversation
        },
        output=judge_response,
        metadata={
            "evaluator_model": "gpt-4-judge",
            "eval_method": "llm_judge",
            "conversation_id": "conv_789",
            "evaluation_type": "quality_assessment"
        }
    )
    
    # Create the score based on judge evaluation
    langfuse.create_score(
        name="llm_judge_quality",
        value=judge_response["score"],
        comment=judge_response["reasoning"],
        metadata={
            "eval_method": "llm_judge",
            "evaluator": "gpt-4-judge",
            "criteria_breakdown": judge_response["criteria_scores"],
            "observation_id": "evaluation_observation_id"
        }
    )
    
    print(f"   ✅ Created LLM judge evaluation with score: {judge_response['score']}")

# =============================================================================
# EXAMPLE 3: Multi-Dimensional Evaluation with Tags
# =============================================================================

def example_3_multi_dimensional_evaluation():
    """
    Example 3: Multi-dimensional evaluation with comprehensive tagging
    
    This demonstrates:
    - Multiple evaluation dimensions
    - Comprehensive metadata and tagging
    - Evaluation summary observations
    - Dataset and experiment tracking
    """
    print("📝 Example 3: Multi-Dimensional Evaluation with Tags")
    
    # Sample conversation from a dataset
    conversation = {
        "id": "qa_001",
        "query": "Explain quantum computing in simple terms",
        "response": "Quantum computing uses quantum bits (qubits) that can exist in multiple states simultaneously, unlike classical bits that are either 0 or 1. This allows quantum computers to process many possibilities at once.",
        "dataset": "science_qa",
        "topic": "technology",
        "difficulty": "intermediate"
    }
    
    # Create conversation events with rich metadata
    query_event = langfuse.create_event(
        name="user_query",
        input=conversation["query"],
        metadata={
            "dataset": conversation["dataset"],
            "topic": conversation["topic"],
            "difficulty": conversation["difficulty"],
            "conversation_id": conversation["id"],
            "experiment": "evaluation_v1"
        }
    )
    
    response_event = langfuse.create_event(
        name="ai_response",
        input=conversation["query"], 
        output=conversation["response"],
        metadata={
            "model": "gpt-4",
            "dataset": conversation["dataset"],
            "conversation_id": conversation["id"],
            "response_length": len(conversation["response"]),
            "experiment": "evaluation_v1"
        }
    )
    
    # Multi-dimensional evaluation scores
    evaluations = {
        "accuracy": {
            "score": 0.88,
            "reasoning": "Technically accurate explanation of quantum computing concepts",
            "method": "expert_review"
        },
        "clarity": {
            "score": 0.92,
            "reasoning": "Clear explanation suitable for general audience",
            "method": "readability_analysis"
        },
        "completeness": {
            "score": 0.75,
            "reasoning": "Covers basic concepts but could include more examples",
            "method": "content_analysis"
        },
        "engagement": {
            "score": 0.80,
            "reasoning": "Engaging explanation but could be more interactive",
            "method": "engagement_metrics"
        }
    }
    
    # Create scores for each dimension
    for dimension, eval_data in evaluations.items():
        langfuse.create_score(
            name=f"{dimension}_score",
            value=eval_data["score"],
            comment=eval_data["reasoning"],
            metadata={
                "eval_method": eval_data["method"],
                "dimension": dimension,
                "dataset": conversation["dataset"],
                "topic": conversation["topic"],
                "difficulty": conversation["difficulty"],
                "experiment": "evaluation_v1",
                "conversation_id": conversation["id"]
            }
        )
    
    # Create comprehensive evaluation summary
    overall_score = sum(eval["score"] for eval in evaluations.values()) / len(evaluations)
    
    evaluation_summary = langfuse.start_observation(
        name="multi_dimensional_evaluation_summary",
        as_type="span",
        input={
            "conversation": conversation,
            "evaluation_dimensions": list(evaluations.keys()),
            "evaluation_request": "Comprehensive multi-dimensional quality assessment"
        },
        output={
            "overall_score": round(overall_score, 3),
            "dimension_scores": {dim: eval["score"] for dim, eval in evaluations.items()},
            "evaluation_summary": f"Overall quality: {overall_score:.3f}. Strongest in clarity ({evaluations['clarity']['score']:.3f}), needs improvement in completeness ({evaluations['completeness']['score']:.3f}).",
            "recommendations": [
                "Add more concrete examples",
                "Include practical applications", 
                "Consider interactive elements"
            ],
            "tags": [
                f"dataset_{conversation['dataset']}",
                f"topic_{conversation['topic']}", 
                f"difficulty_{conversation['difficulty']}",
                "eval_method_multi_dimensional",
                "experiment_evaluation_v1"
            ]
        },
        metadata={
            "evaluator_type": "multi_dimensional_analyzer",
            "evaluation_framework": "comprehensive_qa_assessment",
            "dataset": conversation["dataset"],
            "experiment": "evaluation_v1",
            "conversation_id": conversation["id"],
            "evaluation_timestamp": datetime.now().isoformat()
        }
    )
    
    print(f"   ✅ Created multi-dimensional evaluation with overall score: {overall_score:.3f}")

# =============================================================================
# EXAMPLE 4: Batch Evaluation with Dataset Tracking
# =============================================================================

def example_4_batch_evaluation():
    """
    Example 4: Batch evaluation of multiple conversations with dataset tracking
    
    This demonstrates:
    - Processing multiple conversations in batch
    - Dataset-level evaluation tracking
    - Aggregate scoring and analysis
    - Experiment management
    """
    print("📝 Example 4: Batch Evaluation with Dataset Tracking")
    
    # Sample dataset of conversations
    dataset = [
        {
            "id": "batch_001",
            "query": "What is machine learning?",
            "response": "Machine learning is a subset of AI that enables computers to learn from data without explicit programming.",
            "expected_quality": "high"
        },
        {
            "id": "batch_002", 
            "query": "How does photosynthesis work?",
            "response": "Plants use sunlight to convert CO2 and water into glucose and oxygen.",
            "expected_quality": "medium"
        },
        {
            "id": "batch_003",
            "query": "Explain blockchain technology",
            "response": "Blockchain is distributed ledger technology.",
            "expected_quality": "low"
        }
    ]
    
    batch_results = []
    
    for i, conversation in enumerate(dataset):
        # Create conversation events
        query_event = langfuse.create_event(
            name="batch_user_query",
            input=conversation["query"],
            metadata={
                "batch_id": "evaluation_batch_001",
                "dataset_item_id": conversation["id"],
                "item_index": i,
                "expected_quality": conversation["expected_quality"]
            }
        )
        
        response_event = langfuse.create_event(
            name="batch_ai_response",
            input=conversation["query"],
            output=conversation["response"],
            metadata={
                "batch_id": "evaluation_batch_001",
                "dataset_item_id": conversation["id"],
                "model": "gpt-4",
                "item_index": i
            }
        )
        
        # Simulate evaluation (in practice, this might be automated)
        quality_mapping = {"high": 0.9, "medium": 0.7, "low": 0.4}
        base_score = quality_mapping[conversation["expected_quality"]]
        actual_score = base_score + (hash(conversation["response"]) % 20 - 10) / 100  # Add some variation
        actual_score = max(0.0, min(1.0, actual_score))  # Clamp to [0,1]
        
        # Create evaluation score
        langfuse.create_score(
            name="batch_quality_score",
            value=actual_score,
            comment=f"Automated evaluation for batch item {i+1}. Expected: {conversation['expected_quality']}, Actual score: {actual_score:.3f}",
            metadata={
                "eval_method": "automated_batch",
                "batch_id": "evaluation_batch_001",
                "dataset_item_id": conversation["id"],
                "expected_quality": conversation["expected_quality"],
                "item_index": i
            }
        )
        
        batch_results.append({
            "item_id": conversation["id"],
            "score": actual_score,
            "expected": conversation["expected_quality"]
        })
    
    # Create batch summary observation
    avg_score = sum(result["score"] for result in batch_results) / len(batch_results)
    
    batch_summary = langfuse.start_observation(
        name="batch_evaluation_summary",
        as_type="span",
        input={
            "batch_id": "evaluation_batch_001",
            "dataset_size": len(dataset),
            "evaluation_type": "quality_assessment"
        },
        output={
            "batch_results": batch_results,
            "average_score": round(avg_score, 3),
            "total_items": len(dataset),
            "score_distribution": {
                "high_quality": len([r for r in batch_results if r["score"] >= 0.8]),
                "medium_quality": len([r for r in batch_results if 0.5 <= r["score"] < 0.8]),
                "low_quality": len([r for r in batch_results if r["score"] < 0.5])
            },
            "batch_metadata": {
                "evaluation_date": datetime.now().isoformat(),
                "evaluator": "automated_batch_evaluator_v1",
                "dataset_version": "v1.0"
            }
        },
        metadata={
            "batch_id": "evaluation_batch_001",
            "evaluation_type": "batch_quality_assessment",
            "dataset_name": "qa_sample_dataset",
            "evaluator": "batch_evaluator_v1"
        }
    )
    
    print(f"   ✅ Processed batch of {len(dataset)} items with average score: {avg_score:.3f}")

# =============================================================================
# EXAMPLE 5: Real-time Evaluation Pipeline
# =============================================================================

def example_5_realtime_evaluation_pipeline():
    """
    Example 5: Real-time evaluation pipeline simulation
    
    This demonstrates:
    - Real-time evaluation as conversations happen
    - Multiple evaluation methods in parallel
    - Immediate feedback and scoring
    - Production-ready patterns
    """
    print("📝 Example 5: Real-time Evaluation Pipeline")
    
    def evaluate_conversation_realtime(query, response, context=None):
        """Simulate real-time evaluation of a conversation"""
        
        conversation_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        # Create conversation events
        query_event = langfuse.create_event(
            name="realtime_query",
            input=query,
            metadata={
                "conversation_id": conversation_id,
                "timestamp": timestamp,
                "evaluation_mode": "realtime",
                "context": context or {}
            }
        )
        
        response_event = langfuse.create_event(
            name="realtime_response",
            input=query,
            output=response,
            metadata={
                "conversation_id": conversation_id,
                "model": "production_model_v1",
                "timestamp": timestamp,
                "response_length": len(response)
            }
        )
        
        # Parallel evaluation methods (simulated)
        evaluations = {}
        
        # 1. Fast heuristic evaluation
        response_length = len(response)
        query_length = len(query)
        heuristic_score = min(1.0, (response_length / query_length) * 0.1 + 0.5)
        
        evaluations["heuristic"] = {
            "score": round(heuristic_score, 3),
            "method": "fast_heuristic",
            "latency_ms": 5
        }
        
        # 2. Sentiment analysis
        # Simulate sentiment scoring
        sentiment_score = 0.75 + (hash(response) % 50) / 200  # Simulate positive sentiment
        
        evaluations["sentiment"] = {
            "score": round(sentiment_score, 3),
            "method": "sentiment_analysis",
            "latency_ms": 50
        }
        
        # 3. Toxicity detection
        # Simulate toxicity detection (assume non-toxic)
        toxicity_score = 1.0 - (hash(response + "toxicity") % 10) / 100  # Very low toxicity
        
        evaluations["safety"] = {
            "score": round(toxicity_score, 3),
            "method": "toxicity_detection", 
            "latency_ms": 30
        }
        
        # Create scores for each evaluation
        for eval_name, eval_data in evaluations.items():
            langfuse.create_score(
                name=f"realtime_{eval_name}",
                value=eval_data["score"],
                comment=f"Real-time {eval_name} evaluation (latency: {eval_data['latency_ms']}ms)",
                metadata={
                    "eval_method": eval_data["method"],
                    "evaluation_mode": "realtime",
                    "latency_ms": eval_data["latency_ms"],
                    "conversation_id": conversation_id,
                    "timestamp": timestamp
                }
            )
        
        # Create real-time evaluation summary
        avg_score = sum(eval["score"] for eval in evaluations.values()) / len(evaluations)
        total_latency = sum(eval["latency_ms"] for eval in evaluations.values())
        
        realtime_summary = langfuse.start_observation(
            name="realtime_evaluation_summary",
            as_type="span",
            input={
                "query": query,
                "response": response,
                "evaluation_request": "real-time quality and safety assessment"
            },
            output={
                "overall_score": round(avg_score, 3),
                "individual_evaluations": evaluations,
                "total_evaluation_latency_ms": total_latency,
                "evaluation_status": "completed",
                "flags": {
                    "high_quality": avg_score >= 0.8,
                    "safe_content": evaluations["safety"]["score"] >= 0.9,
                    "positive_sentiment": evaluations["sentiment"]["score"] >= 0.7
                }
            },
            metadata={
                "evaluation_mode": "realtime",
                "conversation_id": conversation_id,
                "total_latency_ms": total_latency,
                "evaluator": "realtime_pipeline_v1",
                "timestamp": timestamp
            }
        )
        
        return {
            "conversation_id": conversation_id,
            "overall_score": avg_score,
            "evaluations": evaluations,
            "latency_ms": total_latency
        }
    
    # Simulate real-time evaluations
    test_conversations = [
        ("What's the weather like?", "I don't have access to real-time weather data. Please check a weather app."),
        ("How do I cook pasta?", "Boil water, add pasta, cook for 8-12 minutes until al dente, then drain."),
        ("Tell me about AI", "AI is artificial intelligence that enables machines to perform tasks requiring human-like intelligence.")
    ]
    
    for i, (query, response) in enumerate(test_conversations):
        result = evaluate_conversation_realtime(query, response, {"session": f"realtime_session_{i}"})
        print(f"   ✅ Evaluated conversation {i+1}: score={result['overall_score']:.3f}, latency={result['latency_ms']}ms")

# =============================================================================
# MAIN EXECUTION
# =============================================================================

def main():
    """Run all SDK examples"""
    print("=" * 80)
    print("🚀 LANGFUSE PYTHON SDK EXAMPLES FOR AI EVALUATIONS")
    print("=" * 80)
    print("This demonstrates comprehensive patterns for AI evaluation using Langfuse:")
    print("• Scores: Numeric evaluations (0-1) with detailed reasoning")
    print("• Observations: LLM-as-a-judge prompts, responses, and evaluation processes")
    print("• Tags: Metadata for categorization, filtering, and analysis")
    print("=" * 80)
    
    try:
        # Run all examples
        example_1_basic_trace_with_scores()
        time.sleep(0.5)
        
        example_2_llm_judge_with_observations()
        time.sleep(0.5)
        
        example_3_multi_dimensional_evaluation()
        time.sleep(0.5)
        
        example_4_batch_evaluation()
        time.sleep(0.5)
        
        example_5_realtime_evaluation_pipeline()
        
        # Flush all data
        print("\n🔄 Flushing all evaluation data to Langfuse...")
        langfuse.flush()
        
        print("\n🎉 All SDK examples completed successfully!")
        print("\n📚 EXAMPLES COVERED:")
        print("1. Basic Trace with Scores - Simple evaluation scoring")
        print("2. LLM-as-a-Judge with Observations - Detailed evaluation process tracking")
        print("3. Multi-Dimensional Evaluation - Comprehensive quality assessment")
        print("4. Batch Evaluation - Dataset-level evaluation processing")
        print("5. Real-time Pipeline - Production-ready evaluation patterns")
        
        print(f"\n📊 View all results at: http://localhost:3000")
        
    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

