"""Twilio integration for WhatsApp messaging."""
import os
from twilio.rest import Client
from utils.logger import logger


# Global Twilio client (lazy initialization)
_twilio_client: Client = None


def get_twilio_client() -> Client:
    """Get or create Twilio client."""
    global _twilio_client
    if _twilio_client is None:
        account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        
        if not account_sid or not auth_token:
            raise ValueError("TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN must be set")
        
        _twilio_client = Client(account_sid, auth_token)
    
    return _twilio_client


def send_whatsapp_message(to: str, body: str) -> bool:
    """
    Send a WhatsApp message via Twilio.
    
    Args:
        to: Recipient phone number (with whatsapp: prefix)
        body: Message body
        
    Returns:
        True if successful, False otherwise
    """
    try:
        client = get_twilio_client()
        from_number = os.getenv("TWILIO_PHONE_NUMBER")
        
        if not from_number:
            logger.error("TWILIO_PHONE_NUMBER not configured")
            return False
        
        # Ensure whatsapp: prefix
        if not to.startswith("whatsapp:"):
            to = f"whatsapp:{to}"
        
        if not from_number.startswith("whatsapp:"):
            from_number = f"whatsapp:{from_number}"
        
        message = client.messages.create(
            body=body,
            from_=from_number,
            to=to
        )
        
        logger.info(f"Sent WhatsApp message: {message.sid}")
        return True
    
    except Exception as e:
        logger.error(f"Error sending WhatsApp message: {e}", exc_info=True)
        return False

