"""
Analizador de Trading
"""
from .gemini_client import get_gemini_client
from .screenshot import capture_screen
from config.settings import SYSTEM_PROMPT


class TradingAnalyzer:
    def __init__(self):
        self.gemini = get_gemini_client()
    
    def analyze_hypothesis(self, hypothesis: str, with_screenshot: bool = False, history: list = None) -> str:
        """Analizar una hipótesis con o sin imagen"""
        try:
            if not self.gemini:
                return "❌ Error: Cliente Gemini no inicializado. Verifica tu API Key."

            if with_screenshot:
                screenshot_bytes = capture_screen()
                # La visión de Gemini todavía no soporta historial largo de la misma manera que texto,
                # así que pasamos solo el mensaje actual + imagen
                response = self.gemini.chat_with_image(hypothesis, screenshot_bytes)
            else:
                response = self.gemini.chat_text(hypothesis, session_history=history)
            
            return response
        except Exception as e:
            return f"❌ Error en análisis: {str(e)}"
    
    def quick_chat(self, message: str, history: list = None) -> str:
        """Chat rápido con QuantIA"""
        if not self.gemini:
            return "❌ Error: API Key no configurada."
        return self.gemini.chat_text(message, session_history=history)


trading_analyzer = None

def get_trading_analyzer():
    global trading_analyzer
    if trading_analyzer is None:
        trading_analyzer = TradingAnalyzer()
    return trading_analyzer
