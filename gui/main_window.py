"""
Ventana Principal - CON VERIFICACIÓN MT5
"""
import customtkinter as ctk
from .styles import Theme
from .chat_panel import ChatPanel
from .input_panel import InputPanel
from .news_panel import NewsPanel
from .emotional_panel import EmotionalPanel
from .alerts_panel import AlertsPanel
from .logs_panel import LogsPanel, set_logs_panel, log_message
from .settings_panel import SettingsPanel
from core.mt5_connector import get_mt5_connector
from services.trading_analyzer import get_trading_analyzer
from services.mt5_service import get_mt5_status_simple
import threading


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("JARVIS v2.0 - Asistente de Trading")
        self.geometry("1600x900")
        self.configure(fg_color=Theme.BG_DARK)
        
        self.mt5 = get_mt5_connector()
        self.trading_analyzer = None
        self.mt5_checked = False
        
        self._setup_layout()
        self._init_services()
        
    def _setup_layout(self):
        self.grid_columnconfigure(0, weight=0, minsize=320)
        self.grid_columnconfigure(1, weight=1, minsize=400)
        self.grid_columnconfigure(2, weight=2)
        self.grid_rowconfigure(0, weight=1)
        
        # === COLUMNA 0: HERRAMIENTAS ===
        tools_col = ctk.CTkFrame(self, fg_color="transparent")
        tools_col.grid(row=0, column=0, sticky="nsew", padx=(15, 5), pady=15)
        
        # Estado MT5 (importante!)
        self.mt5_status_frame = ctk.CTkFrame(tools_col, fg_color=Theme.BG_MEDIUM, corner_radius=10)
        self.mt5_status_frame.pack(fill="x", pady=(0, 10))
        
        self.mt5_status_label = ctk.CTkLabel(
            self.mt5_status_frame,
            text="🔄 Verificando MT5...",
            font=Theme.small_font(),
            text_color=Theme.WARNING
        )
        self.mt5_status_label.pack(pady=(10, 5), padx=10)
        
        # Botón reconectar
        self.reconnect_btn = ctk.CTkButton(
            self.mt5_status_frame,
            text="🔗 Reconectar",
            width=100,
            height=25,
            fg_color=Theme.ACCENT,
            command=self._reconnect_mt5
        )
        self.reconnect_btn.pack(pady=(5, 10))
        
        # Settings / API Toggle
        self.settings_panel = SettingsPanel(tools_col)
        self.settings_panel.pack(fill="x", pady=(0, 10))

        # Paneles
        self.news_panel = NewsPanel(tools_col)
        self.news_panel.pack(fill="x", pady=(0, 10))
        
        self.alerts_panel = AlertsPanel(tools_col)
        self.alerts_panel.pack(fill="both", expand=True, pady=10)
        
        self.logs_panel = LogsPanel(tools_col)
        self.logs_panel.pack(fill="both", expand=True, pady=(10, 0))
        set_logs_panel(self.logs_panel)
        
        # === COLUMNA 1: HIPÓTESIS ===
        self.input_panel = InputPanel(
            self,
            on_analyze_callback=self._on_analyze
        )
        self.input_panel.grid(row=0, column=1, sticky="nsew", padx=5, pady=15)
        
        # === COLUMNA 2: CHAT ===
        self.chat_panel = ChatPanel(self)
        self.chat_panel.grid(row=0, column=2, sticky="nsew", padx=(5, 15), pady=15)
        
        # Centrar
        self.update_idletasks()
        x = (self.winfo_screenwidth() - self.winfo_width()) // 2
        y = (self.winfo_screenheight() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
        
    def _init_services(self):
        """Iniciar servicios"""
        # Verificar MT5 al inicio
        threading.Thread(target=self._check_mt5_initial, daemon=True).start()
        
    def _check_mt5_initial(self):
        """Verificar MT5 al iniciar"""
        self.after(0, self._update_mt5_status)
    
    def _update_mt5_status(self):
        """Actualizar estado de MT5"""
        status = get_mt5_status_simple()
        
        if "✅" in status:
            self.mt5_status_label.configure(text=status, text_color=Theme.SUCCESS)
            self.logs_panel.add_log("MT5 conectado", "success")
        else:
            self.mt5_status_label.configure(text=status + "\n⚠️ Abre MT5 para análisis completo", text_color=Theme.DANGER)
            self.logs_panel.add_log("MT5 desconectado", "error")
            
            # Avisar en chat
            self.chat_panel._add_message(
                "Sistema ⚠️",
                "MT5 está cerrado. Abre MetaTrader 5 para análisis con datos reales.",
                is_user=False,
                save=False
            )
        
        self.mt5_checked = True
        
        # Verificar cada 30 segundos
        self.after(30000, self._update_mt5_status)
    
    def _reconnect_mt5(self):
        """Reconectar a MT5"""
        self.mt5_status_label.configure(text="🔄 Reconectando...", text_color=Theme.WARNING)
        threading.Thread(target=self._do_reconnect, daemon=True).start()

    def _do_reconnect(self):
        """Hilo de reconexión"""
        from services.mt5_service import force_mt5_connect
        
        success, msg = force_mt5_connect()
        
        if success:
            self.after(0, lambda: self.mt5_status_label.configure(text=msg, text_color=Theme.SUCCESS))
            self.after(0, lambda: self.logs_panel.add_log("MT5 reconectado", "success"))
            self.after(0, lambda: self.chat_panel._add_message(
                "Sistema ✅",
                "MT5 conectado correctamente. Ya podés analizar.",
                is_user=False, save=False
            ))
        else:
            self.after(0, lambda: self.mt5_status_label.configure(
                text=msg + "\n⚠️ Abre MT5 e inicia sesión",
                text_color=Theme.DANGER
            ))
            self.after(0, lambda: self.logs_panel.add_log(f"MT5 error: {msg}", "error"))
        
    def _on_analyze(self, hypothesis: str, with_screenshot: bool = False):
        # Verificar MT5 antes de analizar
        if not self.mt5_checked:
            self._update_mt5_status()
        
        status = get_mt5_status_simple()
        
        if "❌" in status:
            self.chat_panel._add_message(
                "Sistema ⚠️",
                f"MT5 no disponible: {status}\n\nAbre MT5 e intenta de nuevo.",
                is_user=False,
                save=False
            )
            return
        
        if self.trading_analyzer is None:
            self.trading_analyzer = get_trading_analyzer()
            
        self.logs_panel.add_log(f"Iniciando análisis (screenshot: {with_screenshot})", "info")
        
        threading.Thread(
            target=self._analyze_process,
            args=(hypothesis, with_screenshot),
            daemon=True
        ).start()
        
    def _analyze_process(self, hypothesis: str, with_screenshot: bool):
        try:
            history = []
            if self.chat_panel.current_session_id:
                history = self.chat_panel.db.get_session_messages(self.chat_panel.current_session_id)
            
            prefix = "📸 [Con Gráfico]\n" if with_screenshot else ""
            self.after(0, lambda: self.chat_panel._add_message("Tú", f"{prefix}{hypothesis}", is_user=True))
            
            response = self.trading_analyzer.analyze_hypothesis(hypothesis, with_screenshot, history=history)
            
            self.after(0, lambda: self.chat_panel._add_message("QuantIA 📈", response, is_user=False))
            self.after(0, lambda: self.input_panel.set_status("✅ Análisis completo", "success"))
            self.after(0, lambda: self.logs_panel.add_log("Análisis completado", "success"))
            
        except Exception as e:
            self.after(0, lambda: self.chat_panel._add_message("Sistema", f"❌ Error: {str(e)}", is_user=False))
            self.after(0, lambda: self.input_panel.set_status("❌ Falló", "error"))
            self.after(0, lambda: self.logs_panel.add_log(f"Error: {str(e)}", "error"))
