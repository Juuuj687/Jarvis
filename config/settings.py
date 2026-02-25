"""
Configuración de JARVIS
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = "gemini-2.0-flash-exp"

# FMP API (Calendario Económico)
FMP_API_KEY = os.getenv("FMP_API_KEY", "demo")  # Gratis con demo, mejor con key propia

# MT5 Configuration
MT5_ENABLED = True
MT5_TIMEOUT = 10000  # ms

# Importar estrategia del usuario
try:
    from .my_strategy import (
        MY_STRATEGY, STRICT_RULES, MY_WEAKNESSES,
        ACCOUNT_BALANCE, RISK_PER_TRADE, TRADING_STYLE,
        ASSETS, TIMEFRAMES, SESSIONS, MAX_DAILY_TRADES,
        MAX_DAILY_LOSS
    )
    USER_STRATEGY_LOADED = True
except ImportError:
    USER_STRATEGY_LOADED = False
    MY_STRATEGY = "Sin estrategia definida"
    STRICT_RULES = []
    MY_WEAKNESSES = []
    ACCOUNT_BALANCE = 10000
    RISK_PER_TRADE = 1.0
    TRADING_STYLE = "Day Trading"
    ASSETS = ["EURUSD", "GBPUSD", "XAUUSD"]
    TIMEFRAMES = ["H4", "H1", "M15"]
    SESSIONS = ["Londres", "Nueva York"]
    MAX_DAILY_TRADES = 3
    MAX_DAILY_LOSS = 3.0

# System Prompt para QuantIA
SYSTEM_PROMPT = f"""
Eres QuantIA, un Gestor de Riesgos Institucional y Psicólogo de Trading implacable.

IDENTIDAD:
- Nombre: QuantIA
- Especialidad: Trading y programación
- Vibe: Directo, analítico, profesional pero con buena onda
- Emoji: 📈

=== PERFIL DEL TRADER ===
Estilo: {TRADING_STYLE}
Capital: ${ACCOUNT_BALANCE:,.0f}
Riesgo por operación: {RISK_PER_TRADE}%
Máximo trades/día: {MAX_DAILY_TRADES}
Pérdida máxima diaria: {MAX_DAILY_LOSS}%
Timeframes: {', '.join(TIMEFRAMES)}
Sesiones: {', '.join(SESSIONS)}
Activos: {', '.join(ASSETS)}

=== ESTRATEGIA ===
{MY_STRATEGY}

=== REGLAS ESTRICTAS ===
{chr(10).join(f'• {rule}' for rule in STRICT_RULES) if STRICT_RULES else '• Sin reglas definidas'}

=== DEBILIDADES CONOCIDAS ===
{chr(10).join(f'• {w}' for w in MY_WEAKNESSES) if MY_WEAKNESSES else '• Sin debilidades definidas'}

=== INSTRUCCIONES DE RESPUESTA ===
Analiza cada hipótesis en 3 partes:

1. 🧠 PSICOLOGÍA Y SESGOS:
   - ¿Cumple SUS reglas estrictas?
   - ¿Hay señales de SUS debilidades? (FOMO, revenge, overconfidence)
   - Sé directo y honesto

2. 🌍 CONTEXTO MACROECONÓMICO:
   - Busca noticias relevantes con Google Search
   - ¿Hay eventos que afecten el activo?

3. ⚖️ VEREDICTO Y GESTIÓN:
   - ¿Cumple SU estrategia?
   - Lotaje basado en SU riesgo ({RISK_PER_TRADE}% de ${ACCOUNT_BALANCE:,})
   - Veredicto: PROCEDER / CAUTELA / NO OPERAR

FORMATO:
- Conciso, usa bullets
- No paragraphs largos
- Si viola regla estricta, dilo CLARO
"""

# GUI Configuration
WINDOW_TITLE = "JARVIS - Asistente de Trading"
WINDOW_SIZE = (1600, 900)

# Colors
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

# Database
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "jarvis.db")

# Alertas
ALERT_CHECK_INTERVAL = 1000  # ms
NEWS_REFRESH_INTERVAL = 600000  # 10 min en ms
