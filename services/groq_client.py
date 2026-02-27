"""
Cliente de Groq API
"""
import requests
from config.settings import GROQ_API_KEY, GROQ_MODEL, SYSTEM_PROMPT
import logging

logger = logging.getLogger(__name__)


class GroqClient:
    def __init__(self):
        if not GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY no está configurada")
        
        self.api_key = GROQ_API_KEY
        self.model = GROQ_MODEL
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        print(f"✅ Groq inicializado: {self.model}")
    
    def chat_text(self, user_message: str, session_history: list = None) -> str:
        try:
            # Construir mensajes
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            
            if session_history:
                for msg in session_history[-10:]:
                    role = "user" if msg["role"] == "user" else "assistant"
                    messages.append({"role": role, "content": msg["content"]})
            
            messages.append({"role": "user", "content": user_message})
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 2048
            }
            
            response = requests.post(self.api_url, headers=headers, json=data, timeout=60)
            
            if response.status_code != 200:
                return f"❌ Error Groq {response.status_code}: {response.text[:200]}"
            
            result = response.json()
            return result["choices"][0]["message"]["content"]
            
        except Exception as e:
            logger.error(f"Error Groq: {e}")
            return f"❌ Error Groq: {str(e)}"
    
    def chat_with_image(self, user_message: str, image_bytes: bytes) -> str:
        # Groq no soporta visión todavía
        return "❌ Groq no soporta imágenes aún. Usá texto."


groq_client = None

def get_groq_client():
    global groq_client
    if groq_client is None:
        try:
            groq_client = GroqClient()
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
    return groq_client
