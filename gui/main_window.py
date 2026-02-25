"""
Ventana Principal de JARVIS Pro
"""
import customtkinter as ctk
from .styles import Theme
from .chat_panel import ChatPanel
from .input_panel import InputPanel
from .news_panel import NewsPanel
from .emotional_panel import EmotionalPanel
from .alerts_panel import AlertsPanel
from core.mt5_connector import get_mt5_connector
from services.trading_analyzer import get_trading_analyzer
import threading


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("JARVIS v2.0 - Asistente de Trading Profesional")
        self.geometry("1600x900")
        self.configure(fg_color=Theme.BG_DARK)
        
        self.mt5 = get_mt5_connector()
        self.trading_analyzer = None
        
        self._setup_layout()
        self._init_services()
        
    def _setup_layout(self):
        # Grid: 3 columnas, 1 fila
        # Col 0: Herramientas (News, Emotional, Alerts) - 350px
        # Col 1: Hipótesis (Input) - 500px
        # Col 2: Chat (Brain) - flexible
        
        self.grid_columnconfigure(0, weight=0, minsize=350)
        self.grid_columnconfigure(1, weight=1, minsize=450)
        self.grid_columnconfigure(2, weight=2)
        self.grid_rowconfigure(0, weight=1)
        
        # --- COLUMNA 0: HERRAMIENTAS ---
        tools_col = ctk.CTkFrame(self, fg_color="transparent")
        tools_col.grid(row=0, column=0, sticky="nsew", padx=(15, 5), pady=15)
        
        self.news_panel = NewsPanel(tools_col)
        self.news_panel.pack(fill="x", pady=(0, 10))
        
        self.emotional_panel = EmotionalPanel(tools_col)
        self.emotional_panel.pack(fill="x", pady=10)
        
        self.alerts_panel = AlertsPanel(tools_col)
        self.alerts_panel.pack(fill="both", expand=True, pady=(10, 0))
        
        # --- COLUMNA 1: HIPÓTESIS ---
        self.input_panel = InputPanel(
            self,
            on_analyze_callback=self._on_analyze
        )
        self.input_panel.grid(row=0, column=1, sticky="nsew", padx=5, pady=15)
        
        # --- COLUMNA 2: CHAT ---
        self.chat_panel = ChatPanel(self)
        self.chat_panel.grid(row=0, column=2, sticky="nsew", padx=(5, 15), pady=15)
        
        # Centrar
        self.update_idletasks()
        x = (self.winfo_screenwidth() - self.winfo_width()) // 2
        y = (self.winfo_screenheight() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
        
    def _init_services(self):
        """Conexión inicial con MT5"""
        threading.Thread(target=self._mt5_connect, daemon=True).start()
    
    def _mt5_connect(self):
        success, message = self.mt5.connect()
        # Podrías mostrar un toast o aviso en la UI si falla
        print(f"MT5: {message}")
        
    def _on_analyze(self, hypothesis: str, with_screenshot: bool = False):
        if self.trading_analyzer is None:
            self.trading_analyzer = get_trading_analyzer()
            
        # Ejecutar en hilo diferente para no congelar la UI
        threading.Thread(
            target=self._analyze_process,
            args=(hypothesis, with_screenshot),
            daemon=True
        ).start()
        
    def _analyze_process(self, hypothesis: str, with_screenshot: bool):
        try:
            # Obtener historial de chat para contexto
            history = []
            if self.chat_panel.current_session_id:
                history = self.chat_panel.db.get_session_messages(self.chat_panel.current_session_id)
            
            # Avisar al chat que estamos analizando
            prefix = "📸 [Analizando Gráfico...]\n" if with_screenshot else ""
            self.after(0, lambda: self.chat_panel._add_message("Tú", f"{prefix}{hypothesis}", is_user=True))
            
            # Llamar al analizador
            response = self.trading_analyzer.analyze_hypothesis(hypothesis, with_screenshot, history=history)
            
            # Mostrar respuesta
            self.after(0, lambda: self.chat_panel._add_message("QuantIA 📈", response, is_user=False))
            self.after(0, lambda: self.input_panel.set_status("✅ Análisis completo", "success"))
            self.after(0, lambda: self.emotional_panel.refresh_stats())
            
        except Exception as e:
            self.after(0, lambda: self.chat_panel._add_message("Sistema", f"❌ Error: {str(e)}", is_user=False))
            self.after(0, lambda: self.input_panel.set_status("❌ Falló", "error"))
