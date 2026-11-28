
# Stage 7: LangGraph Agent

## Objective
Build an AI agent using LangGraph and Amazon Bedrock that can answer questions about repository backups and preview restore operations.

## Implementation
1. Installed langgraph, langchain-core, langchain-aws and langchain-ollama.
2. Created app/agent.py using LangGraph's create_react_agent.
3. Configured Amazon Nova Lite through ChatBedrockConverse, using AWS_REGION and LLM_PROVIDER from the environment.
4. Added three tools:
   - list_backups(owner, repo): retrieves repository backups from PostgreSQL.
   - count_issues(backup_id): returns the issue count for a backup.
   - restore_dry_run(owner, repo, backup_id): previews a restore without modifying GitHub.
5. Added POST /agent/chat to app/main.py to accept a message and return the agent's answer.

## Testing
- Agent initialization: Passed.
- FastAPI application import: Passed.
- Bedrock connection and inference: Passed.
- list_backups: Passed; returned 3 backup records.
- count_issues: Passed; returned 2 issues for backup ID 3.
- restore_dry_run: Passed; previewed backup ID 3 containing 2 issues without modifying GitHub.

## Outcome
The LangGraph agent successfully connects to Amazon Nova Lite through AWS Bedrock. It can select the appropriate tool, retrieve backup information from PostgreSQL, and provide safe restore previews.

## How the Agent Works
1. The user sends a question to POST /agent/chat.
2. LangGraph sends the question and available tool descriptions to the language model.
3. The model decides whether a tool is needed and selects the appropriate tool.
4. The selected tool runs and returns its result.
5. LangGraph sends the tool result back to the model.
6. The model prepares a natural-language answer for the user.

The restore tool only creates a preview and does not modify GitHub.
