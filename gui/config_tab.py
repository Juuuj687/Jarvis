"""
Panel de Configuración con Tabs
"""
import customtkinter as ctk
from .styles import Theme
from config.settings import (
    ACTIVE_API, GOOGLE_API_KEY, OPENROUTER_API_KEY,
    ACCOUNT_BALANCE, RISK_PER_TRADE, TRADING_STYLE,
    ASSETS, TIMEFRAMES, SESSIONS, MAX_DAILY_TRADES, MAX_DAILY_LOSS,
    MY_STRATEGY, STRICT_RULES, MY_WEAKNESSES
)
import os


class ConfigTab(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(fg_color=Theme.BG_DARK)
        self._create_widgets()
    
    def _create_widgets(self):
        # Tabs internos
        self.inner_tabs = ctk.CTkTabview(self, fg_color=Theme.BG_DARK)
        self.inner_tabs.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Tab API
        self.tab_api = self.inner_tabs.add("🤖 API")
        self._create_api_tab()
        
        # Tab Estrategia
        self.tab_strategy = self.inner_tabs.add("📋 Estrategia")
        self._create_strategy_tab()
        
        # Tab Trading
        self.tab_trading = self.inner_tabs.add("💰 Trading")
        self._create_trading_tab()
    
    def _create_api_tab(self):
        """Configuración de API"""
        frame = ctk.CTkFrame(self.tab_api, fg_color=Theme.BG_MEDIUM, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            frame,
            text="⚙️ Configuración de API",
            font=Theme.subheader_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(pady=20, padx=20, anchor="w")
        
        # Estado actual
        ctk.CTkLabel(
            frame,
            text=f"API Activa: {ACTIVE_API.upper()}",
            font=Theme.normal_font(),
            text_color=Theme.ACCENT
        ).pack(pady=5, padx=20, anchor="w")
        
        # Google
        google_status = "✅ Configurada" if GOOGLE_API_KEY else "❌ No configurada"
        ctk.CTkLabel(
            frame,
            text=f"🔵 Google: {google_status}",
            font=Theme.normal_font(),
            text_color=Theme.TEXT_SECONDARY
        ).pack(pady=5, padx=20, anchor="w")
        
        # OpenRouter
        or_status = "✅ Configurada" if OPENROUTER_API_KEY else "❌ No configurada"
        ctk.CTkLabel(
            frame,
            text=f"🟠 OpenRouter: {or_status}",
            font=Theme.normal_font(),
            text_color=Theme.TEXT_SECONDARY
        ).pack(pady=5, padx=20, anchor="w")
        
        # Instrucciones
        ctk.CTkLabel(
            frame,
            text="📝 Para cambiar: editá el archivo .env",
            font=Theme.small_font(),
            text_color=Theme.TEXT_SECONDARY
        ).pack(pady=20, padx=20, anchor="w")
        
        ctk.CTkLabel(
            frame,
            text="ACTIVE_API=google  # o openrouter",
            font=ctk.CTkFont(family="Consolas", size=11),
            text_color=Theme.INFO
        ).pack(pady=2, padx=20, anchor="w")
    
    def _create_strategy_tab(self):
        """Configuración de Estrategia"""
        frame = ctk.CTkFrame(self.tab_strategy, fg_color=Theme.BG_MEDIUM, corner_radius=10)
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            frame,
            text="📋 Mi Estrategia",
            font=Theme.subheader_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(pady=20, padx=20, anchor="w")
        
        # Mostrar estrategia actual
        ctk.CTkLabel(
            frame,
            text="Estrategia:",
            font=Theme.normal_font(),
            text_color=Theme.TEXT_SECONDARY
        ).pack(pady=(10, 2), padx=20, anchor="w")
        
        strategy_text = ctk.CTkTextbox(frame, height=100, fg_color=Theme.BG_LIGHT)
        strategy_text.pack(pady=5, padx=20, fill="x")
        strategy_text.insert("0.0", MY_STRATEGY)
        strategy_text.configure(state="disabled")
        
        # Reglas
        ctk.CTkLabel(
            frame,
            text="Reglas:",
            font=Theme.normal_font(),
            text_color=Theme.TEXT_SECONDARY
        ).pack(pady=(10, 2), padx=20, anchor="w")
        
        rules = "\n".join(f"• {r}" for r in STRICT_RULES)
        rules_text = ctk.CTkTextbox(frame, height=80, fg_color=Theme.BG_LIGHT)
        rules_text.pack(pady=5, padx=20, fill="x")
        rules_text.insert("0.0", rules)
        rules_text.configure(state="disabled")
        
        ctk.CTkLabel(
            frame,
            text="📝 Editá config/my_strategy.py para cambiar",
            font=Theme.small_font(),
            text_color=Theme.WARNING
        ).pack(pady=20, padx=20, anchor="w")
    
    def _create_trading_tab(self):
        """Configuración de Trading"""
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
            f"📊 Riesgo por trade: {RISK_PER_TRADE}%",
            f"📈 Estilo: {TRADING_STYLE}",
            f"🎯 Activos: {', '.join(ASSETS)}",
            f"⏰ Timeframes: {', '.join(TIMEFRAMES)}",
            f"🌍 Sesiones: {', '.join(SESSIONS)}",
            f"📉 Max trades/día: {MAX_DAILY_TRADES}",
            f"🛡️ Max pérdida diaria: {MAX_DAILY_LOSS}%",
        ]
        
        for item in info:
            ctk.CTkLabel(
                frame,
                text=item,
                font=Theme.normal_font(),
                text_color=Theme.TEXT_SECONDARY
            ).pack(pady=3, padx=20, anchor="w")
        
        ctk.CTkLabel(
            frame,
            text="📝 Editá config/my_strategy.py para cambiar",
            font=Theme.small_font(),
            text_color=Theme.WARNING
        ).pack(pady=20, padx=20, anchor="w")
