"""
Analizador comprehensivo que combina análisis fundamental, técnico, cuantitativo y cualitativo.
Genera recomendación de inversión con precio justo, ratio riesgo/beneficio y decisión de entrada.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass


@dataclass
class InvestmentDecision:
    """Clase para representar una decisión de inversión."""
    ticker: str
    action: str  # BUY, HOLD, SELL
    confidence: float  # 0-100
    fair_value: float
    current_price: float
    upside_downside: float
    risk_reward_ratio: float
    stop_loss: float
    take_profit: float
    position_size_recommendation: float  # % del portafolio
    reasoning: Dict
    timestamp: datetime


class ComprehensiveAnalyzer:
    """
    Analizador comprehensivo que integra múltiples enfoques para decisiones de inversión.
    
    Combina:
    1. Análisis Fundamental (valoración intrínseca)
    2. Análisis Técnico (timing de entrada)
    3. Análisis Cuantitativo (métricas estadísticas)
    4. Análisis Cualitativo (IA para sentimiento y factores cualitativos)
    """
    
    def __init__(self):
        from src.analyzers.fundamental_analyzer import FundamentalAnalyzer
        from src.analyzers.technical_analyzer import TechnicalAnalyzer
        from src.analyzers.quantitative_analyzer import QuantitativeAnalyzer
        
        self.fundamental = FundamentalAnalyzer()
        self.technical = TechnicalAnalyzer()
        self.quantitative = QuantitativeAnalyzer()
    
    def analyze(
        self,
        ticker: str,
        data_source=None,
        include_ai: bool = True
    ) -> 'ComprehensiveAnalysis':
        """
        Realizar análisis completo de un activo.
        
        Args:
            ticker: Símbolo del activo
            data_source: Instancia de YahooFinanceData (opcional, se crea si no se proporciona)
            include_ai: Incluir análisis cualitativo con IA
            
        Returns:
            Objeto ComprehensiveAnalysis con todos los resultados
        """
        if data_source is None:
            from src.data_sources.yahoo_finance_data import YahooFinanceData
            data_source = YahooFinanceData()
        
        # 1. Análisis Fundamental
        fundamental_analysis = self.fundamental.analyze_financials(ticker, data_source)
        fair_value_analysis = self.fundamental.calculate_fair_value(ticker, data_source)
        
        # 2. Análisis Técnico
        technical_analysis = self.technical.analyze_technicals(ticker, data_source)
        
        # 3. Análisis Cuantitativo
        quantitative_analysis = self.quantitative.analyze_quantitative(ticker, data_source)
        
        # 4. Análisis Cualitativo (IA)
        qualitative_analysis = {}
        if include_ai:
            qualitative_analysis = self._analyze_qualitative(ticker, data_source)
        
        # Crear objeto de análisis completo
        analysis = ComprehensiveAnalysis(
            ticker=ticker,
            fundamental=fundamental_analysis,
            fair_value=fair_value_analysis,
            technical=technical_analysis,
            quantitative=quantitative_analysis,
            qualitative=qualitative_analysis,
            timestamp=datetime.now()
        )
        
        return analysis
    
    def get_investment_decision(
        self,
        analysis: 'ComprehensiveAnalysis',
        risk_tolerance: str = 'MODERATE'
    ) -> InvestmentDecision:
        """
        Generar decisión de inversión basada en análisis completo.
        
        Args:
            analysis: Objeto ComprehensiveAnalysis
            risk_tolerance: Tolerancia al riesgo ('CONSERVATIVE', 'MODERATE', 'AGGRESSIVE')
            
        Returns:
            InvestmentDecision con recomendación detallada
        """
        ticker = analysis.ticker
        
        # Obtener métricas clave
        current_price = analysis.fair_value.get('current_price', 0)
        fair_value = analysis.fair_value.get('consensus_fair_value', current_price)
        
        # Calcular upside/downside
        if current_price and current_price > 0:
            upside_downside = (fair_value - current_price) / current_price
        else:
            upside_downside = 0
        
        # Scores por categoría
        fundamental_score = self._calculate_fundamental_score(analysis)
        technical_score = self._calculate_technical_score(analysis)
        quantitative_score = self._calculate_quantitative_score(analysis)
        qualitative_score = self._calculate_qualitative_score(analysis)
        
        # Ponderar scores según importancia
        weights = {
            'fundamental': 0.35,
            'technical': 0.25,
            'quantitative': 0.25,
            'qualitative': 0.15
        }
        
        composite_score = (
            fundamental_score * weights['fundamental'] +
            technical_score * weights['technical'] +
            quantitative_score * weights['quantitative'] +
            qualitative_score * weights['qualitative']
        )
        
        # Ajustar por tolerancia al riesgo
        if risk_tolerance == 'CONSERVATIVE':
            # Mayor peso a fundamental, menor a técnico
            weights['fundamental'] = 0.50
            weights['technical'] = 0.15
        elif risk_tolerance == 'AGGRESSIVE':
            # Mayor peso a técnico y quantitative
            weights['fundamental'] = 0.25
            weights['technical'] = 0.35
        
        # Recalcular con pesos ajustados
        composite_score_adjusted = (
            fundamental_score * weights['fundamental'] +
            technical_score * weights['technical'] +
            quantitative_score * weights['quantitative'] +
            qualitative_score * weights['qualitative']
        )
        
        # Determinar acción
        if composite_score_adjusted >= 0.75:
            action = 'STRONG BUY'
        elif composite_score_adjusted >= 0.60:
            action = 'BUY'
        elif composite_score_adjusted >= 0.45:
            action = 'HOLD'
        elif composite_score_adjusted >= 0.30:
            action = 'SELL'
        else:
            action = 'STRONG SELL'
        
        # Calcular confianza
        confidence = int(composite_score_adjusted * 100)
        
        # Calcular ratio riesgo/beneficio
        technical_signals = analysis.technical.get('signals', {})
        stop_loss = technical_signals.get('stop_loss') or (current_price * 0.90 if current_price else 0)
        take_profit_targets = technical_signals.get('take_profit', (current_price * 1.05 if current_price else 0, current_price * 1.10 if current_price else 0))
        take_profit = take_profit_targets[1] if isinstance(take_profit_targets, tuple) else (take_profit_targets or (current_price * 1.10 if current_price else 0))
        
        if stop_loss and current_price and stop_loss < current_price:
            risk = current_price - stop_loss
            reward = (take_profit - current_price) if take_profit else ((fair_value - current_price) if fair_value else 0)
            risk_reward_ratio = reward / risk if risk > 0 else 0
        else:
            risk_reward_ratio = upside_downside / 0.10 if upside_downside and upside_downside > 0 else 0
        
        # Recomendación de tamaño de posición
        position_size = self._calculate_position_size(
            composite_score_adjusted,
            risk_reward_ratio,
            risk_tolerance
        )
        
        # Generar razonamiento
        reasoning = {
            'fundamental_score': fundamental_score,
            'technical_score': technical_score,
            'quantitative_score': quantitative_score,
            'qualitative_score': qualitative_score,
            'composite_score': composite_score_adjusted,
            'key_strengths': self._identify_strengths(analysis),
            'key_risks': self._identify_risks(analysis),
            'catalysts': self._identify_catalysts(analysis)
        }
        
        decision = InvestmentDecision(
            ticker=ticker,
            action=action,
            confidence=confidence,
            fair_value=fair_value,
            current_price=current_price,
            upside_downside=upside_downside,
            risk_reward_ratio=risk_reward_ratio,
            stop_loss=stop_loss,
            take_profit=take_profit,
            position_size_recommendation=position_size,
            reasoning=reasoning,
            timestamp=datetime.now()
        )
        
        return decision
    
    def _calculate_fundamental_score(self, analysis: 'ComprehensiveAnalysis') -> float:
        """Calcular score fundamental (0-1)."""
        score = 0.0
        
        # Score de valoración (upside)
        upside = analysis.fair_value.get('upside_downside') or 0
        if upside > 0.30:
            score += 0.4
        elif upside > 0.15:
            score += 0.3
        elif upside > 0.05:
            score += 0.2
        elif upside > 0:
            score += 0.1
        
        # Score de salud financiera
        financials = analysis.fundamental
        if financials:
            profitability = financials.get('profitability', {}).get('score', 0.5) or 0.5
            liquidity = financials.get('liquidity', {}).get('score', 0.5) or 0.5
            leverage = financials.get('leverage', {}).get('score', 0.5) or 0.5
            
            score += 0.2 * profitability
            score += 0.2 * liquidity
            score += 0.2 * leverage
        
        return min(score, 1.0)
    
    def _calculate_technical_score(self, analysis: 'ComprehensiveAnalysis') -> float:
        """Calcular score técnico (0-1)."""
        score = 0.0
        
        signals = analysis.technical.get('signals', {})
        final_signal = signals.get('final_signal', 'NEUTRAL')
        
        if final_signal == 'STRONG BUY':
            score += 0.5
        elif final_signal == 'BUY':
            score += 0.35
        elif final_signal == 'NEUTRAL':
            score += 0.2
        elif final_signal == 'SELL':
            score += 0.1
        # STRONG SELL = 0
        
        # Trend score
        trend = analysis.technical.get('trend', {})
        overall_trend = trend.get('overall_trend', 'NEUTRAL')
        
        if overall_trend == 'BULLISH':
            score += 0.3
        elif overall_trend == 'NEUTRAL':
            score += 0.15
        
        # Momentum score
        momentum = analysis.technical.get('momentum', {})
        rsi = momentum.get('rsi', 50)
        
        if 30 <= rsi <= 70:
            score += 0.2
        elif rsi < 30:  # Oversold puede ser oportunidad
            score += 0.25
        
        return min(score, 1.0)
    
    def _calculate_quantitative_score(self, analysis: 'ComprehensiveAnalysis') -> float:
        """Calcular score cuantitativo (0-1)."""
        score = 0.0
        
        quant = analysis.quantitative
        
        # Mean reversion opportunity
        mr_opportunity = quant.get('mean_reversion', {})
        if mr_opportunity:
            zscore = mr_opportunity.get('zscore', 0)
            if zscore < -2:
                score += 0.4
            elif zscore < -1:
                score += 0.25
            elif abs(zscore) <= 1:
                score += 0.15
        
        # Volatility score
        volatility = quant.get('volatility', {})
        vol_regime = volatility.get('regime', 'NORMAL')
        
        if vol_regime == 'LOW':
            score += 0.2  # Menor riesgo
        elif vol_regime == 'NORMAL':
            score += 0.15
        
        # Statistical metrics
        stats = quant.get('statistics', {})
        sharpe = stats.get('sharpe_ratio', 0)
        
        if sharpe > 1.5:
            score += 0.4
        elif sharpe > 1.0:
            score += 0.3
        elif sharpe > 0.5:
            score += 0.2
        
        return min(score, 1.0)
    
    def _calculate_qualitative_score(self, analysis: 'ComprehensiveAnalysis') -> float:
        """Calcular score cualitativo (0-1)."""
        qualitative = analysis.qualitative
        
        if not qualitative:
            return 0.5  # Neutral si no hay análisis cualitativo
        
        # Sentiment score
        sentiment = qualitative.get('sentiment', {})
        sentiment_score = sentiment.get('overall_score', 0.5)
        
        # Moat/competitive advantage
        moat = qualitative.get('moat', {})
        moat_score = moat.get('strength', 0.5)
        
        # Management quality
        management = qualitative.get('management', {})
        management_score = management.get('quality', 0.5)
        
        score = (sentiment_score * 0.4 + moat_score * 0.35 + management_score * 0.25)
        
        return min(score, 1.0)
    
    def _calculate_position_size(
        self,
        composite_score: float,
        risk_reward_ratio: float,
        risk_tolerance: str
    ) -> float:
        """Calcular tamaño de posición recomendado (% del portafolio)."""
        base_size = 5.0  # 5% base
        
        # Ajustar por composite score
        if composite_score >= 0.75:
            base_size *= 2.0
        elif composite_score >= 0.60:
            base_size *= 1.5
        elif composite_score >= 0.45:
            base_size *= 1.0
        else:
            base_size *= 0.5
        
        # Ajustar por risk/reward
        if risk_reward_ratio >= 3.0:
            base_size *= 1.3
        elif risk_reward_ratio >= 2.0:
            base_size *= 1.1
        
        # Ajustar por tolerancia al riesgo
        if risk_tolerance == 'CONSERVATIVE':
            base_size *= 0.7
        elif risk_tolerance == 'AGGRESSIVE':
            base_size *= 1.5
        
        # Cap máximo
        max_position = {'CONSERVATIVE': 10, 'MODERATE': 15, 'AGGRESSIVE': 25}
        
        return min(base_size, max_position.get(risk_tolerance, 15))
    
    def _identify_strengths(self, analysis: 'ComprehensiveAnalysis') -> List[str]:
        """Identificar fortalezas clave del activo."""
        strengths = []
        
        # Fundamental strengths
        upside = analysis.fair_value.get('upside_downside') or 0
        if upside > 0.20:
            strengths.append(f"Subvaluado: {upside*100:.1f}% de upside vs precio justo")
        
        financials = analysis.fundamental.get('profitability', {}) or {}
        roe = financials.get('return_on_equity') or 0
        if roe and roe > 0.15:
            strengths.append(f"Alto ROE: {roe*100:.1f}%")
        
        # Technical strengths
        trend = analysis.technical.get('trend', {}) or {}
        if trend.get('overall_trend') == 'BULLISH':
            strengths.append("Tendencia alcista confirmada")
        
        if trend.get('golden_cross'):
            strengths.append("Golden Cross reciente")
        
        momentum = analysis.technical.get('momentum', {}) or {}
        if momentum.get('rsi_signal') == 'OVERSOLD':
            strengths.append("RSI en zona de sobreventa (oportunidad)")
        
        return strengths[:5]  # Top 5
    
    def _identify_risks(self, analysis: 'ComprehensiveAnalysis') -> List[str]:
        """Identificar riesgos clave del activo."""
        risks = []
        
        # Fundamental risks
        financials = analysis.fundamental.get('leverage', {}) or {}
        debt_to_equity = financials.get('debt_to_equity') or 0
        if debt_to_equity and debt_to_equity > 1.5:
            risks.append(f"Alto endeudamiento: D/E {debt_to_equity:.2f}")
        
        # Technical risks
        trend = analysis.technical.get('trend', {}) or {}
        if trend.get('overall_trend') == 'BEARISH':
            risks.append("Tendencia bajista")
        
        if trend.get('death_cross'):
            risks.append("Death Cross reciente")
        
        momentum = analysis.technical.get('momentum', {}) or {}
        if momentum.get('rsi_signal') == 'OVERBOUGHT':
            risks.append("RSI en zona de sobrecompra")
        
        # Valuation risks
        upside = analysis.fair_value.get('upside_downside') or 0
        if upside and upside < -0.15:
            risks.append(f"Sobrevaluado: {abs(upside)*100:.1f}% sobre precio justo")
        
        return risks[:5]  # Top 5
    
    def _identify_catalysts(self, analysis: 'ComprehensiveAnalysis') -> List[str]:
        """Identificar catalizadores potenciales."""
        catalysts = []
        
        # Calendar events
        calendar = analysis.qualitative.get('calendar_events', {})
        
        if calendar.get('upcoming_earnings'):
            catalysts.append("Próximos earnings report")
        
        if calendar.get('upcoming_dividend'):
            catalysts.append("Próximo pago de dividendos")
        
        # Technical catalysts
        technical = analysis.technical
        if technical.get('trend', {}).get('golden_cross'):
            catalysts.append("Momentum técnico positivo")
        
        # Mean reversion
        quant = analysis.quantitative.get('mean_reversion', {})
        if quant.get('zscore', 0) < -2:
            catalysts.append("Oportunidad de reversión a la media")
        
        return catalysts[:5]
    
    def _analyze_qualitative(self, ticker: str, data_source) -> Dict:
        """
        Análisis cualitativo usando IA (simulado).
        
        En producción, esto integraría con APIs de NLP para:
        - Análisis de sentimiento de noticias
        - Análisis de transcripciones de earnings calls
        - Evaluación de ventajas competitivas
        """
        company_info = data_source.get_company_info(ticker)
        key_stats = data_source.get_key_statistics(ticker)
        
        # Simulación de análisis cualitativo
        # En producción usar modelos de ML/NLP reales
        
        qualitative = {
            'sentiment': {
                'news_sentiment': 0.6,  # Placeholder
                'social_sentiment': 0.5,
                'analyst_sentiment': key_stats.get('recommendation', 'hold'),
                'overall_score': 0.55
            },
            'moat': {
                'brand_strength': 0.6,
                'switching_costs': 0.5,
                'network_effects': 0.4,
                'cost_advantages': 0.5,
                'strength': 0.5
            },
            'management': {
                'track_record': 0.6,
                'capital_allocation': 0.5,
                'insider_ownership': key_stats.get('held_by_insiders', 0),
                'quality': 0.55
            },
            'calendar_events': {
                'upcoming_earnings': False,
                'upcoming_dividend': (key_stats.get('dividend_yield') or 0) > 0,
                'sector_events': []
            }
        }
        
        return qualitative


class ComprehensiveAnalysis:
    """Clase para almacenar resultados de análisis comprehensivo."""
    
    def __init__(
        self,
        ticker: str,
        fundamental: Dict,
        fair_value: Dict,
        technical: Dict,
        quantitative: Dict,
        qualitative: Dict,
        timestamp: datetime
    ):
        self.ticker = ticker
        self.fundamental = fundamental
        self.fair_value = fair_value
        self.technical = technical
        self.quantitative = quantitative
        self.qualitative = qualitative
        self.timestamp = timestamp
    
    def to_dict(self) -> Dict:
        """Convertir a diccionario."""
        return {
            'ticker': self.ticker,
            'timestamp': self.timestamp.isoformat(),
            'fundamental': self.fundamental,
            'fair_value': self.fair_value,
            'technical': self.technical,
            'quantitative': self.quantitative,
            'qualitative': self.qualitative
        }
    
    def get_investment_decision(
        self,
        risk_tolerance: str = 'MODERATE'
    ) -> InvestmentDecision:
        """Obtener decisión de inversión."""
        analyzer = ComprehensiveAnalyzer()
        return analyzer.get_investment_decision(self, risk_tolerance)
