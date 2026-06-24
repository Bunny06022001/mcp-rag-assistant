from pydantic import BaseModel

class ChatRequest(BaseModel):
    session_id:str
    query: str

from pydantic import BaseModel


class RagRequest(BaseModel):
    query: str