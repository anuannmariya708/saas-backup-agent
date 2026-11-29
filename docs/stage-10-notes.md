\# Stage 10 – GitHub Actions CI/CD and EC2 Deployment



\## 1. Objective

Automate testing and deployment of the SaaS Backup Agent using GitHub Actions and AWS EC2.



\## 2. EC2 Setup

\- Launched an Ubuntu 24.04 EC2 instance.

\- Installed Docker and Docker Compose.

\- Cloned the GitHub repository.

\- Configured environment variables on EC2.

\- Attached an IAM role with S3 access permissions.

\- Configured security group rules for SSH and application access.



\## 3. GitHub Actions CI/CD

Created `.github/workflows/ci.yml` with two jobs:



\### Test Job

\- Runs on every push.

\- Uses Python 3.11.

\- Installs project dependencies.

\- Runs automated tests using pytest.

\- Uses test-only environment variables.



\### Deploy Job

\- Runs only on pushes to the main branch.

\- Starts after the test job succeeds.

\- Uses a self-hosted GitHub Actions runner installed on EC2.

\- Pulls the latest code.

\- Rebuilds and restarts Docker containers.



\## 4. Self-Hosted Runner

Installed and configured the GitHub Actions self-hosted runner on EC2.



The runner allows GitHub Actions to execute deployment commands directly on the EC2 instance without exposing SSH to GitHub-hosted runners.



\## 5. Docker Deployment

The deployment uses Docker Compose to run:

\- FastAPI application

\- PostgreSQL database

\- Neo4j graph database



The application image is rebuilt automatically during deployment.



\## 6. Verification

\- Automated test suite: 22 tests passed.

\- Docker image built successfully.

\- Application container recreated successfully.

\- PostgreSQL and Neo4j containers remained running.

\- Live `/health` endpoint returned `{"status":"ok"}`.



\## 7. Security

\- AWS permissions are provided through an EC2 IAM role.

\- Environment secrets are stored outside Git.

\- SSH access is restricted through the EC2 security group.

\- Test jobs use dummy AWS credentials and a test bucket.



\## 8. Outcome

Successfully implemented an automated CI/CD pipeline that tests the application and deploys it to AWS EC2 after successful tests.

