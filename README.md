# Langfuse AI Evaluation Demo

A comprehensive demonstration of AI evaluation capabilities using Langfuse, featuring synthetic data generation, multi-dimensional scoring, and production-ready evaluation patterns.

## 🎯 Overview

This demo showcases how to implement robust AI evaluation systems using Langfuse, covering:

- **Scores (numeric 0-1)**: Every trace/span can carry multiple score objects with detailed reasoning
- **Observations (string/JSON)**: Raw LLM-as-a-judge prompts and responses that produced the scores  
- **Tags**: Optional labels like `eval_method="llm_judge"` or `dataset="golden_qa"` for categorization

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.11+
- Git

### 1. Clone and Setup

```bash
git clone https://github.com/kaljuvee/langfuse-demo.git
cd langfuse-demo
```

### 2. Start Langfuse Locally

```bash
# Clone official Langfuse repository
git clone https://github.com/langfuse/langfuse.git
cd langfuse

# Update docker-compose.yml with secure secrets (see langfuse_credentials.md)
# Start Langfuse
sudo docker compose up -d

# Verify it's running
curl -I http://localhost:3000
```

### 3. Install Python Dependencies

```bash
pip install langfuse
```

### 4. Run the Demo

```bash
# Run the comprehensive evaluation demo
python3 working_evaluation_demo.py

# Or run the SDK examples
python3 python_sdk_examples.py

# Or try the evaluation utilities
python3 evaluation_utilities.py
```

### 5. View Results

