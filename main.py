#!/usr/bin/env python3
"""
JARVIS v2.0 - Asistente de Trading
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    print("🚀 JARVIS iniciándose...")
    print("="*50)
    
    # Verificar API
    from config.settings import GOOGLE_API_KEY, OPENROUTER_API_KEY, ACTIVE_API
    
    if ACTIVE_API == "google":
        if not GOOGLE_API_KEY:
            print("⚠️ ERROR: GOOGLE_API_KEY no configurada")
            print("   Ve a: https://aistudio.google.com/app/apikey")
            print("   Y agrega tu key en el archivo .env")
        else:
            print("✅ Google API configurada")
    
    # Verificar MT5
    try:
        from services.mt5_service import get_mt5_status_simple
        status = get_mt5_status_simple()
        print(f"MT5: {status}")
    except Exception as e:
        print(f"⚠️ MT5: {e}")
    
    print("="*50)
    print("💡 La app se abrirá en una ventana")
    print("="*50 + "\n")
    
    # Ocultar terminal raíz
    import tkinter as tk
    tk.Tk().withdraw()
    
    # Lanzar GUI
    try:
        from gui.main_window import MainWindow
        app = MainWindow()
        app.mainloop()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        input("Presiona Enter para salir...")


if __name__ == "__main__":
    main()
