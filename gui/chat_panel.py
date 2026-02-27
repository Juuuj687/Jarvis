"""
Panel de Chat con Memoria, Sesiones y Botón Copiar
"""
import customtkinter as ctk
from .styles import Theme
from services.trading_analyzer import get_trading_analyzer
from core.database import Database
from config.settings import DB_PATH
import threading


class ChatPanel(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(fg_color=Theme.BG_DARK)
        
        self.db = Database(DB_PATH)
        self.trading_analyzer = None
        self.current_session_id = None
        
        self._create_widgets()
        self._init_session()
    
    def _create_widgets(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(
            header,
            text="💬 QuantIA GPT",
            font=Theme.header_font(),
            text_color=Theme.TEXT_PRIMARY
        ).pack(side="left")
        
        self.new_chat_btn = ctk.CTkButton(
            header,
            text="+ Nuevo Chat",
            width=100,
            fg_color=Theme.ACCENT,
            command=self._new_session
        )
        self.new_chat_btn.pack(side="right")
        
        # Área de mensajes
        self.chat_frame = ctk.CTkScrollableFrame(
            self,
            fg_color=Theme.BG_MEDIUM,
            corner_radius=10,
            border_color=Theme.BORDER,
            border_width=1
        )
        self.chat_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        # Input rápido
        input_container = ctk.CTkFrame(self, fg_color="transparent")
        input_container.pack(pady=(0, 15), padx=20, fill="x")
        
        self.entry = ctk.CTkEntry(
            input_container,
            placeholder_text="Haz una pregunta...",
            height=45,
            fg_color=Theme.BG_MEDIUM,
            border_color=Theme.BORDER,
            text_color=Theme.TEXT_PRIMARY
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry.bind("<Return>", lambda e: self._send_message())
        
        self.send_btn = ctk.CTkButton(
            input_container,
            text="Enviar",
            width=80,
            height=45,
            command=self._send_message
        )
        self.send_btn.pack(side="right")
    
    def _init_session(self):
        """Cargar última sesión o crear nueva"""
        sessions = self.db.get_sessions(limit=1)
        if sessions:
            self._load_session(sessions[0]["id"])
        else:
            self._new_session()
            
    def _new_session(self):
        self.current_session_id = self.db.create_session()
        for child in self.chat_frame.winfo_children():
            child.destroy()
        self._add_message("QuantIA 📈", "Nueva sesión iniciada. ¿En qué puedo ayudarte?", is_user=False, save=False)
        
    def _load_session(self, session_id):
        self.current_session_id = session_id
        for child in self.chat_frame.winfo_children():
            child.destroy()
            
        messages = self.db.get_session_messages(session_id)
        for msg in messages:
            is_user = (msg["role"] == "user")
            sender = "Tú" if is_user else "QuantIA 📈"
            self._add_message(sender, msg["content"], is_user=is_user, save=False)
            
    def _add_message(self, sender: str, message: str, is_user: bool = True, save: bool = True):
        if save and self.current_session_id:
            role = "user" if is_user else "assistant"
            self.db.add_message(self.current_session_id, role, message)
            
        msg_frame = ctk.CTkFrame(
            self.chat_frame,
            fg_color=Theme.BG_LIGHT if is_user else Theme.BG_DARK,
            corner_radius=10,
            border_width=1 if not is_user else 0,
            border_color=Theme.ACCENT if not is_user else None
        )
        msg_frame.pack(pady=5, padx=5, fill="x")
        
        # Sender
        sender_color = Theme.SUCCESS if not is_user else Theme.INFO
        ctk.CTkLabel(
            msg_frame,
            text=sender,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=sender_color
        ).pack(pady=(8, 0), padx=15, anchor="w")
        
        # Mensaje
        msg_label = ctk.CTkLabel(
            msg_frame,
            text=message,
            font=Theme.normal_font(),
            text_color=Theme.TEXT_PRIMARY,
            wraplength=700,
            justify="left",
            anchor="w"
        )
        msg_label.pack(pady=(2, 10), padx=15, anchor="w")
        
        # === BOTÓN COPIAR (TODOS LOS MENSAJES) ===
        btn_frame = ctk.CTkFrame(msg_frame, fg_color="transparent")
        btn_frame.pack(pady=(0, 5), padx=15, anchor="e")
        
        copy_btn = ctk.CTkButton(
            btn_frame,
            text="📋 Copiar",
            width=70,
            height=25,
            fg_color=Theme.BG_MEDIUM,
            command=lambda m=message: self._copy_to_clipboard(m)
        )
        copy_btn.pack()
        
        # Scroll al final
        self.after(10, lambda: self.chat_frame._parent_canvas.yview_moveto(1.0))
    
    def _copy_to_clipboard(self, text):
        """Copiar mensaje al portapapeles"""
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
    
    def _send_message(self):
        message = self.entry.get().strip()
        if not message:
            return
        
        self.entry.delete(0, "end")
        self._add_message("Tú", message, is_user=True)
        
        history = self.db.get_session_messages(self.current_session_id)
        
        threading.Thread(target=self._get_response, args=(message, history), daemon=True).start()
    
    def _get_response(self, message: str, history: list):
        try:
            if self.trading_analyzer is None:
                self.trading_analyzer = get_trading_analyzer()
            
            response = self.trading_analyzer.quick_chat(message, history=history)
            self.after(0, lambda: self._add_message("QuantIA 📈", response, is_user=False))
        except Exception as e:
            self.after(0, lambda: self._add_message("Sistema", f"❌ Error: {str(e)}", is_user=False))
