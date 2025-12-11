"""Twilio webhook endpoint for WhatsApp."""
from fastapi import APIRouter, Request, HTTPException, Form
from twilio.request_validator import RequestValidator
import os
from typing import Optional
from agent.kavak_agent import KavakAgent
from integrations.twilio import send_whatsapp_message
from utils.logger import logger


router = APIRouter(prefix="/webhook", tags=["webhook"])


# Global agent instance (lazy initialization)
_agent: Optional[KavakAgent] = None


def get_agent() -> KavakAgent:
    """Get or create agent instance."""
    global _agent
    if _agent is None:
        _agent = KavakAgent()
    return _agent


@router.post("/twilio/whatsapp")
async def twilio_whatsapp_webhook(request: Request):
    """
    Handle incoming WhatsApp messages from Twilio.
    
    This endpoint receives POST requests from Twilio when a user sends a message.
    """
    try:
        # Get form data from Twilio
        form_data = await request.form()
        
        # Validate Twilio request (optional but recommended)
        twilio_auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        if twilio_auth_token:
            validator = RequestValidator(twilio_auth_token)
            url = str(request.url)
            signature = request.headers.get("X-Twilio-Signature", "")
            
            if not validator.validate(url, form_data, signature):
                logger.warning("Invalid Twilio signature")
                raise HTTPException(status_code=403, detail="Invalid signature")
        
        # Extract message data
        from_number = form_data.get("From", "")
        message_body = form_data.get("Body", "")
        message_sid = form_data.get("MessageSid", "")
        
        if not message_body:
            logger.warning("Empty message body received")
            return {"status": "ok", "message": "Empty message ignored"}
        
        # Extract user ID from phone number (remove whatsapp: prefix)
        user_id = from_number.replace("whatsapp:", "")
        
        logger.info(f"Received message from {user_id}: {message_body[:100]}")
        
        # Process message with agent
        agent = get_agent()
        result = agent.process_message(
            user_message=message_body,
            user_id=user_id,
            conversation_id=user_id
        )
        
        response_text = result["response"]
        
        # Send response via Twilio
        twilio_phone = os.getenv("TWILIO_PHONE_NUMBER")
        if not twilio_phone:
            logger.error("TWILIO_PHONE_NUMBER not configured")
            return {"status": "error", "message": "Twilio not configured"}
        
        # Send WhatsApp message
        send_whatsapp_message(
            to=from_number,
            body=response_text
        )
        
        logger.info(f"Sent response to {user_id}")
        
        # Return TwiML response (empty, as we're using async messaging)
        from fastapi.responses import Response
        return Response(
            content='<?xml version="1.0" encoding="UTF-8"?><Response></Response>',
            media_type="application/xml"
        )
    
    except Exception as e:
        logger.error(f"Error in webhook: {e}", exc_info=True)
        # Return empty response to avoid Twilio retries
        from fastapi.responses import Response
        return Response(
            content='<?xml version="1.0" encoding="UTF-8"?><Response></Response>',
            media_type="application/xml"
        )