Open [http://localhost:3000](http://localhost:3000) to see your evaluation data in the Langfuse dashboard.

## 📊 What Gets Demonstrated

### Scores (Numeric 0-1)
Every trace and span can carry multiple score objects that include:
- **Numeric value** (0-1 scale)
- **Detailed reasoning** explaining the score
- **Metadata** with evaluation method, evaluator info, timestamps
- **Multiple dimensions** (quality, helpfulness, accuracy, safety, etc.)

### Observations (String/JSON)  
Raw evaluation processes captured as observations:
- **LLM-as-a-judge prompts** and responses
- **Evaluation summaries** with multi-dimensional analysis
- **Input/output tracking** for evaluation workflows
- **Metadata** linking observations to scores and traces

### Tags (via Metadata)
Flexible labeling system for categorization:
- `eval_method`: "llm_judge", "rule_based", "fact_checking", "heuristic"
- `dataset`: "synthetic_qa", "golden_dataset", "production_samples"  
- `topic`: "geography", "cooking", "technology", "science"
- `quality_level`: "high", "medium", "low"
- `experiment`: "baseline_v1", "improved_model_v2"



## 🔬 AI Evaluations in Langfuse

### Where AI Evaluations Live in Langfuse

AI evaluations in Langfuse are organized into three main components:

#### 1. Scores (Numeric 0-1)
- **Location**: Attached to traces, spans, or observations
- **Structure**: Numeric value + reasoning + metadata
- **Use Cases**: Quality metrics, safety scores, accuracy ratings
- **Example**:
  ```python
  langfuse.create_score(
      name="response_quality",
      value=0.85,
      comment="High quality response with accurate information",
      metadata={
          "eval_method": "llm_judge",
          "evaluator": "gpt-4-evaluator",
          "criteria": ["accuracy", "completeness", "clarity"]
      }
  )
  ```

#### 2. Observations (String/JSON)
- **Location**: Stored as generation or span observations
- **Structure**: Input (evaluation prompt) + Output (evaluation result)
- **Use Cases**: LLM-as-a-judge workflows, evaluation process tracking
- **Example**:
  ```python
  langfuse.start_observation(
      name="llm_judge_evaluation",
      as_type="generation",
      input={
          "judge_prompt": "Evaluate this response for quality...",
          "conversation": {"query": "...", "response": "..."}
      },
      output={
          "score": 0.85,
          "reasoning": "Response demonstrates high quality...",
          "criteria_scores": {"accuracy": 0.9, "clarity": 0.8}
      }
  )
  ```

#### 3. Tags (via Metadata)
- **Location**: Embedded in metadata fields across all objects
- **Structure**: Key-value pairs for categorization
- **Use Cases**: Filtering, grouping, experiment tracking
- **Example**:
  ```python
  metadata = {
      "eval_method": "llm_judge",
      "dataset": "golden_qa", 
      "topic": "science",
      "experiment": "baseline_v1"
  }
  ```

### How You Push Evaluations to Langfuse

The demo demonstrates multiple patterns for pushing evaluation data:

#### Pattern 1: Direct Score Creation
```python
# Create conversation events
user_event = langfuse.create_event(name="user_query", input=query)
ai_event = langfuse.create_event(name="ai_response", input=query, output=response)

# Add evaluation scores
langfuse.create_score(
    name="quality_score",
    value=0.85,
    comment="Detailed evaluation reasoning...",
    metadata={"eval_method": "llm_judge"}
)
```

#### Pattern 2: LLM-as-a-Judge with Observations
```python
# Create observation for evaluation process
judge_observation = langfuse.start_observation(
    name="quality_evaluation",
    as_type="generation",
    input={"judge_prompt": "...", "conversation": "..."},
    output={"score": 0.85, "reasoning": "..."}
)

# Create corresponding score
langfuse.create_score(name="llm_judge_quality", value=0.85)
```

#### Pattern 3: Batch Evaluation
```python
for conversation in dataset:
    # Create conversation trace
    conv_id = create_conversation_trace(conversation)
    
    # Run multiple evaluators
    for evaluator in evaluators:
        result = evaluator(conversation)
        langfuse.create_score(
            name=result["metric"],
            value=result["score"],
            metadata={"batch_id": batch_id}
        )
```

#### Pattern 4: Real-time Evaluation Pipeline
```python
def evaluate_realtime(query, response):
    # Create conversation events
    events = create_conversation_events(query, response)
    
    # Parallel evaluation methods
    evaluations = run_parallel_evaluations(query, response)
    
    # Push scores immediately
    for eval_name, eval_data in evaluations.items():
        langfuse.create_score(
            name=eval_name,
            value=eval_data["score"],
            metadata={"evaluation_mode": "realtime"}
        )
```


## 📁 Demo Files

### Core Demo Scripts

#### `working_evaluation_demo.py`
**Purpose**: Main demonstration of AI evaluation features
**What it shows**:
- Creating conversation events (user queries + AI responses)
- Multiple evaluation scores (quality, helpfulness, accuracy)
- LLM-as-a-judge observations with detailed prompts/responses
- Multi-dimensional evaluation summaries
- Comprehensive metadata and tagging

**Key Features**:
```python
# Creates 4 sample conversations with different quality levels
# Demonstrates 3 evaluation methods per conversation:
# 1. Response Quality (LLM-as-a-judge simulation)
# 2. Helpfulness (Rule-based scoring)  
# 3. Factual Accuracy (Fact-checking simulation)
```

#### `python_sdk_examples.py`
**Purpose**: Comprehensive Python SDK usage examples
**What it shows**:
- 5 different evaluation patterns and use cases
- Best practices for production implementations
- Advanced features like batch processing and real-time evaluation

**Examples Included**:
1. **Basic Trace with Scores** - Simple evaluation scoring
2. **LLM-as-a-Judge with Observations** - Detailed evaluation process tracking
3. **Multi-Dimensional Evaluation** - Comprehensive quality assessment
4. **Batch Evaluation** - Dataset-level evaluation processing
5. **Real-time Pipeline** - Production-ready evaluation patterns

#### `evaluation_utilities.py`
**Purpose**: Reusable utility functions and helper classes
**What it provides**:
- `LangfuseEvaluationUtils` class with common evaluation patterns
- Sample evaluator functions (quality, helpfulness, safety)
- Batch processing utilities
- Best practices for evaluation workflows

### Configuration Files

#### `langfuse_credentials.md`
Contains the API credentials and setup information:
- Secret Key: `sk-lf-7733bbe5-8491-4efb-b348-2cb721d127ef`
- Public Key: `pk-lf-d76ad5fc-231d-4a4b-a129-0fb12dd09826`
- Host: `http://localhost:3000`

#### `setup_notes.md`
Step-by-step setup instructions and troubleshooting tips.

### Test Scripts

#### `simple_langfuse_test.py`
Basic connectivity and API testing.

#### `inspect_langfuse_api.py`
API method signature inspection and compatibility testing.

## 🛠️ Installation & Setup

### Detailed Setup Instructions

#### Step 1: Environment Preparation
```bash
# Ensure Docker is installed and running
docker --version
docker-compose --version

# If Docker is not installed:
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo systemctl start docker
sudo systemctl enable docker
```

#### Step 2: Langfuse Installation
```bash
# Clone the official Langfuse repository
git clone https://github.com/langfuse/langfuse.git
cd langfuse

# Generate secure secrets for production use
openssl rand -hex 32  # Use for passwords and keys

# Update docker-compose.yml with secure credentials
# See langfuse_credentials.md for the configuration used in this demo

# Start Langfuse services
sudo docker compose up -d

# Verify services are running
sudo docker ps
curl -I http://localhost:3000
```

#### Step 3: Python Environment Setup
```bash
# Install required Python packages
pip install langfuse

# Verify installation
python -c "import langfuse; print('Langfuse installed successfully')"
```

#### Step 4: Create Langfuse Project
1. Open http://localhost:3000 in your browser
2. Create an account (use the demo credentials from the setup)
3. Create an organization: "Langfuse-Demo-Org"
4. Create a project: "AI-Evaluation-Demo"
5. Note the API keys generated (already configured in demo files)

### Troubleshooting

#### Common Issues

**Docker Compose Fails to Start**
```bash
# Check Docker daemon status
sudo systemctl status docker

# Restart Docker if needed
sudo systemctl restart docker

# Check for port conflicts
sudo netstat -tulpn | grep :3000
```

**API Connection Errors**
```bash
# Verify Langfuse is accessible
curl -I http://localhost:3000

# Check API credentials in your script
python -c "
from langfuse import Langfuse
client = Langfuse(
    secret_key='sk-lf-7733bbe5-8491-4efb-b348-2cb721d127ef',
    public_key='pk-lf-d76ad5fc-231d-4a4b-a129-0fb12dd09826',
    host='http://localhost:3000'
)
print('Connection test:', client.auth_check())
"
```

**No Data Appearing in Dashboard**
- Check for API errors in script output
- Verify flush() is called: `langfuse.flush()`
- Wait a few seconds for data processing
- Check the correct project is selected in dashboard


## 💡 Usage Examples

### Example 1: Simple Quality Evaluation

```python
from langfuse import Langfuse

# Initialize client
langfuse = Langfuse(
    secret_key="your-secret-key",
    public_key="your-public-key", 
    host="http://localhost:3000"
)

# Create conversation
query = "What is the capital of France?"
response = "The capital of France is Paris."

# Create events
user_event = langfuse.create_event(
    name="user_query",
    input=query,
    metadata={"topic": "geography"}
)

ai_event = langfuse.create_event(
    name="ai_response",
    input=query,
    output=response,
    metadata={"model": "gpt-4"}
)

# Add evaluation score
langfuse.create_score(
    name="accuracy",
    value=1.0,
    comment="Factually correct answer",
    metadata={
        "eval_method": "fact_check",
        "evaluator": "human_expert"
    }
)

# Ensure data is sent
langfuse.flush()
```

### Example 2: LLM-as-a-Judge Evaluation

```python
# Evaluation prompt for the judge
judge_prompt = f"""
Evaluate this AI response for quality on a scale of 0-1:

Question: {query}
Response: {response}

Consider accuracy, completeness, and clarity.
Provide a score and reasoning.
"""

# Simulated judge response (in practice, call actual LLM)
judge_result = {
    "score": 0.95,
    "reasoning": "Accurate, direct answer with good clarity",
    "criteria": {
        "accuracy": 1.0,
        "completeness": 0.9,
        "clarity": 0.95
    }
}

# Create observation for judge evaluation
judge_observation = langfuse.start_observation(
    name="llm_judge_evaluation",
    as_type="generation",
    input={
        "judge_prompt": judge_prompt,
        "conversation": {"query": query, "response": response}
    },
    output=judge_result,
    metadata={
        "evaluator_model": "gpt-4-judge",
        "eval_method": "llm_judge"
    }
)

# Create score based on judge evaluation
langfuse.create_score(
    name="llm_judge_quality",
    value=judge_result["score"],
    comment=judge_result["reasoning"],
    metadata={
        "eval_method": "llm_judge",
        "evaluator": "gpt-4-judge",
        "criteria_breakdown": judge_result["criteria"]
    }
)
```

### Example 3: Batch Dataset Evaluation

```python
# Sample dataset
conversations = [
    {"query": "What is AI?", "response": "AI is artificial intelligence..."},
    {"query": "How to cook pasta?", "response": "Boil water, add pasta..."},
    # ... more conversations
]

batch_id = "evaluation_batch_001"

for i, conv in enumerate(conversations):
    # Create conversation events
    conv_id = f"conv_{i}"
    
    langfuse.create_event(
        name="batch_query",
        input=conv["query"],
        metadata={"batch_id": batch_id, "conv_id": conv_id}
    )
    
    langfuse.create_event(
        name="batch_response", 
        input=conv["query"],
        output=conv["response"],
        metadata={"batch_id": batch_id, "conv_id": conv_id}
    )
    
    # Run evaluation (simplified)
    quality_score = evaluate_quality(conv["query"], conv["response"])
    
    langfuse.create_score(
        name="batch_quality",
        value=quality_score,
        metadata={
            "batch_id": batch_id,
            "conv_id": conv_id,
            "eval_method": "automated"
        }
    )

# Create batch summary
langfuse.start_observation(
    name="batch_summary",
    as_type="span",
    input={"batch_id": batch_id, "total_items": len(conversations)},
    output={"average_score": 0.82, "completed_items": len(conversations)},
    metadata={"batch_id": batch_id}
)
```

## 🎯 Best Practices

### Evaluation Design

#### 1. Multi-Dimensional Scoring
Don't rely on a single score. Use multiple evaluation dimensions:
```python
evaluation_dimensions = [
    "accuracy",      # Factual correctness
    "helpfulness",   # Utility to the user
    "clarity",       # Ease of understanding  
    "safety",        # Absence of harmful content
    "relevance"      # Alignment with query intent
]
```

#### 2. Consistent Metadata Structure
Use standardized metadata for better filtering and analysis:
```python
standard_metadata = {
    "eval_method": "llm_judge|rule_based|human|hybrid",
    "evaluator": "model_name_version|human_id|system_name",
    "dataset": "dataset_name_version",
    "experiment": "experiment_identifier",
    "timestamp": "ISO_8601_timestamp"
}
```

#### 3. Evaluation Reasoning
Always include detailed reasoning for scores:
```python
langfuse.create_score(
    name="quality",
    value=0.85,
    comment="High quality response. Accurate information (0.9), good structure (0.8), could be more comprehensive (0.8). Overall: 0.85",
    metadata={"criteria_breakdown": {"accuracy": 0.9, "structure": 0.8, "completeness": 0.8}}
)
```

### Production Considerations

#### 1. Error Handling
```python
try:
    langfuse.create_score(name="quality", value=score)
except Exception as e:
    logger.error(f"Failed to create score: {e}")
    # Implement fallback or retry logic
```

#### 2. Batch Processing
For large datasets, process in batches and use flush strategically:
```python
for i, item in enumerate(large_dataset):
    process_item(item)
    
    # Flush every 100 items
    if i % 100 == 0:
        langfuse.flush()

# Final flush
langfuse.flush()
```

#### 3. Async Evaluation
For real-time systems, consider async evaluation:
```python
import asyncio

async def evaluate_async(conversation):
    # Run evaluation in background
    result = await run_evaluation(conversation)
    
    # Push to Langfuse
    langfuse.create_score(
        name="async_quality",
        value=result["score"],
        metadata={"evaluation_mode": "async"}
    )
```

### Dashboard Usage

#### Viewing Evaluations in Langfuse

1. **Scores View** (`/scores`): See all evaluation scores with filtering
2. **Traces View** (`/traces`): View conversation flows with embedded scores  
3. **Dashboard** (`/dashboard`): Aggregate metrics and trends
4. **Datasets** (`/datasets`): Manage evaluation datasets

#### Filtering and Analysis

Use metadata for powerful filtering:
- Filter by `eval_method` to compare evaluation approaches
- Group by `dataset` to analyze performance across datasets
- Track experiments using `experiment` metadata
- Monitor quality trends over time using timestamps

## 🔍 Understanding the Results

### What to Look For

#### In the Scores View
- **Score Distribution**: Are most scores in expected ranges?
- **Evaluation Methods**: How do different evaluators compare?
- **Reasoning Quality**: Are explanations detailed and helpful?

#### In the Traces View  
- **Conversation Flow**: Can you follow the user query → AI response → evaluation flow?
- **Multiple Scores**: Are conversations evaluated across multiple dimensions?
- **Metadata Richness**: Is there enough context for analysis?

#### In Observations
- **Evaluation Process**: Can you see the LLM-as-a-judge prompts and responses?
- **Input/Output Clarity**: Are evaluation inputs and outputs well-structured?
- **Evaluation Summaries**: Do multi-dimensional evaluations provide good insights?

### Sample Analysis Questions

1. **Quality Trends**: How does response quality vary by topic or difficulty?
2. **Evaluator Agreement**: Do different evaluation methods agree on quality?
3. **Dataset Performance**: Which datasets show the highest/lowest quality scores?
4. **Evaluation Coverage**: Are all important dimensions being evaluated?

## 🚀 Next Steps

### Extending the Demo

1. **Add Real LLM Calls**: Replace simulated evaluations with actual LLM API calls
2. **Custom Evaluators**: Implement domain-specific evaluation logic
3. **A/B Testing**: Compare different models or prompts using evaluation scores
4. **Production Integration**: Integrate evaluation pipeline into your AI application

### Advanced Features

1. **Automated Evaluation Triggers**: Set up automatic evaluation on new conversations
2. **Evaluation Dashboards**: Create custom views for specific evaluation metrics
3. **Quality Monitoring**: Set up alerts for quality degradation
4. **Evaluation Datasets**: Build golden datasets for consistent evaluation

## 📚 Additional Resources

- [Langfuse Documentation](https://langfuse.com/docs)
- [Langfuse Python SDK](https://langfuse.com/docs/sdk/python)
- [AI Evaluation Best Practices](https://langfuse.com/docs/scores)
- [LLM-as-a-Judge Patterns](https://langfuse.com/docs/scores/model-based-evals)

## 🤝 Contributing

This demo is part of the Langfuse community examples. To contribute:

1. Fork the repository
2. Create a feature branch
3. Add your evaluation examples or improvements
4. Submit a pull request

## 📄 License

This demo is provided under the MIT License. See LICENSE file for details.

---

**Happy Evaluating! 🎉**

For questions or support, visit the [Langfuse Discord](https://discord.gg/7YXP4rQH) or [GitHub Issues](https://github.com/langfuse/langfuse/issues).

