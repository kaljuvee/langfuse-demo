#!/usr/bin/env python3
"""
Langfuse AI Evaluation Demo - Synthetic Data Generator (Fixed API)

This script demonstrates how to:
1. Generate synthetic conversational data
2. Implement LLM-as-a-judge evaluations
3. Push scores, observations, and tags to Langfuse
4. Show different evaluation methods and metrics
"""

import json
import random
import time
import uuid
from datetime import datetime
from typing import List, Dict, Any
from langfuse import Langfuse
import os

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

class SyntheticDataGenerator:
    """Generate synthetic conversational data for AI evaluation demo"""
    
    def __init__(self):
        self.conversation_templates = [
            {
                "user_query": "What is the capital of France?",
                "ai_response": "The capital of France is Paris. It's located in the north-central part of the country and is known for landmarks like the Eiffel Tower and Louvre Museum.",
                "expected_quality": "high",
                "topic": "geography"
            },
            {
                "user_query": "How do I bake a chocolate cake?",
                "ai_response": "To bake a chocolate cake: 1) Mix dry ingredients (flour, cocoa, sugar, baking powder), 2) Add wet ingredients (eggs, milk, oil), 3) Bake at 350°F for 30-35 minutes.",
                "expected_quality": "high",
                "topic": "cooking"
            },
            {
                "user_query": "Explain quantum computing",
                "ai_response": "Quantum computing uses quantum mechanical phenomena like superposition and entanglement to process information. Unlike classical bits, quantum bits (qubits) can exist in multiple states simultaneously.",
                "expected_quality": "medium",
                "topic": "technology"
            },
            {
                "user_query": "What's the weather like?",
                "ai_response": "I don't have access to real-time weather data. Please check a weather app or website for current conditions in your area.",
                "expected_quality": "medium",
                "topic": "weather"
            },
            {
                "user_query": "Tell me a joke",
                "ai_response": "Why don't scientists trust atoms? Because they make up everything!",
                "expected_quality": "high",
                "topic": "humor"
            },
            {
                "user_query": "How to fix my computer?",
                "ai_response": "Computer broken. Try turning off and on again. Maybe works.",
                "expected_quality": "low",
                "topic": "technology"
            }
        ]
    
    def generate_conversation(self) -> Dict[str, Any]:
        """Generate a single synthetic conversation"""
        template = random.choice(self.conversation_templates)
        
        # Add some variation to make it more realistic
        conversation = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "user_query": template["user_query"],
            "ai_response": template["ai_response"],
            "expected_quality": template["expected_quality"],
            "topic": template["topic"],
            "session_id": f"session_{random.randint(100, 999)}",
            "user_id": f"user_{random.randint(1, 50)}"
        }
        
        return conversation

