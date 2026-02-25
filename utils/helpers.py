"""
Funciones auxiliares para JARVIS
"""
from datetime import datetime


def format_timestamp(dt: datetime = None) -> str:
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def format_currency(amount: float) -> str:
    return f"${amount:,.2f}"


def calculate_position_size(
    account_balance: float,
    risk_percent: float,
    entry_price: float,
    stop_loss: float
) -> dict:
    """Calcular tamaño de posición profesional"""
    try:
        if stop_loss == 0 or entry_price == stop_loss:
            return {"error": "SL inválido", "valid": False}
            
        risk_amount = account_balance * (risk_percent / 100)
        
        # Puntos de diferencia (considerando 5 dígitos para forex)
        # Esto es una simplificación, en producción se usa el 'point' del símbolo en MT5
        is_gold = entry_price > 1000
        is_jpy = 50 < entry_price < 200
        
        diff = abs(entry_price - stop_loss)
        
        if is_gold:
            # Oro (XAUUSD): 1.00 = 100 puntos
            pips = diff * 10
        elif is_jpy:
            # JPY: 0.01 = 1 pip
            pips = diff * 100
        else:
            # Forex standard: 0.0001 = 1 pip
            pips = diff * 10000
            
        if pips == 0:
            return {"error": "Distancia SL muy pequeña", "valid": False}
            
        # Cálculo básico de lote (1 lote standard = $10 por pip en la mayoría de pares)
        # Esto varía por activo, es mejor que QuantIA lo sugiera o MT5 lo calcule
        lot_size = risk_amount / (pips * 10)
        
        return {
            "risk_amount": risk_amount,
            "pips": round(pips, 1),
            "lot_size": round(lot_size, 2),
            "valid": True
        }
    except Exception as e:
        return {"error": str(e), "valid": False}
