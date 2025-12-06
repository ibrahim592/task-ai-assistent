from pydantic import BaseModel

class TaskInput(BaseModel):
    user_command: str

class Task(BaseModel):
    id: str
    title: str
    deadline: str
    status: str = "pending"