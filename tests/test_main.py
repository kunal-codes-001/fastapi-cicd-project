from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import pytest

from database import Base
from main import app, get_db

@pytest.fixture(scope="function")
def sample_data():
    print("Fixture is running")
    return {
        "title": "Learn Pytest",
        "completed": False
    }

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def client():
    # Create fresh database tables
    Base.metadata.create_all(bind=test_engine)

    # Connect API to test database
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        # Remove database override
        app.dependency_overrides.pop(get_db, None)

        # Clean database after test
        Base.metadata.drop_all(bind=test_engine)


def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to our Task Management API"
    }


def test_create_task(client, sample_data):
    response = client.post(
        "/tasks",
        json=sample_data
    )

    assert response.status_code == 201

    data = response.json()

    assert data["message"] == "Task created successfully"
    assert data["task"]["title"] == "Learn Pytest"
    assert data["task"]["completed"] is False



def test_get_tasks(client, sample_data):
    # First create a task
    client.post("/tasks", json=sample_data)

    # Then get all tasks
    response = client.get("/tasks")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "Learn Pytest"



def test_get_task_by_id(client, sample_data):
    # Create a task
    create_response = client.post("/tasks", json=sample_data)

    # Get the newly created task ID
    task_id = create_response.json()["task"]["id"]

    # Get task by ID
    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == task_id
    assert data["title"] == "Learn Pytest"
    assert data["completed"] is False


def test_update_task(client, sample_data):
    # Create a task first
    create_response = client.post("/tasks", json=sample_data)

    task_id = create_response.json()["task"]["id"]

    # Update the task
    response = client.put(
        f"/tasks/{task_id}",
        json={
            "title": "Learn FastAPI and Pytest",
            "completed": True
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Task updated successfully"
    assert data["task"]["title"] == "Learn FastAPI and Pytest"
    assert data["task"]["completed"] is True

def test_delete_task(client, sample_data):
    # Create a task first
    create_response = client.post("/tasks", json=sample_data)

    task_id = create_response.json()["task"]["id"]

    # Delete the task
    response = client.delete(f"/tasks/{task_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Task deleted successfully"
    assert data["task"]["id"] == task_id
    assert data["task"]["title"] == "Learn Pytest"

def test_get_non_existing_task(client):
    response = client.get("/tasks/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_delete_non_existing_task(client):
    response = client.delete("/tasks/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}

def test_sample_data(sample_data):
    assert sample_data["title"] == "Learn Pytest"
    assert sample_data["completed"] is False