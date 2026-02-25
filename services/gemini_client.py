"""
Cliente de Gemini API
"""
from google import genai
from google.genai import types
from config.settings import GEMINI_API_KEY, GEMINI_MODEL, SYSTEM_PROMPT


class GeminiClient:
    def __init__(self):
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY no está configurada")
        
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.model = GEMINI_MODEL
        self.chat_sessions = {}  # Cache de chats por ID
    
    def chat_text(self, user_message: str, session_history: list = None) -> str:
        """Enviar mensaje de texto a Gemini con contexto"""
        try:
            tools = [types.Tool(google_search=types.GoogleSearch())]
            config = types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                tools=tools
            )
            
            # Formatear historial si existe
            contents = []
            if session_history:
                for msg in session_history:
                    role = "user" if msg["role"] == "user" else "model"
                    contents.append(types.Content(role=role, parts=[types.Part(text=msg["content"])]))
            
            # Agregar mensaje actual
            contents.append(types.Content(role="user", parts=[types.Part(text=user_message)]))
            
            response = self.client.models.generate_content(
                model=self.model,
                contents=contents,
                config=config
            )
            return response.text
            
        except Exception as e:
            return f"❌ Error Gemini: {str(e)}"
    
    def chat_with_image(self, user_message: str, image_bytes: bytes) -> str:
        """Enviar mensaje + imagen a Gemini"""
        try:
            tools = [types.Tool(google_search=types.GoogleSearch())]
            config = types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                tools=tools
            )
            
            image_part = types.Part(
                inline_data=types.Blob(
                    data=image_bytes,
                    mime_type="image/png"
                )
            )
            text_part = types.Part(text=user_message)
            
            response = self.client.models.generate_content(
                model=self.model,
                contents=[image_part, text_part],
                config=config
            )
            return response.text
            
        except Exception as e:
            return f"❌ Error Gemini (Vision): {str(e)}"


gemini_client = None

def get_gemini_client():
    global gemini_client
    if gemini_client is None:
        try:
            gemini_client = GeminiClient()
        except Exception as e:
            print(f"Error iniciando Gemini Client: {e}")
            return None
    return gemini_client
