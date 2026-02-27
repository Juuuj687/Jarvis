"""
Panel de Configuración y API Toggle
"""
import customtkinter as ctk
from .styles import Theme
from config.settings import ACTIVE_API, GOOGLE_API_KEY, OPENROUTER_API_KEY


class SettingsPanel(ctk.CTkFrame):
    def __init__(self, master, on_api_change_callback=None, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(fg_color=Theme.BG_DARK)
        self.on_api_change = on_api_change_callback
        self._create_widgets()

    def _create_widgets(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(pady=10, padx=20, fill="x")

        ctk.CTkLabel(
            header,
            text="⚙️ Configuración",
            font=Theme.subheader_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(side="left")

        # API Selection
        api_frame = ctk.CTkFrame(self, fg_color=Theme.BG_MEDIUM, corner_radius=10)
        api_frame.pack(pady=10, padx=20, fill="x")

        ctk.CTkLabel(
            api_frame,
            text="🤖 API de IA:",
            font=Theme.normal_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(pady=(10, 5), padx=10, anchor="w")

        # Toggle buttons
        toggle_frame = ctk.CTkFrame(api_frame, fg_color="transparent")
        toggle_frame.pack(pady=5, padx=10, fill="x")

        # Google button
        self.google_btn = ctk.CTkButton(
            toggle_frame,
            text="🔵 Google (Gratis)",
            width=140,
            height=35,
            fg_color=Theme.ACCENT if ACTIVE_API == "google" else Theme.BG_LIGHT,
            command=lambda: self._set_api("google")
        )
        self.google_btn.pack(side="left", padx=(0, 10))

        # OpenRouter button
        self.openrouter_btn = ctk.CTkButton(
            toggle_frame,
            text="🟠 OpenRouter",
            width=140,
            height=35,
            fg_color=Theme.ACCENT if ACTIVE_API == "openrouter" else Theme.BG_LIGHT,
            command=lambda: self._set_api("openrouter")
        )
        self.openrouter_btn.pack(side="left")

        # Status
        self.status_label = ctk.CTkLabel(
            api_frame,
            text=self._get_api_status(),
            font=Theme.small_font(),
            text_color=Theme.SUCCESS if self._is_api_available() else Theme.DANGER
        )
        self.status_label.pack(pady=(5, 10), padx=10, anchor="w")

    def _get_api_status(self):
        if ACTIVE_API == "google":
            if GOOGLE_API_KEY:
                return "✅ Google API configurada"
            else:
                return "❌ Google API sin key"
        else:
            if OPENROUTER_API_KEY:
                return "✅ OpenRouter configurado"
            else:
                return "❌ OpenRouter sin key"

    def _is_api_available(self):
        if ACTIVE_API == "google":
            return bool(GOOGLE_API_KEY)
        else:
            return bool(OPENROUTER_API_KEY)

    def _set_api(self, api_name):
        """Cambiar API (visual) - para cambiar realmente, editar .env"""
        self.google_btn.configure(
            fg_color=Theme.ACCENT if api_name == "google" else Theme.BG_LIGHT
        )
        self.openrouter_btn.configure(
            fg_color=Theme.ACCENT if api_name == "openrouter" else Theme.BG_LIGHT
        )

        self.status_label.configure(
            text=f"💡 Edita .env: ACTIVE_API={api_name}",
            text_color=Theme.WARNING
        )

        if self.on_api_change:
            self.on_api_change(api_name)
