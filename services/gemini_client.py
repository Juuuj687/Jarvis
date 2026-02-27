"""
Cliente de Google Gemini API
"""
import google.genai as genai
from google.genai import types
from config.settings import GOOGLE_API_KEY, GOOGLE_MODEL, SYSTEM_PROMPT
import logging
import io
from PIL import Image

logger = logging.getLogger(__name__)


class GeminiClient:
    def __init__(self):
        if not GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY no está configurada")
        
        self.client = genai.Client(api_key=GOOGLE_API_KEY)
        self.model_name = GOOGLE_MODEL
        print(f"✅ Gemini inicializado: {self.model_name}")
    
    def chat_text(self, user_message: str, session_history: list = None) -> str:
        try:
            # Mensaje con system prompt incluido
            full_message = f"{SYSTEM_PROMPT}\n\n---\n\nUsuario: {user_message}"
            
            # Contents
            contents = []
            
            if session_history:
                for msg in session_history[-10:]:
                    role = "user" if msg["role"] == "user" else "model"
                    contents.append(types.Content(
                        role=role,
                        parts=[types.Part(text=msg["content"])]
                    ))
            
            contents.append(types.Content(
                role="user",
                parts=[types.Part(text=full_message)]
            ))
            
            # Enviar SIN config de system instruction
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents
            )
            
            return response.text
            
        except Exception as e:
            logger.error(f"Error Gemini: {e}")
            return f"❌ Error Gemini: {str(e)}"
    
    def chat_with_image(self, user_message: str, image_bytes: bytes) -> str:
        try:
            full_message = f"{SYSTEM_PROMPT}\n\n---\n\nUsuario: {user_message}"
            
            image = Image.open(io.BytesIO(image_bytes))
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=[full_message, image]
            )
            
            return response.text
            
        except Exception as e:
            logger.error(f"Error Vision: {e}")
            return f"❌ Error Vision: {str(e)}"


gemini_client = None

def get_gemini_client():
    global gemini_client
    if gemini_client is None:
        try:
            gemini_client = GeminiClient()
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
    return gemini_client
