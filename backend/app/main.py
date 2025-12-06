from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware  # <--- IMPORT THIS
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
import uuid
from .models import TaskInput
from .utils import parse_intent, send_nudge

# Global Memory (The Database)
TASKS_DB = []

# Scheduler Setup
scheduler = BackgroundScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.start()
    print("🚀 Backend Online & Scheduler Running...")
    yield
    scheduler.shutdown()

app = FastAPI(lifespan=lifespan)

# --- INTEGRATION FIX (CORS) ---
# This tells Python: "It's okay to accept commands from React"
origins = [
    "http://localhost:5173",  # Keep this
    "http://localhost:5174",  # <--- ADD THIS LINE (The port from your screenshot)
    "http://127.0.0.1:5174",  # <--- ADD THIS TOO
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],    # Allow GET, POST, DELETE, etc.
    allow_headers=["*"],
)
# ------------------------------

@app.get("/")
def home():
    return {"status": "Online"}

@app.get("/tasks")
def get_tasks():
    return TASKS_DB

@app.post("/add-task")
async def add_task(input: TaskInput):
    # 1. Parse Intent (AI)
    parsed = parse_intent(input.user_command)
    
    # 2. Create Task
    task_id = str(uuid.uuid4())
    new_task = {
        "id": task_id,
        "title": parsed["title"],
        "deadline": parsed["deadline"],
        "status": "pending"
    }
    TASKS_DB.append(new_task)
    
    # 3. Schedule Nudge (Automation)
    try:
        run_date = datetime.fromisoformat(new_task["deadline"])
        scheduler.add_job(
            send_nudge, 
            'date', 
            run_date=run_date, 
            args=[new_task["title"]],
            id=task_id
        )
        print(f"✅ Scheduled: {new_task['title']} at {run_date}")
    except Exception as e:
        print(f"⚠️ Scheduler Error: {e}")

    return {"status": "success", "task": new_task}
@app.delete("/tasks/{task_id}")
def delete_task(task_id: str):
    global TASKS_DB
    # Keep only the tasks that DO NOT match the ID
    TASKS_DB = [task for task in TASKS_DB if task['id'] != task_id]
    return {"status": "success"}