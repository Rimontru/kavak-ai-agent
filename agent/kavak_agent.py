"""Main Kavak AI Agent orchestrator."""
import os
from typing import Dict, List, Optional, Any
from openai import OpenAI
from utils.logger import logger
from agent.prompts import SYSTEM_PROMPT, get_tools_description, format_vehicle_list
from agent.intent_classifier import classify_intent
from agent.tool_dispatcher import ToolDispatcher
from agent.verifier import ResponseVerifier
from agent.context import get_context_manager


class KavakAgent:
    """Main agent orchestrator for Kavak commercial bot."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        """
        Initialize Kavak agent.
        
        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: OpenAI model to use
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key is required")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.tool_dispatcher = ToolDispatcher()
        self.verifier = ResponseVerifier()
        self.context_manager = get_context_manager()
        self.tools_description = get_tools_description()
    
    def process_message(
        self,
        user_message: str,
        user_id: str,
        conversation_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process a user message and generate a response.
        
        Args:
            user_message: User's message
            user_id: User identifier
            conversation_id: Optional conversation ID (uses user_id if not provided)
            
        Returns:
            Dictionary with response and metadata
        """
        try:
            # Get or create context
            context_id = conversation_id or user_id
            context = self.context_manager.get_context(context_id)
            
            # Add user message to context
            context.add_message("user", user_message)
            
            # Classify intent
            intent = classify_intent(user_message)
            logger.info(f"Classified intent: {intent} for user {user_id}")
            
            # Get conversation history
            history = context.get_history(include_system=False)
            
            # Prepare messages for OpenAI
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT}
            ] + history
            
            # Call OpenAI with function calling
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=self.tools_description,
                tool_choice="auto",
                temperature=0.7
            )
            
            assistant_message = response.choices[0].message
            tools_used = []
            vehicles_found = None
            
            # Handle tool calls
            if assistant_message.tool_calls:
                for tool_call in assistant_message.tool_calls:
                    tool_name = tool_call.function.name
                    import json
                    tool_args = json.loads(tool_call.function.arguments)  # Parse JSON arguments safely
                    
                    logger.info(f"Calling tool: {tool_name} with args: {tool_args}")
                    
                    # Execute tool
                    tool_result = self.tool_dispatcher.execute_tool(tool_name, **tool_args)
                    
                    tools_used.append({
                        "name": tool_name,
                        "args": tool_args,
                        "result": tool_result
                    })
                    
                    # Store vehicles if search_catalog was used
                    if tool_name == "search_catalog" and tool_result.get("success"):
                        vehicles_found = tool_result.get("vehicles", [])
                    
                    # Add tool result to messages
                    messages.append({
                        "role": "assistant",
                        "content": None,
                        "tool_calls": [
                            {
                                "id": tool_call.id,
                                "type": "function",
                                "function": {
                                    "name": tool_name,
                                    "arguments": tool_call.function.arguments
                                }
                            }
                        ]
                    })
                    
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": self._format_tool_result(tool_name, tool_result)
                    })
                
                # Get final response after tool calls
                final_response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.7
                )
                
                assistant_message = final_response.choices[0].message
            
            # Extract response text
            response_text = assistant_message.content or ""
            
            # Verify response
            verification = self.verifier.verify_response(
                response_text,
                tools_used,
                vehicles_found
            )
            
            # If verification failed, regenerate response
            if not verification["valid"]:
                logger.warning(f"Response verification failed: {verification['issues']}")
                # Add verification feedback to messages
                messages.append({
                    "role": "assistant",
                    "content": response_text
                })
                messages.append({
                    "role": "user",
                    "content": (
                        f"La respuesta anterior tenía problemas: {', '.join(verification['issues'])}. "
                        "Por favor corrige la respuesta usando solo la información de las herramientas."
                    )
                })
                
                # Regenerate
                final_response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.7
                )
                response_text = final_response.choices[0].message.content or ""
            
            # Add assistant response to context
            context.add_message(
                "assistant",
                response_text,
                metadata={
                    "intent": intent,
                    "tools_used": [t["name"] for t in tools_used],
                    "verification": verification
                }
            )
            
            return {
                "response": response_text,
                "intent": intent,
                "tools_used": tools_used,
                "verification": verification,
                "conversation_id": context_id
            }
        
        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
            return {
                "response": (
                    "Lo siento, ocurrió un error al procesar tu mensaje. "
                    "Por favor intenta de nuevo o contacta con soporte."
                ),
                "error": str(e),
                "intent": "error"
            }
    
    def _format_tool_result(self, tool_name: str, tool_result: Dict) -> str:
        """
        Format tool result for OpenAI.
        
        Args:
            tool_name: Name of the tool
            tool_result: Tool execution result
            
        Returns:
            Formatted string
        """
        import json
        
        if not tool_result.get("success"):
            return json.dumps({
                "error": tool_result.get("error", "Unknown error"),
                "success": False
            })
        
        if tool_name == "search_catalog":
            vehicles = tool_result.get("vehicles", [])
            return format_vehicle_list(vehicles)
        
        elif tool_name == "financing_tool":
            financing = tool_result.get("financing", {})
            return json.dumps({
                "monthly_payment": financing.get("monthly_payment"),
                "total_paid": financing.get("total_paid"),
                "interest_paid": financing.get("interest_paid"),
                "financed_amount": financing.get("financed_amount"),
                "years": financing.get("years"),
                "months": financing.get("months")
            })
        
        elif tool_name == "kavak_kb":
            return tool_result.get("content", "")
        
        elif tool_name == "fuzzy_fix":
            suggestions = tool_result.get("suggestions", {})
            return json.dumps(suggestions)
        
        return json.dumps(tool_result)

