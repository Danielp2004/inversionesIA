"""
Analizador cuantitativo para métricas estadísticas y oportunidades basadas en datos.
Incluye análisis de reversión a la media, volatilidad, correlaciones y factores de riesgo.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from scipy import stats


class QuantitativeAnalyzer:
    """
    Analizador cuantitativo para identificar oportunidades basadas en estadísticas.
    
    Métricas implementadas:
    - Reversión a la media (Z-Score)
    - Volatilidad histórica y realizada
    - Ratio de Sharpe, Sortino
    - Correlaciones y Beta
    - Análisis de distribución de retornos
    - Factores de riesgo
    """
    
    def __init__(self):
        self.risk_free_rate = 0.045  # Tasa libre de riesgo anual
    
    def analyze_quantitative(self, ticker: str, data_source) -> Dict:
        """
        Realizar análisis cuantitativo completo.
        
        Args:
            ticker: Símbolo del activo
            data_source: Instancia de YahooFinanceData
            
        Returns:
            Diccionario con análisis cuantitativo completo
        """
        # Obtener datos históricos
        data = data_source.get_historical_data(ticker, period='2y', interval='1d')
        
        if data.empty:
            return {'error': 'No se pudieron obtener datos históricos'}
        
        analysis = {
            'ticker': ticker,
            'timestamp': datetime.now(),
            'mean_reversion': self._analyze_mean_reversion(data),
            'volatility': self._analyze_volatility(data),
            'statistics': self._calculate_statistics(data),
            'risk_metrics': self._calculate_risk_metrics(data),
            'distribution': self._analyze_distribution(data)
        }
        
        return analysis
    
    def _analyze_mean_reversion(self, data: pd.DataFrame) -> Dict:
        """Analizar oportunidad de reversión a la media."""
        close = data['Close']
        
        # Z-Score con diferentes ventanas
        zscore_20 = self._calculate_zscore(close, window=20)
        zscore_50 = self._calculate_zscore(close, window=50)
        zscore_200 = self._calculate_zscore(close, window=200)
        
        current_zscore_20 = zscore_20.iloc[-1]
        current_zscore_50 = zscore_50.iloc[-1]
        current_zscore_200 = zscore_200.iloc[-1]
        
        # Distancia a medias móviles
        ma_20 = close.rolling(20).mean().iloc[-1]
        ma_50 = close.rolling(50).mean().iloc[-1]
        ma_200 = close.rolling(200).mean().iloc[-1]
        
        current_price = close.iloc[-1]
        
        dist_ma_20 = ((current_price - ma_20) / ma_20) * 100
        dist_ma_50 = ((current_price - ma_50) / ma_50) * 100
        dist_ma_200 = ((current_price - ma_200) / ma_200) * 100
        
        # Determinar señal de reversión
        signal = 'NEUTRAL'
        strength = 0
        
        # Si múltiples Z-Scores indican sobreventa extrema
        if current_zscore_20 < -2 and current_zscore_50 < -1.5:
            signal = 'STRONG BUY (Oversold)'
            strength = min(abs(current_zscore_20) + abs(current_zscore_50), 10)
        elif current_zscore_20 > 2 and current_zscore_50 > 1.5:
            signal = 'STRONG SELL (Overbought)'
            strength = min(abs(current_zscore_20) + abs(current_zscore_50), 10)
        elif current_zscore_20 < -1.5:
            signal = 'BUY (Oversold)'
            strength = abs(current_zscore_20)
        elif current_zscore_20 > 1.5:
            signal = 'SELL (Overbought)'
            strength = abs(current_zscore_20)
        
        # Probabilidad de reversión (basada en histórico)
        reversion_prob = self._estimate_reversion_probability(close, current_zscore_20)
        
        return {
            'zscore_20': current_zscore_20,
            'zscore_50': current_zscore_50,
            'zscore_200': current_zscore_200,
            'dist_ma_20': dist_ma_20,
            'dist_ma_50': dist_ma_50,
            'dist_ma_200': dist_ma_200,
            'signal': signal,
            'strength': strength,
            'reversion_probability': reversion_prob,
            'mean_price_20': ma_20,
            'mean_price_50': ma_50,
            'mean_price_200': ma_200
        }
    
    def _analyze_volatility(self, data: pd.DataFrame) -> Dict:
        """Analizar volatilidad desde múltiples perspectivas."""
        close = data['Close']
        high = data['High']
        low = data['Low']
        
        returns = close.pct_change().dropna()
        
        # Volatilidad histórica (anualizada)
        hist_vol_daily = returns.std()
        hist_vol_annual = hist_vol_daily * np.sqrt(252)
        
        # Volatilidad realizada (últimos 20 días)
        realized_vol_20 = returns.tail(20).std() * np.sqrt(252)
        
        # Volatilidad de Parkinson (usa High-Low)
        parkinson_vol = self._calculate_parkinson_volatility(high, low)
        
        # ATR (Average True Range)
        atr = self._calculate_atr(high, low, close)
        
        # Volatilidad relativa (vs propio histórico)
        vol_percentile = self._calculate_volatility_percentile(returns)
        
        # Régimen de volatilidad
        if vol_percentile > 80:
            regime = 'VERY HIGH'
        elif vol_percentile > 60:
            regime = 'HIGH'
        elif vol_percentile > 40:
            regime = 'NORMAL'
        elif vol_percentile > 20:
            regime = 'LOW'
        else:
            regime = 'VERY LOW'
        
        return {
            'historical_volatility': hist_vol_annual,
            'realized_volatility_20d': realized_vol_20,
            'parkinson_volatility': parkinson_vol.iloc[-1] if isinstance(parkinson_vol, pd.Series) else parkinson_vol,
            'atr': atr.iloc[-1] if isinstance(atr, pd.Series) else atr,
            'volatility_percentile': vol_percentile,
            'regime': regime,
            'vol_trend': 'INCREASING' if realized_vol_20 > hist_vol_annual else 'DECREASING'
        }
    
    def _calculate_statistics(self, data: pd.DataFrame) -> Dict:
        """Calcular estadísticas de retornos."""
        close = data['Close']
        returns = close.pct_change().dropna()
        
        # Retornos acumulados
        total_return = (close.iloc[-1] / close.iloc[0]) - 1
        
        # Retorno anualizado
        days = (data.index[-1] - data.index[0]).days
        annualized_return = (1 + total_return) ** (365 / days) - 1 if days > 0 else 0
        
        # Sharpe Ratio (asumiendo daily returns)
        excess_returns = returns - (self.risk_free_rate / 252)
        sharpe_ratio = np.sqrt(252) * excess_returns.mean() / returns.std() if returns.std() > 0 else 0
        
        # Sortino Ratio (solo volatilidad negativa)
        downside_returns = returns[returns < 0]
        downside_std = downside_returns.std()
        sortino_ratio = np.sqrt(252) * excess_returns.mean() / downside_std if downside_std > 0 else 0
        
        # Calmar Ratio (retorno / max drawdown)
        max_drawdown = self._calculate_max_drawdown(close)
        calmar_ratio = annualized_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        # Win rate (días positivos vs negativos)
        positive_days = (returns > 0).sum()
        total_days = len(returns)
        win_rate = positive_days / total_days if total_days > 0 else 0
        
        # Mejor/peor día
        best_day = returns.max()
        worst_day = returns.min()
        
        # Skewness y Kurtosis
        skewness = returns.skew()
        kurtosis = returns.kurtosis()
        
        return {
            'total_return': total_return,
            'annualized_return': annualized_return,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'calmar_ratio': calmar_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'best_day': best_day,
            'worst_day': worst_day,
            'skewness': skewness,
            'kurtosis': kurtosis,
            'avg_daily_return': returns.mean(),
            'avg_monthly_return': returns.resample('M').mean().mean() if len(returns) > 30 else returns.mean() * 21
        }
    
    def _calculate_risk_metrics(self, data: pd.DataFrame) -> Dict:
        """Calcular métricas de riesgo."""
        close = data['Close']
        returns = close.pct_change().dropna()
        
        # Value at Risk (VaR) - 95%
        var_95 = returns.quantile(0.05)
        var_99 = returns.quantile(0.01)
        
        # Expected Shortfall (CVaR)
        cvar_95 = returns[returns <= var_95].mean()
        cvar_99 = returns[returns <= var_99].mean()
        
        # Beta (vs SPY como proxy del mercado)
        # Nota: En producción calcular beta real vs benchmark
        beta = 1.0  # Placeholder
        
        # Maximum Drawdown
        max_drawdown = self._calculate_max_drawdown(close)
        
        # Ulcer Index (medida de dolor del drawdown)
        ulcer_index = self._calculate_ulcer_index(close)
        
        # Tail Risk Ratio
        tail_risk = abs(cvar_95) / returns.std() if returns.std() > 0 else 0
        
        return {
            'var_95': var_95,
            'var_99': var_99,
            'cvar_95': cvar_95,
            'cvar_99': cvar_99,
            'beta': beta,
            'max_drawdown': max_drawdown,
            'ulcer_index': ulcer_index,
            'tail_risk_ratio': tail_risk,
            'downside_deviation': returns[returns < 0].std(),
            'upside_capture': returns[returns > 0].mean() if (returns > 0).any() else 0
        }
    
    def _analyze_distribution(self, data: pd.DataFrame) -> Dict:
        """Analizar distribución de retornos."""
        close = data['Close']
        returns = close.pct_change().dropna()
        
        # Test de normalidad (Jarque-Bera)
        jb_stat, jb_pvalue = stats.jarque_bera(returns.dropna())
        is_normal = jb_pvalue > 0.05
        
        # Percentiles
        percentiles = {
            'p1': returns.quantile(0.01),
            'p5': returns.quantile(0.05),
            'p10': returns.quantile(0.10),
            'p25': returns.quantile(0.25),
            'p50': returns.quantile(0.50),
            'p75': returns.quantile(0.75),
            'p90': returns.quantile(0.90),
            'p95': returns.quantile(0.95),
            'p99': returns.quantile(0.99)
        }
        
        # Frecuencia de retornos extremos
        extreme_positive = (returns > 2 * returns.std()).sum()
        extreme_negative = (returns < -2 * returns.std()).sum()
        total = len(returns)
        
        return {
            'is_normal_distribution': is_normal,
            'jarque_bera_stat': jb_stat,
            'jarque_bera_pvalue': jb_pvalue,
            'percentiles': percentiles,
            'extreme_positive_count': extreme_positive,
            'extreme_negative_count': extreme_negative,
            'extreme_positive_pct': extreme_positive / total * 100 if total > 0 else 0,
            'extreme_negative_pct': extreme_negative / total * 100 if total > 0 else 0,
            'skewness': returns.skew(),
            'excess_kurtosis': returns.kurtosis()
        }
    
    # Helper methods
    def _calculate_zscore(self, prices: pd.Series, window: int = 20) -> pd.Series:
        """Calcular Z-Score de precios."""
        rolling_mean = prices.rolling(window=window).mean()
        rolling_std = prices.rolling(window=window).std()
        return (prices - rolling_mean) / rolling_std
    
    def _calculate_parkinson_volatility(
        self, 
        high: pd.Series, 
        low: pd.Series, 
        window: int = 20
    ) -> pd.Series:
        """Calcular volatilidad de Parkinson (usa High-Low)."""
        ln_hl = np.log(high / low)
        parkinson = np.sqrt((1 / (4 * np.log(2))) * (ln_hl ** 2).rolling(window).mean()) * np.sqrt(252)
        return parkinson
    
    def _calculate_atr(
        self, 
        high: pd.Series, 
        low: pd.Series, 
        close: pd.Series, 
        period: int = 14
    ) -> pd.Series:
        """Calcular Average True Range."""
        prev_close = close.shift(1)
        tr1 = high - low
        tr2 = abs(high - prev_close)
        tr3 = abs(low - prev_close)
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        return tr.rolling(period).mean()
    
    def _calculate_volatility_percentile(self, returns: pd.Series, window: int = 252) -> float:
        """Calcular percentil de volatilidad actual vs histórico."""
        if len(returns) < window:
            return 50.0
        
        # Volatilidad rolling
        rolling_vol = returns.rolling(20).std() * np.sqrt(252)
        
        current_vol = rolling_vol.iloc[-1]
        historical_vols = rolling_vol.dropna()
        
        percentile = (historical_vols < current_vol).sum() / len(historical_vols) * 100
        
        return percentile
    
    def _calculate_max_drawdown(self, prices: pd.Series) -> float:
        """Calcular máximo drawdown."""
        peak = prices.expanding().max()
        drawdown = (prices - peak) / peak
        return drawdown.min()
    
    def _calculate_ulcer_index(self, prices: pd.Series, window: int = 21) -> float:
        """Calcular Ulcer Index (medida de dolor del drawdown)."""
        peak = prices.expanding().max()
        drawdown_pct = (prices - peak) / peak * 100
        
        # Square of drawdowns
        squared_dd = drawdown_pct ** 2
        
        # Rolling mean of squared drawdowns
        mean_squared_dd = squared_dd.rolling(window).mean()
        
        # Square root
        ulcer_index = np.sqrt(mean_squared_dd)
        
        return ulcer_index.iloc[-1]
    
    def _estimate_reversion_probability(
        self, 
        prices: pd.Series, 
        current_zscore: float,
        lookback: int = 252
    ) -> float:
        """
        Estimar probabilidad de reversión basada en histórico.
        
        Args:
            prices: Serie de precios
            current_zscore: Z-Score actual
            lookback: Período de lookback
            
        Returns:
            Probabilidad estimada de reversión (0-1)
        """
        if len(prices) < lookback:
            return 0.5
        
        # Calcular Z-Scores históricos
        zscores = self._calculate_zscore(prices, window=20).dropna()
        
        # Encontrar instancias similares en el pasado
        similar_instances = abs(zscores - current_zscore) < 0.5
        
        if similar_instances.sum() < 5:
            # No hay suficientes instancias similares
            # Usar distribución normal como aproximación
            from scipy.stats import norm
            prob = 2 * (1 - norm.cdf(abs(current_zscore)))
            return prob
        
        # Calcular cuántas de esas instancias revertieron en los próximos N días
        reversion_window = 10  # días
        reverted_count = 0
        
        indices = zscores[similar_instances].index
        
        for idx in indices:
            idx_pos = zscores.index.get_loc(idx)
            if idx_pos + reversion_window < len(zscores):
                future_zscore = zscores.iloc[idx_pos + reversion_window]
                # Consideramos que revirtió si el Z-Score se acercó a 0
                if abs(future_zscore) < abs(current_zscore):
                    reverted_count += 1
        
        probability = reverted_count / len(indices) if len(indices) > 0 else 0.5
        
        return probability
