# Investment Decision & Portfolio Management System

Sistema avanzado para identificar oportunidades de inversión, analizar activos (acciones, ETFs, criptomonedas) y tomar decisiones basadas en análisis fundamental, técnico, cuantitativo y cualitativo con IA.

## Características Principales

### 1. Detección de Oportunidades
- **Reversión a la media**: Identifica activos sobrecomprados/sobrevenidos
- **Eventos de calendario**: Ganancias, dividendos, splits, eventos macroeconómicos
- **Ciclos económicos**: Análisis sectorial según fase del ciclo
- **Screening multi-criterio**: Filtros personalizados por región (Colombia/USA)

### 2. Análisis Detallado por Activo
- **Análisis Fundamental**: 
  - Ratios financieros (P/E, P/B, ROE, DEBT/EQUITY)
  - Crecimiento de ingresos y beneficios
  - Flujo de caja libre
  - Valoración DCF y múltiplos comparables
  
- **Análisis Técnico**:
  - Indicadores: RSI, MACD, Medias Móviles, Bandas de Bollinger
  - Patrones de velas japonesas
  - Soportes y resistencias
  - Volumen y momentum
  
- **Análisis Cuantitativo**:
  - Reversión a la media estadística
  - Correlaciones y beta
  - Volatilidad histórica e implícita
  - Backtesting de estrategias
  
- **Análisis Cualitativo con IA**:
  - Sentimiento de noticias y redes sociales
  - Análisis de transcripciones de earnings calls
  - Evaluación de ventajas competitivas
  - Riesgos regulatorios y geopolíticos

### 3. Valuación y Decisión de Inversión
- **Precio Justo**: Múltiples métodos de valoración
- **Ratio Riesgo/Beneficio**: Cálculo automático
- **Probabilidad de Éxito**: Basado en histórico y condiciones actuales
- **Recomendación**: BUY/HOLD/SELL con nivel de confianza
- **Tamaño de Posición**: Según riesgo y correlación con cartera

## Estructura del Proyecto

```
investment-system/
├── src/
│   ├── data_sources/       # APIs gratuitas (Yahoo Finance, Alpha Vantage, etc.)
│   ├── screeners/          # Detección de oportunidades
│   ├── analyzers/          # Análisis fundamental, técnico, cuantitativo
│   ├── models/             # Modelos de valuación y ML
│   └── utils/              # Utilidades y helpers
├── notebooks/              # Análisis exploratorio y backtesting
├── config/                 # Configuraciones y parámetros
└── tests/                  # Pruebas unitarias
```

## Requisitos

- Python 3.8+
- Librerías: pandas, numpy, yfinance, ta-lib, scikit-learn, requests

## Uso Básico

```python
from src.screeners.opportunity_finder import OpportunityFinder
from src.analyzers.comprehensive_analyzer import ComprehensiveAnalyzer

# 1. Identificar oportunidades
screener = OpportunityFinder(region='COLOMBIA_USA')
opportunities = screener.find_mean_reversion_candidates()

# 2. Analizar activo en detalle
analyzer = ComprehensiveAnalyzer()
analysis = analyzer.analyze('ECOPETROL.BVC', include_ai=True)

# 3. Obtener recomendación
decision = analysis.get_investment_decision()
print(f"Precio Justo: ${decision.fair_value}")
print(f"Ratio Riesgo/Beneficio: {decision.risk_reward_ratio}")
print(f"Recomendación: {decision.action} ({decision.confidence}%)")
```

## APIs Gratuitas Utilizadas

- **Yahoo Finance**: Datos históricos y fundamentales
- **Alpha Vantage**: Indicadores técnicos y datos macro
- **Financial Modeling Prep**: Estados financieros (tier gratuito)
- **News API**: Sentimiento de noticias
- **Google Trends**: Interés en temas específicos

## Enfoque Regional

- **Colombia**: BVC, principales acciones (ECOPETROL, Bancolombia, ISA, etc.)
- **USA**: NYSE, NASDAQ, ETFs sectoriales
- **Latinoamérica**: Mercados selectos de Brasil, México, Chile

## Roadmap

- [x] Estructura base del proyecto
- [ ] Implementar screener de oportunidades
- [ ] Integrar análisis fundamental automatizado
- [ ] Módulo de análisis técnico completo
- [ ] Integración con IA para análisis cualitativo
- [ ] Modelo de valuación DCF y múltiplos
- [ ] Dashboard interactivo (Streamlit/Plotly)
- [ ] Backtesting de estrategias
- [ ] Gestión de cartera y optimización

## Licencia

MIT License
