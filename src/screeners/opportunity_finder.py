"""
Módulo principal de screeners para identificar oportunidades de inversión.
Combina múltiples estrategias: reversión a la media, eventos de calendario, ciclos económicos.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta

from src.data_sources.yahoo_finance_data import YahooFinanceData
from src.data_sources.market_calendar import MarketCalendar
from src.screeners.mean_reversion_screener import MeanReversionScreener


class OpportunityFinder:
    """
    Clase principal para identificar oportunidades de inversión.
    
    Combina múltiples enfoques:
    1. Reversión a la media (técnico)
    2. Eventos de calendario (earnings, dividendos)
    3. Ciclos económicos (análisis sectorial)
    4. Screening fundamental (valoración)
    """
    
    def __init__(self, region: str = 'ALL'):
        """
        Args:
            region: Región de interés ('ALL', 'USA', 'COLOMBIA', 'LATAM')
        """
        self.region = region
        self.data_source = YahooFinanceData()
        self.calendar = MarketCalendar()
        self.mr_screener = MeanReversionScreener()
        
        # Definir tickers por región
        self.tickers_by_region = self._get_regional_tickers()
    
    def _get_regional_tickers(self) -> Dict[str, List[str]]:
        """
        Obtener lista de tickers por región.
        
        Returns:
            Diccionario región -> lista de tickers
        """
        tickers = {
            'USA': [],
            'COLOMBIA': [],
            'LATAM': []
        }
        
        # USA: Principales acciones y ETFs sectoriales
        us_stocks = [
            'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'TSLA', 'NVDA',
            'JPM', 'V', 'JNJ', 'WMT', 'PG', 'MA', 'UNH', 'HD',
            'DIS', 'PYPL', 'BAC', 'ADBE', 'CRM', 'NFLX', 'CMCSA',
            'XOM', 'CVX', 'PFE', 'ABBV', 'KO', 'PEP', 'MRK', 'TMO'
        ]
        
        us_etfs = ['SPY', 'QQQ', 'IWM', 'DIA']  # ETFs principales
        
        # ETFs sectoriales
        sector_etfs = self.data_source.get_us_sector_etfs()
        us_etfs.extend(list(sector_etfs.values()))
        
        tickers['USA'] = us_stocks + us_etfs
        
        # Colombia: Acciones principales BVC
        tickers['COLOMBIA'] = self.data_source.get_colombian_stocks()
        
        # Latam: Algunos tickers adicionales (México, Brasil, Chile)
        latam_stocks = [
            'AMX.MX',     # América Móvil (México)
            'WALMEX.MX',  # Walmart México
            'GMEXICOB.MX',# Grupo México
            'VALE3.SA',   # Vale (Brasil)
            'PETR4.SA',   # Petrobras (Brasil)
            'ITUB4.SA',   # Itaú (Brasil)
            'CHILE.SN',   # Índice chileno
            'COPEC.SN'    # COPEC (Chile)
        ]
        tickers['LATAM'] = latam_stocks
        
        return tickers
    
    def get_all_tickers(self) -> List[str]:
        """
        Obtener todos los tickers según región configurada.
        
        Returns:
            Lista de tickers
        """
        if self.region == 'ALL':
            all_tickers = []
            for region_tickers in self.tickers_by_region.values():
                all_tickers.extend(region_tickers)
            return list(set(all_tickers))
        elif self.region in self.tickers_by_region:
            return self.tickers_by_region[self.region]
        else:
            return []
    
    def find_mean_reversion_opportunities(
        self,
        min_score: float = 0.5,
        strategy: str = 'all'
    ) -> pd.DataFrame:
        """
        Identificar oportunidades de reversión a la media.
        
        Args:
            min_score: Score mínimo para considerar oportunidad
            strategy: Estrategia específica o 'all'
            
        Returns:
            DataFrame con oportunidades
        """
        tickers = self.get_all_tickers()
        
        opportunities = self.mr_screener.screen_for_opportunities(
            tickers=tickers,
            data_source=self.data_source,
            strategy=strategy
        )
        
        if opportunities.empty:
            return opportunities
        
        # Filtrar por score mínimo
        filtered = opportunities[opportunities['composite_score'] >= min_score]
        
        return filtered
    
    def find_oversold_opportunities(
        self,
        min_conditions: int = 2
    ) -> pd.DataFrame:
        """
        Encontrar activos en sobreventa extrema (múltiples indicadores).
        
        Args:
            min_conditions: Mínimo de indicadores que deben señalar compra
            
        Returns:
            DataFrame con oportunidades de sobreventa
        """
        tickers = self.get_all_tickers()
        
        opportunities = self.mr_screener.find_extreme_oversold(
            tickers=tickers,
            data_source=self.data_source,
            min_conditions=min_conditions
        )
        
        return opportunities
    
    def find_calendar_opportunities(
        self,
        days_ahead: int = 30,
        include_earnings: bool = True,
        include_dividends: bool = True,
        include_economic_events: bool = True
    ) -> Dict[str, pd.DataFrame]:
        """
        Identificar oportunidades basadas en eventos de calendario.
        
        Args:
            days_ahead: Días hacia adelante para buscar eventos
            include_earnings: Incluir earnings reports
            include_dividends: Incluir pagos de dividendos
            include_economic_events: Incluir eventos económicos
            
        Returns:
            Diccionario con DataFrames por tipo de evento
        """
        opportunities = {}
        
        start_date = datetime.now().strftime('%Y-%m-%d')
        end_date = (datetime.now() + timedelta(days=days_ahead)).strftime('%Y-%m-%d')
        
        # Earnings Calendar
        if include_earnings:
            earnings = self.calendar.get_earnings_calendar(
                start_date=start_date,
                end_date=end_date,
                country='US'
            )
            
            if not earnings.empty:
                # Analizar tickers con earnings próximos
                opportunities['earnings'] = earnings
                
                # Podríamos añadir estrategia: comprar antes de earnings si está oversold
                # Esto requeriría análisis adicional por ticker
        
        # Dividend Calendar
        if include_dividends:
            dividends = self.calendar.get_dividend_calendar(
                start_date=start_date,
                end_date=end_date
            )
            
            if not dividends.empty:
                opportunities['dividends'] = dividends
        
        # Economic Events
        if include_economic_events:
            us_events = self.calendar.get_economic_events(
                start_date=start_date,
                end_date=end_date,
                country='US',
                importance='high'
            )
            
            co_events = self.calendar.get_economic_events(
                start_date=start_date,
                end_date=end_date,
                country='CO',
                importance='high'
            )
            
            all_events = pd.concat([us_events, co_events], ignore_index=True)
            
            if not all_events.empty:
                opportunities['economic_events'] = all_events
        
        return opportunities
    
    def find_sector_rotation_opportunities(
        self,
        economic_phase: str = None
    ) -> Dict[str, List[str]]:
        """
        Identificar oportunidades basadas en rotación sectorial por ciclo económico.
        
        Args:
            economic_phase: Fase del ciclo ('expansion', 'peak', 'contraction', 'trough')
                           Si es None, intenta determinar automáticamente
            
        Returns:
            Diccionario fase -> lista de sectores/ETFs recomendados
        """
        # Sectores por fase del ciclo económico
        sector_allocation = {
            'expansion': [
                'Technology',      # XLK
                'Consumer Discretionary',  # XLY
                'Industrials',     # XLI
                'Materials'        # XLB
            ],
            'peak': [
                'Energy',          # XLE
                'Materials',       # XLB
                'Healthcare'       # XLV
            ],
            'contraction': [
                'Healthcare',      # XLV
                'Consumer Staples',# XLP
                'Utilities'        # XLU
            ],
            'trough': [
                'Financials',      # XLF
                'Technology',      # XLK
                'Industrials'      # XLI
            ]
        }
        
        # Si no se especifica fase, intentar determinar basado en indicadores
        if economic_phase is None:
            economic_phase = self._estimate_economic_phase()
        
        # Obtener tickers de ETFs sectoriales
        sector_etfs = self.data_source.get_us_sector_etfs()
        
        recommended_sectors = sector_allocation.get(economic_phase, [])
        
        opportunities = {
            'phase': economic_phase,
            'sectors': recommended_sectors,
            'etfs': [sector_etfs.get(sector) for sector in recommended_sectors if sector in sector_etfs]
        }
        
        return opportunities
    
    def _estimate_economic_phase(self) -> str:
        """
        Estimar fase actual del ciclo económico basado en indicadores simples.
        
        Returns:
            Fase estimada ('expansion', 'peak', 'contraction', 'trough')
        """
        # Implementación simplificada
        # En producción usaría múltiples indicadores macroeconómicos
        
        try:
            # Obtener rendimiento de bonos (curva de yield)
            # 10Y Treasury vs 2Y Treasury
            tnx_10y = self.data_source.get_historical_data('^TNX', period='3mo')
            tnx_2y = self.data_source.get_historical_data('^IRX', period='3mo')
            
            # Obtener SPY para tendencia del mercado
            spy_data = self.data_source.get_historical_data('SPY', period='1y')
            
            if tnx_10y.empty or tnx_2y.empty or spy_data.empty:
                return 'expansion'  # Default
            
            # Calcular spread (10Y - 2Y)
            # Yield curve invertida suele preceder recesión
            current_10y = tnx_10y['Close'].iloc[-1] if not tnx_10y.empty else 4.0
            current_2y = tnx_2y['Close'].iloc[-1] if not tnx_2y.empty else 4.5
            
            spread = current_10y - current_2y
            
            # Tendencia del mercado (precio vs MA200)
            current_price = spy_data['Close'].iloc[-1]
            ma_200 = spy_data['Close'].rolling(200).mean().iloc[-1]
            
            price_vs_ma = (current_price - ma_200) / ma_200
            
            # Lógica simple de determinación
            if spread < 0:  # Yield curve invertida
                if price_vs_ma > 0.1:
                    return 'peak'
                elif price_vs_ma < -0.1:
                    return 'contraction'
                else:
                    return 'peak'
            else:  # Yield curve normal
                if price_vs_ma > 0.05:
                    return 'expansion'
                elif price_vs_ma < -0.1:
                    return 'trough'
                else:
                    return 'expansion'
                    
        except Exception as e:
            print(f"Error estimando fase económica: {e}")
            return 'expansion'  # Default
    
    def generate_opportunity_report(
        self,
        include_technical: bool = True,
        include_calendar: bool = True,
        include_sector: bool = True
    ) -> Dict:
        """
        Generar reporte completo de oportunidades.
        
        Args:
            include_technical: Incluir análisis técnico (reversión a media)
            include_calendar: Incluir oportunidades de calendario
            include_sector: Incluir recomendaciones sectoriales
            
        Returns:
            Diccionario con reporte completo
        """
        report = {
            'timestamp': datetime.now(),
            'region': self.region,
            'opportunities': {}
        }
        
        # Oportunidades técnicas
        if include_technical:
            mr_opportunities = self.find_mean_reversion_opportunities(min_score=0.5)
            oversold_opportunities = self.find_oversold_opportunities(min_conditions=2)
            
            report['opportunities']['mean_reversion'] = {
                'summary': f"{len(mr_opportunities)} oportunidades encontradas",
                'top_picks': mr_opportunities.head(10).to_dict('records') if not mr_opportunities.empty else [],
                'extreme_oversold': oversold_opportunities.head(10).to_dict('records') if not oversold_opportunities.empty else []
            }
        
        # Oportunidades de calendario
        if include_calendar:
            calendar_opps = self.find_calendar_opportunities(days_ahead=30)
            report['opportunities']['calendar'] = {
                'earnings_count': len(calendar_opps.get('earnings', [])),
                'dividends_count': len(calendar_opps.get('dividends', [])),
                'economic_events_count': len(calendar_opps.get('economic_events', []))
            }
        
        # Rotación sectorial
        if include_sector:
            sector_opps = self.find_sector_rotation_opportunities()
            report['opportunities']['sector_rotation'] = sector_opps
        
        return report
    
    def analyze_single_ticker(self, ticker: str) -> Dict:
        """
        Analizar un ticker individual en detalle.
        
        Args:
            ticker: Símbolo del activo
            
        Returns:
            Diccionario con análisis completo
        """
        from src.analyzers.comprehensive_analyzer import ComprehensiveAnalyzer
        
        analyzer = ComprehensiveAnalyzer()
        analysis = analyzer.analyze(ticker, data_source=self.data_source)
        
        return analysis
