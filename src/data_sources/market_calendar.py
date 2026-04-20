"""
Calendario de mercado para identificar eventos importantes:
- Earnings reports
- Dividendos
- Eventos macroeconómicos
- Holidays del mercado
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import requests
from bs4 import BeautifulSoup


class MarketCalendar:
    """Clase para obtener eventos de calendario del mercado."""
    
    def __init__(self):
        self.holidays_cache = {}
    
    def get_earnings_calendar(
        self, 
        start_date: str = None, 
        end_date: str = None,
        country: str = 'US'
    ) -> pd.DataFrame:
        """
        Obtener calendario de earnings report.
        
        Args:
            start_date: Fecha inicio (YYYY-MM-DD)
            end_date: Fecha fin (YYYY-MM-DD)
            country: País (US, CO, etc.)
            
        Returns:
            DataFrame con earnings calendar
        """
        if start_date is None:
            start_date = datetime.now().strftime('%Y-%m-%d')
        if end_date is None:
            end_date = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
        
        # Nota: APIs gratuitas de earnings calendar son limitadas
        # Esta es una implementación básica que puede extenderse con APIs pagas
        
        earnings_data = []
        
        # Para Colombia, los earnings son menos frecuentes y más difíciles de obtener gratis
        if country == 'CO':
            print("Nota: El calendario de earnings para Colombia tiene disponibilidad limitada en APIs gratuitas")
            return pd.DataFrame(columns=['ticker', 'company', 'report_date', 'period', 'estimate', 'actual'])
        
        # Para USA podemos usar Yahoo Finance u otras fuentes
        try:
            # Implementación placeholder - en producción usar API real
            from src.data_sources.yahoo_finance_data import YahooFinanceData
            
            yf_data = YahooFinanceData()
            
            # Obtener tickers principales
            us_stocks = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'TSLA', 'NVDA', 'JPM', 'V', 'JNJ']
            
            for ticker in us_stocks:
                calendar = yf_data.get_earnings_calendar(ticker)
                if calendar and 'Earnings Date' in calendar:
                    earnings_dates = calendar['Earnings Date']
                    if isinstance(earnings_dates, list):
                        for date in earnings_dates:
                            earnings_data.append({
                                'ticker': ticker,
                                'company': ticker,
                                'report_date': date,
                                'period': 'Quarterly',
                                'estimate': None,
                                'actual': None
                            })
            
            if earnings_data:
                return pd.DataFrame(earnings_data)
            else:
                return pd.DataFrame(columns=['ticker', 'company', 'report_date', 'period', 'estimate', 'actual'])
                
        except Exception as e:
            print(f"Error obteniendo calendario de earnings: {e}")
            return pd.DataFrame(columns=['ticker', 'company', 'report_date', 'period', 'estimate', 'actual'])
    
    def get_dividend_calendar(
        self, 
        start_date: str = None, 
        end_date: str = None,
        tickers: List[str] = None
    ) -> pd.DataFrame:
        """
        Obtener calendario de dividendos.
        
        Args:
            start_date: Fecha inicio (YYYY-MM-DD)
            end_date: Fecha fin (YYYY-MM-DD)
            tickers: Lista de tickers a consultar
            
        Returns:
            DataFrame con calendario de dividendos
        """
        if start_date is None:
            start_date = datetime.now().strftime('%Y-%m-%d')
        if end_date is None:
            end_date = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
        
        dividend_data = []
        
        try:
            from src.data_sources.yahoo_finance_data import YahooFinanceData
            
            yf_data = YahooFinanceData()
            
            if tickers is None:
                # Usar tickers populares que pagan dividendos
                tickers = ['AAPL', 'MSFT', 'JNJ', 'KO', 'PEP', 'PG', 'VZ', 'T', 'XOM', 'CVX']
            
            for ticker in tickers:
                stock = yf_data.get_key_statistics(ticker)
                if stock.get('dividend_rate'):
                    # Obtener información de dividendos
                    try:
                        yf_ticker = yf.Ticker(ticker)
                        dividends = yf_ticker.dividends
                        
                        if not dividends.empty:
                            last_dividend_date = dividends.index[-1]
                            last_dividend_amount = dividends.iloc[-1]
                            
                            # Estimar próximo dividendo (asumiendo quarterly)
                            next_dividend = last_dividend_date + pd.DateOffset(months=3)
                            
                            if start_date <= str(next_dividend.date())[:10] <= end_date:
                                dividend_data.append({
                                    'ticker': ticker,
                                    'ex_dividend_date': next_dividend.date(),
                                    'payment_date': (next_dividend + pd.DateOffset(days=15)).date(),
                                    'amount': last_dividend_amount,
                                    'annual_yield': stock.get('dividend_yield', 0)
                                })
                    except:
                        continue
            
            if dividend_data:
                return pd.DataFrame(dividend_data)
            else:
                return pd.DataFrame(columns=['ticker', 'ex_dividend_date', 'payment_date', 'amount', 'annual_yield'])
                
        except Exception as e:
            print(f"Error obteniendo calendario de dividendos: {e}")
            return pd.DataFrame(columns=['ticker', 'ex_dividend_date', 'payment_date', 'amount', 'annual_yield'])
    
    def get_economic_events(
        self, 
        start_date: str = None, 
        end_date: str = None,
        country: str = 'US',
        importance: str = 'high'
    ) -> pd.DataFrame:
        """
        Obtener eventos económicos importantes.
        
        Args:
            start_date: Fecha inicio (YYYY-MM-DD)
            end_date: Fecha fin (YYYY-MM-DD)
            country: País (US, CO, etc.)
            importance: Importancia (high, medium, low)
            
        Returns:
            DataFrame con eventos económicos
        """
        if start_date is None:
            start_date = datetime.now().strftime('%Y-%m-%d')
        if end_date is None:
            end_date = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
        
        economic_events = []
        
        # Eventos típicos por país
        if country == 'US':
            events = [
                'FOMC Meeting',
                'Non-Farm Payrolls',
                'CPI Release',
                'GDP Report',
                'Fed Chair Speech',
                'Retail Sales',
                'ISM Manufacturing',
                'Initial Jobless Claims'
            ]
        elif country == 'CO':
            events = [
                'Junta Banco de la República',
                'IPC Inflación',
                'PIB Colombia',
                'Balanza Comercial',
                'Remesas',
                'Producción Industrial'
            ]
        else:
            events = []
        
        # Generar fechas aproximadas (en producción usar API real como Investing.com o ForexFactory)
        try:
            from datetime import datetime
            
            start = datetime.strptime(start_date, '%Y-%m-%d')
            end = datetime.strptime(end_date, '%Y-%m-%d')
            
            current = start
            while current <= end:
                # Simular eventos en días específicos del mes
                if current.day in [1, 5, 10, 15, 20, 25]:
                    for event in events[:3]:  # Primeros 3 eventos
                        economic_events.append({
                            'date': current.strftime('%Y-%m-%d'),
                            'event': event,
                            'country': country,
                            'importance': importance,
                            'actual': None,
                            'forecast': None,
                            'previous': None
                        })
                current += timedelta(days=1)
            
            if economic_events:
                return pd.DataFrame(economic_events)
            else:
                return pd.DataFrame(columns=['date', 'event', 'country', 'importance', 'actual', 'forecast', 'previous'])
                
        except Exception as e:
            print(f"Error obteniendo eventos económicos: {e}")
            return pd.DataFrame(columns=['date', 'event', 'country', 'importance', 'actual', 'forecast', 'previous'])
    
    def get_market_holidays(self, year: int = None, country: str = 'US') -> List[datetime]:
        """
        Obtener días festivos del mercado.
        
        Args:
            year: Año
            country: País (US, CO, etc.)
            
        Returns:
            Lista de fechas festivas
        """
        if year is None:
            year = datetime.now().year
        
        cache_key = f"{year}_{country}"
        if cache_key in self.holidays_cache:
            return self.holidays_cache[cache_key]
        
        holidays = []
        
        if country == 'US':
            # Días festivos del mercado estadounidense (NYSE/NASDAQ)
            us_holidays = [
                (1, 1),    # New Year's Day
                (1, 15),   # Martin Luther King Jr. Day (aprox)
                (2, 19),   # Presidents Day (aprox)
                (3, 29),   # Good Friday (varía)
                (5, 27),   # Memorial Day (aprox)
                (6, 19),   # Juneteenth
                (7, 4),    # Independence Day
                (9, 2),    # Labor Day (aprox)
                (11, 28),  # Thanksgiving (aprox)
                (12, 25)   # Christmas
            ]
            
            for month, day in us_holidays:
                try:
                    holidays.append(datetime(year, month, day))
                except:
                    pass
        
        elif country == 'CO':
            # Días festivos del mercado colombiano (BVC) - aproximados
            co_holidays = [
                (1, 1),    # Año Nuevo
                (1, 6),    # Reyes Magos
                (3, 19),   # San José
                (3, 28),   # Jueves Santo
                (3, 29),   # Viernes Santo
                (5, 1),    # Día del Trabajo
                (5, 13),   # Ascensión del Señor
                (6, 3),    # Corpus Christi
                (6, 24),   # Sagrado Corazón
                (7, 1),    # San Pedro y San Pablo
                (7, 20),   # Independencia
                (8, 7),    # Batalla de Boyacá
                (8, 19),   # Asunción de la Virgen
                (10, 14),  # Raza
                (11, 4),   # Todos los Santos
                (11, 11),  # Independencia de Cartagena
                (12, 8),   # Inmaculada Concepción
                (12, 25)   # Navidad
            ]
            
            for month, day in co_holidays:
                try:
                    holidays.append(datetime(year, month, day))
                except:
                    pass
        
        self.holidays_cache[cache_key] = holidays
        return holidays
    
    def is_market_open(self, date: datetime = None, country: str = 'US') -> bool:
        """
        Verificar si el mercado está abierto en una fecha.
        
        Args:
            date: Fecha a verificar
            country: País
            
        Returns:
            True si el mercado está abierto, False si es festivo o fin de semana
        """
        if date is None:
            date = datetime.now()
        
        # Verificar fin de semana
        if date.weekday() >= 5:  # Sábado=5, Domingo=6
            return False
        
        # Verificar festivos
        holidays = self.get_market_holidays(date.year, country)
        for holiday in holidays:
            if (date.month == holiday.month and 
                date.day == holiday.day and 
                date.year == holiday.year):
                return False
        
        return True
    
    def get_trading_days(
        self, 
        start_date: datetime, 
        end_date: datetime,
        country: str = 'US'
    ) -> List[datetime]:
        """
        Obtener lista de días hábiles del mercado.
        
        Args:
            start_date: Fecha inicio
            end_date: Fecha fin
            country: País
            
        Returns:
            Lista de días hábiles
        """
        trading_days = []
        current = start_date
        
        while current <= end_date:
            if self.is_market_open(current, country):
                trading_days.append(current)
            current += timedelta(days=1)
        
        return trading_days
    
    def get_next_earnings_season(self, date: datetime = None) -> Dict:
        """
        Obtener información de la próxima temporada de earnings.
        
        Args:
            date: Fecha de referencia
            
        Returns:
            Diccionario con información de la temporada
        """
        if date is None:
            date = datetime.now()
        
        # Temporadas de earnings en USA (aproximado)
        # Q4: mediados de enero - finales de febrero
        # Q1: mediados de abril - finales de mayo
        # Q2: mediados de julio - finales de agosto
        # Q3: mediados de octubre - finales de noviembre
        
        quarter_start_months = {1: 'Q4', 4: 'Q1', 7: 'Q2', 10: 'Q3'}
        
        current_month = date.month
        current_year = date.year
        
        # Determinar trimestre actual
        if current_month in [1, 2]:
            quarter = 'Q4'
            year = current_year - 1
        elif current_month in [4, 5]:
            quarter = 'Q1'
            year = current_year
        elif current_month in [7, 8]:
            quarter = 'Q2'
            year = current_year
        elif current_month in [10, 11]:
            quarter = 'Q3'
            year = current_year
        else:
            # Entre temporadas
            if current_month == 3:
                quarter = 'Q1'
                year = current_year
            elif current_month == 6:
                quarter = 'Q2'
                year = current_year
            elif current_month == 9:
                quarter = 'Q3'
                year = current_year
            else:  # Diciembre
                quarter = 'Q4'
                year = current_year
        
        return {
            'quarter': quarter,
            'year': year,
            'estimated_start': datetime(year, [1, 4, 7, 10][['Q4', 'Q1', 'Q2', 'Q3'].index(quarter)], 15),
            'estimated_end': datetime(year, [2, 5, 8, 11][['Q4', 'Q1', 'Q2', 'Q3'].index(quarter)], 28)
        }
