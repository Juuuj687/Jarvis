#!/usr/bin/env python3
"""
JARVIS v2.0 - Asistente de Trading Profesional
"""
import sys
import os
import threading

# Asegurar que el directorio raíz está en el path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.main_window import MainWindow
from config.settings import GEMINI_API_KEY
from core.mt5_connector import get_mt5_connector


def check_environment():
    """Verificar requisitos mínimos"""
    if not GEMINI_API_KEY or "tu_api_key" in GEMINI_API_KEY:
        print("\n" + "="*50)
        print("❌ ERROR: GEMINI_API_KEY no detectada.")
        print("📝 Por favor, agrega tu API Key en el archivo JARVIS/.env")
        print("="*50 + "\n")
        return False
    return True


def main():
    print("\n" + "🚀" + " JARVIS v2.0 ".center(46, "=") + "🚀")
    print("Iniciando componentes profesionales...")
    
    if not check_environment():
        # A pesar del error de API, permitimos abrir la GUI para que el usuario pueda ver el error allí
        pass
    
    try:
        # 1. Instanciar Ventana Principal
        app = MainWindow()
        
        print("✅ GUI cargada")
        print("📈 Monitoreando señales y noticias...")
        print("💡 Escribe 'ayuda' en el chat para ver comandos\n")
        
        # 2. Ejecutar Loop Principal
        app.mainloop()
        
    except KeyboardInterrupt:
        print("\n👋 Cerrando JARVIS...")
    except Exception as e:
        print(f"\n❌ Error Crítico: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        # Asegurar desconexión de MT5
        mt5 = get_mt5_connector()
        mt5.disconnect()


if __name__ == "__main__":
    main()
