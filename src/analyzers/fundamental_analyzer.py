"""
Analizador fundamental para evaluación detallada de estados financieros y ratios.
Calcula precio justo mediante múltiples métodos de valoración.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime


class FundamentalAnalyzer:
    """
    Analizador fundamental para evaluar salud financiera y valoración de empresas.
    
    Métodos de valoración implementados:
    1. DCF (Discounted Cash Flow)
    2. Múltiplos comparables (P/E, P/B, EV/EBITDA)
    3. Valoración por dividendos (Gordon Growth Model)
    4. Valoración basada en activos (Book Value)
    """
    
    def __init__(self):
        self.risk_free_rate = 0.045  # Tasa libre de riesgo (10Y Treasury)
        self.market_risk_premium = 0.06  # Prima de riesgo de mercado
    
    def analyze_financials(self, ticker: str, data_source) -> Dict:
        """
        Analizar estados financieros completos.
        
        Args:
            ticker: Símbolo del activo
            data_source: Instancia de YahooFinanceData
            
        Returns:
            Diccionario con análisis financiero completo
        """
        financials = data_source.get_financials(ticker)
        key_stats = data_source.get_key_statistics(ticker)
        
        if not financials or not key_stats:
            return {'error': 'No se pudieron obtener datos financieros'}
        
        analysis = {
            'ticker': ticker,
            'timestamp': datetime.now(),
            'profitability': self._analyze_profitability(key_stats, financials),
            'liquidity': self._analyze_liquidity(key_stats, financials),
            'leverage': self._analyze_leverage(key_stats, financials),
            'efficiency': self._analyze_efficiency(key_stats, financials),
            'growth': self._analyze_growth(financials),
            'cash_flow_health': self._analyze_cash_flow(financials)
        }
        
        return analysis
    
    def _analyze_profitability(self, key_stats: Dict, financials: Dict) -> Dict:
        """Analizar rentabilidad de la empresa."""
        return {
            'profit_margin': key_stats.get('profit_margin', 0),
            'operating_margin': key_stats.get('operating_margin', 0),
            'gross_margin': key_stats.get('gross_margins', 0),
            'return_on_equity': key_stats.get('return_on_equity', 0),
            'return_on_assets': key_stats.get('return_on_assets', 0),
            'ebitda_margin': key_stats.get('ebitda_margins', 0),
            'score': self._calculate_profitability_score(key_stats)
        }
    
    def _analyze_liquidity(self, key_stats: Dict, financials: Dict) -> Dict:
        """Analizar liquidez de la empresa."""
        current_ratio = key_stats.get('current_ratio', 0)
        quick_ratio = key_stats.get('quick_ratio', 0)
        
        return {
            'current_ratio': current_ratio,
            'quick_ratio': quick_ratio,
            'cash_ratio': None,  # Requeriría cálculo adicional
            'working_capital_trend': 'stable',  # Placeholder
            'score': self._calculate_liquidity_score(current_ratio, quick_ratio)
        }
    
    def _analyze_leverage(self, key_stats: Dict, financials: Dict) -> Dict:
        """Analizar apalancamiento/deuda de la empresa."""
        debt_to_equity = key_stats.get('debt_to_equity', 0)
        
        return {
            'debt_to_equity': debt_to_equity,
            'debt_to_assets': None,
            'interest_coverage': None,
            'net_debt_to_ebitda': None,
            'score': self._calculate_leverage_score(debt_to_equity)
        }
    
    def _analyze_efficiency(self, key_stats: Dict, financials: Dict) -> Dict:
        """Analizar eficiencia operativa."""
        return {
            'asset_turnover': None,
            'inventory_turnover': None,
            'receivables_turnover': None,
            'days_sales_outstanding': None,
            'score': 0.5  # Placeholder
        }
    
    def _analyze_growth(self, financials: Dict) -> Dict:
        """Analizar crecimiento histórico."""
        # En producción calcularía tasas de crecimiento reales de los estados financieros
        return {
            'revenue_growth_3y': None,
            'revenue_growth_5y': None,
            'earnings_growth_3y': None,
            'earnings_growth_5y': None,
            'fcf_growth_3y': None,
            'score': 0.5  # Placeholder
        }
    
    def _analyze_cash_flow(self, financials: Dict) -> Dict:
        """Analizar salud del flujo de caja."""
        return {
            'operating_cash_flow_trend': 'stable',
            'free_cash_flow_trend': 'stable',
            'capex_intensity': None,
            'fcf_conversion': None,
            'score': 0.5  # Placeholder
        }
    
    def _calculate_profitability_score(self, key_stats: Dict) -> float:
        """Calcular score de rentabilidad (0-1)."""
        score = 0.0
        
        roe = key_stats.get('return_on_equity', 0) or 0
        if roe > 0.20:
            score += 0.4
        elif roe > 0.15:
            score += 0.3
        elif roe > 0.10:
            score += 0.2
        elif roe > 0:
            score += 0.1
        
        profit_margin = key_stats.get('profit_margin', 0) or 0
        if profit_margin > 0.20:
            score += 0.3
        elif profit_margin > 0.15:
            score += 0.2
        elif profit_margin > 0.10:
            score += 0.1
        
        operating_margin = key_stats.get('operating_margin', 0) or 0
        if operating_margin > 0.15:
            score += 0.3
        elif operating_margin > 0.10:
            score += 0.2
        elif operating_margin > 0.05:
            score += 0.1
        
        return min(score, 1.0)
    
    def _calculate_liquidity_score(self, current_ratio: float, quick_ratio: float) -> float:
        """Calcular score de liquidez (0-1)."""
        score = 0.0
        
        if current_ratio and current_ratio > 2.0:
            score += 0.5
        elif current_ratio and current_ratio > 1.5:
            score += 0.4
        elif current_ratio and current_ratio > 1.0:
            score += 0.3
        elif current_ratio and current_ratio > 0.5:
            score += 0.1
        
        if quick_ratio and quick_ratio > 1.5:
            score += 0.5
        elif quick_ratio and quick_ratio > 1.0:
            score += 0.4
        elif quick_ratio and quick_ratio > 0.5:
            score += 0.2
        
        return min(score, 1.0)
    
    def _calculate_leverage_score(self, debt_to_equity: float) -> float:
        """Calcular score de apalancamiento (0-1, menor deuda = mayor score)."""
        if not debt_to_equity:
            return 0.5
        
        if debt_to_equity < 0.3:
            return 1.0
        elif debt_to_equity < 0.5:
            return 0.8
        elif debt_to_equity < 1.0:
            return 0.6
        elif debt_to_equity < 2.0:
            return 0.4
        else:
            return 0.2
    
    def calculate_fair_value(
        self,
        ticker: str,
        data_source,
        methods: List[str] = None
    ) -> Dict:
        """
        Calcular precio justo usando múltiples métodos.
        
        Args:
            ticker: Símbolo del activo
            data_source: Instancia de YahooFinanceData
            methods: Métodos a usar ['dcf', 'multiples', 'gordon', 'book_value']
            
        Returns:
            Diccionario con valoración por método y consenso
        """
        if methods is None:
            methods = ['dcf', 'multiples', 'gordon', 'book_value']
        
        key_stats = data_source.get_key_statistics(ticker)
        company_info = data_source.get_company_info(ticker)
        
        if not key_stats:
            return {'error': 'No se pudieron obtener datos para valoración'}
        
        current_price = key_stats.get('market_cap', 0)
        if not current_price:
            # Intentar obtener precio actual de otra forma
            historical = data_source.get_historical_data(ticker, period='1d')
            if not historical.empty:
                current_price = historical['Close'].iloc[-1]
        
        valuations = {}
        
        # 1. DCF Valuation
        if 'dcf' in methods:
            dcf_value = self._calculate_dcf(ticker, key_stats, data_source)
            valuations['dcf'] = dcf_value
        
        # 2. Multiples-based Valuation
        if 'multiples' in methods:
            multiples_value = self._calculate_multiples_valuation(ticker, key_stats)
            valuations['multiples'] = multiples_value
        
        # 3. Gordon Growth Model (para empresas que pagan dividendos)
        if 'gordon' in methods:
            gordon_value = self._calculate_gordon_growth(ticker, key_stats)
            valuations['gordon'] = gordon_value
        
        # 4. Book Value
        if 'book_value' in methods:
            book_value = self._calculate_book_value(ticker, key_stats)
            valuations['book_value'] = book_value
        
        # Calcular consenso
        fair_values = [v.get('fair_value', 0) for v in valuations.values() if v.get('fair_value')]
        
        if fair_values:
            consensus_fair_value = np.mean(fair_values)
            upside_downside = (consensus_fair_value - current_price) / current_price
            
            # Determinar recomendación basada en upside
            if upside_downside > 0.30:
                recommendation = 'STRONG BUY'
            elif upside_downside > 0.15:
                recommendation = 'BUY'
            elif upside_downside > 0.05:
                recommendation = 'HOLD'
            elif upside_downside > -0.10:
                recommendation = 'HOLD'
            elif upside_downside > -0.25:
                recommendation = 'SELL'
            else:
                recommendation = 'STRONG SELL'
        else:
            consensus_fair_value = None
            upside_downside = None
            recommendation = 'HOLD'
        
        return {
            'ticker': ticker,
            'current_price': current_price,
            'valuations': valuations,
            'consensus_fair_value': consensus_fair_value,
            'upside_downside': upside_downside,
            'recommendation': recommendation,
            'timestamp': datetime.now()
        }
    
    def _calculate_dcf(
        self,
        ticker: str,
        key_stats: Dict,
        data_source,
        projection_years: int = 5,
        terminal_growth: float = 0.025,
        wacc: float = None
    ) -> Dict:
        """
        Calcular valoración DCF simplificada.
        
        Nota: Implementación simplificada. En producción usar proyecciones más detalladas.
        """
        # Obtener Free Cash Flow
        fcf = key_stats.get('free_cashflow')
        if not fcf or fcf <= 0:
            return {'method': 'dcf', 'fair_value': None, 'note': 'FCF negativo o no disponible'}
        
        # Calcular WACC si no se proporciona
        if wacc is None:
            beta = key_stats.get('beta', 1.0) or 1.0
            debt_to_equity = key_stats.get('debt_to_equity', 0.5) or 0.5
            cost_of_equity = self.risk_free_rate + beta * self.market_risk_premium
            
            # Asumir costo de deuda del 5% y tasa impositiva del 25%
            cost_of_debt = 0.05
            tax_rate = 0.25
            
            equity_weight = 1 / (1 + debt_to_equity)
            debt_weight = debt_to_equity / (1 + debt_to_equity)
            
            wacc = (equity_weight * cost_of_equity) + (debt_weight * cost_of_debt * (1 - tax_rate))
        
        # Proyectar FCF (asumiendo crecimiento basado en histórico)
        growth_rate = key_stats.get('earnings_growth', 0.05) or 0.05
        growth_rate = min(growth_rate, 0.15)  # Cap crecimiento al 15%
        
        projected_fcf = []
        for year in range(1, projection_years + 1):
            projected_fcf.append(fcf * (1 + growth_rate) ** year)
        
        # Calcular valor terminal
        terminal_value = projected_fcf[-1] * (1 + terminal_growth) / (wacc - terminal_growth)
        
        # Descontar flujos
        present_value_fcf = sum([
            fcf_t / ((1 + wacc) ** t) 
            for t, fcf_t in enumerate(projected_fcf, 1)
        ])
        
        present_value_terminal = terminal_value / ((1 + wacc) ** projection_years)
        
        enterprise_value = present_value_fcf + present_value_terminal
        
        # Convertir a equity value
        market_cap = key_stats.get('market_cap', 0) or 0
        total_debt = key_stats.get('enterprise_value', market_cap) - market_cap
        cash = key_stats.get('operating_cashflow', 0) * 0.5  # Estimación rough
        
        equity_value = enterprise_value - total_debt + cash
        
        # Calcular fair value por acción
        shares_outstanding = key_stats.get('shares_outstanding', 0)
        if shares_outstanding and shares_outstanding > 0:
            fair_value_per_share = equity_value / shares_outstanding
        else:
            fair_value_per_share = None
        
        return {
            'method': 'dcf',
            'fair_value': fair_value_per_share,
            'enterprise_value': enterprise_value,
            'equity_value': equity_value,
            'wacc': wacc,
            'terminal_growth': terminal_growth,
            'projected_fcf': projected_fcf
        }
    
    def _calculate_multiples_valuation(
        self,
        ticker: str,
        key_stats: Dict
    ) -> Dict:
        """
        Calcular valoración basada en múltiplos comparables.
        """
        # Obtener múltiplos actuales
        pe_ratio = key_stats.get('trailing_pe')
        pb_ratio = key_stats.get('price_to_book')
        ps_ratio = key_stats.get('price_to_sales')
        ev_ebitda = key_stats.get('enterprise_to_ebitda')
        
        # Múltiplos justos estimados (basados en promedios históricos del mercado)
        # En producción usar comparación con pares del sector
        fair_pe = 18.0  # Promedio histórico S&P 500
        fair_pb = 3.0
        fair_ps = 2.5
        fair_ev_ebitda = 14.0
        
        # Obtener métricas fundamentales
        eps = key_stats.get('earnings_per_share', 0) or 0
        book_value = key_stats.get('book_value_per_share', 0) or 0
        revenue_per_share = key_stats.get('revenue_per_share', 0) or 0
        
        # Calcular fair value por cada múltiplo
        valuations = []
        
        if eps > 0:
            valuations.append(fair_pe * eps)
        
        if book_value > 0:
            valuations.append(fair_pb * book_value)
        
        if revenue_per_share > 0:
            valuations.append(fair_ps * revenue_per_share)
        
        if valuations:
            fair_value = np.mean(valuations)
        else:
            fair_value = None
        
        return {
            'method': 'multiples',
            'fair_value': fair_value,
            'pe_based': fair_pe * eps if eps > 0 else None,
            'pb_based': fair_pb * book_value if book_value > 0 else None,
            'ps_based': fair_ps * revenue_per_share if revenue_per_share > 0 else None,
            'current_pe': pe_ratio,
            'current_pb': pb_ratio
        }
    
    def _calculate_gordon_growth(
        self,
        ticker: str,
        key_stats: Dict
    ) -> Dict:
        """
        Calcular valoración usando modelo de crecimiento de Gordon (dividendos).
        """
        dividend_rate = key_stats.get('dividend_rate')
        dividend_yield = key_stats.get('dividend_yield', 0) or 0
        
        if not dividend_rate or dividend_rate <= 0:
            return {'method': 'gordon', 'fair_value': None, 'note': 'No paga dividendos'}
        
        # Estimar crecimiento de dividendos
        # Usar crecimiento de earnings como proxy
        growth_rate = key_stats.get('earnings_growth', 0.03) or 0.03
        growth_rate = min(growth_rate, 0.06)  # Cap conservador para dividendos
        
        # Required rate of return (usando CAPM simplificado)
        beta = key_stats.get('beta', 1.0) or 1.0
        required_return = self.risk_free_rate + beta * self.market_risk_premium
        
        # Validar que growth < required_return
        if growth_rate >= required_return:
            growth_rate = required_return - 0.01
        
        # Gordon Growth Formula: P = D1 / (r - g)
        next_dividend = dividend_rate * (1 + growth_rate)
        fair_value = next_dividend / (required_return - growth_rate)
        
        return {
            'method': 'gordon',
            'fair_value': fair_value,
            'dividend_rate': dividend_rate,
            'growth_rate': growth_rate,
            'required_return': required_return
        }
    
    def _calculate_book_value(
        self,
        ticker: str,
        key_stats: Dict
    ) -> Dict:
        """
        Calcular valoración basada en valor en libros.
        """
        book_value_per_share = key_stats.get('book_value_per_share')
        
        if not book_value_per_share:
            return {'method': 'book_value', 'fair_value': None, 'note': 'Book value no disponible'}
        
        # Aplicar descuento/premio basado en ROE
        roe = key_stats.get('return_on_equity', 0) or 0
        
        # Si ROE > 15%, aplicar premio; si ROE < 5%, aplicar descuento
        if roe > 0.15:
            adjustment_factor = 1.2
        elif roe > 0.10:
            adjustment_factor = 1.0
        elif roe > 0.05:
            adjustment_factor = 0.9
        else:
            adjustment_factor = 0.7
        
        fair_value = book_value_per_share * adjustment_factor
        
        return {
            'method': 'book_value',
            'fair_value': fair_value,
            'book_value_per_share': book_value_per_share,
            'adjustment_factor': adjustment_factor,
            'roe': roe
        }
