
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pathlib import Path

from main import run_agent, resume_email

app = FastAPI(title="Supervisor Agent API")

FRONTEND_DIR = Path(__file__).parent / "frontend"


class QueryRequest(BaseModel):
    thread_id: str
    message: str


class ApprovalRequest(BaseModel):
    thread_id: str
    decision: str


@app.post("/api/query")
def query_agent(request: QueryRequest):

    try:
        return run_agent(
            query=request.message,
            thread_id=request.thread_id
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.post("/api/approval")
def approve_email(request: ApprovalRequest):

    try:
        return resume_email(
            thread_id=request.thread_id,
            decision=request.decision
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Serve frontend files.
app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static"
)


@app.get("/")
def home():
    return FileResponse(FRONTEND_DIR / "index.html")
