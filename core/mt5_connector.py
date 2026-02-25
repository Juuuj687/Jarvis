"""
Conector para MetaTrader 5
"""
import MetaTrader5 as mt5
from typing import Optional, Dict, List, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class MT5Connector:
    """Conexión y operaciones con MT5"""
    
    def __init__(self):
        self.connected = False
        self._symbols_cache = {}
    
    def connect(self) -> Tuple[bool, str]:
        """Conectar a MT5"""
        try:
            if not mt5.initialize():
                error = f"Error iniciando MT5: {mt5.last_error()}"
                logger.error(error)
                return False, error
            
            self.connected = True
            logger.info("MT5 conectado exitosamente")
            return True, "Conectado a MT5"
            
        except Exception as e:
            error = f"Error conectando a MT5: {str(e)}"
            logger.error(error)
            return False, error
    
    def disconnect(self):
        """Desconectar de MT5"""
        if self.connected:
            mt5.shutdown()
            self.connected = False
            logger.info("MT5 desconectado")
    
    def is_connected(self) -> bool:
        """Verificar conexión"""
        if not self.connected:
            return False
        
        # Verificar que MT5 sigue respondiendo
        try:
            mt5.terminal_info()
            return True
        except:
            self.connected = False
            return False
    
    def get_account_info(self) -> Optional[Dict]:
        """Obtener información de la cuenta"""
        if not self.is_connected():
            return None
        
        info = mt5.account_info()
        if info is None:
            return None
        
        return {
            "balance": info.balance,
            "equity": info.equity,
            "margin": info.margin,
            "free_margin": info.margin_free,
            "profit": info.profit,
            "currency": info.currency,
            "leverage": info.leverage
        }
    
    def get_symbol_price(self, symbol: str) -> Optional[Dict]:
        """Obtener precio actual de un símbolo"""
        if not self.is_connected():
            return None
        
        try:
            tick = mt5.symbol_info_tick(symbol)
            if tick is None:
                return None
            
            return {
                "symbol": symbol,
                "bid": tick.bid,
                "ask": tick.ask,
                "spread": tick.ask - tick.bid,
                "time": datetime.fromtimestamp(tick.time)
            }
        except Exception as e:
            logger.error(f"Error obteniendo precio de {symbol}: {e}")
            return None
    
    def get_open_positions(self) -> List[Dict]:
        """Obtener posiciones abiertas"""
        if not self.is_connected():
            return []
        
        positions = mt5.positions_get()
        if positions is None:
            return []
        
        return [
            {
                "ticket": pos.ticket,
                "symbol": pos.symbol,
                "type": "buy" if pos.type == 0 else "sell",
                "volume": pos.volume,
                "open_price": pos.price_open,
                "current_price": pos.price_current,
                "sl": pos.sl,
                "tp": pos.tp,
                "profit": pos.profit,
                "comment": pos.comment,
                "open_time": datetime.fromtimestamp(pos.time)
            }
            for pos in positions
        ]
    
    def get_daily_stats(self) -> Dict:
        """Obtener estadísticas del día"""
        if not self.is_connected():
            return {"trades": 0, "pnl": 0.0}
        
        from datetime import datetime, timedelta
        
        # Obtener historial de hoy
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        tomorrow = today + timedelta(days=1)
        
        deals = mt5.history_deals_get(today, tomorrow)
        
        if deals is None:
            return {"trades": 0, "pnl": 0.0}
        
        trades = 0
        pnl = 0.0
        
        for deal in deals:
            if deal.entry == 1:  # Deal de salida
                trades += 1
                pnl += deal.profit
        
        return {
            "trades": trades,
            "pnl": pnl
        }
    
    def check_alert(self, symbol: str, price_level: float, direction: str) -> bool:
        """Verificar si se activó una alerta"""
        price = self.get_symbol_price(symbol)
        if not price:
            return False
        
        if direction == "above":
            return price["bid"] >= price_level
        elif direction == "below":
            return price["ask"] <= price_level
        
        return False
    
    def get_symbols(self) -> List[str]:
        """Obtener lista de símbolos disponibles"""
        if not self.is_connected():
            return []
        
        symbols = mt5.symbols_get()
        if symbols is None:
            return []
        
        return [s.name for s in symbols if s.visible]


# Instancia global
mt5_connector = None

def get_mt5_connector() -> MT5Connector:
    """Obtener instancia del conector MT5"""
    global mt5_connector
    if mt5_connector is None:
        mt5_connector = MT5Connector()
    return mt5_connector
