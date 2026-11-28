# Stage 6: Neo4j Graph Database Integration

## Objective
Integrate Neo4j as a graph database to store and retrieve relationships between GitHub users, repositories, and issues.

## Implementation
1. Added Neo4j service to Docker Compose.
2. Installed the Neo4j Python driver.
3. Created `app/graph_db.py` for Neo4j connection and graph operations.
4. Created User, Repo, and Issue nodes.
5. Implemented OWNS, HAS_ISSUE, and OPENED_BY relationships using MERGE.
6. Integrated graph updates into the backup service.
7. Added `GET /graph/{owner}/{repo}` endpoint to retrieve repository issue relationships.

## Testing
- Neo4j Docker container started successfully.
- Neo4j connection test passed.
- Verified User, Repo, and Issue nodes in Neo4j Browser.
- Verified OWNS, HAS_ISSUE, and OPENED_BY relationships.
- Tested backup integration successfully.
- Tested graph API endpoint successfully (HTTP 200).
- Ran automated tests successfully.

Total tests passed: 20.

## Outcome
Neo4j successfully stores GitHub user, repository, and issue relationships. The graph API retrieves repository issue details, including issue titles, descriptions, and openers.