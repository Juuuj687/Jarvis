"""
Estilos GUI para JARVIS
"""
import customtkinter as ctk
from config.settings import COLORS

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class Theme:
    BG_DARK = COLORS["bg_dark"]
    BG_MEDIUM = COLORS["bg_medium"]
    BG_LIGHT = COLORS["bg_light"]
    ACCENT = COLORS["accent"]
    ACCENT_SECONDARY = COLORS["accent_secondary"]
    TEXT_PRIMARY = COLORS["text_primary"]
    TEXT_SECONDARY = COLORS["text_secondary"]
    SUCCESS = COLORS["success"]
    WARNING = COLORS["warning"]
    DANGER = COLORS["danger"]
    INFO = COLORS["info"]
    BORDER = COLORS["border"]

    @staticmethod
    def header_font():
        return ctk.CTkFont(size=18, weight="bold")
    
    @staticmethod
    def subheader_font():
        return ctk.CTkFont(size=14, weight="bold")
    
    @staticmethod
    def normal_font():
        return ctk.CTkFont(size=13)
    
    @staticmethod
    def small_font():
        return ctk.CTkFont(size=11)
