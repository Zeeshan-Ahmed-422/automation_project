from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.tasks import run_automation_task
from backend.models import TaskRequest
from backend.database import tasks_db
import uuid

app = FastAPI(title="Automation Backend API")

# ---------------- CORS ----------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- Health check ----------------
@app.get("/")
def home():
    return {"status": "running", "message": "Automation API is ready!"}

# ---------------- Run Task ----------------
@app.post("/api/run-task")
def run_task(request: TaskRequest, background: BackgroundTasks):
    task_id = str(uuid.uuid4())
    tasks_db[task_id] = {"status": "queued"}

    try:
        background.add_task(run_automation_task, task_id, request.dict())
    except Exception as e:
        tasks_db[task_id] = {"status": "failed", "error": str(e)}
        raise HTTPException(status_code=500, detail=str(e))

    return {"task_id": task_id, "status": "queued"}

# ---------------- Status Check ----------------
@app.get("/api/status/{task_id}")
def get_status(task_id: str):
    return tasks_db.get(task_id, {"error": "task not found"})
