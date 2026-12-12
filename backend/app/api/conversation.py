from fastapi import APIRouter

from ..agent.conversation import handle
from ..config import get_settings
from ..models.schemas import MessageRequest

router = APIRouter(prefix="/api/conversation", tags=["conversation"])


@router.post("/message")
def message(req: MessageRequest):
    return handle(req.session_id, req.text, req.language, get_settings())
