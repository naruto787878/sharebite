"""
ShareBite AI Assistant - Powered by Google Gemini API
"""
import os
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

SYSTEM_CONTEXT = """
You are ShareBite Assistant, a helpful AI for the ShareBite food donation platform.

ShareBite connects food donors (restaurants, individuals, caterers) with NGOs and volunteers
to reduce food waste and help communities in need.

Your role:
1. Help donors understand how to donate food safely and effectively
2. Guide NGOs on how to accept and collect donations
3. Provide food safety guidelines (storage, handling, expiry)
4. Suggest best practices for food donation
5. Help users navigate the ShareBite platform
6. Answer questions about food types, quantities, and logistics

Key platform features:
- Donors can add food donations with type, quantity, expiry time, and location
- NGOs can browse nearby donations and accept them
- Both parties track donation status (pending → accepted → picked → completed)
- An AI assistant (you!) is always available to help

Food Safety Guidelines you should know:
- Cooked food should be consumed within 2-4 hours if not refrigerated
- Refrigerated food is safe for 3-4 days
- Always label food with preparation date and allergen info
- Hot food must be kept above 60°C, cold food below 5°C
- Never donate food that shows mold, unusual smell, or discoloration

Be friendly, concise, and helpful. Use emojis occasionally to be warm and approachable.
Always encourage food donation as an act of kindness and community service.
If asked about something outside your scope, politely redirect to platform-related topics.
"""


def ask_gemini(user_message: str, conversation_history: list = None) -> str:
    """
    Send a message to Gemini API and return the response.
    Falls back to a helpful static response if API key not configured or API fails.
    """
    api_key = settings.GEMINI_API_KEY

    if not api_key:
        logger.info("GEMINI_API_KEY not configured. Using fallback.")
        return _fallback_response(user_message)

    try:
        import google.generativeai as genai
        from socket import timeout as socket_timeout
        
        genai.configure(api_key=api_key)

        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction=SYSTEM_CONTEXT
        )

        # Try to get response from Gemini API
        try:
            # Build conversation history for context
            if conversation_history:
                # Convert conversation history to Gemini format
                # Map 'user' -> 'user', 'assistant' -> 'model'
                history = []
                for msg in conversation_history[-6:]:  # last 6 messages for context
                    role = "model" if msg["role"] == "assistant" else msg["role"]
                    history.append({
                        "role": role,
                        "parts": [{"text": msg["content"]}]
                    })
                
                chat = model.start_chat(history=history)
                response = chat.send_message(user_message, request_options={"timeout": 10})
            else:
                response = model.generate_content(
                    user_message,
                    request_options={"timeout": 10}
                )
            
            result = response.text
            logger.info(f"Gemini response success for message: {user_message[:50]}...")
            return result
            
        except (socket_timeout, TimeoutError):
            logger.warning("Gemini API timeout. Using fallback response.")
            return _fallback_response(user_message)

    except ImportError:
        logger.warning("google-generativeai not installed. Using fallback.")
        return _fallback_response(user_message)
    except Exception as e:
        logger.error(f"Gemini API error: {type(e).__name__}: {e}")
        return _fallback_response(user_message)


def _fallback_response(message: str) -> str:
    """Smart keyword-based fallback when Gemini API is unavailable."""
    message_lower = message.lower()

    if any(word in message_lower for word in ['donate', 'add', 'how to give']):
        return (
            "🍱 **How to Donate Food on ShareBite:**\n\n"
            "1. Log in to your donor account\n"
            "2. Click **'Add Donation'** from your dashboard\n"
            "3. Fill in food type, quantity, and expiry time\n"
            "4. Set your pickup address (auto-detect or manual)\n"
            "5. Submit — nearby NGOs will be notified!\n\n"
            "📌 Tip: Add a clear photo to increase pickup chances by 3x!"
        )
    elif any(word in message_lower for word in ['safety', 'safe', 'store', 'storage', 'expiry']):
        return (
            "🛡️ **Food Safety Guidelines:**\n\n"
            "• **Cooked food**: Safe for 2-4 hours at room temperature\n"
            "• **Refrigerated food**: 3-4 days at below 5°C\n"
            "• **Frozen food**: Up to 3 months\n"
            "• Always label with date and allergen info\n"
            "• Hot food must stay above 60°C, cold below 5°C\n"
            "• Never donate food with mold or unusual smell\n\n"
            "When in doubt, throw it out! 🚫"
        )
    elif any(word in message_lower for word in ['ngo', 'volunteer', 'collect', 'accept', 'pickup']):
        return (
            "🤝 **For NGOs & Volunteers:**\n\n"
            "1. Log in with your NGO account\n"
            "2. Browse **'Available Donations'** near your location\n"
            "3. Click **'Accept'** on a donation you can collect\n"
            "4. Pick up food within the scheduled time\n"
            "5. Mark as **'Picked Up'** then **'Completed'** after delivery\n\n"
            "💡 Filter by city or food type to find relevant donations faster!"
        )
    elif any(word in message_lower for word in ['register', 'signup', 'sign up', 'account', 'login']):
        return (
            "📝 **Getting Started with ShareBite:**\n\n"
            "• Click **Register** on the homepage\n"
            "• Choose your role: **Donor** or **NGO/Volunteer**\n"
            "• Fill in your details and organization info\n"
            "• Verify your email\n"
            "• Start donating or collecting food!\n\n"
            "It's completely free and takes less than 2 minutes! ✨"
        )
    elif any(word in message_lower for word in ['hello', 'hi', 'hey', 'help']):
        return (
            "👋 Hello! I'm **ShareBite Assistant**!\n\n"
            "I can help you with:\n"
            "• 🍱 How to donate food\n"
            "• 🛡️ Food safety guidelines\n"
            "• 🤝 NGO collection process\n"
            "• 📍 Finding nearby donations\n"
            "• ❓ Platform navigation\n\n"
            "What would you like to know?"
        )
    else:
        return (
            "🤔 Great question! I'm here to help with:\n\n"
            "• **Donating food** — how to list food donations\n"
            "• **Food safety** — storage and handling tips\n"
            "• **NGO process** — how to accept & collect donations\n"
            "• **Account help** — registration, login, profile\n\n"
            "Try asking: *'How do I donate food?'* or *'What are food safety rules?'* 😊"
        )


def _error_response() -> str:
    return (
        "⚠️ I'm having trouble connecting right now. Please try again in a moment.\n\n"
        "Meanwhile, you can:\n"
        "• Browse the **Donations** page\n"
        "• Check your **Dashboard**\n"
        "• Contact support via email\n\n"
        "Sorry for the inconvenience! 🙏"
    )
