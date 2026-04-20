"""
Módulo de screeners para identificar oportunidades de inversión:
- Reversión a la media
- Oportunidades por calendario
- Ciclos económicos
- Screening multi-criterio
"""

from .opportunity_finder import OpportunityFinder
from .mean_reversion_screener import MeanReversionScreener

__all__ = [
    'OpportunityFinder',
    'MeanReversionScreener'
]
