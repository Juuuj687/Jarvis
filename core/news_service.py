"""
Servicio de Calendario Económico
"""
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class NewsService:
    """Obtener eventos económicos del calendario"""
    
    def __init__(self, api_key: str = "demo"):
        self.api_key = api_key
        self.base_url = "https://financialmodelingprep.com/api/v3"
        self.cache = {}
        self.cache_time = None
    
    def get_economic_calendar(self, days_ahead: int = 1) -> List[Dict]:
        """
        Obtener calendario económico
        
        Args:
            days_ahead: Días hacia adelante (1 = hoy y mañana)
        
        Returns:
            Lista de eventos económicos
        """
        try:
            today = datetime.now()
            from_date = today.strftime("%Y-%m-%d")
            to_date = (today + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
            
            # Check cache
            cache_key = f"{from_date}_{to_date}"
            if self.cache_time and (datetime.now() - self.cache_time).seconds < 600:
                if cache_key in self.cache:
                    return self.cache[cache_key]
            
            url = f"{self.base_url}/economic_calendar"
            params = {
                "from": from_date,
                "to": to_date,
                "apikey": self.api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code != 200:
                logger.error(f"Error API: {response.status_code}")
                return self._get_fallback_news()
            
            data = response.json()
            
            # Filtrar y formatear
            events = self._parse_events(data)
            
            # Cache
            self.cache[cache_key] = events
            self.cache_time = datetime.now()
            
            return events
        except Exception as e:
            logger.error(f"Error obteniendo calendario: {e}")
            return self._get_fallback_news()
    
    def _parse_events(self, data: List) -> List[Dict]:
        """Parsear eventos de la API"""
        events = []
        
        for item in data:
            # Determinar impacto
            impact = item.get("impact", "Low")
            if isinstance(impact, str):
                impact_lower = impact.lower()
                if impact_lower in ["high", "alto"]:
                    impact_level = "high"
                elif impact_lower in ["medium", "medio"]:
                    impact_level = "medium"
                else:
                    impact_level = "low"
            else:
                impact_level = "low"
            
            event = {
                "date": item.get("date", ""),
                "time": item.get("date", "")[11:16] if len(item.get("date", "")) >= 16 else "",
                "country": item.get("country", "US"),
                "currency": self._get_currency(item.get("country", "US")),
                "event": item.get("event", ""),
                "impact": impact_level,
                "actual": item.get("actual", ""),
                "forecast": item.get("forecast", ""),
                "previous": item.get("previous", "")
            }
            
            # Solo eventos de divisas principales
            if event["currency"] in ["USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CHF", "NZD"]:
                events.append(event)
        
        # Ordenar por fecha
        events.sort(key=lambda x: x["date"])
        
        return events
    
    def _get_currency(self, country: str) -> str:
        """Obtener código de moneda desde país"""
        mapping = {
            "US": "USD",
            "United States": "USD",
            "EU": "EUR",
            "European Union": "EUR",
            "GB": "GBP",
            "United Kingdom": "GBP",
            "JP": "JPY",
            "Japan": "JPY",
            "AU": "AUD",
            "Australia": "AUD",
            "CA": "CAD",
            "Canada": "CAD",
            "CH": "CHF",
            "Switzerland": "CHF",
            "NZ": "NZD",
            "New Zealand": "NZD"
        }
        return mapping.get(country, "USD")
    
    def _get_fallback_news(self) -> List[Dict]:
        """Datos de respaldo si la API falla"""
        return [
            {
                "date": datetime.now().strftime("%Y-%m-%d") + "T08:30:00",
                "time": "08:30",
                "country": "US",
                "currency": "USD",
                "event": "Calendario no disponible",
                "impact": "medium",
                "actual": "-",
                "forecast": "-",
                "previous": "-"
            }
        ]
    
    def get_high_impact_events(self, hours_ahead: int = 24) -> List[Dict]:
        """Obtener solo eventos de alto impacto"""
        events = self.get_economic_calendar()
        
        now = datetime.now()
        cutoff = now + timedelta(hours=hours_ahead)
        
        high_impact = []
        for event in events:
            if event["impact"] == "high":
                try:
                    event_time = datetime.fromisoformat(event["date"].replace("Z", "+00:00"))
                    if now <= event_time.replace(tzinfo=None) <= cutoff:
                        high_impact.append(event)
                except:
                    pass
        
        return high_impact
    
    def format_event_for_display(self, event: Dict) -> str:
        """Formatear evento para mostrar"""
        impact_emoji = {
            "high": "🔴",
            "medium": "🟡",
            "low": "🟢"
        }
        
        currency_flag = {
            "USD": "🇺🇸",
            "EUR": "🇪🇺",
            "GBP": "🇬🇧",
            "JPY": "🇯🇵",
            "AUD": "🇦🇺",
            "CAD": "🇨🇦",
            "CHF": "🇨🇭",
            "NZD": "🇳🇿"
        }
        emoji = impact_emoji.get(event["impact"], "⚪")
        flag = currency_flag.get(event["currency"], "🏳️")
        time = event["time"] or "??:??"
        
        return f"{time}  {flag} {event['currency']}  {emoji}  {event['event']}"


# Instancia global
news_service = None

def get_news_service(api_key: str = "demo") -> NewsService:
    """Obtener instancia del servicio de noticias"""
    global news_service
    if news_service is None:
        news_service = NewsService(api_key)
    return news_service
