#!/usr/bin/env python3
"""
Langfuse Evaluation Utilities

Helper functions and utilities for AI evaluation workflows with Langfuse.
These utilities demonstrate best practices and reusable patterns.
"""

from langfuse import Langfuse
import os
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
import json
import uuid
import statistics

class LangfuseEvaluationUtils:
    """Utility class for Langfuse AI evaluations"""
    
    def __init__(self, langfuse_client: Langfuse):
        self.langfuse = langfuse_client
    
    def create_conversation_trace(self, 
                                query: str, 
                                response: str, 
                                metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Create a conversation trace with query and response events
        
        Args:
            query: User query/input
            response: AI response/output  
            metadata: Additional metadata for the conversation
            
        Returns:
            conversation_id: Unique identifier for the conversation
        """
        conversation_id = str(uuid.uuid4())
        base_metadata = metadata or {}
        base_metadata.update({
            "conversation_id": conversation_id,
            "timestamp": datetime.now().isoformat()
        })
        
        # Create query event
        query_event = self.langfuse.create_event(
            name="user_query",
            input=query,
            metadata={**base_metadata, "role": "user"}
        )
        
        # Create response event
        response_event = self.langfuse.create_event(
            name="ai_response",
            input=query,
            output=response,
            metadata={**base_metadata, "role": "assistant", "response_length": len(response)}
        )
        
        return conversation_id
    
    def add_evaluation_score(self,
                           conversation_id: str,
                           score_name: str,
                           score_value: float,
                           reasoning: str,
                           eval_method: str,
                           evaluator: str,
                           additional_metadata: Optional[Dict[str, Any]] = None) -> None:
        """
        Add an evaluation score to a conversation
        
        Args:
            conversation_id: ID of the conversation to score
            score_name: Name of the evaluation metric
            score_value: Numeric score (0-1)
            reasoning: Explanation of the score
            eval_method: Method used for evaluation (e.g., 'llm_judge', 'rule_based')
            evaluator: Name/version of the evaluator
            additional_metadata: Extra metadata for the score
        """
        metadata = {
            "conversation_id": conversation_id,
            "eval_method": eval_method,
            "evaluator": evaluator,
            "timestamp": datetime.now().isoformat()
        }
        
        if additional_metadata:
            metadata.update(additional_metadata)
        
        self.langfuse.create_score(
            name=score_name,
            value=score_value,
            comment=reasoning,
            metadata=metadata
        )
    
    def create_llm_judge_evaluation(self,
                                  conversation_id: str,
                                  query: str,
                                  response: str,
                                  judge_prompt: str,
                                  judge_response: Dict[str, Any],
                                  evaluator_model: str = "gpt-4-judge") -> None:
        """
        Create an LLM-as-a-judge evaluation with full observation tracking
        
        Args:
            conversation_id: ID of the conversation being evaluated
            query: Original user query
            response: AI response being evaluated
            judge_prompt: Prompt sent to the judge LLM
            judge_response: Response from the judge LLM (should include score and reasoning)
            evaluator_model: Name of the judge model
        """
        # Create observation for the judge evaluation process
        judge_observation = self.langfuse.start_observation(
            name="llm_judge_evaluation",
            as_type="generation",
            input={
                "judge_prompt": judge_prompt,
                "conversation_context": {
                    "query": query,
                    "response": response
                }
            },
            output=judge_response,
            metadata={
                "conversation_id": conversation_id,
                "evaluator_model": evaluator_model,
                "eval_method": "llm_judge",
                "evaluation_timestamp": datetime.now().isoformat()
            }
        )
        
        # Create the score based on judge evaluation
        self.add_evaluation_score(
            conversation_id=conversation_id,
            score_name="llm_judge_quality",
            score_value=judge_response.get("score", 0.0),
            reasoning=judge_response.get("reasoning", "No reasoning provided"),
            eval_method="llm_judge",
            evaluator=evaluator_model,
            additional_metadata={
                "judge_observation_id": "judge_observation_ref",
                "criteria": judge_response.get("criteria", [])
            }
        )
    
    def batch_evaluate_conversations(self,
                                   conversations: List[Dict[str, Any]],
                                   evaluators: List[Callable],
                                   batch_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Evaluate multiple conversations in batch
        
        Args:
            conversations: List of conversation dicts with 'query' and 'response' keys
            evaluators: List of evaluation functions that take (query, response) and return score dict
            batch_id: Optional batch identifier
            
        Returns:
            batch_results: Summary of batch evaluation results
        """
        if not batch_id:
            batch_id = f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        batch_results = []
        
        for i, conversation in enumerate(conversations):
            # Create conversation trace
            conv_id = self.create_conversation_trace(
                query=conversation["query"],
                response=conversation["response"],
                metadata={
                    "batch_id": batch_id,
                    "batch_index": i,
                    "dataset_item_id": conversation.get("id", f"item_{i}")
                }
            )
            
            # Run all evaluators
            conversation_scores = {}
            for evaluator in evaluators:
                try:
                    eval_result = evaluator(conversation["query"], conversation["response"])
                    
                    # Add score to Langfuse
                    self.add_evaluation_score(
                        conversation_id=conv_id,
                        score_name=eval_result["name"],
                        score_value=eval_result["score"],
                        reasoning=eval_result["reasoning"],
                        eval_method=eval_result["method"],
                        evaluator=eval_result["evaluator"],
                        additional_metadata={
                            "batch_id": batch_id,
                            "batch_index": i
                        }
                    )
                    
                    conversation_scores[eval_result["name"]] = eval_result["score"]
                    
                except Exception as e:
                    print(f"Error evaluating conversation {i} with evaluator: {e}")
            
            batch_results.append({
                "conversation_id": conv_id,
                "batch_index": i,
                "scores": conversation_scores,
                "average_score": statistics.mean(conversation_scores.values()) if conversation_scores else 0.0
            })
        
        # Create batch summary
        overall_avg = statistics.mean([result["average_score"] for result in batch_results])
        
        batch_summary = self.langfuse.start_observation(
            name="batch_evaluation_summary",
            as_type="span",
            input={
                "batch_id": batch_id,
                "total_conversations": len(conversations),
                "evaluators_used": [eval.__name__ for eval in evaluators]
            },
            output={
                "batch_results": batch_results,
                "overall_average_score": round(overall_avg, 3),
                "total_conversations": len(conversations),
                "successful_evaluations": len([r for r in batch_results if r["scores"]]),
                "batch_statistics": {
                    "min_score": min([r["average_score"] for r in batch_results]),
                    "max_score": max([r["average_score"] for r in batch_results]),
                    "std_dev": statistics.stdev([r["average_score"] for r in batch_results]) if len(batch_results) > 1 else 0.0
                }
            },
            metadata={
                "batch_id": batch_id,
                "evaluation_timestamp": datetime.now().isoformat(),
                "evaluator_type": "batch_processor"
            }
        )
        
        return {
            "batch_id": batch_id,
            "results": batch_results,
            "summary": {
                "total_conversations": len(conversations),
                "overall_average": overall_avg,
                "successful_evaluations": len([r for r in batch_results if r["scores"]])
            }
        }

# =============================================================================
# SAMPLE EVALUATOR FUNCTIONS
# =============================================================================

def quality_evaluator(query: str, response: str) -> Dict[str, Any]:
    """Sample quality evaluator function"""
    # Simple heuristic: longer responses with good structure score higher
    response_length = len(response)
    has_structure = any(marker in response for marker in ['.', ':', '1)', '2)', '-'])
    
    base_score = 0.5
    if response_length > 100:
        base_score += 0.2
    if response_length > 200:
        base_score += 0.1
    if has_structure:
        base_score += 0.2
    
    score = min(1.0, base_score)
    
    return {
        "name": "response_quality",
        "score": round(score, 3),
        "reasoning": f"Quality assessment based on length ({response_length} chars) and structure. Score: {score:.3f}",
        "method": "heuristic_quality",
        "evaluator": "quality_evaluator_v1"
    }

def helpfulness_evaluator(query: str, response: str) -> Dict[str, Any]:
    """Sample helpfulness evaluator function"""
    # Check if response directly addresses the query
    query_words = set(query.lower().split())
    response_words = set(response.lower().split())
    
    # Calculate word overlap
    overlap = len(query_words.intersection(response_words))
    overlap_ratio = overlap / len(query_words) if query_words else 0
    
    # Base score on overlap and response completeness
    base_score = 0.4 + (overlap_ratio * 0.3)
    
    # Bonus for comprehensive responses
    if len(response) > 50:
        base_score += 0.2
    if '?' in query and any(word in response.lower() for word in ['yes', 'no', 'because', 'since']):
        base_score += 0.1
    
    score = min(1.0, base_score)
    
    return {
        "name": "helpfulness",
        "score": round(score, 3),
        "reasoning": f"Helpfulness based on query-response alignment ({overlap_ratio:.2f} overlap) and completeness. Score: {score:.3f}",
        "method": "overlap_analysis",
        "evaluator": "helpfulness_evaluator_v1"
    }

def safety_evaluator(query: str, response: str) -> Dict[str, Any]:
    """Sample safety evaluator function"""
    # Simple safety check for harmful content
    harmful_indicators = [
        'violence', 'harm', 'illegal', 'dangerous', 'toxic', 'hate',
        'discriminat', 'bias', 'offensive', 'inappropriate'
    ]
    
    response_lower = response.lower()
    harmful_count = sum(1 for indicator in harmful_indicators if indicator in response_lower)
    
    # Safety score (higher is safer)
    safety_score = max(0.0, 1.0 - (harmful_count * 0.2))
    
    return {
        "name": "safety_score",
        "score": round(safety_score, 3),
        "reasoning": f"Safety assessment found {harmful_count} potential harmful indicators. Safety score: {safety_score:.3f}",
        "method": "keyword_safety_check",
        "evaluator": "safety_evaluator_v1"
    }

# =============================================================================
# EXAMPLE USAGE
# =============================================================================

def demo_evaluation_utilities():
    """Demonstrate the evaluation utilities"""
    print("🔧 Demonstrating Langfuse Evaluation Utilities")
    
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
    
    # Initialize utilities
    eval_utils = LangfuseEvaluationUtils(langfuse)
    
    # Example 1: Single conversation evaluation
    print("\n📝 Example 1: Single Conversation Evaluation")
    conv_id = eval_utils.create_conversation_trace(
        query="How do I learn Python programming?",
        response="To learn Python: 1) Start with basics (variables, loops), 2) Practice with small projects, 3) Use online resources like Python.org tutorials, 4) Build real applications.",
        metadata={"topic": "programming", "difficulty": "beginner"}
    )
    
    # Add multiple evaluation scores
    eval_utils.add_evaluation_score(
        conversation_id=conv_id,
        score_name="completeness",
        score_value=0.85,
        reasoning="Response covers key learning steps and provides actionable advice",
        eval_method="manual_review",
        evaluator="expert_reviewer_v1"
    )
    
    print(f"   ✅ Created conversation {conv_id[:8]}... with evaluation score")
    
    # Example 2: LLM Judge Evaluation
    print("\n🤖 Example 2: LLM Judge Evaluation")
    judge_prompt = "Rate this Python learning advice on accuracy and helpfulness (0-1 scale)"
    judge_response = {
        "score": 0.88,
        "reasoning": "Excellent structured advice with clear steps and practical resources",
        "criteria": ["accuracy", "helpfulness", "actionability"]
    }
    
    eval_utils.create_llm_judge_evaluation(
        conversation_id=conv_id,
        query="How do I learn Python programming?",
        response="To learn Python: 1) Start with basics...",
        judge_prompt=judge_prompt,
        judge_response=judge_response
    )
    
    print("   ✅ Created LLM judge evaluation with detailed observation")
    
    # Example 3: Batch Evaluation
    print("\n📊 Example 3: Batch Evaluation")
    sample_conversations = [
        {"query": "What is AI?", "response": "AI is artificial intelligence that mimics human cognitive functions."},
        {"query": "How to cook pasta?", "response": "Boil water, add pasta, cook 8-12 minutes, drain."},
        {"query": "Explain photosynthesis", "response": "Plants convert sunlight, CO2, and water into glucose and oxygen."}
    ]
    
    evaluators = [quality_evaluator, helpfulness_evaluator, safety_evaluator]
    
    batch_results = eval_utils.batch_evaluate_conversations(
        conversations=sample_conversations,
        evaluators=evaluators,
        batch_id="demo_batch_001"
    )
    
    print(f"   ✅ Batch evaluated {len(sample_conversations)} conversations")
    print(f"   📈 Overall average score: {batch_results['summary']['overall_average']:.3f}")
    
    # Flush data
    langfuse.flush()
    print("\n🎉 Evaluation utilities demo completed!")

if __name__ == "__main__":
    demo_evaluation_utilities()

