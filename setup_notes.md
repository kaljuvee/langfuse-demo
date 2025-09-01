# Langfuse Setup Instructions

## Requirements
- git
- docker & docker compose

## Setup Steps
1. Clone Langfuse Repository:
   ```bash
   git clone https://github.com/langfuse/langfuse.git
   cd langfuse
   ```

2. Start the application:
   ```bash
   docker compose up
   ```

3. Wait for containers to start (2-3 minutes until langfuse-web-1 logs "Ready")

4. Access UI at: http://localhost:3000

## Notes
- Need to update secrets in docker-compose.yml before running
- After setup, Langfuse will be available at localhost:3000

