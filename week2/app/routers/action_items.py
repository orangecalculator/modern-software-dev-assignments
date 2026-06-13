from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel

from fastapi import APIRouter, HTTPException

from .. import db
from ..services.extract import extract_action_items, extract_action_items_llm


router = APIRouter(prefix="/action-items", tags=["action-items"])

class ExtractRequest(BaseModel):
    text: str
    save_note: bool = False

class ActionItem(BaseModel):
    id: int
    text: str

class ExtractResponse(BaseModel):
    note_id: Optional[int] = None
    items: List[ActionItem]

class ActionItemRow(BaseModel):
    id: int
    note_id: Optional[int]
    text: str
    done: bool
    created_at: str

class MarkDoneRequest(BaseModel):
    done: bool = True

class MarkDoneResponse(BaseModel):
    id: int
    done: bool

@router.post("/extract", response_model=ExtractResponse)
def extract(payload: ExtractRequest) -> ExtractResponse:
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="text is required")

    note_id: Optional[int] = None
    if payload.save_note:
        note_id = db.insert_note(text)

    items = extract_action_items(text)
    ids = db.insert_action_items(items, note_id=note_id)
    return ExtractResponse(note_id=note_id, items=[ActionItem(id=i, text=t) for i, t in zip(ids, items)])


@router.post("/extract-llm", response_model=ExtractResponse)
def extract_llm(payload: ExtractRequest) -> ExtractResponse:
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="text is required")

    note_id: Optional[int] = None
    if payload.save_note:
        note_id = db.insert_note(text)

    items = extract_action_items_llm(text)
    ids = db.insert_action_items(items, note_id=note_id)
    return ExtractResponse(
        note_id=note_id, items=[ActionItem(id=i, text=t) for i, t in zip(ids, items)]
    )


@router.get("", response_model=List[ActionItemRow])
def list_all(note_id: Optional[int] = None) -> List[ActionItemRow]:
    rows = db.list_action_items(note_id=note_id)
    return [
        ActionItemRow(
            id=r["id"],
            note_id=r["note_id"],
            text=r["text"],
            done=bool(r["done"]),
            created_at=r["created_at"],
        )
        for r in rows
    ]


@router.post("/{action_item_id}/done", response_model=MarkDoneResponse)
def mark_done(action_item_id: int, payload: MarkDoneRequest) -> MarkDoneResponse:
    done = payload.done
    db.mark_action_item_done(action_item_id, done)
    return MarkDoneResponse(id=action_item_id, done=done)
