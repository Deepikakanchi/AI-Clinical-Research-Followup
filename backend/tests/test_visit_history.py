"""
tests/test_visit_history.py - Full visit timeline, owned by Rajnish Maurya (Person 1).
GET /api/audit-events/visits/{visit_id} returns the visit's own events plus its notes,
AI drafts and review decisions, oldest first, only for the owner or assigned reviewer.
"""
from tests.conftest import auth_headers, query


def owners_of(visit_id: int) -> tuple[str, str]:
    return query("SELECT p.coordinator_code, p.reviewer_code FROM visits v "
                 "JOIN participants p ON p.participant_id = v.participant_id WHERE v.visit_id = %s", (visit_id,))[0]


def test_timeline_has_visit_note_draft_and_review_events_in_order(client):
    coordinator, _ = owners_of(2)            # seed visit 2: completed, notes, draft, approved review
    events = client.get("/api/audit-events/visits/2", headers=auth_headers(client, coordinator)).json()
    actions = [e["action"] for e in events]
    assert {"VISIT_SCHEDULED", "VISIT_STATUS_CHANGED", "NOTE_ADDED", "AI_DRAFT_REQUESTED", "REVIEW_APPROVED"} <= set(actions)
    times = [e["created_at"] for e in events]
    assert times == sorted(times)            # oldest first
    assert {e["entity_type"] for e in events} == {"visit", "note", "summary", "review"}


def test_rejected_review_appears_in_timeline(client):
    coordinator, _ = owners_of(4)            # seed visit 4: draft rejected
    actions = [e["action"] for e in client.get("/api/audit-events/visits/4", headers=auth_headers(client, coordinator)).json()]
    assert "REVIEW_REJECTED" in actions


def test_assigned_reviewer_can_see_timeline(client):
    _, reviewer = owners_of(2)
    assert client.get("/api/audit-events/visits/2", headers=auth_headers(client, reviewer)).status_code == 200


def test_other_coordinator_gets_404(client, coordinators):
    owner, _ = owners_of(2)
    other = next(c for c in coordinators if c != owner)
    assert client.get("/api/audit-events/visits/2", headers=auth_headers(client, other)).status_code == 404


def test_timeline_needs_sign_in(client):
    assert client.get("/api/audit-events/visits/2").status_code == 401