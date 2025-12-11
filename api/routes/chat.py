"""Chat endpoint for direct API testing."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from agent.kavak_agent import KavakAgent
from utils.logger import logger


router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    """Chat request model."""
    message: str
    user_id: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response model."""
    response: str
    intent: str
    conversation_id: str
    tools_used: list = []


# Global agent instance (lazy initialization)
_agent: Optional[KavakAgent] = None


def get_agent() -> KavakAgent:
    """Get or create agent instance."""
    global _agent
    if _agent is None:
        _agent = KavakAgent()
    return _agent


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Process a chat message and return response.
    
    This endpoint is for direct API testing without WhatsApp.
    """
    try:
        agent = get_agent()
        result = agent.process_message(
            user_message=request.message,
            user_id=request.user_id,
            conversation_id=request.conversation_id
        )
        
        return ChatResponse(
            response=result["response"],
            intent=result.get("intent", "general"),
            conversation_id=result.get("conversation_id", request.user_id),
            tools_used=[tool["name"] for tool in result.get("tools_used", [])]
        )
    
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

