"""
Panel de Input de Hipótesis
"""
import customtkinter as ctk
from .styles import Theme


class InputPanel(ctk.CTkFrame):
    def __init__(self, master, on_analyze_callback, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(fg_color=Theme.BG_DARK)
        self.on_analyze = on_analyze_callback
        self._create_widgets()
    
    def _create_widgets(self):
        # Header
        ctk.CTkLabel(
            self,
            text="📊 Nueva Hipótesis",
            font=Theme.header_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(pady=(15, 10), padx=20, anchor="w")
        
        # Container principal
        container = ctk.CTkFrame(self, fg_color=Theme.BG_MEDIUM, corner_radius=15, border_color=Theme.BORDER, border_width=1)
        container.pack(pady=10, padx=20, fill="both", expand=True)
        
        # Área de texto
        self.hypothesis_text = ctk.CTkTextbox(
            container,
            height=300,
            fg_color="transparent",
            font=Theme.normal_font(),
            text_color=Theme.TEXT_PRIMARY,
            undo=True
        )
        self.hypothesis_text.pack(pady=10, padx=15, fill="both", expand=True)
        self.hypothesis_text.insert("0.0", "Ej: Veo un Order Block en H1 del XAUUSD con FVG. La tendencia en H4 es alcista. ¿Crees que es buen momento para comprar?")
        
        # Botones de Acción
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(pady=15, padx=20, fill="x")
        
        # Botón solo texto
        self.text_btn = ctk.CTkButton(
            actions,
            text="Analizar Texto",
            height=45,
            fg_color=Theme.BG_LIGHT,
            hover_color=Theme.ACCENT_SECONDARY,
            command=self._on_text_click
        )
        self.text_btn.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        # Botón capturar
        self.capture_btn = ctk.CTkButton(
            actions,
            text="📸 Capturar y Analizar",
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=Theme.ACCENT,
            hover_color=Theme.SUCCESS,
            command=self._on_capture_click
        )
        self.capture_btn.pack(side="right", fill="x", expand=True, padx=(5, 0))
        
        # Barra de estado
        self.status_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.status_frame.pack(pady=(5, 15), padx=20, fill="x")
        
        self.status_dot = ctk.CTkLabel(self.status_frame, text="●", text_color=Theme.SUCCESS, font=ctk.CTkFont(size=16))
        self.status_dot.pack(side="left")
        
        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="Sistema Listo",
            font=Theme.small_font(),
            text_color=Theme.TEXT_SECONDARY
        )
        self.status_label.pack(side="left", padx=5)
    
    def _on_capture_click(self):
        text = self.hypothesis_text.get("0.0", "end-1c").strip()
        self.set_status("Capturando pantalla...", "info")
        self.on_analyze(text, with_screenshot=True)
    
    def _on_text_click(self):
        text = self.hypothesis_text.get("0.0", "end-1c").strip()
        self.set_status("Analizando...", "info")
        self.on_analyze(text, with_screenshot=False)
    
    def set_status(self, message: str, status_type: str = "info"):
        colors = {
            "success": Theme.SUCCESS, 
            "warning": Theme.WARNING, 
            "error": Theme.DANGER, 
            "info": Theme.INFO
        }
        color = colors.get(status_type, Theme.TEXT_PRIMARY)
        self.status_label.configure(text=message, text_color=color)
        self.status_dot.configure(text_color=color)
        
    def clear_input(self):
        self.hypothesis_text.delete("0.0", "end")
