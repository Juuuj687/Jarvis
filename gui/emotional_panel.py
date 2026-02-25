"""
Panel de Perfil Emocional y Gestión
"""
import customtkinter as ctk
from .styles import Theme
from core.database import Database
from config.settings import DB_PATH
from datetime import datetime


class EmotionalPanel(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(fg_color=Theme.BG_MEDIUM, corner_radius=10, border_color=Theme.BORDER, border_width=1)
        
        self.db = Database(DB_PATH)
        self._create_widgets()
        self.refresh_stats()
    
    def _create_widgets(self):
        # Título
        ctk.CTkLabel(
            self,
            text="🧠 Perfil Emocional",
            font=Theme.subheader_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(pady=10, padx=15, anchor="w")
        
        stats_grid = ctk.CTkFrame(self, fg_color="transparent")
        stats_grid.pack(fill="x", padx=15, pady=5)
        
        # Stats de hoy
        self.trades_val = self._add_stat(stats_grid, "Trades Hoy", "0", 0, 0)
        self.pnl_val = self._add_stat(stats_grid, "PnL Hoy", "0.0%", 0, 1)
        self.streak_val = self._add_stat(stats_grid, "Racha Actual", "0", 1, 0)
        self.status_val = self._add_stat(stats_grid, "Estado", "Neutral", 1, 1)
        
        # Notas rápidas
        ctk.CTkLabel(
            self,
            text="Notas de Sesión:",
            font=Theme.small_font(),
            text_color=Theme.TEXT_SECONDARY
        ).pack(padx=15, pady=(10, 0), anchor="w")
        
        self.notes_text = ctk.CTkTextbox(
            self,
            height=100,
            fg_color=Theme.BG_DARK,
            font=Theme.small_font(),
            border_color=Theme.BORDER,
            border_width=1
        )
        self.notes_text.pack(fill="x", padx=15, pady=5)
        self.notes_text.bind("<FocusOut>", lambda e: self.save_notes())
        
        # Botón de Reset Emocional
        self.reset_btn = ctk.CTkButton(
            self,
            text="Parar de Operar (Pánico)",
            fg_color=Theme.DANGER,
            hover_color="#c0392b",
            font=Theme.small_font(),
            command=self.lock_trading
        )
        self.reset_btn.pack(fill="x", padx=15, pady=10)
    
    def _add_stat(self, parent, label, value, row, col):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)
        
        ctk.CTkLabel(frame, text=label, font=Theme.small_font(), text_color=Theme.TEXT_SECONDARY).pack(anchor="w")
        val_lbl = ctk.CTkLabel(frame, text=value, font=ctk.CTkFont(size=14, weight="bold"), text_color=Theme.TEXT_PRIMARY)
        val_lbl.pack(anchor="w")
        
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_columnconfigure(1, weight=1)
        return val_lbl
    
    def refresh_stats(self):
        profile = self.db.get_emotional_profile()
        
        self.trades_val.configure(text=str(profile["trades_today"]))
        
        pnl = profile["pnl_percent"]
        pnl_color = Theme.SUCCESS if pnl > 0 else (Theme.DANGER if pnl < 0 else Theme.TEXT_PRIMARY)
        self.pnl_val.configure(text=f"{pnl:+.2f}%", text_color=pnl_color)
        
        wins = profile["consecutive_wins"]
        losses = profile["consecutive_losses"]
        if wins > 0:
            self.streak_val.configure(text=f"{wins} Wins 🔥", text_color=Theme.SUCCESS)
        elif losses > 0:
            self.streak_val.configure(text=f"{losses} Loss 💀", text_color=Theme.DANGER)
        else:
            self.streak_val.configure(text="0", text_color=Theme.TEXT_PRIMARY)
        
        # Lógica de estado
        if profile["consecutive_losses"] >= 2:
            self.status_val.configure(text="BAJO RIESGO", text_color=Theme.WARNING)
        elif profile["consecutive_losses"] >= 3:
            self.status_val.configure(text="PARAR YA", text_color=Theme.DANGER)
        else:
            self.status_val.configure(text="ESTABLE", text_color=Theme.SUCCESS)
        
        # Cargar notas
        if profile["notes"]:
            self.notes_text.delete("0.0", "end")
            self.notes_text.insert("0.0", profile["notes"])
    
    def save_notes(self):
        notes = self.notes_text.get("0.0", "end-1c")
        self.db.update_emotional_profile(notes=notes)
    
    def lock_trading(self):
        # Una acción dramática para el trader
        self.reset_btn.configure(text="SESIÓN CERRADA", state="disabled")
        self.db.update_emotional_profile(notes="EL USUARIO ACTIVÓ BOTÓN DE PÁNICO. NO OPERAR MÁS.")
        self.save_notes()
