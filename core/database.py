"""
Base de datos SQLite para JARVIS
"""
import sqlite3
import os
import json
from datetime import datetime
from typing import Optional, List, Dict, Any


class Database:
    """Manejo de base de datos SQLite"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._ensure_db_dir()
        self._init_db()
    
    def _ensure_db_dir(self):
        """Crear directorio de datos si no existe"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def _get_connection(self) -> sqlite3.Connection:
        """Obtener conexión a la base de datos"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_db(self):
        """Inicializar tablas"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Tabla de sesiones de chat
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabla de mensajes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                has_image BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES chat_sessions(id)
            )
        ''')
        
        # Tabla de perfil emocional
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS emotional_profile (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL UNIQUE,
                trades_today INTEGER DEFAULT 0,
                pnl_percent REAL DEFAULT 0.0,
                consecutive_losses INTEGER DEFAULT 0,
                consecutive_wins INTEGER DEFAULT 0,
                last_trade_result TEXT,
                last_trade_time TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabla de alertas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                price_level REAL NOT NULL,
                direction TEXT NOT NULL,
                label TEXT,
                is_active BOOLEAN DEFAULT TRUE,
                triggered_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabla de operaciones (journal)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                direction TEXT NOT NULL,
                entry_price REAL NOT NULL,
                exit_price REAL,
                stop_loss REAL,
                take_profit REAL,
                lot_size REAL,
                pnl REAL,
                pnl_percent REAL,
                status TEXT DEFAULT 'open',
                notes TEXT,
                opened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                closed_at TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # ========== SESIONES DE CHAT ==========
    
    def create_session(self, title: Optional[str] = None) -> int:
        """Crear nueva sesión de chat"""
        if not title:
            title = f"Sesión {datetime.now().strftime('%d %b %Y - %H:%M')}"
        
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO chat_sessions (title) VALUES (?)",
            (title,)
        )
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return session_id
    
    def get_sessions(self, limit: int = 50) -> List[Dict]:
        """Obtener lista de sesiones"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.*, COUNT(m.id) as message_count
            FROM chat_sessions s
            LEFT JOIN chat_messages m ON s.id = m.session_id
            GROUP BY s.id
            ORDER BY s.updated_at DESC
            LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def get_session_messages(self, session_id: int) -> List[Dict]:
        """Obtener mensajes de una sesión"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM chat_messages
            WHERE session_id = ?
            ORDER BY created_at ASC
        ''', (session_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def add_message(self, session_id: int, role: str, content: str, has_image: bool = False) -> int:
        """Agregar mensaje a sesión"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO chat_messages (session_id, role, content, has_image)
            VALUES (?, ?, ?, ?)
        ''', (session_id, role, content, has_image))
        message_id = cursor.lastrowid
        
        # Actualizar timestamp de sesión
        cursor.execute('''
            UPDATE chat_sessions SET updated_at = CURRENT_TIMESTAMP WHERE id = ?
        ''', (session_id,))
        
        conn.commit()
        conn.close()
        return message_id
    
    def delete_session(self, session_id: int) -> bool:
        """Eliminar sesión y sus mensajes"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM chat_messages WHERE session_id = ?", (session_id,))
        cursor.execute("DELETE FROM chat_sessions WHERE id = ?", (session_id,))
        conn.commit()
        conn.close()
        return True
    
    # ========== PERFIL EMOCIONAL ==========
    
    def get_emotional_profile(self, date: Optional[str] = None) -> Dict:
        """Obtener perfil emocional del día"""
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
        
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM emotional_profile WHERE date = ?
        ''', (date,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        
        # Crear perfil nuevo si no existe
        return self._create_emotional_profile(date)
    
    def _create_emotional_profile(self, date: str) -> Dict:
        """Crear nuevo perfil emocional"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO emotional_profile (date)
            VALUES (?)
        ''', (date,))
        conn.commit()
        conn.close()
        
        return {
            "date": date,
            "trades_today": 0,
            "pnl_percent": 0.0,
            "consecutive_losses": 0,
            "consecutive_wins": 0,
            "last_trade_result": None,
            "last_trade_time": None,
            "notes": ""
        }
    
    def update_emotional_profile(self, date: Optional[str] = None, **kwargs) -> bool:
        """Actualizar perfil emocional"""
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
        
        allowed_fields = [
            "trades_today", "pnl_percent", "consecutive_losses",
            "consecutive_wins", "last_trade_result", "last_trade_time", "notes"
        ]
        
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not updates:
            return False
        
        set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [date]
        
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(f'''
            UPDATE emotional_profile
            SET {set_clause}, updated_at = CURRENT_TIMESTAMP
            WHERE date = ?
        ''', values)
        conn.commit()
        conn.close()
        return True
    
    def record_trade_result(self, result: str, pnl_percent: float = 0.0):
        """Registrar resultado de trade y actualizar perfil"""
        date = datetime.now().strftime("%Y-%m-%d")
        profile = self.get_emotional_profile(date)
        
        updates = {
            "trades_today": profile["trades_today"] + 1,
            "pnl_percent": profile["pnl_percent"] + pnl_percent,
            "last_trade_result": result,
            "last_trade_time": datetime.now().strftime("%H:%M")
        }
        
        if result == "loss":
            updates["consecutive_losses"] = profile["consecutive_losses"] + 1
            updates["consecutive_wins"] = 0
        elif result == "win":
            updates["consecutive_wins"] = profile["consecutive_wins"] + 1
            updates["consecutive_losses"] = 0
        
        self.update_emotional_profile(date, **updates)
    
    # ========== ALERTAS ==========
    
    def add_alert(self, symbol: str, price_level: float, direction: str, label: str = "") -> int:
        """Agregar alerta de precio"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO alerts (symbol, price_level, direction, label)
            VALUES (?, ?, ?, ?)
        ''', (symbol, price_level, direction, label))
        alert_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return alert_id
    
    def get_active_alerts(self) -> List[Dict]:
        """Obtener alertas activas"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM alerts
            WHERE is_active = TRUE
            ORDER BY created_at DESC
        ''')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def trigger_alert(self, alert_id: int):
        """Marcar alerta como activada"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE alerts
            SET is_active = FALSE, triggered_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (alert_id,))
        conn.commit()
        conn.close()
    
    def delete_alert(self, alert_id: int):
        """Eliminar alerta"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM alerts WHERE id = ?", (alert_id,))
        conn.commit()
        conn.close()
    
    # ========== JOURNAL DE OPERACIONES ==========
    
    def add_trade(self, symbol: str, direction: str, entry_price: float,
                  stop_loss: float = None, take_profit: float = None,
                  lot_size: float = None, notes: str = "") -> int:
        """Registrar nueva operación"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO trades (symbol, direction, entry_price, stop_loss, take_profit, lot_size, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (symbol, direction, entry_price, stop_loss, take_profit, lot_size, notes))
        trade_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return trade_id
    
    def close_trade(self, trade_id: int, exit_price: float, pnl: float, pnl_percent: float):
        """Cerrar operación"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE trades
            SET exit_price = ?, pnl = ?, pnl_percent = ?, status = 'closed', closed_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (exit_price, pnl, pnl_percent, trade_id))
        conn.commit()
        conn.close()
        
        # Actualizar perfil emocional
        result = "win" if pnl > 0 else "loss"
        self.record_trade_result(result, pnl_percent)
    
    def get_open_trades(self) -> List[Dict]:
        """Obtener operaciones abiertas"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM trades WHERE status = 'open' ORDER BY opened_at DESC
        ''')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def get_trade_history(self, limit: int = 50) -> List[Dict]:
        """Obtener historial de operaciones"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM trades ORDER BY opened_at DESC LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
