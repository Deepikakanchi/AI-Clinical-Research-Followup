"""
tests/test_note_lock.py - Notes are closed once a summary is approved, owned by Rajnish Maurya (Person 1).
Seed: visit 1 has an APPROVED review, visit 4 has a REJECTED review (both COORD-01's participants).
"""
from tests.conftest import auth_headers, query

NOTE = {"observation_text": "Follow-up observation added after the review decision."}


def owner(visit_id: int) -> str:
    return query("SELECT p.coordinator_code FROM visits v JOIN participants p "
                 "ON p.participant_id = v.participant_id WHERE v.visit_id = %s", (visit_id,))[0][0]


def test_no_notes_after_approval(client):
    response = client.post("/api/visits/1/notes", json=NOTE, headers=auth_headers(client, owner(1)))
    assert response.status_code == 409 and "approved" in response.json()["detail"]
    assert query("SELECT COUNT(*) FROM visit_notes WHERE visit_id = 1") == [(1,)]


def test_notes_allowed_after_rejection(client):
    response = client.post("/api/visits/4/notes", json=NOTE, headers=auth_headers(client, owner(4)))
    assert response.status_code == 201


def test_other_coordinator_still_gets_404_not_409(client, coordinators):
    other = next(c for c in coordinators if c != owner(1))
    assert client.post("/api/visits/1/notes", json=NOTE, headers=auth_headers(client, other)).status_code == 404