"""
Cliente de OpenRouter API
"""
import requests
import base64
from config.settings import OPENROUTER_API_KEY, OPENROUTER_MODEL, SYSTEM_PROMPT


class OpenRouterClient:
    def __init__(self):
        if not OPENROUTER_API_KEY:
            raise ValueError("OPENROUTER_API_KEY no está configurada")
        
        self.api_key = OPENROUTER_API_KEY
        self.model = OPENROUTER_MODEL
        self.api_url = "https://openrouter.ai/api/v1/chat/completions"
    
    def chat_text(self, user_message: str, session_history: list = None, mt5_context: str = None) -> str:
        """Enviar mensaje con contexto de MT5"""
        try:
            # Construir mensaje del sistema
            system_msg = SYSTEM_PROMPT
            
            # Agregar contexto de MT5 si existe
            if mt5_context:
                system_msg += f"\n\n=== DATOS REALES DEL MERCADO ===\n{mt5_context}"
            
            messages = [{"role": "system", "content": system_msg}]
            
            if session_history:
                for msg in session_history[-10:]:
                    role = "user" if msg["role"] == "user" else "assistant"
                    messages.append({"role": role, "content": msg["content"]})
            
            messages.append({"role": "user", "content": user_message})
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "HTTP-Referer": "https://jarvis.local",
                "X-OpenRouter-Title": "JARVIS Trading Bot"
            }
            
            data = {
                "model": self.model,
                "messages": messages
            }
            
            response = requests.post(self.api_url, headers=headers, json=data, timeout=120)
            
            if response.status_code != 200:
                return f"❌ Error {response.status_code}: {response.text[:200]}"
            
            result = response.json()
            return result["choices"][0]["message"]["content"]
            
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def chat_with_image(self, user_message: str, image_bytes: bytes, mt5_context: str = None) -> str:
        """Enviar mensaje + imagen + datos MT5"""
        try:
            image_b64 = base64.b64encode(image_bytes).decode('utf-8')
            
            # Mensaje del sistema con datos reales
            system_msg = SYSTEM_PROMPT
            if mt5_context:
                system_msg += f"\n\n=== DATOS REALES DEL MERCADO ===\n{mt5_context}"
            
            messages = [
                {"role": "system", "content": system_msg},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_message},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{image_b64}"}
                        }
                    ]
                }
            ]
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "HTTP-Referer": "https://jarvis.local",
                "X-OpenRouter-Title": "JARVIS Trading Bot"
            }
            
            data = {
                "model": self.model,
                "messages": messages
            }
            
            response = requests.post(self.api_url, headers=headers, json=data, timeout=120)
            
            if response.status_code != 200:
                return f"❌ Error Vision {response.status_code}: {response.text[:200]}"
            
            result = response.json()
            return result["choices"][0]["message"]["content"]
            
        except Exception as e:
            return f"❌ Error Vision: {str(e)}"


openrouter_client = None

def get_openrouter_client():
    global openrouter_client
    if openrouter_client is None:
        try:
            openrouter_client = OpenRouterClient()
        except Exception as e:
            print(f"Error: {e}")
            return None
    return openrouter_client
