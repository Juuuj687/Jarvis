"""
Ventana Principal - 3 PANELES + TABS
"""
import customtkinter as ctk
from .styles import Theme
from .chat_panel import ChatPanel
from .input_panel import InputPanel
from .news_panel import NewsPanel
from .alerts_panel import AlertsPanel
from .logs_panel import LogsPanel, set_logs_panel
from core.mt5_connector import get_mt5_connector
from services.trading_analyzer import get_trading_analyzer
from services.mt5_service import get_mt5_status_simple
import threading
import os


class ConfigPanel(ctk.CTkFrame):
    """Panel de Configuración"""
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(fg_color=Theme.BG_DARK)
        self._create_widgets()
    
    def _create_widgets(self):
        # Tabs internos
        self.tabs = ctk.CTkTabview(self, fg_color=Theme.BG_DARK)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Tab API
        self.tab_api = self.tabs.add("🤖 API")
        self._create_api_tab()
        
        # Tab Estrategia
        self.tab_strategy = self.tabs.add("📋 Estrategia")
        self._create_strategy_tab()
        
        # Tab Trading
        self.tab_trading = self.tabs.add("💰 Trading")
        self._create_trading_tab()
    
    def _create_api_tab(self):
        frame = ctk.CTkFrame(self.tab_api, fg_color=Theme.BG_MEDIUM, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(
            frame,
            text="⚙️ Configuración de API",
            font=Theme.subheader_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(pady=20, padx=20, anchor="w")
        
        # Leer del .env
        env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env")
        google_key = ""
        or_key = ""
        groq_key = ""
        active = "groq"
        
        if os.path.exists(env_path):
            try:
                with open(env_path, "r", encoding="utf-8") as f:
                    for line in f:
                        if line.startswith("GOOGLE_API_KEY="):
                            google_key = line.split("=", 1)[1].strip()
                        elif line.startswith("OPENROUTER_API_KEY="):
                            or_key = line.split("=", 1)[1].strip()
                        elif line.startswith("GROQ_API_KEY="):
                            groq_key = line.split("=", 1)[1].strip()
                        elif line.startswith("ACTIVE_API="):
                            active = line.split("=", 1)[1].strip()
            except:
                pass
        
        ctk.CTkLabel(
            frame,
            text=f"API Activa: {active.upper()}",
            font=Theme.normal_font(),
            text_color=Theme.ACCENT
        ).pack(pady=5, padx=20, anchor="w")
        
        ctk.CTkLabel(
            frame,
            text=f"🔵 Google: {'✅' if google_key else '❌'}",
            font=Theme.normal_font(),
            text_color=Theme.TEXT_SECONDARY
        ).pack(pady=5, padx=20, anchor="w")
        
        ctk.CTkLabel(
            frame,
            text=f"🟠 Groq: {'✅' if groq_key else '❌'}",
            font=Theme.normal_font(),
            text_color=Theme.TEXT_SECONDARY
        ).pack(pady=5, padx=20, anchor="w")
        
        ctk.CTkLabel(
            frame,
            text=f"🟢 OpenRouter: {'✅' if or_key else '❌'}",
            font=Theme.normal_font(),
            text_color=Theme.TEXT_SECONDARY
        ).pack(pady=5, padx=20, anchor="w")
        
        ctk.CTkLabel(
            frame,
            text="📝 Editá .env para cambiar",
            font=Theme.small_font(),
            text_color=Theme.WARNING
        ).pack(pady=20, padx=20, anchor="w")
    
    def _create_strategy_tab(self):
        from config.settings import MY_STRATEGY, STRICT_RULES
        
        frame = ctk.CTkFrame(self.tab_strategy, fg_color=Theme.BG_MEDIUM, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            frame,
            text="📋 Mi Estrategia",
            font=Theme.subheader_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(pady=20, padx=20, anchor="w")
        
        ctk.CTkLabel(
            frame,
            text=MY_STRATEGY,
            font=Theme.normal_font(),
            text_color=Theme.TEXT_SECONDARY,
            wraplength=500,
            justify="left"
        ).pack(pady=10, padx=20, anchor="w")
        
        ctk.CTkLabel(
            frame,
            text="Reglas:",
            font=Theme.normal_font(),
            text_color=Theme.ACCENT
        ).pack(pady=(20, 5), padx=20, anchor="w")
        
        rules = "\n".join(f"• {r}" for r in STRICT_RULES)
        ctk.CTkLabel(
            frame,
            text=rules,
            font=Theme.normal_font(),
            text_color=Theme.TEXT_SECONDARY,
            justify="left"
        ).pack(pady=5, padx=20, anchor="w")
    
    def _create_trading_tab(self):
        from config.settings import (
            ACCOUNT_BALANCE, RISK_PER_TRADE, TRADING_STYLE,
            ASSETS, TIMEFRAMES, MAX_DAILY_TRADES, MAX_DAILY_LOSS
        )
        
        frame = ctk.CTkFrame(self.tab_trading, fg_color=Theme.BG_MEDIUM, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(
            frame,
            text="💰 Configuración de Trading",
            font=Theme.subheader_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(pady=20, padx=20, anchor="w")
        
        info = [
            f"💵 Balance: ${ACCOUNT_BALANCE:,.0f}",
            f"📊 Riesgo: {RISK_PER_TRADE}%",
            f"📈 Estilo: {TRADING_STYLE}",
            f"🎯 Activos: {', '.join(ASSETS)}",
            f"⏰ TF: {', '.join(TIMEFRAMES)}",
            f"📉 Max trades: {MAX_DAILY_TRADES}",
            f"🛡️ Max pérdida: {MAX_DAILY_LOSS}%",
        ]
        
        for item in info:
            ctk.CTkLabel(
                frame,
                text=item,
                font=Theme.normal_font(),
                text_color=Theme.TEXT_SECONDARY
            ).pack(pady=3, padx=20, anchor="w")


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("JARVIS v2.0")
        self.geometry("1600x900")
        self.configure(fg_color=Theme.BG_DARK)
        
        self.mt5 = get_mt5_connector()
        self.trading_analyzer = None
        self.mt5_checked = False
        
        self._setup_layout()
        self._init_services()
        
    def _setup_layout(self):
        # === TABS PRINCIPALES ===
        self.tabs = ctk.CTkTabview(self, fg_color=Theme.BG_DARK)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Tab Principal
        self.tab_main = self.tabs.add("🎯 Principal")
        
        # Tab Configuración
        self.tab_config = self.tabs.add("⚙️ Configuración")
        
        # === LAYOUT TAB PRINCIPAL ===
        self.tab_main.grid_columnconfigure(0, weight=1)
        self.tab_main.grid_columnconfigure(1, weight=1)
        self.tab_main.grid_columnconfigure(2, weight=1)
        self.tab_main.grid_rowconfigure(0, weight=1)
        
        # === PANEL 1: IZQUIERDA ===
        self.panel_izq = ctk.CTkFrame(self.tab_main, fg_color="transparent")
        self.panel_izq.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        
        ctk.CTkLabel(self.panel_izq, text="🛠️ HERRAMIENTAS", font=Theme.subheader_font(), text_color=Theme.TEXT_PRIMARY).pack(pady=(0, 10), anchor="w", padx=10)
        
        # MT5 Status
        self.mt5_status_frame = ctk.CTkFrame(self.panel_izq, fg_color=Theme.BG_MEDIUM, corner_radius=10)
        self.mt5_status_frame.pack(fill="x", pady=(0, 10))
        
        self.mt5_status_label = ctk.CTkLabel(self.mt5_status_frame, text="🔄 MT5...", font=Theme.small_font(), text_color=Theme.WARNING)
        self.mt5_status_label.pack(pady=10, padx=10)
        
        # News
        self.news_panel = NewsPanel(self.panel_izq)
        self.news_panel.pack(fill="both", expand=True, pady=(0, 10))
        
        # Alertas
        self.alerts_panel = AlertsPanel(self.panel_izq)
        self.alerts_panel.pack(fill="both", expand=True)
        
        # === PANEL 2: CENTRO ===
        self.panel_centro = ctk.CTkFrame(self.tab_main, fg_color="transparent")
        self.panel_centro.grid(row=0, column=1, sticky="nsew", padx=5, pady=10)
        
        ctk.CTkLabel(self.panel_centro, text="📊 NUEVA HIPÓTESIS", font=Theme.subheader_font(), text_color=Theme.TEXT_PRIMARY).pack(pady=(0, 10), anchor="w", padx=10)
        
        # Input
        self.input_panel = InputPanel(self.panel_centro, on_analyze_callback=self._on_analyze)
        self.input_panel.pack(fill="x", pady=(0, 10))
        
        # Logs
        ctk.CTkLabel(self.panel_centro, text="📋 LOGS", font=Theme.subheader_font(), text_color=Theme.TEXT_PRIMARY).pack(pady=(0, 10), anchor="w", padx=10)
        
        self.logs_panel = LogsPanel(self.panel_centro)
        self.logs_panel.pack(fill="both", expand=True)
        set_logs_panel(self.logs_panel)
        
        # === PANEL 3: DERECHA ===
        self.panel_der = ctk.CTkFrame(self.tab_main, fg_color="transparent")
        self.panel_der.grid(row=0, column=2, sticky="nsew", padx=(5, 10), pady=10)
        
        ctk.CTkLabel(self.panel_der, text="💬 QUANTIA GPT", font=Theme.subheader_font(), text_color=Theme.TEXT_PRIMARY).pack(pady=(0, 10), anchor="w", padx=10)
        
        # Chat
        self.chat_panel = ChatPanel(self.panel_der)
        self.chat_panel.pack(fill="both", expand=True)
        
        # === TAB CONFIGURACIÓN ===
        self.config_panel = ConfigPanel(self.tab_config)
        self.config_panel.pack(fill="both", expand=True)
        
    def _init_services(self):
        threading.Thread(target=self._check_mt5_initial, daemon=True).start()
        
    def _check_mt5_initial(self):
        self.after(0, self._update_mt5_status)
    
    def _update_mt5_status(self):
        try:
            status = get_mt5_status_simple()
            if "✅" in status:
                self.mt5_status_label.configure(text=status, text_color=Theme.SUCCESS)
            else:
                self.mt5_status_label.configure(text=status, text_color=Theme.DANGER)
        except:
            self.mt5_status_label.configure(text="❌ MT5 no disponible", text_color=Theme.DANGER)
        
        self.mt5_checked = True
        
    def _on_analyze(self, hypothesis: str, with_screenshot: bool = False):
        if self.trading_analyzer is None:
            self.trading_analyzer = get_trading_analyzer()
            
        self.logs_panel.add_log("Iniciando análisis...", "info")
        
        threading.Thread(target=self._analyze_process, args=(hypothesis, with_screenshot), daemon=True).start()
        
    def _analyze_process(self, hypothesis: str, with_screenshot: bool):
        try:
            history = []
            if hasattr(self.chat_panel, 'current_session_id'):
                history = self.chat_panel.db.get_session_messages(self.chat_panel.current_session_id)
            
            prefix = "📸 [Con Gráfico]\n" if with_screenshot else ""
            self.after(0, lambda: self.chat_panel._add_message("Tú", f"{prefix}{hypothesis}", is_user=True))
            
            response = self.trading_analyzer.analyze_hypothesis(hypothesis, with_screenshot, history=history)
            
            self.after(0, lambda: self.chat_panel._add_message("QuantIA 📈", response, is_user=False))
            self.after(0, lambda: self.input_panel.set_status("✅ Listo", "success"))
            self.after(0, lambda: self.logs_panel.add_log("Análisis completado", "success"))
            
        except Exception as e:
            self.after(0, lambda: self.chat_panel._add_message("Sistema", f"❌ Error: {str(e)}", is_user=False))
            self.after(0, lambda: self.logs_panel.add_log(f"Error: {str(e)}", "error"))
