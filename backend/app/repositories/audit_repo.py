"""
repositories/audit_repo.py - SQL access for audit_events, owned by Rajnish Maurya (Person 1).
Append-only: insert and read only (the database blocks updates and deletes).

Used by services/audit_service.py.
"""

from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.db.models import AiSummary, AuditEvent, SummaryReview, VisitNote


def add(db: Session, event: AuditEvent) -> AuditEvent:
    db.add(event)
    db.flush()
    return event


def list_for_entity(db: Session, entity_type: str, entity_id: int) -> list[AuditEvent]:
    return list(db.scalars(
        select(AuditEvent)
        .where(AuditEvent.entity_type == entity_type, AuditEvent.entity_id == entity_id)
        .order_by(AuditEvent.created_at, AuditEvent.event_id)
    ))


def list_for_visit(db: Session, visit_id: int) -> list[AuditEvent]:
    """The visit's full timeline: the visit itself, its notes, its AI drafts and their reviews."""
    note_ids = select(VisitNote.note_id).where(VisitNote.visit_id == visit_id)
    summary_ids = select(AiSummary.summary_id).where(AiSummary.visit_id == visit_id)
    review_ids = select(SummaryReview.review_id).where(SummaryReview.summary_id.in_(summary_ids))
    return list(db.scalars(
        select(AuditEvent)
        .where(or_(
            and_(AuditEvent.entity_type == "visit", AuditEvent.entity_id == visit_id),
            and_(AuditEvent.entity_type == "note", AuditEvent.entity_id.in_(note_ids)),
            and_(AuditEvent.entity_type == "summary", AuditEvent.entity_id.in_(summary_ids)),
            and_(AuditEvent.entity_type == "review", AuditEvent.entity_id.in_(review_ids)),
        ))
        .order_by(AuditEvent.created_at, AuditEvent.event_id)
    ))

# """
# repositories/audit_repo.py - SQL access for audit_events, owned by Rajnish Maurya.
# Append-only: insert and read only (the database blocks updates and deletes).

# Used by services/audit_service.py.
# """
# from sqlalchemy import select
# from sqlalchemy.orm import Session

# from app.db.models import AuditEvent


# def add(db: Session, event: AuditEvent) -> AuditEvent:
#     db.add(event)
#     db.flush()
#     return event


# def list_for_entity(db: Session, entity_type: str, entity_id: int) -> list[AuditEvent]:
#     return list(db.scalars(
#         select(AuditEvent)
#         .where(AuditEvent.entity_type == entity_type, AuditEvent.entity_id == entity_id)
#         .order_by(AuditEvent.created_at, AuditEvent.event_id)
#     ))