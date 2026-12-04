import os
import sys
import pytest

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app import create_app
from models import db

@pytest.fixture
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SECRET_KEY": "test-secret-key"
    })
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client

def test_register_and_login_flow(client):
    res = client.post("/register", data={
        "full_name": "Dr. Ahmed",
        "email": "ahmed@uni.edu",
        "password": "Password123",
        "role": "instructor"
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b"Account created successfully" in res.data

    res = client.post("/login", data={
        "email": "ahmed@uni.edu",
        "password": "Password123"
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b"Dr. Ahmed (Instructor)" in res.data

def test_course_enrollment_and_unenrollment(client):
    # 1. Register & login as Instructor
    client.post("/register", data={
        "full_name": "Dr. Sara",
        "email": "sara@uni.edu",
        "password": "Password123",
        "role": "instructor"
    })
    client.post("/login", data={"email": "sara@uni.edu", "password": "Password123"})

    # 2. Instructor creates a course
    res = client.post("/courses/create", data={
        "course_code": "CSAI203",
        "title": "Software Engineering",
        "description": "MVC Architecture Project"
    }, follow_redirects=True)
    assert b"Course created successfully" in res.data

    # 3. Logout & register as Student
    client.get("/logout")
    client.post("/register", data={
        "full_name": "Youssef Khaled",
        "email": "youssef@uni.edu",
        "password": "Password123",
        "role": "student"
    })
    client.post("/login", data={"email": "youssef@uni.edu", "password": "Password123"})

    # 4. Student should be blocked from creating a course
    res = client.post("/courses/create", data={
        "course_code": "HACK101",
        "title": "Unauthorized Course"
    }, follow_redirects=True)
    assert b"Access denied for your role" in res.data

    # 5. Student enrolls in CSAI203
    res = client.post("/courses/1/enroll", follow_redirects=True)
    assert b"Enrolled in Software Engineering" in res.data

    # 6. Student unenrolls from CSAI203
    res = client.post("/courses/1/unenroll", follow_redirects=True)
    assert b"Unenrolled from Software Engineering" in res.data
