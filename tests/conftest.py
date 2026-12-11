from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture(autouse=True)
def isolated_activities():
    original = deepcopy(activities)
    test_activities = {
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
    activities.clear()
    activities.update(deepcopy(test_activities))
    try:
        yield
    finally:
        activities.clear()
        activities.update(original)


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
