"""
Panel de Alertas de Precio
"""
import customtkinter as ctk
from .styles import Theme
from core.database import Database
from core.mt5_connector import get_mt5_connector
from config.settings import DB_PATH, ALERT_CHECK_INTERVAL
import threading


class AlertsPanel(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(fg_color=Theme.BG_MEDIUM, corner_radius=10, border_color=Theme.BORDER, border_width=1)
        
        self.db = Database(DB_PATH)
        self.mt5 = get_mt5_connector()
        self._create_widgets()
        self.refresh_alerts()
        self._start_monitor()
    
    def _create_widgets(self):
        # Título
        ctk.CTkLabel(
            self,
            text="🔔 Alertas de Precio",
            font=Theme.subheader_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(pady=10, padx=15, anchor="w")
        
        # Input para nueva alerta
        input_frame = ctk.CTkFrame(self, fg_color=Theme.BG_DARK, corner_radius=5)
        input_frame.pack(fill="x", padx=10, pady=5)
        
        self.symbol_entry = ctk.CTkEntry(input_frame, placeholder_text="Símbolo (XAUUSD)", width=100, font=Theme.small_font())
        self.symbol_entry.grid(row=0, column=0, padx=5, pady=5)
        
        self.price_entry = ctk.CTkEntry(input_frame, placeholder_text="Precio", width=80, font=Theme.small_font())
        self.price_entry.grid(row=0, column=1, padx=5, pady=5)
        
        self.dir_var = ctk.StringVar(value="above")
        self.dir_menu = ctk.CTkOptionMenu(
            input_frame, 
            values=["above", "below"], 
            variable=self.dir_var,
            width=80,
            font=Theme.small_font()
        )
        self.dir_menu.grid(row=0, column=2, padx=5, pady=5)
        
        self.add_btn = ctk.CTkButton(
            self, 
            text="+ Agregar Alerta", 
            fg_color=Theme.ACCENT, 
            hover_color=Theme.SUCCESS,
            height=30,
            command=self.add_alert
        )
        self.add_btn.pack(fill="x", padx=10, pady=5)
        
        # Lista de alertas
        self.alerts_list = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            height=150
        )
        self.alerts_list.pack(fill="both", expand=True, padx=5, pady=5)
    
    def add_alert(self):
        symbol = self.symbol_entry.get().upper().strip()
        price = self.price_entry.get().strip()
        direction = self.dir_var.get()
        
        if not symbol or not price:
            return
            
        try:
            price_float = float(price)
            self.db.add_alert(symbol, price_float, direction)
            self.symbol_entry.delete(0, "end")
            self.price_entry.delete(0, "end")
            self.refresh_alerts()
        except ValueError:
            pass
    
    def refresh_alerts(self):
        # Limpiar
        for child in self.alerts_list.winfo_children():
            child.destroy()
            
        alerts = self.db.get_active_alerts()
        for alert in alerts:
            row = ctk.CTkFrame(self.alerts_list, fg_color=Theme.BG_DARK, pady=2)
            row.pack(fill="x", pady=2)
            
            icon = "🔼" if alert["direction"] == "above" else "🔽"
            text = f"{alert['symbol']} {icon} {alert['price_level']}"
            
            ctk.CTkLabel(row, text=text, font=Theme.small_font()).pack(side="left", padx=10)
            
            btn = ctk.CTkButton(
                row, text="❌", width=25, height=25, 
                fg_color="transparent", text_color=Theme.DANGER,
                command=lambda id=alert["id"]: self.delete_alert(id)
            )
            btn.pack(side="right", padx=5)
            
    def delete_alert(self, alert_id):
        self.db.delete_alert(alert_id)
        self.refresh_alerts()
        
    def _start_monitor(self):
        """Ciclo de monitoreo de alertas"""
        def check():
            if self.mt5.is_connected():
                active_alerts = self.db.get_active_alerts()
                for alert in active_alerts:
                    if self.mt5.check_alert(alert["symbol"], alert["price_level"], alert["direction"]):
                        # ¡ALERTA DISPARADA!
                        self._handle_trigger(alert)
                        
            self.after(ALERT_CHECK_INTERVAL, check)
            
        check()
        
    def _handle_trigger(self, alert):
        self.db.trigger_alert(alert["id"])
        self.after(0, self.refresh_alerts)
        
        # Notificar visualmente (puedes añadir sonido aquí)
        print(f"🚨 ALERTA DISPARADA: {alert['symbol']} en {alert['price_level']}")
        # Aquí podrías integrarlo con el chat para que QuantIA comente la alerta
