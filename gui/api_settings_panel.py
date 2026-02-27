"""
Panel de Configuración de API en la App
"""
import customtkinter as ctk
from .styles import Theme
import os


class APISettingsPanel(ctk.CTkFrame):
    def __init__(self, master, on_save_callback=None, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(fg_color=Theme.BG_DARK)
        self.on_save = on_save_callback
        self._create_widgets()
        self._load_from_env()
    
    def _create_widgets(self):
        # Título
        ctk.CTkLabel(
            self,
            text="🔑 Configuración de APIs",
            font=Theme.subheader_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(pady=10, padx=20, anchor="w")
        
        # Google API
        google_frame = ctk.CTkFrame(self, fg_color=Theme.BG_MEDIUM, corner_radius=10)
        google_frame.pack(pady=5, padx=20, fill="x")
        
        ctk.CTkLabel(
            google_frame,
            text="🔵 Google AI (Gratis)",
            font=Theme.normal_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(pady=(10, 5), padx=10, anchor="w")
        
        self.google_key_entry = ctk.CTkEntry(
            google_frame,
            placeholder_text="Pegá tu Google API Key aquí",
            fg_color=Theme.BG_LIGHT,
            text_color=Theme.TEXT_PRIMARY
        )
        self.google_key_entry.pack(pady=5, padx=10, fill="x")
        
        # OpenRouter API
        or_frame = ctk.CTkFrame(self, fg_color=Theme.BG_MEDIUM, corner_radius=10)
        or_frame.pack(pady=5, padx=20, fill="x")
        
        ctk.CTkLabel(
            or_frame,
            text="🟠 OpenRouter (Necesita créditos)",
            font=Theme.normal_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(pady=(10, 5), padx=10, anchor="w")
        
        self.or_key_entry = ctk.CTkEntry(
            or_frame,
            placeholder_text="Pegá tu OpenRouter API Key aquí",
            fg_color=Theme.BG_LIGHT,
            text_color=Theme.TEXT_PRIMARY
        )
        self.or_key_entry.pack(pady=5, padx=10, fill="x")
        
        # Selector de API activa
        selector_frame = ctk.CTkFrame(self, fg_color=Theme.BG_MEDIUM, corner_radius=10)
        selector_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(
            selector_frame,
            text="🤖 API Activa:",
            font=Theme.normal_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(pady=(10, 5), padx=10, anchor="w")
        
        # Botones toggle
        btn_frame = ctk.CTkFrame(selector_frame, fg_color="transparent")
        btn_frame.pack(pady=5, padx=10, fill="x")
        
        self.google_btn = ctk.CTkButton(
            btn_frame,
            text="🔵 Google",
            width=100,
            command=lambda: self._set_active("google")
        )
        self.google_btn.pack(side="left", padx=(0, 10))
        
        self.or_btn = ctk.CTkButton(
            btn_frame,
            text="🟠 OpenRouter",
            width=100,
            command=lambda: self._set_active("openrouter")
        )
        self.or_btn.pack(side="left")
        
        # Guardar
        self.save_btn = ctk.CTkButton(
            self,
            text="💾 Guardar y Recargar",
            fg_color=Theme.ACCENT,
            command=self._save
        )
        self.save_btn.pack(pady=15, padx=20)
        
        # Estado
        self.status_label = ctk.CTkLabel(
            self,
            text="",
            font=Theme.small_font(),
            text_color=Theme.SUCCESS
        )
        self.status_label.pack(pady=5, padx=20)
    
    def _load_from_env(self):
        """Cargar desde .env"""
        # Por ahora leer del archivo
        env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env")
        
        google_key = ""
        or_key = ""
        active = "google"
        
        if os.path.exists(env_path):
            with open(env_path, "r") as f:
                for line in f:
                    if line.startswith("GOOGLE_API_KEY="):
                        google_key = line.split("=", 1)[1].strip()
                    elif line.startswith("OPENROUTER_API_KEY="):
                        or_key = line.split("=", 1)[1].strip()
                    elif line.startswith("ACTIVE_API="):
                        active = line.split("=", 1)[1].strip()
        
        self.google_key_entry.insert(0, google_key)
        self.or_key_entry.insert(0, or_key)
        self._set_active(active)
    
    def _set_active(self, api_name):
        """Seleccionar API activa"""
        self.google_btn.configure(
            fg_color=Theme.ACCENT if api_name == "google" else Theme.BG_LIGHT
        )
        self.or_btn.configure(
            fg_color=Theme.ACCENT if api_name == "openrouter" else Theme.BG_LIGHT
        )
        self.active_api = api_name

    def _save(self):
        """Guardar en .env"""
        try:
            google_key = self.google_key_entry.get().strip()
            or_key = self.or_key_entry.get().strip()
            active = getattr(self, 'active_api', 'google')
            
            env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env")
            
            # Leer archivo actual
            lines = []
            if os.path.exists(env_path):
                with open(env_path, "r") as f:
                    lines = f.readlines()
            
            # Actualizar o agregar
            new_lines = []
            found_google = False
            found_or = False
            found_active = False
            
            for line in lines:
                if line.startswith("GOOGLE_API_KEY="):
                    new_lines.append(f"GOOGLE_API_KEY={google_key}\n")
                    found_google = True
                elif line.startswith("OPENROUTER_API_KEY="):
                    new_lines.append(f"OPENROUTER_API_KEY={or_key}\n")
                    found_or = True
                elif line.startswith("ACTIVE_API="):
                    new_lines.append(f"ACTIVE_API={active}\n")
                    found_active = True
                else:
                    new_lines.append(line)
            
            if not found_google:
                new_lines.append(f"GOOGLE_API_KEY={google_key}\n")
            if not found_or:
                new_lines.append(f"OPENROUTER_API_KEY={or_key}\n")
            if not found_active:
                new_lines.append(f"ACTIVE_API={active}\n")
            
            with open(env_path, "w") as f:
                f.writelines(new_lines)
            
            self.status_label.configure(
                text="✅ Guardado! Reiniciá la app para aplicar cambios",
                text_color=Theme.SUCCESS
            )
            
        except Exception as e:
            self.status_label.configure(
                text=f"❌ Error: {str(e)}",
                text_color=Theme.DANGER
            )
