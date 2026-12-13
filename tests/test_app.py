import pytest


def test_root_redirects_to_index(client):
    # Arrange
    url = "/"

    # Act
    response = client.get(url, follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_details_and_participants(client):
    # Arrange
    expected = {
        "Chess Club": {
            "description": "Play chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": ["existing@example.com"],
        },
        "Art Workshop": {
            "description": "Make art",
            "schedule": "Mondays",
            "max_participants": 10,
            "participants": [],
        },
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected


def test_signup_adds_participant(client):
    # Arrange
    activity = "Art Workshop"
    email = "student+art@example.com"

    # Act
    response = client.post(f"/activities/{activity}/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {activity}"}
    assert client.get("/activities").json()[activity]["participants"] == [email]


def test_unregister_removes_participant(client):
    # Arrange
    activity = "Chess Club"
    email = "existing@example.com"

    # Act
    response = client.delete(f"/activities/{activity}/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from {activity}"}
    assert client.get("/activities").json()[activity]["participants"] == []


@pytest.mark.parametrize(
    ("method", "activity", "email", "status", "detail"),
    [
        ("POST", "Unknown Club", "student@example.com", 404, "Activity not found"),
        (
            "POST",
            "Chess Club",
            "existing@example.com",
            400,
            "existing@example.com is already registered for Chess Club",
        ),
        ("DELETE", "Unknown Club", "student@example.com", 404, "Activity not found"),
        (
            "DELETE",
            "Chess Club",
            "student@example.com",
            404,
            "student@example.com is not registered for Chess Club",
        ),
    ],
)
def test_signup_errors_leave_activities_unchanged(
    client, method, activity, email, status, detail
):
    # Arrange
    before = client.get("/activities").json()

    # Act
    response = client.request(
        method, f"/activities/{activity}/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == status
    assert response.json() == {"detail": detail}
    assert client.get("/activities").json() == before


@pytest.mark.parametrize("method", ["POST", "DELETE"])
def test_signup_requires_email(client, method):
    # Arrange
    before = client.get("/activities").json()

    # Act
    response = client.request(method, "/activities/Chess Club/signup")

    # Assert
    assert response.status_code == 422
    assert any(
        error["loc"] == ["query", "email"]
        and error["type"] in ("missing", "value_error.missing")
        for error in response.json()["detail"]
    )
    assert client.get("/activities").json() == before
