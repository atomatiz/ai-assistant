from typing import List, Optional

from pydantic import BaseModel

from .message import Message


class Context(BaseModel):
    id: str
    messages: List[Message]
    current_model: Optional[str] = None