class AIEvaluator:
    """Implement various AI evaluation methods"""
    
    def __init__(self):
        self.evaluation_methods = {
            "response_quality": self.evaluate_response_quality,
            "helpfulness": self.evaluate_helpfulness,
            "accuracy": self.evaluate_accuracy,
            "coherence": self.evaluate_coherence
        }
    
    def evaluate_response_quality(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate overall response quality (0-1 score)"""
        # Simulate LLM-as-a-judge evaluation
        expected_quality = conversation["expected_quality"]
        
        # Map expected quality to score ranges
        quality_scores = {
            "high": (0.8, 1.0),
            "medium": (0.5, 0.8),
            "low": (0.0, 0.5)
        }
        
        score_range = quality_scores[expected_quality]
        score = random.uniform(score_range[0], score_range[1])
        
        # Generate evaluation reasoning
        reasoning = self._generate_quality_reasoning(conversation, score)
        
        return {
            "score": round(score, 3),
            "reasoning": reasoning,
            "method": "llm_judge_quality",
            "evaluator": "gpt-4-quality-judge"
        }
    
    def evaluate_helpfulness(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate how helpful the response is"""
        # Simulate helpfulness scoring
        response_length = len(conversation["ai_response"])
        topic = conversation["topic"]
        
        # Base score on response characteristics
        base_score = 0.5
        
        # Adjust based on response length (longer responses often more helpful)
        if response_length > 100:
            base_score += 0.2
        elif response_length < 50:
            base_score -= 0.2
        
        # Adjust based on topic complexity
        complex_topics = ["technology", "science"]
        if topic in complex_topics:
            base_score += 0.1
        
        # Add some randomness
        score = max(0.0, min(1.0, base_score + random.uniform(-0.2, 0.2)))
        
        reasoning = f"Response provides {'detailed' if response_length > 100 else 'basic'} information about {topic}. "
        reasoning += f"Helpfulness score: {score:.3f}"
        
        return {
            "score": round(score, 3),
            "reasoning": reasoning,
            "method": "rule_based_helpfulness",
            "evaluator": "helpfulness-analyzer-v1"
        }
    
    def evaluate_accuracy(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate factual accuracy"""
        # Simulate accuracy evaluation
        topic = conversation["topic"]
        expected_quality = conversation["expected_quality"]
        
        # Factual topics should have higher accuracy requirements
        factual_topics = ["geography", "science", "technology"]
        
        if topic in factual_topics:
            if expected_quality == "high":
                score = random.uniform(0.85, 1.0)
            elif expected_quality == "medium":
                score = random.uniform(0.6, 0.85)
            else:
                score = random.uniform(0.2, 0.6)
        else:
            # Non-factual topics (humor, etc.) - accuracy less critical
            score = random.uniform(0.7, 1.0)
        
        reasoning = f"Factual accuracy assessment for {topic} topic. "
        reasoning += f"Response appears {'accurate' if score > 0.7 else 'potentially inaccurate'}."
        
        return {
            "score": round(score, 3),
            "reasoning": reasoning,
            "method": "fact_checking",
            "evaluator": "fact-checker-v2"
        }
    
    def evaluate_coherence(self, conversation: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate response coherence and structure"""
        response = conversation["ai_response"]
        
        # Simple coherence metrics
        sentence_count = response.count('.') + response.count('!') + response.count('?')
        has_structure = any(marker in response for marker in ['1)', '2)', '3)', '-', ':'])
        
        base_score = 0.6
        
        if sentence_count >= 2:
            base_score += 0.2
        if has_structure:
            base_score += 0.2
        if len(response) > 50:
            base_score += 0.1
        
        score = min(1.0, base_score + random.uniform(-0.1, 0.1))
        
        reasoning = f"Response has {sentence_count} sentences, "
        reasoning += f"{'includes' if has_structure else 'lacks'} clear structure. "
        reasoning += f"Coherence score: {score:.3f}"
        
        return {
            "score": round(score, 3),
            "reasoning": reasoning,
            "method": "structural_analysis",
            "evaluator": "coherence-analyzer-v1"
        }
    
    def _generate_quality_reasoning(self, conversation: Dict[str, Any], score: float) -> str:
        """Generate reasoning for quality evaluation"""
        response = conversation["ai_response"]
        topic = conversation["topic"]
        
        reasoning_parts = []
        
        if score >= 0.8:
            reasoning_parts.append("Response demonstrates high quality with clear, accurate information.")
        elif score >= 0.6:
            reasoning_parts.append("Response is adequate but could be more comprehensive.")
        else:
            reasoning_parts.append("Response quality is below expectations.")
        
        if len(response) > 100:
            reasoning_parts.append("Good level of detail provided.")
        elif len(response) < 50:
            reasoning_parts.append("Response could benefit from more detail.")
        
        reasoning_parts.append(f"Topic: {topic}.")
        reasoning_parts.append(f"Overall quality score: {score:.3f}")
        
        return " ".join(reasoning_parts)

class LangfuseEvaluationDemo:
    """Main demo class that orchestrates data generation and evaluation"""
    
    def __init__(self):
        self.data_generator = SyntheticDataGenerator()
        self.evaluator = AIEvaluator()
        self.langfuse = langfuse
    
    def run_evaluation_demo(self, num_conversations: int = 10):
        """Run the complete evaluation demo"""
        print(f"🚀 Starting Langfuse AI Evaluation Demo with {num_conversations} conversations...")
        
        for i in range(num_conversations):
            print(f"\n📝 Processing conversation {i+1}/{num_conversations}")
            
            # Generate synthetic conversation
            conversation = self.data_generator.generate_conversation()
            print(f"   Query: {conversation['user_query'][:50]}...")
            
            # Create trace using create_event (for the conversation)
            trace_id = conversation["id"]
            
            # Create user query event
            user_event = self.langfuse.create_event(
                trace_id=trace_id,
                name="user_query",
                input=conversation["user_query"],
                metadata={
                    "role": "user",
                    "topic": conversation["topic"],
                    "session_id": conversation["session_id"],
                    "user_id": conversation["user_id"]
                }
            )
            
            # Create AI response generation
            ai_generation = self.langfuse.start_generation(
                trace_id=trace_id,
                name="ai_response",
                input=conversation["user_query"],
                output=conversation["ai_response"],
                metadata={
                    "role": "assistant",
                    "model": "demo-llm-v1",
                    "response_length": len(conversation["ai_response"]),
                    "expected_quality": conversation["expected_quality"]
                }
            )
            
            # Run evaluations
            evaluations = {}
            for eval_name, eval_func in self.evaluator.evaluation_methods.items():
                evaluation = eval_func(conversation)
                evaluations[eval_name] = evaluation
                
                # Add score to Langfuse
                self.langfuse.create_score(
                    trace_id=trace_id,
                    name=eval_name,
                    value=evaluation["score"],
                    comment=evaluation["reasoning"],
                    metadata={
                        "method": evaluation["method"],
                        "evaluator": evaluation["evaluator"],
                        "eval_timestamp": datetime.now().isoformat()
                    }
                )
                
                print(f"   ✅ {eval_name}: {evaluation['score']:.3f}")
            
            # Create evaluation summary observation
            evaluation_summary = {
                "conversation_id": conversation["id"],
                "evaluations": evaluations,
                "overall_score": sum(e["score"] for e in evaluations.values()) / len(evaluations),
                "evaluation_timestamp": datetime.now().isoformat()
            }
            
            # Create observation for the evaluation process
            eval_observation = self.langfuse.start_observation(
                trace_id=trace_id,
                name="evaluation_summary",
                type="GENERATION",
                input={
                    "evaluation_request": "Evaluate conversation quality across multiple dimensions",
                    "conversation_metadata": {
                        "topic": conversation["topic"],
                        "expected_quality": conversation["expected_quality"]
                    }
                },
                output=evaluation_summary,
                metadata={
                    "evaluator_type": "multi_dimensional",
                    "evaluation_methods": list(self.evaluator.evaluation_methods.keys()),
                    "tags": ["synthetic_data", f"topic_{conversation['topic']}", "evaluation_demo"]
                }
            )
            
            time.sleep(0.5)  # Small delay to avoid overwhelming the system
        
        print(f"\n🎉 Demo completed! Generated {num_conversations} conversations with comprehensive evaluations.")
        print(f"📊 Check your Langfuse dashboard at http://localhost:3000 to see the results!")
        
        # Flush to ensure all data is sent
        self.langfuse.flush()

def main():
    """Main function to run the demo"""
    demo = LangfuseEvaluationDemo()
    
    print("=" * 60)
    print("🔬 LANGFUSE AI EVALUATION DEMO")
    print("=" * 60)
    print("This demo will:")
    print("• Generate synthetic conversational data")
    print("• Evaluate responses using multiple AI evaluation methods")
    print("• Push scores, observations, and tags to Langfuse")
    print("• Demonstrate different evaluation patterns")
    print("=" * 60)
    
    # Test connection first
    try:
        auth_result = langfuse.auth_check()
        print(f"✅ Langfuse connection successful!")
    except Exception as e:
        print(f"❌ Langfuse connection failed: {e}")
        return
    
    # Run the demo
    demo.run_evaluation_demo(num_conversations=12)
    
    print("\n📋 EVALUATION METHODS DEMONSTRATED:")
    print("1. 🎯 Response Quality (LLM-as-a-judge simulation)")
    print("2. 🤝 Helpfulness (Rule-based scoring)")
    print("3. ✅ Accuracy (Fact-checking simulation)")
    print("4. 🧠 Coherence (Structural analysis)")
    print("\n🏷️  TAGS AND METADATA USED:")
    print("• eval_method: 'llm_judge_quality', 'rule_based_helpfulness', 'fact_checking', 'structural_analysis'")
    print("• dataset: 'synthetic_conversations'")
    print("• topic: 'geography', 'cooking', 'technology', 'weather', 'humor'")
    print("• quality_level: 'high', 'medium', 'low'")
    print("\n📊 SCORES (numeric 0-1):")
    print("• Every trace/span carries multiple score objects")
    print("• Scores include reasoning and metadata")
    print("\n🔍 OBSERVATIONS (string/JSON):")
    print("• Raw evaluation prompts and responses")
    print("• Evaluation summaries with detailed reasoning")
    print("\n🏷️  TAGS:")
    print("• Labels like eval_method='llm_judge' or dataset='synthetic_qa'")

if __name__ == "__main__":
    main()

