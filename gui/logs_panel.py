"""
Panel de Logs y Errores
"""
import customtkinter as ctk
from .styles import Theme
from datetime import datetime


class LogsPanel(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(fg_color=Theme.BG_DARK)
        self._create_widgets()
    
    def _create_widgets(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(
            header,
            text="📋 Logs y Errores",
            font=Theme.subheader_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(side="left")
        
        self.clear_btn = ctk.CTkButton(
            header,
            text="🗑️",
            width=30,
            height=25,
            fg_color=Theme.DANGER,
            command=self._clear_logs
        )
        self.clear_btn.pack(side="right")
        
        # Área de logs
        self.logs_text = ctk.CTkTextbox(
            self,
            fg_color=Theme.BG_MEDIUM,
            font=ctk.CTkFont(size=10, family="Consolas"),
            text_color=Theme.TEXT_PRIMARY,
            wrap="word"
        )
        self.logs_text.pack(pady=10, padx=20, fill="both", expand=True)
        self.logs_text.configure(state="disabled")
        
        # Mensaje inicial
        self.add_log("Sistema iniciado", "success")
    
    def add_log(self, message: str, log_type: str = "info"):
        """Agregar log"""
        colors = {
            "info": Theme.TEXT_SECONDARY,
            "error": Theme.DANGER,
            "warning": Theme.WARNING,
            "success": Theme.SUCCESS
        }
        color = colors.get(log_type, Theme.TEXT_SECONDARY)
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        self.logs_text.configure(state="normal")
        self.logs_text.insert("end", f"[{timestamp}] [{log_type.upper()}] {message}\n")
        self.logs_text.see("end")
        self.logs_text.configure(state="disabled")
    
    def _clear_logs(self):
        self.logs_text.configure(state="normal")
        self.logs_text.delete("0.0", "end")
        self.logs_text.configure(state="disabled")
        self.add_log("Logs limpiados", "info")


# Variable global para acceder desde otros módulos
logs_panel = None

def set_logs_panel(panel):
    global logs_panel
    logs_panel = panel

def log_message(message: str, log_type: str = "info"):
    """Función helper para agregar logs desde cualquier parte"""
    if logs_panel:
        logs_panel.add_log(message, log_type)
