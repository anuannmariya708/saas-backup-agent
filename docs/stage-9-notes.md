@'
# Stage 9 – Dockerization

## Objective
Containerize the SaaS Backup Agent application and run the application, PostgreSQL, and Neo4j using Docker Compose.

## 1. Dockerfile

Created a Dockerfile using `python:3.11-slim`.

The Dockerfile:
- Sets `/app` as the working directory.
- Copies `requirements.txt`.
- Installs Python dependencies.
- Copies the application source code.
- Exposes port 8000.
- Starts FastAPI using Uvicorn.

## 2. Docker Ignore

Created `.dockerignore` to exclude unnecessary and sensitive files from the Docker build context.

Excluded:
- Python virtual environment
- Python cache files
- `.env` files
- Git repository data
- Pytest cache
- Diagnostic logs

The `.env.example` file is allowed in the build context.

## 3. Docker Compose

Updated `docker-compose.yml` to run three services:

### Application
- Builds from the project Dockerfile.
- Container name: `saas-backup-app`
- Port: 8000
- Loads environment variables from `.env`.

### PostgreSQL
- Image: `postgres:16`
- Container name: `saas-backup-postgres`
- Host port: 5433
- Container port: 5432
- Uses a persistent Docker volume.

### Neo4j
- Image: `neo4j:5`
- Container name: `saas-backup-neo4j`
- HTTP port: 7474
- Bolt port: 7687
- Uses a persistent Docker volume.

## 4. Dependencies

Updated `requirements.txt` to include the installed Neo4j and LangGraph dependencies:

- neo4j
- langgraph
- langchain-core
- langchain-aws
- langchain-ollama

## 5. Build and Startup

Validated the Docker Compose configuration:

```powershell
docker compose config --quiet