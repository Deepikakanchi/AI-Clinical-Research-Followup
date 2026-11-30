"""Visit notes.  (US-15, US-16)

Workflow (v2): notes hold observations only; follow-up actions come from the AI
draft and the reviewer's decision. Once a reviewer has APPROVED a summary for the
visit, the record is final and no more notes can be added (409). After a REJECTED
decision, the coordinator can add a new note and request a new draft.
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.auth import COORDINATOR, CurrentUser, get_current_user, require_role
from app.core.errors import ConflictError, NotFoundError
from app.db.session import get_db
from app.repositories import visit_repo
from app.schemas.note import NoteCreate, NoteOut
from app.services import visit_service

router = APIRouter(prefix="/api/visits/{visit_id}/notes", tags=["Visit notes"])

APPROVED_LOCK_MESSAGE = "This visit has a reviewer-approved summary, so no more notes can be added."


@router.post("", response_model=NoteOut, status_code=status.HTTP_201_CREATED,
             responses={401: {}, 403: {}, 404: {}, 409: {"description": "Visit not COMPLETED, or summary already approved"}, 422: {}},
             summary="Add an observation note to a COMPLETED visit (append-only)")
def add_note(visit_id: int, data: NoteCreate, db: Session = Depends(get_db),
             user: CurrentUser = Depends(require_role(COORDINATOR))):
    # Ownership first (404 for other coordinators' visits), then the approval lock (409).
    if visit_repo.get_scoped(db, user, visit_id) is None:
        raise NotFoundError(f"No visit {visit_id} found")
    if visit_repo.has_approved_summary(db, visit_id):
        raise ConflictError(APPROVED_LOCK_MESSAGE)
    return visit_service.add_note(db, user, visit_id, data.observation_text, [])


@router.get("", response_model=list[NoteOut], responses={401: {}, 404: {}}, summary="Source notes, oldest first")
def list_notes(visit_id: int, db: Session = Depends(get_db), user: CurrentUser = Depends(get_current_user)):
    return visit_service.list_notes(db, user, visit_id)

# """Visit notes.  (US-15, US-16)

# Workflow (v2): notes hold observations only; follow-up actions come from the AI
# draft and the reviewer's decision.
# """
# from fastapi import APIRouter, Depends, status
# from sqlalchemy.orm import Session

# from app.core.auth import COORDINATOR, CurrentUser, get_current_user, require_role
# from app.db.session import get_db
# from app.schemas.note import NoteCreate, NoteOut
# from app.services import visit_service

# router = APIRouter(prefix="/api/visits/{visit_id}/notes", tags=["Visit notes"])


# @router.post("", response_model=NoteOut, status_code=status.HTTP_201_CREATED,
#              responses={401: {}, 403: {}, 404: {}, 409: {"description": "Visit not COMPLETED"}, 422: {}},
#              summary="Add an observation note to a COMPLETED visit (append-only)")
# def add_note(visit_id: int, data: NoteCreate, db: Session = Depends(get_db),
#              user: CurrentUser = Depends(require_role(COORDINATOR))):
#     return visit_service.add_note(db, user, visit_id, data.observation_text, [])


# @router.get("", response_model=list[NoteOut], responses={401: {}, 404: {}}, summary="Source notes, oldest first")
# def list_notes(visit_id: int, db: Session = Depends(get_db), user: CurrentUser = Depends(get_current_user)):
#     return visit_service.list_notes(db, user, visit_id)