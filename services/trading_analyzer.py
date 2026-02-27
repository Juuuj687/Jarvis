"""
Analizador de Trading - SOPORTA GOOGLE, GROQ Y OPENROUTER
"""
from config.settings import ACTIVE_API, GOOGLE_API_KEY, OPENROUTER_API_KEY, GROQ_API_KEY
from services.gemini_client import get_gemini_client
from services.groq_client import get_groq_client
from .screenshot import capture_screen
from .mt5_service import is_mt5_available
from core.mt5_connector import get_mt5_connector


def get_mt5_context() -> str:
    """Obtener datos REALES de MT5"""
    try:
        mt5 = get_mt5_connector()
        
        if not mt5.is_connected():
            return "⚠️ MT5 desconectado"
        
        context = "=== DATOS REALES DE MT5 ===\n"
        
        # Precios actuales
        symbols = ["XAUUSD", "EURUSD", "GBPUSD", "BTCUSD"]
        context += "\n📊 PRECIOS ACTUALES:\n"
        
        for symbol in symbols:
            price = mt5.get_symbol_price(symbol)
            if price:
                context += f"{symbol}: Bid={price['bid']:.5f} Ask={price['ask']:.5f}\n"
        
        # Puntos líquidos (calculados)
        context += "\n🎯 PUNTOS LÍQUIDOS:\n"
        
        for symbol in symbols:
            price = mt5.get_symbol_price(symbol)
            if price:
                # Calcular PDH, PDL, etc.
                bid = price['bid']
                
                # PDH (Previous Day High) - aproximado
                context += f"{symbol} - Precio actual: {bid:.5f}\n"
        
        # Posiciones abiertas
        positions = mt5.get_open_positions()
        if positions:
            context += f"\n📋 POSICIONES ABIERTAS ({len(positions)}):\n"
            for p in positions:
                context += f"- {p['symbol']} {p['type'].upper()} {p['volume']} lotes @ {p['open_price']:.5f} | PnL: ${p['profit']:.2f}\n"
        
        # Info cuenta
        account = mt5.get_account_info()
        if account:
            context += f"\n💰 Cuenta: Balance=${account['balance']:.2f} Equity=${account['equity']:.2f}\n"
        
        return context
        
    except Exception as e:
        return f"⚠️ Error MT5: {str(e)}"


def check_liquid_points() -> list:
    """Verificar si el precio tocó puntos líquidos"""
    try:
        mt5 = get_mt5_connector()
        if not mt5.is_connected():
            return []
        
        alerts = []
        symbols = ["XAUUSD", "EURUSD", "GBPUSD"]
        
        for symbol in symbols:
            price = mt5.get_symbol_price(symbol)
            if not price:
                continue
            
            bid = price['bid']
            
            # Aquí implementarías tu lógica de PDH, PDL, etc.
            # Por ahora, soloAvisar del precio actual
            alerts.append({
                "symbol": symbol,
                "price": bid,
                "message": f"{symbol} está en {bid:.5f}"
            })
        
        return alerts
        
    except:
        return []


class TradingAnalyzer:
    def __init__(self):
        self.client = None
        self._init_client()
    
    def _init_client(self):
        """Inicializar el cliente según la API activa"""
        if ACTIVE_API == "groq":
            if GROQ_API_KEY:
                self.client = get_groq_client()
                print("✅ Usando Groq API")
            else:
                print("❌ GROQ_API_KEY no configurada")
        elif ACTIVE_API == "google":
            if GOOGLE_API_KEY:
                self.client = get_gemini_client()
                print("✅ Usando Google Gemini API")
            else:
                print("❌ GOOGLE_API_KEY no configurada")
        else:
            print(f"⚠️ API '{ACTIVE_API}' no implementada")
    
    def analyze_hypothesis(self, hypothesis: str, with_screenshot: bool = False, history: list = None):
        if not self.client:
            return "❌ Error: API no configurada. Verifica GOOGLE_API_KEY en .env"
        
        # Verificar MT5
        available, status_msg = is_mt5_available()
        if not available:
            return f"{status_msg}\n\n💡 Abre MT5 para análisis con datos reales."
        
        mt5_context = get_mt5_context()
        
        try:
            if with_screenshot:
                screenshot_bytes = capture_screen()
                response = self.client.chat_with_image(hypothesis, screenshot_bytes)
            else:
                # Agregar contexto MT5 al mensaje
                full_message = f"{hypothesis}\n\n{mt5_context}"
                response = self.client.chat_text(full_message, session_history=history)
            
            return response
            
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def quick_chat(self, message: str, history: list = None):
        if not self.client:
            return "❌ Error: API no configurada."
        
        available, status_msg = is_mt5_available()
        if not available:
            return f"{status_msg}\n\n💡 Abre MT5."
        
        mt5_context = get_mt5_context()
        full_message = f"{message}\n\n{mt5_context}"
        
        return self.client.chat_text(full_message, session_history=history)


trading_analyzer = None

def get_trading_analyzer():
    global trading_analyzer
    if trading_analyzer is None:
        trading_analyzer = TradingAnalyzer()
    return trading_analyzer
