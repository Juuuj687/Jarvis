"""
Configuración de JARVIS
"""
import os
from dotenv import load_dotenv

load_dotenv()

# === SELECCIÓN DE API ===
ACTIVE_API = os.getenv("ACTIVE_API", "groq")

# === GROQ API (nueva!) ===
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = "llama-3.1-8b-instant"  # Más rápido y económico

# === GOOGLE API ===
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
GOOGLE_MODEL = "gemini-2.0-flash"

# === OPENROUTER API ===
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL = "openrouter/free"

# === FMP API ===
FMP_API_KEY = os.getenv("FMP_API_KEY", "demo")

# === MT5 Configuration ===
MT5_ENABLED = True
MT5_TIMEOUT = 10000

# === IMPORTAR ESTRATEGIA ===
try:
    from .my_strategy import (
        MY_STRATEGY, STRICT_RULES, MY_WEAKNESSES,
        ACCOUNT_BALANCE, RISK_PER_TRADE, TRADING_STYLE,
        ASSETS, TIMEFRAMES, SESSIONS, MAX_DAILY_TRADES,
        MAX_DAILY_LOSS
    )
except ImportError:
    MY_STRATEGY = "Estrategia personalizada"
    STRICT_RULES = ["No operar sin SL", "Max 3 trades día", "Riesgo máximo 1%"]
    MY_WEAKNESSES = ["FOMO", "Revenge trading"]
    ACCOUNT_BALANCE = 10000
    RISK_PER_TRADE = 1.0
    TRADING_STYLE = "Day Trading"
    ASSETS = ["XAUUSD", "EURUSD", "GBPUSD"]
    TIMEFRAMES = ["H1", "H4", "M15"]
    SESSIONS = ["Londres", "Nueva York"]
    MAX_DAILY_TRADES = 3
    MAX_DAILY_LOSS = 3.0

# === SYSTEM PROMPT ===
SYSTEM_PROMPT = """
Eres QuantIA, asistente de TRADING MECÁNICO.

=== HORARIO DE OPERACIÓN ===
- Horario: 3AM a 12PM (hora Colombia)
- Mercados: Forex, Oro

=== ESTRATEGIA MECÁNICA ===
1. BUSCAR PUNTOS LÍQUIDOS:
   - PDH (Previous Day High)
   - PDL (Previous Day Low)
   - Tokyo High/Low
   - London High/Low
   - Swing de 1H

2. CONFIRMACIÓN EN M5:
   - CH (Change of Character) = Rotura de estructura
   - IFVG (Indemand Fair Value Gap) = GAP

3. ENTRADA:
   - Cuando precio toca punto líquido
   - Buscar confirmación en M5
   - Entrar en el 75% del retroceso

=== TU TRABAJO ===
1. Cuando el usuario pregunte sobre un activo, USÁ los PRECIOS REALES de MT5
2. No inventes precios - usa los datos que te doy
3. Analizá si el precio está cerca de niveles importantes
4. Respondé SI o NO a la pregunta de entrada
5. Da razones específicas

=== FORMATO DE RESPUESTA ===

🔍 ANÁLISIS REAL:

• Precio actual: [del MT5]
• Punto líquido: [¿tocó?]
• Confirmación M5: [¿sí/no?]

🧠 VERIFICACIÓN:

• ¿Se cumplen las condiciones de la estrategia?
• ¿Hay confirmación?

💰 DECISIÓN:

• Entry: precio
• SL: precio
• TP: precio
• Tamaño: lotes

🎯 RESPUESTA: SÍ ENTRAR / NO ENTRAR

"""

# === COLORES ===
COLORS = {
    "bg_dark": "#0d1117",
    "bg_medium": "#161b22",
    "bg_light": "#21262d",
    "accent": "#238636",
    "accent_secondary": "#1f6feb",
    "text_primary": "#e6edf3",
    "text_secondary": "#8b949e",
    "success": "#3fb950",
    "warning": "#d29922",
    "danger": "#f85149",
    "info": "#58a6ff",
    "border": "#30363d"
}

# === RUTAS ===
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "jarvis.db")

# === INTERVALOS ===
NEWS_REFRESH_INTERVAL = 600000  # 10 minutos
ALERT_CHECK_INTERVAL = 1000  # 1 segundo

# === WINDOW ===
WINDOW_TITLE = "JARVIS - Asistente de Trading"
WINDOW_SIZE = (1600, 900)
