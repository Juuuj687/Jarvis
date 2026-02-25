"""
Panel de Noticias Económicas
"""
import customtkinter as ctk
from .styles import Theme
from core.news_service import get_news_service
from config.settings import FMP_API_KEY, NEWS_REFRESH_INTERVAL
import threading


class NewsPanel(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(fg_color=Theme.BG_MEDIUM, corner_radius=10, border_color=Theme.BORDER, border_width=1)
        
        self.news_service = get_news_service(FMP_API_KEY)
        self._create_widgets()
        self.refresh_news()
    
    def _create_widgets(self):
        # Título
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(
            header,
            text="📅 Calendario Económico",
            font=Theme.subheader_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(side="left")
        
        self.refresh_btn = ctk.CTkButton(
            header,
            text="🔄",
            width=30,
            height=25,
            fg_color=Theme.BG_LIGHT,
            hover_color=Theme.ACCENT_SECONDARY,
            command=self.refresh_news
        )
        self.refresh_btn.pack(side="right")
        
        # Scrollable area para noticias
        self.news_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            height=250
        )
        self.news_frame.pack(fill="both", expand=True, padx=5, pady=(0, 10))
        
        self.loading_label = ctk.CTkLabel(
            self.news_frame,
            text="Cargando noticias...",
            font=Theme.small_font(),
            text_color=Theme.TEXT_SECONDARY
        )
        self.loading_label.pack(pady=20)
    
    def refresh_news(self):
        self.refresh_btn.configure(state="disabled")
        threading.Thread(target=self._fetch_news, daemon=True).start()
        
        # Auto-refresh cada N ms
        self.after(NEWS_REFRESH_INTERVAL, self.refresh_news)
    
    def _fetch_news(self):
        try:
            events = self.news_service.get_economic_calendar()
            self.after(0, lambda: self._update_display(events))
        except Exception as e:
            print(f"Error en refresh_news: {e}")
            self.after(0, lambda: self.refresh_btn.configure(state="normal"))
    
    def _update_display(self, events):
        # Limpiar
        for child in self.news_frame.winfo_children():
            child.destroy()
        
        if not events:
            ctk.CTkLabel(
                self.news_frame,
                text="No hay eventos importantes",
                font=Theme.small_font()
            ).pack(pady=10)
        else:
            for event in events:
                self._add_event_row(event)
        
        self.refresh_btn.configure(state="normal")
    
    def _add_event_row(self, event):
        row = ctk.CTkFrame(self.news_frame, fg_color="transparent")
        row.pack(fill="x", pady=2)
        
        # Color según impacto
        impact_colors = {
            "high": Theme.DANGER,
            "medium": Theme.WARNING,
            "low": Theme.SUCCESS
        }
        color = impact_colors.get(event["impact"], Theme.TEXT_SECONDARY)
        
        # Formato: [Time] [Currency] [Event]
        display_text = self.news_service.format_event_for_display(event)
        
        lbl = ctk.CTkLabel(
            row,
            text=display_text,
            font=Theme.small_font(),
            text_color=Theme.TEXT_PRIMARY if event["impact"] != "high" else color,
            justify="left",
            anchor="w"
        )
        lbl.pack(side="left", fill="x", expand=True)
        
        # Tooltip o borde si es alto impacto
        if event["impact"] == "high":
            row.configure(border_color=Theme.DANGER, border_width=1)
