
from pydantic import BaseModel
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
import models

app = FastAPI()
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
tasks = []
class TaskCreate(BaseModel):
    title: str
    completed: bool = False


class Task(BaseModel):
    id: int
    title: str
    completed: bool = False


class TaskUpdate(BaseModel):
    title: str
    completed: bool

@app.post("/tasks", status_code=201)
def create_task(task_data: TaskCreate, db: Session = Depends(get_db)):

    new_task = models.Task(
        title=task_data.title,
        completed=task_data.completed
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return {
        "message": "Task created successfully",
        "task": new_task
    }

@app.get("/tasks")
def get_tasks(db: Session = Depends(get_db)):
    return db.query(models.Task).all()

@app.get("/")
def home():
    return {"message": "Welcome to our Task Management API"}

@app.get("/tasks/{task_id}")
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()

    if task:
        return task

    raise HTTPException(
        status_code=404,
        detail="Task not found"
    )

@app.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    updated_data: TaskUpdate,
    db: Session = Depends(get_db)
):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()

    if task:
        task.title = updated_data.title
        task.completed = updated_data.completed

        db.commit()
        db.refresh(task)

        return {
            "message": "Task updated successfully",
            "task": task
        }

    raise HTTPException(
        status_code=404,
        detail="Task not found"
    )

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):

    task = db.query(models.Task).filter(models.Task.id == task_id).first()

    if task:
        db.delete(task)
        db.commit()

        return {
            "message": "Task deleted successfully",
            "task": task
        }

    raise HTTPException(
        status_code=404,
        detail="Task not found"
    )