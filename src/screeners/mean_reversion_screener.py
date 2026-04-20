"""
Screener de reversión a la media para identificar activos sobrecomprados o sobrevenidos.
Estrategia basada en desviaciones estándar, RSI extremos y distancia a medias móviles.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta


class MeanReversionScreener:
    """
    Screener para identificar oportunidades de reversión a la media.
    
    Estrategias implementadas:
    1. Z-Score de precios (desviación de la media)
    2. RSI extremo (sobrecompra/sobreventa)
    3. Distancia a medias móviles (50d, 200d)
    4. Bandas de Bollinger (toque/extensión)
    5. Gap estadístico
    """
    
    def __init__(self, lookback_period: int = 252):
        """
        Args:
            lookback_period: Período de lookback en días para cálculos (default: 1 año trading)
        """
        self.lookback_period = lookback_period
        
    def calculate_zscore(self, prices: pd.Series, window: int = 20) -> pd.Series:
        """
        Calcular Z-Score de los precios.
        
        Args:
            prices: Serie de precios
            window: Ventana para media móvil
            
        Returns:
            Serie con Z-Score
        """
        rolling_mean = prices.rolling(window=window).mean()
        rolling_std = prices.rolling(window=window).std()
        
        zscore = (prices - rolling_mean) / rolling_std
        
        return zscore
    
    def calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """
        Calcular RSI (Relative Strength Index).
        
        Args:
            prices: Serie de precios de cierre
            period: Período para cálculo (default: 14)
            
        Returns:
            Serie con valores RSI
        """
        delta = prices.diff()
        
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def calculate_distance_to_ma(
        self, 
        prices: pd.Series, 
        ma_periods: List[int] = [20, 50, 200]
    ) -> Dict[str, pd.Series]:
        """
        Calcular distancia porcentual a diferentes medias móviles.
        
        Args:
            prices: Serie de precios
            ma_periods: Lista de períodos para medias móviles
            
        Returns:
            Diccionario con distancias a cada MA
        """
        distances = {}
        
        for period in ma_periods:
            ma = prices.rolling(window=period).mean()
            distance = ((prices - ma) / ma) * 100
            distances[f'ma_{period}'] = distance
        
        return distances
    
    def detect_bollinger_position(
        self, 
        prices: pd.Series, 
        window: int = 20, 
        num_std: float = 2.0
    ) -> pd.DataFrame:
        """
        Detectar posición relativa a Bandas de Bollinger.
        
        Args:
            prices: Serie de precios
            window: Ventana para bandas
            num_std: Número de desviaciones estándar
            
        Returns:
            DataFrame con posición y %B
        """
        sma = prices.rolling(window=window).mean()
        std = prices.rolling(window=window).std()
        
        upper_band = sma + (num_std * std)
        lower_band = sma - (num_std * std)
        
        # %B indicator: dónde está el precio relativo a las bandas
        percent_b = (prices - lower_band) / (upper_band - lower_band)
        
        # Posición
        position = pd.Series(index=prices.index, dtype=str)
        position[prices > upper_band] = 'Above Upper'
        position[(prices <= upper_band) & (prices > sma)] = 'Upper Half'
        position[(prices <= sma) & (prices >= lower_band)] = 'Lower Half'
        position[prices < lower_band] = 'Below Lower'
        
        result = pd.DataFrame({
            'upper_band': upper_band,
            'lower_band': lower_band,
            'sma': sma,
            'percent_b': percent_b,
            'position': position
        })
        
        return result
    
    def screen_for_opportunities(
        self,
        tickers: List[str],
        data_source,
        strategy: str = 'all',
        thresholds: Dict = None
    ) -> pd.DataFrame:
        """
        Screenear múltiples tickers buscando oportunidades de reversión.
        
        Args:
            tickers: Lista de tickers a analizar
            data_source: Instancia de YahooFinanceData
            strategy: Estrategia ('zscore', 'rsi', 'bollinger', 'distance_ma', 'all')
            thresholds: Umbrales personalizados
            
        Returns:
            DataFrame con oportunidades ordenadas por potencial
        """
        if thresholds is None:
            thresholds = {
                'zscore_entry': 2.0,      # Z-Score > 2 o < -2
                'rsi_oversold': 30,       # RSI < 30
                'rsi_overbought': 70,     # RSI > 70
                'ma_distance': 15,        # > 15% de la MA
                'bollinger_extreme': 1.0  # %B > 1 o < 0
            }
        
        opportunities = []
        
        for ticker in tickers:
            try:
                # Obtener datos históricos
                data = data_source.get_historical_data(
                    ticker, 
                    period=f'{self.lookback_period}d',
                    interval='1d'
                )
                
                if data.empty or len(data) < 50:
                    continue
                
                close_prices = data['Close']
                
                opportunity = {
                    'ticker': ticker,
                    'current_price': close_prices.iloc[-1],
                    'timestamp': datetime.now()
                }
                
                # 1. Z-Score Strategy
                if strategy in ['zscore', 'all']:
                    zscore = self.calculate_zscore(close_prices)
                    current_zscore = zscore.iloc[-1]
                    
                    opportunity['zscore'] = current_zscore
                    opportunity['zscore_signal'] = None
                    
                    if current_zscore < -thresholds['zscore_entry']:
                        opportunity['zscore_signal'] = 'BUY'
                        opportunity['zscore_strength'] = abs(current_zscore)
                    elif current_zscore > thresholds['zscore_entry']:
                        opportunity['zscore_signal'] = 'SELL'
                        opportunity['zscore_strength'] = abs(current_zscore)
                    else:
                        opportunity['zscore_strength'] = abs(current_zscore)
                
                # 2. RSI Strategy
                if strategy in ['rsi', 'all']:
                    rsi = self.calculate_rsi(close_prices)
                    current_rsi = rsi.iloc[-1]
                    
                    opportunity['rsi'] = current_rsi
                    opportunity['rsi_signal'] = None
                    
                    if current_rsi < thresholds['rsi_oversold']:
                        opportunity['rsi_signal'] = 'BUY'
                        opportunity['rsi_strength'] = thresholds['rsi_oversold'] - current_rsi
                    elif current_rsi > thresholds['rsi_overbought']:
                        opportunity['rsi_signal'] = 'SELL'
                        opportunity['rsi_strength'] = current_rsi - thresholds['rsi_overbought']
                    else:
                        opportunity['rsi_strength'] = 0
                
                # 3. Distance to Moving Average
                if strategy in ['distance_ma', 'all']:
                    distances = self.calculate_distance_to_ma(close_prices)
                    
                    for ma_name, distance_series in distances.items():
                        opportunity[ma_name] = distance_series.iloc[-1]
                        
                        if abs(distance_series.iloc[-1]) > thresholds['ma_distance']:
                            signal = 'BUY' if distance_series.iloc[-1] < 0 else 'SELL'
                            opportunity[f'{ma_name}_signal'] = signal
                            opportunity[f'{ma_name}_strength'] = abs(distance_series.iloc[-1])
                        else:
                            opportunity[f'{ma_name}_strength'] = abs(distance_series.iloc[-1])
                
                # 4. Bollinger Bands Strategy
                if strategy in ['bollinger', 'all']:
                    bb_position = self.detect_bollinger_position(close_prices)
                    current_percent_b = bb_position['percent_b'].iloc[-1]
                    current_position = bb_position['position'].iloc[-1]
                    
                    opportunity['bollinger_percent_b'] = current_percent_b
                    opportunity['bollinger_position'] = current_position
                    opportunity['bollinger_signal'] = None
                    
                    if current_percent_b < 0:
                        opportunity['bollinger_signal'] = 'BUY'
                        opportunity['bollinger_strength'] = abs(current_percent_b)
                    elif current_percent_b > 1:
                        opportunity['bollinger_signal'] = 'SELL'
                        opportunity['bollinger_strength'] = current_percent_b - 1
                    else:
                        opportunity['bollinger_strength'] = min(current_percent_b, 1 - current_percent_b)
                
                # Calcular score combinado
                opportunity['composite_score'] = self._calculate_composite_score(opportunity, strategy)
                
                # Determinar señal final
                opportunity['final_signal'] = self._determine_final_signal(opportunity)
                
                opportunities.append(opportunity)
                
            except Exception as e:
                print(f"Error analizando {ticker}: {e}")
                continue
        
        if not opportunities:
            return pd.DataFrame()
        
        df_opportunities = pd.DataFrame(opportunities)
        
        # Ordenar por composite score (mayor primero para oportunidades de compra)
        df_opportunities = df_opportunities.sort_values(
            'composite_score', 
            ascending=False
        ).reset_index(drop=True)
        
        return df_opportunities
    
    def _calculate_composite_score(
        self, 
        opportunity: Dict, 
        strategy: str
    ) -> float:
        """
        Calcular score combinado basado en múltiples indicadores.
        
        Args:
            opportunity: Diccionario con métricas del activo
            strategy: Estrategia utilizada
            
        Returns:
            Score numérico (positivo = oportunidad de compra, negativo = venta)
        """
        score = 0.0
        weights = {'zscore': 0.25, 'rsi': 0.25, 'ma_distance': 0.25, 'bollinger': 0.25}
        
        # Z-Score contribution
        if 'zscore' in opportunity and opportunity.get('zscore') is not None:
            zscore = opportunity['zscore']
            # Z-score negativo (precio bajo) = score positivo
            score += weights['zscore'] * (-zscore) * 10
        
        # RSI contribution
        if 'rsi' in opportunity and opportunity.get('rsi') is not None:
            rsi = opportunity['rsi']
            # RSI bajo = score positivo
            if rsi < 30:
                score += weights['rsi'] * (30 - rsi) / 3
            elif rsi > 70:
                score -= weights['rsi'] * (rsi - 70) / 3
        
        # MA Distance contribution (usando MA de 50 días)
        if 'ma_50' in opportunity and opportunity.get('ma_50') is not None:
            ma_dist = opportunity['ma_50']
            # Precio debajo de MA = score positivo
            score += weights['ma_distance'] * (-ma_dist / 15)
        
        # Bollinger contribution
        if 'bollinger_percent_b' in opportunity and opportunity.get('bollinger_percent_b') is not None:
            percent_b = opportunity['bollinger_percent_b']
            # %B bajo = score positivo
            if percent_b < 0:
                score += weights['bollinger'] * abs(percent_b) * 2
            elif percent_b > 1:
                score -= weights['bollinger'] * (percent_b - 1) * 2
        
        return score
    
    def _determine_final_signal(self, opportunity: Dict) -> str:
        """
        Determinar señal final basada en consenso de indicadores.
        
        Args:
            opportunity: Diccionario con métricas y señales
            
        Returns:
            'STRONG BUY', 'BUY', 'HOLD', 'SELL', 'STRONG SELL'
        """
        buy_signals = 0
        sell_signals = 0
        
        signals_to_check = [
            'zscore_signal', 'rsi_signal', 
            'ma_20_signal', 'ma_50_signal', 'ma_200_signal',
            'bollinger_signal'
        ]
        
        for signal_key in signals_to_check:
            if signal_key in opportunity and opportunity[signal_key] is not None:
                if opportunity[signal_key] == 'BUY':
                    buy_signals += 1
                elif opportunity[signal_key] == 'SELL':
                    sell_signals += 1
        
        total_signals = buy_signals + sell_signals
        
        if total_signals == 0:
            return 'HOLD'
        
        buy_ratio = buy_signals / total_signals
        
        if buy_ratio >= 0.8:
            return 'STRONG BUY'
        elif buy_ratio >= 0.6:
            return 'BUY'
        elif buy_ratio <= 0.2:
            return 'STRONG SELL'
        elif buy_ratio <= 0.4:
            return 'SELL'
        else:
            return 'HOLD'
    
    def find_extreme_oversold(
        self,
        tickers: List[str],
        data_source,
        min_conditions: int = 2
    ) -> pd.DataFrame:
        """
        Encontrar activos en condiciones extremas de sobreventa.
        
        Args:
            tickers: Lista de tickers
            data_source: Instancia de data source
            min_conditions: Mínimo de indicadores que deben señalar sobreventa
            
        Returns:
            DataFrame con activos en sobreventa extrema
        """
        opportunities = self.screen_for_opportunities(
            tickers, 
            data_source, 
            strategy='all'
        )
        
        if opportunities.empty:
            return pd.DataFrame()
        
        # Filtrar por múltiples condiciones de sobreventa
        extreme_oversold = opportunities[
            (opportunities.get('zscore_signal') == 'BUY') |
            (opportunities.get('rsi_signal') == 'BUY') |
            (opportunities.get('bollinger_signal') == 'BUY')
        ]
        
        # Contar condiciones cumplidas
        def count_buy_conditions(row):
            count = 0
            if row.get('zscore_signal') == 'BUY':
                count += 1
            if row.get('rsi_signal') == 'BUY':
                count += 1
            if row.get('bollinger_signal') == 'BUY':
                count += 1
            if row.get('ma_50_signal') == 'BUY':
                count += 1
            if row.get('ma_200_signal') == 'BUY':
                count += 1
            return count
        
        extreme_oversold = extreme_oversold.copy()
        extreme_oversold['buy_conditions'] = extreme_oversold.apply(count_buy_conditions, axis=1)
        
        # Filtrar por mínimo de condiciones
        extreme_oversold = extreme_oversold[
            extreme_oversold['buy_conditions'] >= min_conditions
        ]
        
        return extreme_oversold.sort_values('composite_score', ascending=False)
