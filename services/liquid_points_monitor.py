"""
Monitor de Puntos Líquidos
"""
from core.mt5_connector import get_mt5_connector
import time


class LiquidPointsMonitor:
    def __init__(self, callback):
        self.callback = callback
        self.running = False
        self.prices = {}
        
    def start(self):
        self.running = True
        # Verificar cada 30 segundos
        
    def check(self):
        try:
            mt5 = get_mt5_connector()
            if not mt5.is_connected():
                return
            
            symbols = ["XAUUSD", "EURUSD", "GBPUSD"]
            
            for symbol in symbols:
                price = mt5.get_symbol_price(symbol)
                if price:
                    old_price = self.prices.get(symbol)
                    new_price = price['bid']
                    
                    # Acá implementarías la lógica de PDH, PDL, etc.
                    # Por ejemplo: si el precio cruza PDH, alertar
                    
                    self.prices[symbol] = new_price
                    
        except:
            pass
