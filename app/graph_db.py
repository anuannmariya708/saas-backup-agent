import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()


def get_driver():
    uri = os.getenv("NEO4J_URI")
    username = os.getenv("NEO4J_USER")
    password = os.getenv("NEO4J_PASSWORD")

    if not uri or not username or not password:
        raise ValueError("Neo4j settings are missing from .env")

    return GraphDatabase.driver(uri, auth=(username, password))


def check_graph_connection():
    driver = get_driver()
    try:
        driver.verify_connectivity()
        return True
    finally:
        driver.close()


def save_repo_graph(owner, repo, issues):
    driver = get_driver()
    repo_full_name = f"{owner}/{repo}"

    try:
        with driver.session() as session:
            session.run(
                """
                MERGE (u:User {login: $owner})
                MERGE (r:Repo {full_name: $repo_full_name})
                MERGE (u)-[:OWNS]->(r)
                """,
                owner=owner,
                repo_full_name=repo_full_name
            )

            current_numbers = [issue["number"] for issue in issues]

            for issue in issues:
                session.run(
                    """
                    MATCH (r:Repo {full_name: $repo_full_name})
                    MERGE (i:Issue {
                        repo_full_name: $repo_full_name,
                        number: $number
                    })
                    SET i.title = $title, i.body = $body
                    MERGE (r)-[:HAS_ISSUE]->(i)
                    """,
                    repo_full_name=repo_full_name,
                    number=issue["number"],
                    title=issue.get("title", ""),
                    body=issue.get("body") or ""
                )

                opener = issue.get("user") or {}
                opened_by = opener.get("login")

                if opened_by:
                    session.run(
                        """
                        MATCH (i:Issue {
                            repo_full_name: $repo_full_name,
                            number: $number
                        })
                        MERGE (u:User {login: $opened_by})
                        MERGE (u)-[:OPENED_BY]->(i)
                        """,
                        repo_full_name=repo_full_name,
                        number=issue["number"],
                        opened_by=opened_by
                    )

            session.run(
                """
                MATCH (r:Repo {full_name: $repo_full_name})
                      -[:HAS_ISSUE]->(i:Issue)
                WHERE NOT i.number IN $current_numbers
                DETACH DELETE i
                """,
                repo_full_name=repo_full_name,
                current_numbers=current_numbers
            )

    finally:
        driver.close()


def get_repo_graph(owner, repo):
    driver = get_driver()
    repo_full_name = f"{owner}/{repo}"

    try:
        with driver.session() as session:
            result = session.run(
                """
                MATCH (r:Repo {full_name: $repo_full_name})
                      -[:HAS_ISSUE]->(i:Issue)
                OPTIONAL MATCH (u:User)-[:OPENED_BY]->(i)
                RETURN i.number AS number,
                       i.title AS title,
                       i.body AS body,
                       u.login AS opened_by
                ORDER BY number
                """,
                repo_full_name=repo_full_name
            )

            return [
                {
                    "number": record["number"],
                    "title": record["title"],
                    "body": record["body"],
                    "opened_by": record["opened_by"]
                }
                for record in result
            ]
    finally:
        driver.close()
