
from fastapi import FastAPI

# Create the FastAPI application
app = FastAPI(title="SaaS Backup and Recovery Agent")


# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "ok"}
