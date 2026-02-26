"""
Servicio de MT5 - Verificar y reconectar
"""
from core.mt5_connector import get_mt5_connector
import time


def is_mt5_available() -> tuple:
    """
    Verificar si MT5 está disponible y conectado
    Returns: (disponible: bool, mensaje: str)
    """
    try:
        mt5 = get_mt5_connector()
        
        # Si no está conectado, intentar conectar
        if not mt5.connected:
            print("🔄 Intentando conectar a MT5...")
            success, msg = mt5.connect()
            if not success:
                return False, f"❌ MT5 desconectado: {msg}"
        
        # Verificar que responde
        if not mt5.is_connected():
            # Intentar reconectar
            print("🔄 Reconectando a MT5...")
            success, msg = mt5.connect()
            if not success:
                return False, f"❌ MT5 no responde: {msg}"
        
        # Obtener info de cuenta
        account = mt5.get_account_info()
        if not account:
            return False, "❌ MT5 abierto pero sin cuenta iniciada. Inicia sesión en MT5."
        
        return True, f"✅ MT5 conectado - Balance: ${account['balance']:.2f}"
        
    except Exception as e:
        return False, f"❌ Error: {str(e)}"


def get_mt5_status_simple() -> str:
    """Verificación simple para mostrar en UI"""
    available, message = is_mt5_available()
    return message


def force_mt5_connect() -> tuple:
    """Forzar conexión a MT5"""
    try:
        mt5 = get_mt5_connector()
        
        # Si ya conectado, verificar
        if mt5.connected and mt5.is_connected():
            account = mt5.get_account_info()
            if account:
                return True, f"✅ Ya conectado - Balance: ${account['balance']:.2f}"
        
        # Intentar conectar
        print("🔄 Conectando a MT5...")
        success, msg = mt5.connect()
        
        if success:
            account = mt5.get_account_info()
            if account:
                return True, f"✅ Conectado - Balance: ${account['balance']:.2f}"
        
        return False, msg
        
    except Exception as e:
        return False, str(e)
