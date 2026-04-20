"""
Conexión a Yahoo Finance para obtener datos históricos, fundamentales y de mercado.
API gratuita sin necesidad de clave API.
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union


class YahooFinanceData:
    """Clase para obtener datos financieros desde Yahoo Finance."""
    
    def __init__(self):
        self.cache = {}
        self.cache_duration = timedelta(minutes=15)
    
    def get_historical_data(
        self, 
        ticker: str, 
        period: str = "1y", 
        interval: str = "1d"
    ) -> pd.DataFrame:
        """
        Obtener datos históricos de precios.
        
        Args:
            ticker: Símbolo del activo (ej: AAPL, ECOPETROL.BVC)
            period: Período de tiempo (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Intervalo de datos (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)
            
        Returns:
            DataFrame con OHLCV y ajustes
        """
        cache_key = f"hist_{ticker}_{period}_{interval}"
        
        if cache_key in self.cache:
            cached_time, data = self.cache[cache_key]
            if datetime.now() - cached_time < self.cache_duration:
                return data
        
        try:
            stock = yf.Ticker(ticker)
            data = stock.history(period=period, interval=interval)
            
            if data.empty:
                print(f"Advertencia: No se encontraron datos para {ticker}")
                return pd.DataFrame()
            
            self.cache[cache_key] = (datetime.now(), data)
            return data
            
        except Exception as e:
            print(f"Error obteniendo datos históricos para {ticker}: {e}")
            return pd.DataFrame()
    
    def get_financials(self, ticker: str) -> Dict:
        """
        Obtener estados financieros principales.
        
        Args:
            ticker: Símbolo del activo
            
        Returns:
            Diccionario con balance sheet, income statement y cash flow
        """
        try:
            stock = yf.Ticker(ticker)
            
            financials = {
                'income_statement': stock.financials,
                'balance_sheet': stock.balance_sheet,
                'cashflow': stock.cashflow,
                'quarterly_income_statement': stock.quarterly_financials,
                'quarterly_balance_sheet': stock.quarterly_balance_sheet,
                'quarterly_cashflow': stock.quarterly_cashflow
            }
            
            return financials
            
        except Exception as e:
            print(f"Error obteniendo financieros para {ticker}: {e}")
            return {}
    
    def get_key_statistics(self, ticker: str) -> Dict:
        """
        Obtener estadísticas clave y ratios de valoración.
        
        Args:
            ticker: Símbolo del activo
            
        Returns:
            Diccionario con métricas clave
        """
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            key_stats = {
                'market_cap': info.get('marketCap'),
                'enterprise_value': info.get('enterpriseValue'),
                'trailing_pe': info.get('trailingPE'),
                'forward_pe': info.get('forwardPE'),
                'peg_ratio': info.get('pegRatio'),
                'price_to_book': info.get('priceToBook'),
                'price_to_sales': info.get('priceToSalesTrailing12Months'),
                'enterprise_to_revenue': info.get('enterpriseToRevenue'),
                'enterprise_to_ebitda': info.get('enterpriseToEbitda'),
                'profit_margin': info.get('profitMargins'),
                'operating_margin': info.get('operatingMargins'),
                'return_on_assets': info.get('returnOnAssets'),
                'return_on_equity': info.get('returnOnEquity'),
                'revenue_per_share': info.get('revenuePerShare'),
                'earnings_per_share': info.get('trailingEps'),
                'book_value_per_share': info.get('bookValue'),
                'free_cashflow': info.get('freeCashflow'),
                'operating_cashflow': info.get('operatingCashflow'),
                'earnings_growth': info.get('earningsGrowth'),
                'revenue_growth': info.get('revenueGrowth'),
                'gross_margins': info.get('grossMargins'),
                'ebitda_margins': info.get('ebitdaMargins'),
                'debt_to_equity': info.get('debtToEquity'),
                'current_ratio': info.get('currentRatio'),
                'quick_ratio': info.get('quickRatio'),
                'dividend_rate': info.get('dividendRate'),
                'dividend_yield': info.get('dividendYield'),
                'payout_ratio': info.get('payoutRatio'),
                'beta': info.get('beta'),
                '52_week_high': info.get('fiftyTwoWeekHigh'),
                '52_week_low': info.get('fiftyTwoWeekLow'),
                '50_day_average': info.get('fiftyDayAverage'),
                '200_day_average': info.get('twoHundredDayAverage'),
                'shares_outstanding': info.get('sharesOutstanding'),
                'float_shares': info.get('floatShares'),
                'held_by_insiders': info.get('heldPercentInsiders'),
                'held_by_institutions': info.get('heldPercentInstitutions'),
                'short_ratio': info.get('shortRatio'),
                'short_percent_of_float': info.get('shortPercentOfFloat'),
                'analyst_target_price': info.get('targetMeanPrice'),
                'recommendation': info.get('recommendationKey'),
                'number_of_analyst_opinions': info.get('numberOfAnalystOpinions')
            }
            
            return key_stats
            
        except Exception as e:
            print(f"Error obteniendo estadísticas para {ticker}: {e}")
            return {}
    
    def get_company_info(self, ticker: str) -> Dict:
        """
        Obtener información general de la empresa.
        
        Args:
            ticker: Símbolo del activo
            
        Returns:
            Diccionario con información de la empresa
        """
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            company_info = {
                'name': info.get('longName'),
                'sector': info.get('sector'),
                'industry': info.get('industry'),
                'country': info.get('country'),
                'city': info.get('city'),
                'website': info.get('website'),
                'description': info.get('longBusinessSummary'),
                'employees': info.get('fullTimeEmployees'),
                'ceo': info.get('officers', [{}])[0].get('name') if info.get('officers') else None,
                'exchange': info.get('exchange'),
                'currency': info.get('currency'),
                'quote_type': info.get('quoteType')
            }
            
            return company_info
            
        except Exception as e:
            print(f"Error obteniendo información de empresa para {ticker}: {e}")
            return {}
    
    def get_recommendations(self, ticker: str) -> pd.DataFrame:
        """
        Obtener recomendaciones de analistas.
        
        Args:
            ticker: Símbolo del activo
            
        Returns:
            DataFrame con recomendaciones históricas
        """
        try:
            stock = yf.Ticker(ticker)
            recommendations = stock.recommendations
            
            if recommendations is None or recommendations.empty:
                return pd.DataFrame()
            
            return recommendations
            
        except Exception as e:
            print(f"Error obteniendo recomendaciones para {ticker}: {e}")
            return pd.DataFrame()
    
    def get_earnings_calendar(self, ticker: str) -> Optional[Dict]:
        """
        Obtener fechas de earnings y eventos corporativos.
        
        Args:
            ticker: Símbolo del activo
            
        Returns:
            Diccionario con fechas de earnings y dividendos
        """
        try:
            stock = yf.Ticker(ticker)
            calendar = stock.calendar
            
            if calendar is None or calendar.empty:
                return None
            
            return calendar.to_dict()
            
        except Exception as e:
            print(f"Error obteniendo calendario para {ticker}: {e}")
            return None
    
    def search_tickers(self, query: str, region: str = 'US') -> List[Dict]:
        """
        Buscar tickers relacionados con una consulta.
        
        Args:
            query: Término de búsqueda
            region: Región (US, BR, MX, CO, etc.)
            
        Returns:
            Lista de diccionarios con información de tickers encontrados
        """
        try:
            from yfinance import search
            results = search(query)
            
            # Filtrar por región si es posible
            if isinstance(results, list):
                return results[:10]  # Retornar top 10 resultados
            
            return []
            
        except Exception as e:
            print(f"Error buscando tickers para '{query}': {e}")
            return []
    
    def get_colombian_stocks(self) -> List[str]:
        """
        Obtener lista de acciones colombianas principales listadas en BVC.
        
        Returns:
            Lista de tickers colombianos
        """
        colombian_stocks = [
            'ECOPETROL.BVC',      # Ecopetrol
            'BCOLOMBIA.BVC',      # Bancolombia
            'GRUPOSURA.BVC',      # Grupo Sura
            'ISA.BVC',            # ISA (Interconexión Eléctrica)
            'CEMARGOS.BVC',       # Cementos Argos
            'NUTRESA.BVC',        # Grupo Nutresa
            'BOGOTA.BVC',         # Banco de Bogotá
            'OCCIDENTE.BVC',      # Banco Occidente
            'PFBCOLOM.BVC',       # PrefBancolombia
            'PFAVAL.BVC',         # PrefGrupoArgos
            'CARTONCOLOM.BVC',    # Carton de Colombia
            'CORFICOLCF.BVC',     # Corpfinanciera
            'GRUPOARGOS.BVC',     # Grupo Argos
            'CELSIA.BVC',         # Celsia
            'EMCALI.BVC',         # EMCALI
            'ENFICC.BVC',         # EnfiCC
            'GEB.BVC',            # GEB
            'IDCOL.BVC',          # Inversiones Dalmariana
            'MINEROS.BVC',        # Mineros
            'QUALA.BVC'           # Quala
        ]
        
        return colombian_stocks
    
    def get_us_sector_etfs(self) -> Dict[str, str]:
        """
        Obtener ETFs sectoriales principales de USA.
        
        Returns:
            Diccionario sector -> ticker ETF
        """
        sector_etfs = {
            'Technology': 'XLK',      # Technology Select Sector SPDR
            'Healthcare': 'XLV',      # Health Care Select Sector SPDR
            'Financials': 'XLF',      # Financial Select Sector SPDR
            'Consumer Discretionary': 'XLY',  # Consumer Discretionary Select Sector SPDR
            'Consumer Staples': 'XLP',  # Consumer Staples Select Sector SPDR
            'Energy': 'XLE',          # Energy Select Sector SPDR
            'Industrials': 'XLI',     # Industrial Select Sector SPDR
            'Materials': 'XLB',       # Materials Select Sector SPDR
            'Real Estate': 'XLRE',    # Real Estate Select Sector SPDR
            'Utilities': 'XLU',       # Utilities Select Sector SPDR
            'Communication Services': 'XLC',  # Communication Services Select Sector SPDR
            'SP500': 'SPY',           # S&P 500 ETF
            'NASDAQ100': 'QQQ',       # NASDAQ 100 ETF
            'Russell2000': 'IWM'      # Russell 2000 ETF
        }
        
        return sector_etfs
