"""
Analizador técnico para evaluación de tendencias, momentum y patrones.
Incluye indicadores técnicos, soportes/resistencias y señales de trading.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime


class TechnicalAnalyzer:
    """
    Analizador técnico para evaluar tendencias, momentum y puntos de entrada/salida.
    
    Indicadores implementados:
    - Medias móviles (SMA, EMA)
    - RSI, MACD, Estocástico
    - Bandas de Bollinger
    - ADX, ATR
    - Volumen y OBV
    - Soportes y resistencias
    """
    
    def __init__(self):
        pass
    
    def analyze_technicals(self, ticker: str, data_source) -> Dict:
        """
        Realizar análisis técnico completo.
        
        Args:
            ticker: Símbolo del activo
            data_source: Instancia de YahooFinanceData
            
        Returns:
            Diccionario con análisis técnico completo
        """
        # Obtener datos históricos
        data = data_source.get_historical_data(ticker, period='2y', interval='1d')
        
        if data.empty:
            return {'error': 'No se pudieron obtener datos históricos'}
        
        analysis = {
            'ticker': ticker,
            'timestamp': datetime.now(),
            'current_price': data['Close'].iloc[-1],
            'trend': self._analyze_trend(data),
            'momentum': self._analyze_momentum(data),
            'volatility': self._analyze_volatility(data),
            'volume': self._analyze_volume(data),
            'support_resistance': self._identify_support_resistance(data),
            'signals': self._generate_signals(data)
        }
        
        return analysis
    
    def _analyze_trend(self, data: pd.DataFrame) -> Dict:
        """Analizar tendencia usando medias móviles."""
        close = data['Close']
        
        # Calcular medias móviles
        sma_20 = close.rolling(20).mean()
        sma_50 = close.rolling(50).mean()
        sma_200 = close.rolling(200).mean()
        ema_12 = close.ewm(span=12).mean()
        ema_26 = close.ewm(span=26).mean()
        
        current_price = close.iloc[-1]
        
        # Determinar tendencia
        trend_scores = {
            'short_term': 0,  # Basado en SMA20
            'medium_term': 0,  # Basado en SMA50
            'long_term': 0     # Basado en SMA200
        }
        
        # Short term
        if current_price > sma_20.iloc[-1]:
            trend_scores['short_term'] = 1
        elif current_price < sma_20.iloc[-1]:
            trend_scores['short_term'] = -1
        
        # Medium term
        if current_price > sma_50.iloc[-1]:
            trend_scores['medium_term'] = 1
        elif current_price < sma_50.iloc[-1]:
            trend_scores['medium_term'] = -1
        
        # Long term
        if current_price > sma_200.iloc[-1]:
            trend_scores['long_term'] = 1
        elif current_price < sma_200.iloc[-1]:
            trend_scores['long_term'] = -1
        
        # Golden/Death cross detection
        golden_cross = False
        death_cross = False
        
        if len(sma_50) > 1 and len(sma_200) > 1:
            if sma_50.iloc[-1] > sma_200.iloc[-1] and sma_50.iloc[-2] <= sma_200.iloc[-2]:
                golden_cross = True
            elif sma_50.iloc[-1] < sma_200.iloc[-1] and sma_50.iloc[-2] >= sma_200.iloc[-2]:
                death_cross = True
        
        overall_trend = 'BULLISH' if sum(trend_scores.values()) > 0 else 'BEARISH' if sum(trend_scores.values()) < 0 else 'NEUTRAL'
        
        return {
            'sma_20': sma_20.iloc[-1],
            'sma_50': sma_50.iloc[-1],
            'sma_200': sma_200.iloc[-1],
            'ema_12': ema_12.iloc[-1],
            'ema_26': ema_26.iloc[-1],
            'price_vs_sma20': ((current_price - sma_20.iloc[-1]) / sma_20.iloc[-1]) * 100,
            'price_vs_sma50': ((current_price - sma_50.iloc[-1]) / sma_50.iloc[-1]) * 100,
            'price_vs_sma200': ((current_price - sma_200.iloc[-1]) / sma_200.iloc[-1]) * 100,
            'trend_scores': trend_scores,
            'overall_trend': overall_trend,
            'golden_cross': golden_cross,
            'death_cross': death_cross
        }
    
    def _analyze_momentum(self, data: pd.DataFrame) -> Dict:
        """Analizar momentum usando RSI, MACD, Estocástico."""
        close = data['Close']
        
        # RSI
        rsi = self._calculate_rsi(close, period=14)
        current_rsi = rsi.iloc[-1]
        
        # MACD
        macd_line, signal_line, histogram = self._calculate_macd(close)
        
        # Estocástico
        k_line, d_line = self._calculate_stochastic(data)
        
        # Williams %R
        williams_r = self._calculate_williams_r(data)
        
        # Interpretación
        rsi_signal = 'OVERBOUGHT' if current_rsi > 70 else 'OVERSOLD' if current_rsi < 30 else 'NEUTRAL'
        
        macd_signal = 'BULLISH' if histogram.iloc[-1] > 0 else 'BEARISH'
        macd_crossover = None
        if len(histogram) > 1:
            if histogram.iloc[-1] > 0 and histogram.iloc[-2] <= 0:
                macd_crossover = 'BULLISH_CROSS'
            elif histogram.iloc[-1] < 0 and histogram.iloc[-2] >= 0:
                macd_crossover = 'BEARISH_CROSS'
        
        stochastic_signal = 'OVERBOUGHT' if k_line.iloc[-1] > 80 else 'OVERSOLD' if k_line.iloc[-1] < 20 else 'NEUTRAL'
        
        return {
            'rsi': current_rsi,
            'rsi_signal': rsi_signal,
            'macd_line': macd_line.iloc[-1],
            'signal_line': signal_line.iloc[-1],
            'histogram': histogram.iloc[-1],
            'macd_signal': macd_signal,
            'macd_crossover': macd_crossover,
            'stochastic_k': k_line.iloc[-1],
            'stochastic_d': d_line.iloc[-1],
            'stochastic_signal': stochastic_signal,
            'williams_r': williams_r.iloc[-1] if isinstance(williams_r, pd.Series) else williams_r
        }
    
    def _analyze_volatility(self, data: pd.DataFrame) -> Dict:
        """Analizar volatilidad usando Bandas de Bollinger y ATR."""
        close = data['Close']
        high = data['High']
        low = data['Low']
        
        # Bandas de Bollinger
        bb_upper, bb_middle, bb_lower = self._calculate_bollinger_bands(close)
        
        current_price = close.iloc[-1]
        percent_b = (current_price - bb_lower.iloc[-1]) / (bb_upper.iloc[-1] - bb_lower.iloc[-1])
        
        bandwidth = (bb_upper.iloc[-1] - bb_lower.iloc[-1]) / bb_middle.iloc[-1]
        
        # ATR (Average True Range)
        atr = self._calculate_atr(high, low, close, period=14)
        
        # Volatilidad histórica
        returns = close.pct_change()
        hist_vol = returns.std() * np.sqrt(252)  # Annualizada
        
        # Interpretación
        bb_position = 'ABOVE_UPPER' if percent_b > 1 else 'BELOW_LOWER' if percent_b < 0 else 'WITHIN_BANDS'
        volatility_regime = 'HIGH' if bandwidth > 0.15 else 'LOW' if bandwidth < 0.05 else 'NORMAL'
        
        return {
            'bb_upper': bb_upper.iloc[-1],
            'bb_middle': bb_middle.iloc[-1],
            'bb_lower': bb_lower.iloc[-1],
            'percent_b': percent_b,
            'bandwidth': bandwidth,
            'bb_position': bb_position,
            'atr': atr.iloc[-1] if isinstance(atr, pd.Series) else atr,
            'historical_volatility': hist_vol,
            'volatility_regime': volatility_regime
        }
    
    def _analyze_volume(self, data: pd.DataFrame) -> Dict:
        """Analizar volumen y flujo de dinero."""
        close = data['Close']
        volume = data['Volume']
        
        # Volumen promedio
        avg_volume_20 = volume.rolling(20).mean()
        avg_volume_50 = volume.rolling(50).mean()
        
        current_volume = volume.iloc[-1]
        
        # Volume ratio
        volume_ratio = current_volume / avg_volume_20.iloc[-1] if avg_volume_20.iloc[-1] > 0 else 1
        
        # OBV (On-Balance Volume)
        obv = self._calculate_obv(close, volume)
        
        # Volume trend
        volume_trend = 'INCREASING' if current_volume > avg_volume_20.iloc[-1] * 1.2 else \
                       'DECREASING' if current_volume < avg_volume_20.iloc[-1] * 0.8 else 'NORMAL'
        
        # Money Flow Index (simplificado)
        mfi = self._calculate_mfi(data)
        
        return {
            'current_volume': current_volume,
            'avg_volume_20': avg_volume_20.iloc[-1],
            'avg_volume_50': avg_volume_50.iloc[-1],
            'volume_ratio': volume_ratio,
            'obv': obv.iloc[-1] if isinstance(obv, pd.Series) else obv,
            'volume_trend': volume_trend,
            'mfi': mfi
        }
    
    def _identify_support_resistance(self, data: pd.DataFrame) -> Dict:
        """Identificar niveles de soporte y resistencia."""
        close = data['Close']
        high = data['High']
        low = data['Low']
        
        # Usar máximos/mínimos recientes
        lookback = 60  # días
        
        recent_highs = high.rolling(lookback).max()
        recent_lows = low.rolling(lookback).min()
        
        # Pivots
        pivot_points = []
        for i in range(lookback, len(data)):
            if high.iloc[i] == recent_highs.iloc[i]:
                pivot_points.append(('resistance', high.iloc[i], data.index[i]))
            if low.iloc[i] == recent_lows.iloc[i]:
                pivot_points.append(('support', low.iloc[i], data.index[i]))
        
        # Ordenar y seleccionar los más relevantes
        resistances = sorted([p[1] for p in pivot_points if p[0] == 'resistance'], reverse=True)[:3]
        supports = sorted([p[1] for p in pivot_points if p[0] == 'support'])[:3]
        
        # Añadir medias móviles como soporte/resistencia dinámica
        sma_50 = close.rolling(50).mean().iloc[-1]
        sma_200 = close.rolling(200).mean().iloc[-1]
        
        current_price = close.iloc[-1]
        
        return {
            'resistances': resistances,
            'supports': supports,
            'dynamic_resistance': sma_50 if current_price < sma_50 else sma_200,
            'dynamic_support': sma_50 if current_price > sma_50 else sma_200,
            'nearest_resistance': min(resistances) if resistances and min(resistances) > current_price else None,
            'nearest_support': max(supports) if supports and max(supports) < current_price else None
        }
    
    def _generate_signals(self, data: pd.DataFrame) -> Dict:
        """Generar señales de trading basadas en múltiples indicadores."""
        trend = self._analyze_trend(data)
        momentum = self._analyze_momentum(data)
        volatility = self._analyze_volatility(data)
        volume = self._analyze_volume(data)
        
        buy_signals = 0
        sell_signals = 0
        
        # Trend signals
        if trend['overall_trend'] == 'BULLISH':
            buy_signals += 2
        elif trend['overall_trend'] == 'BEARISH':
            sell_signals += 2
        
        if trend['golden_cross']:
            buy_signals += 3
        if trend['death_cross']:
            sell_signals += 3
        
        # Momentum signals
        if momentum['rsi_signal'] == 'OVERSOLD':
            buy_signals += 2
        elif momentum['rsi_signal'] == 'OVERBOUGHT':
            sell_signals += 2
        
        if momentum['macd_signal'] == 'BULLISH':
            buy_signals += 1
        elif momentum['macd_signal'] == 'BEARISH':
            sell_signals += 1
        
        if momentum['macd_crossover'] == 'BULLISH_CROSS':
            buy_signals += 2
        elif momentum['macd_crossover'] == 'BEARISH_CROSS':
            sell_signals += 2
        
        if momentum['stochastic_signal'] == 'OVERSOLD':
            buy_signals += 1
        elif momentum['stochastic_signal'] == 'OVERBOUGHT':
            sell_signals += 1
        
        # Volatility signals
        if volatility['bb_position'] == 'BELOW_LOWER':
            buy_signals += 2
        elif volatility['bb_position'] == 'ABOVE_UPPER':
            sell_signals += 2
        
        # Volume signals
        if volume['volume_trend'] == 'INCREASING' and trend['overall_trend'] == 'BULLISH':
            buy_signals += 1
        elif volume['volume_trend'] == 'DECREASING' and trend['overall_trend'] == 'BULLISH':
            sell_signals += 1
        
        # Determinar señal final
        total_signals = buy_signals + sell_signals
        
        if total_signals == 0:
            final_signal = 'NEUTRAL'
            confidence = 0
        else:
            buy_ratio = buy_signals / total_signals
            
            if buy_ratio >= 0.7:
                final_signal = 'STRONG BUY'
                confidence = int(buy_ratio * 100)
            elif buy_ratio >= 0.55:
                final_signal = 'BUY'
                confidence = int(buy_ratio * 100)
            elif buy_ratio <= 0.3:
                final_signal = 'STRONG SELL'
                confidence = int((1 - buy_ratio) * 100)
            elif buy_ratio <= 0.45:
                final_signal = 'SELL'
                confidence = int((1 - buy_ratio) * 100)
            else:
                final_signal = 'NEUTRAL'
                confidence = 50
        
        return {
            'buy_signals': buy_signals,
            'sell_signals': sell_signals,
            'final_signal': final_signal,
            'confidence': confidence,
            'entry_zone': self._suggest_entry_zone(data, volatility),
            'stop_loss': self._suggest_stop_loss(data, volatility),
            'take_profit': self._suggest_take_profit(data, volatility)
        }
    
    def _suggest_entry_zone(self, data: pd.DataFrame, volatility: Dict) -> Tuple[float, float]:
        """Sugerir zona de entrada."""
        current_price = data['Close'].iloc[-1]
        bb_lower = volatility['bb_lower']
        support_levels = self._identify_support_resistance(data)['supports']
        
        # Zona de entrada: cerca de soporte o banda inferior
        entry_low = min(bb_lower, min(support_levels)) if support_levels else bb_lower
        entry_high = current_price * 0.98  # 2% por debajo del precio actual
        
        return (entry_low, entry_high)
    
    def _suggest_stop_loss(self, data: pd.DataFrame, volatility: Dict) -> float:
        """Sugerir nivel de stop loss."""
        current_price = data['Close'].iloc[-1]
        atr = volatility['atr']
        support_levels = self._identify_support_resistance(data)['supports']
        
        # Stop loss: 2x ATR por debajo o bajo el último soporte
        stop_loss_atr = current_price - (2 * atr)
        stop_loss_support = max(support_levels) * 0.98 if support_levels else stop_loss_atr
        
        return min(stop_loss_atr, stop_loss_support)
    
    def _suggest_take_profit(self, data: pd.DataFrame, volatility: Dict) -> Tuple[float, float]:
        """Sugerir niveles de take profit."""
        current_price = data['Close'].iloc[-1]
        resistance_levels = self._identify_support_resistance(data)['resistances']
        
        tp1 = current_price * 1.05  # 5% gain
        tp2 = min(resistance_levels) * 0.98 if resistance_levels and min(resistance_levels) > current_price else current_price * 1.10
        
        return (tp1, tp2)
    
    # Helper methods para cálculos técnicos
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def _calculate_macd(self, prices: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
        ema_12 = prices.ewm(span=12).mean()
        ema_26 = prices.ewm(span=26).mean()
        macd_line = ema_12 - ema_26
        signal_line = macd_line.ewm(span=9).mean()
        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram
    
    def _calculate_stochastic(self, data: pd.DataFrame, k_period: int = 14, d_period: int = 3) -> Tuple[pd.Series, pd.Series]:
        low_min = data['Low'].rolling(k_period).min()
        high_max = data['High'].rolling(k_period).max()
        k_line = 100 * (data['Close'] - low_min) / (high_max - low_min)
        d_line = k_line.rolling(d_period).mean()
        return k_line, d_line
    
    def _calculate_williams_r(self, data: pd.DataFrame, period: int = 14) -> pd.Series:
        high_max = data['High'].rolling(period).max()
        low_min = data['Low'].rolling(period).min()
        williams_r = -100 * (high_max - data['Close']) / (high_max - low_min)
        return williams_r
    
    def _calculate_bollinger_bands(self, prices: pd.Series, window: int = 20, num_std: float = 2) -> Tuple[pd.Series, pd.Series, pd.Series]:
        middle = prices.rolling(window).mean()
        std = prices.rolling(window).std()
        upper = middle + (num_std * std)
        lower = middle - (num_std * std)
        return upper, middle, lower
    
    def _calculate_atr(self, high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        prev_close = close.shift(1)
        tr1 = high - low
        tr2 = abs(high - prev_close)
        tr3 = abs(low - prev_close)
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(period).mean()
        return atr
    
    def _calculate_obv(self, close: pd.Series, volume: pd.Series) -> pd.Series:
        direction = np.sign(close.diff())
        obv = (direction * volume).cumsum()
        return obv
    
    def _calculate_mfi(self, data: pd.DataFrame, period: int = 14) -> float:
        typical_price = (data['High'] + data['Low'] + data['Close']) / 3
        money_flow = typical_price * data['Volume']
        
        delta = typical_price.diff()
        positive_flow = money_flow.where(delta > 0, 0).rolling(period).sum()
        negative_flow = money_flow.where(delta < 0, 0).rolling(period).sum()
        
        mfi = 100 - (100 / (1 + positive_flow / negative_flow))
        return mfi.iloc[-1] if isinstance(mfi, pd.Series) else mfi
