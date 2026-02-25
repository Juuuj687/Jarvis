"""
Captura de pantalla
"""
import mss
import mss.tools
from PIL import Image
import io
import pyautogui
import time


def capture_screen() -> bytes:
    """Capturar pantalla completa"""
    try:
        with mss.mss() as sct:
            # Capturar monitor principal
            monitor = sct.monitors[1]
            screenshot = sct.grab(monitor)
            
            # Convertir a imagen PIL
            img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)
            
            # Guardar en buffer
            img_byte_arr = io.BytesIO()
            img.save(img_byte_arr, format="PNG")
            return img_byte_arr.getvalue()
            
    except Exception as e:
        raise Exception(f"Error al capturar pantalla: {str(e)}")


def capture_region(x: int, y: int, width: int, height: int) -> bytes:
    """Capturar una región específica"""
    try:
        with mss.mss() as sct:
            monitor = {"top": y, "left": x, "width": width, "height": height}
            screenshot = sct.grab(monitor)
            
            img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)
            
            img_byte_arr = io.BytesIO()
            img.save(img_byte_arr, format="PNG")
            return img_byte_arr.getvalue()
            
    except Exception as e:
        raise Exception(f"Error al capturar región: {str(e)}")
