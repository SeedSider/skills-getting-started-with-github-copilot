import pytest
from copy import deepcopy
from fastapi.testclient import TestClient
from src import app as app_module

client = TestClient(app_module.app)

# snapshot of initial activities
_initial_activities = deepcopy(app_module.activities)

@pytest.fixture(autouse=True)
def reset_activities():
    # Arrange: restore the activities store before each test
    app_module.activities = deepcopy(_initial_activities)
    yield


def test_root_redirects():
    # Arrange: client ready (fixture already ran)
    # Act (don't follow redirect to capture the 307/302)
    resp = client.get("/", follow_redirects=False)
    # Assert
    assert resp.status_code in (307, 302)
    assert resp.headers["location"].endswith("/static/index.html")


def test_get_activities_returns_all():
    # Arrange
    expected = deepcopy(_initial_activities)
    # Act
    resp = client.get("/activities")
    # Assert
    assert resp.status_code == 200
    assert resp.json() == expected


def test_signup_success_and_data_changes():
    # Arrange
    activity = "Chess Club"
    email = "new@mergington.edu"
    assert email not in app_module.activities[activity]["participants"]
    # Act
    resp = client.post(f"/activities/{activity}/signup", params={"email": email})
    # Assert
    assert resp.status_code == 200
    assert email in app_module.activities[activity]["participants"]


def test_signup_unknown_activity_404():
    # Arrange
    resp = client.post("/activities/Nonexistent/signup", params={"email": "a@b.com"})
    # Act & Assert
    assert resp.status_code == 404


def test_signup_duplicate_400():
    # Arrange
    activity = "Chess Club"
    email = _initial_activities[activity]["participants"][0]
    # Act
    resp = client.post(f"/activities/{activity}/signup", params={"email": email})
    # Assert
    assert resp.status_code == 400


def test_unregister_success_and_data_changes():
    # Arrange
    activity = "Chess Club"
    email = _initial_activities[activity]["participants"][0]
    assert email in app_module.activities[activity]["participants"]
    # Act
    resp = client.delete(f"/activities/{activity}/signup", params={"email": email})
    # Assert
    assert resp.status_code == 200
    assert email not in app_module.activities[activity]["participants"]


def test_unregister_unknown_activity_404():
    # Arrange
    resp = client.delete("/activities/Nope/signup", params={"email": "x@x.com"})
    # Assert
    assert resp.status_code == 404


def test_unregister_not_signed_up_400():
    # Arrange
    activity = "Chess Club"
    email = "absent@mergington.edu"
    # Act
    resp = client.delete(f"/activities/{activity}/signup", params={"email": email})
    # Assert
    assert resp.status_code == 400
