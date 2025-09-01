# Langfuse Demo Credentials

## Project Information
- Organization: Langfuse-Demo-Org
- Project: AI-Evaluation-Demo
- Host: http://localhost:3000

## API Keys
- Secret Key: sk-lf-7733bbe5-8491-4efb-b348-2cb721d127ef
- Public Key: pk-lf-d76ad5fc-231d-4a4b-a129-0fb12dd09826

## Python Setup Code
```python
from langfuse import Langfuse

langfuse = Langfuse(
    secret_key="sk-lf-7733bbe5-8491-4efb-b348-2cb721d127ef",
    public_key="pk-lf-d76ad5fc-231d-4a4b-a129-0fb12dd09826",
    host="http://localhost:3000"
)
```

## Setup Status
- ✅ Langfuse v2 running locally on port 3000
- ✅ Organization created: Langfuse-Demo-Org
- ✅ Project created: AI-Evaluation-Demo
- ✅ API keys generated and ready for use

