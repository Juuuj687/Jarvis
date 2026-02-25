"""
MI ESTRATEGIA DE TRADING
========================
Edita este archivo con tu estrategia personal.
QuantIA usará esta información para darte consejos personalizados.
"""

# ============================================
# INFORMACIÓN BÁSICA
# ============================================

ACCOUNT_BALANCE = 10000  # Tu capital actual (USD)
RISK_PER_TRADE = 1.0     # % de riesgo por operación
MAX_DAILY_LOSS = 3.0     # % máximo de pérdida diaria
MAX_DAILY_TRADES = 3     # Máximo operaciones por día

# ============================================
# ESTILO DE TRADING
# ============================================

TRADING_STYLE = "Day Trading"

TIMEFRAMES = ["H4", "H1", "M15"]

SESSIONS = ["Londres", "Nueva York"]

# ============================================
# ACTIVOS QUE OPERAS
# ============================================

ASSETS = [
    "EURUSD",
    "GBPUSD",
    "XAUUSD",
    "US30",
]

# ============================================
# TU ESTRATEGIA
# ============================================

MY_STRATEGY = """
ESTRUCTURA DE MERCADO:
1. Identifico tendencia principal en H4 (HH/HL alcista, LH/LL bajista)
2. Busco Order Blocks en H1 que coincidan con la tendencia
3. Espero a que el precio regrese al OB
4. Confirmación en M15 con estructura

REGLAS DE ENTRADA:
- Solo opero a favor de la tendencia H4
- El OB debe haber producido mínimo 50 pips
- Stop loss: 10-15 pips detrás del OB
- Take Profit: mínimo 1:2, ideal 1:3

SETUPS QUE BUSCO:
- Order Blocks institucionales
- Fair Value Gaps (FVG)
- Liquidity Grabs
- Break and Retest

SETUPS QUE EVITO:
- Operar contra tendencia H4
- Entrar en rangos sin dirección
- Operar durante noticias rojas
"""

# ============================================
# REGLAS ESTRICTAS
# ============================================

STRICT_RULES = [
    "Nunca operar sin stop loss",
    "No agregar a posiciones perdedoras",
    "Si pierdo 2 operaciones seguidas, paro por hoy",
    "No operar en los primeros 15 min de la sesión",
    "Cerrar todo antes de noticias de alto impacto",
    "No mover el stop loss en contra",
]

# ============================================
# DEBILIDADES A MONITOREAR
# ============================================

MY_WEAKNESSES = [
    "Muevo el stop loss cuando voy perdiendo",
    "Entro muy rápido sin confirmación",
    "FOMO cuando veo movimiento grande",
    "Overtrading después de ganar",
]

# ============================================
# HORARIOS (UTC)
# ============================================

TRADING_HOURS = {
    "start": "08:00",
    "end": "16:00",
    "avoid_news": True
}
