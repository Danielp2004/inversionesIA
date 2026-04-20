"""
Ejemplo de uso del sistema de inversión.
Demuestra cómo identificar oportunidades y analizar activos en detalle.
"""

from src.screeners.opportunity_finder import OpportunityFinder
from src.analyzers.comprehensive_analyzer import ComprehensiveAnalyzer, InvestmentDecision
from src.data_sources.yahoo_finance_data import YahooFinanceData


def main():
    """Ejemplo completo de flujo de trabajo."""
    
    print("=" * 80)
    print("SISTEMA DE INVERSIÓN - DEMOSTRACIÓN")
    print("=" * 80)
    
    # 1. Inicializar opportunity finder para Colombia y USA
    print("\n[1] Buscando oportunidades de inversión...")
    screener = OpportunityFinder(region='ALL')
    
    # 2. Encontrar oportunidades de reversión a la media
    print("\n[2] Identificando oportunidades de reversión a la media...")
    mr_opportunities = screener.find_mean_reversion_opportunities(min_score=0.3)
    
    if not mr_opportunities.empty:
        print(f"\n    Se encontraron {len(mr_opportunities)} oportunidades:")
        print("\n    Top 5 oportunidades:")
        for idx, row in mr_opportunities.head(5).iterrows():
            rsi_val = row.get('rsi', None)
            rsi_str = f"{rsi_val:.1f}" if pd.notna(rsi_val) else "N/A"
            print(f"    - {row['ticker']}: Score={row['composite_score']:.2f}, "
                  f"Señal={row.get('final_signal', 'N/A')}, RSI={rsi_str}")
    else:
        print("    No se encontraron oportunidades significativas en este momento.")
    
    # 3. Encontrar activos en sobreventa extrema
    print("\n[3] Buscando activos en sobreventa extrema (múltiples indicadores)...")
    oversold_opps = screener.find_oversold_opportunities(min_conditions=2)
    
    if not oversold_opps.empty:
        print(f"\n    Se encontraron {len(oversold_opps)} activos en sobreventa extrema:")
        for idx, row in oversold_opps.head(3).iterrows():
            print(f"    - {row['ticker']}: {row.get('buy_conditions', 0)} indicadores de compra")
    
    # 4. Análisis detallado de un activo específico
    print("\n" + "=" * 80)
    print("[4] ANÁLISIS DETALLADO DE ACTIVO INDIVIDUAL")
    print("=" * 80)
    
    # Ejemplo con una acción colombiana
    ticker_to_analyze = 'ECOPETROL.BVC'
    print(f"\nAnalizando {ticker_to_analyze}...")
    
    analyzer = ComprehensiveAnalyzer()
    analysis = analyzer.analyze(ticker_to_analyze, include_ai=True)
    
    # Obtener decisión de inversión
    decision = analyzer.get_investment_decision(analysis, risk_tolerance='MODERATE')
    
    print_decision_summary(decision)
    
    # 5. Análisis de una acción USA
    print("\n" + "=" * 80)
    print("[5] ANÁLISIS DE ACCIÓN USA")
    print("=" * 80)
    
    ticker_usa = 'AAPL'
    print(f"\nAnalizando {ticker_usa}...")
    
    analysis_usa = analyzer.analyze(ticker_usa, include_ai=True)
    decision_usa = analyzer.get_investment_decision(analysis_usa, risk_tolerance='MODERATE')
    
    print_decision_summary(decision_usa)
    
    # 6. Generar reporte completo de oportunidades
    print("\n" + "=" * 80)
    print("[6] REPORTE COMPLETO DE OPORTUNIDADES")
    print("=" * 80)
    
    report = screener.generate_opportunity_report(
        include_technical=True,
        include_calendar=True,
        include_sector=True
    )
    
    print(f"\nTimestamp: {report['timestamp']}")
    print(f"Región: {report['region']}")
    
    if 'mean_reversion' in report['opportunities']:
        mr_summary = report['opportunities']['mean_reversion']
        print(f"\nOportunidades de reversión a la media:")
        print(f"  - Total encontradas: {mr_summary['summary']}")
        print(f"  - En sobreventa extrema: {len(mr_summary.get('extreme_oversold', []))}")
    
    if 'calendar' in report['opportunities']:
        cal = report['opportunities']['calendar']
        print(f"\nEventos de calendario próximos 30 días:")
        print(f"  - Earnings: {cal.get('earnings_count', 0)}")
        print(f"  - Dividendos: {cal.get('dividends_count', 0)}")
        print(f"  - Eventos económicos: {cal.get('economic_events_count', 0)}")
    
    if 'sector_rotation' in report['opportunities']:
        sector = report['opportunities']['sector_rotation']
        print(f"\nRotación sectorial:")
        print(f"  - Fase económica estimada: {sector.get('phase', 'N/A')}")
        print(f"  - Sectores recomendados: {', '.join(sector.get('sectors', []))}")
        print(f"  - ETFs sugeridos: {', '.join(sector.get('etfs', []))}")
    
    print("\n" + "=" * 80)
    print("FIN DE LA DEMOSTRACIÓN")
    print("=" * 80)


def print_decision_summary(decision: InvestmentDecision):
    """Imprimir resumen de decisión de inversión."""
    print(f"\n{'='*60}")
    print(f"TICKER: {decision.ticker}")
    print(f"{'='*60}")
    print(f"\nRECOMENDACIÓN: {decision.action}")
    print(f"Confianza: {decision.confidence}%")
    
    print(f"\nVALORACIÓN:")
    current_price = decision.current_price or 0
    fair_value = decision.fair_value or 0
    upside = decision.upside_downside or 0
    
    if current_price > 0:
        print(f"  Precio actual: ${current_price:.2f}")
        print(f"  Precio justo: ${fair_value:.2f}")
        print(f"  Upside/Downside: {upside*100:+.1f}%")
    else:
        print("  No hay datos de precio disponibles")
    
    print(f"\nGESTIÓN DE RIESGO:")
    rr_ratio = decision.risk_reward_ratio or 0
    stop_loss = decision.stop_loss or 0
    take_profit = decision.take_profit or 0
    position_size = decision.position_size_recommendation or 0
    
    print(f"  Ratio Riesgo/Beneficio: {rr_ratio:.2f}")
    if stop_loss > 0:
        print(f"  Stop Loss sugerido: ${stop_loss:.2f}")
    if take_profit > 0:
        print(f"  Take Profit sugerido: ${take_profit:.2f}")
    print(f"  Tamaño de posición recomendado: {position_size:.1f}% del portafolio")
    
    reasoning = decision.reasoning or {}
    print(f"\nPUNTAJES POR CATEGORÍA:")
    print(f"  Fundamental: {reasoning.get('fundamental_score', 0):.2f}")
    print(f"  Técnico: {reasoning.get('technical_score', 0):.2f}")
    print(f"  Cuantitativo: {reasoning.get('quantitative_score', 0):.2f}")
    print(f"  Cualitativo: {reasoning.get('qualitative_score', 0):.2f}")
    print(f"  Composite: {reasoning.get('composite_score', 0):.2f}")
    
    strengths = reasoning.get('key_strengths', [])
    if strengths:
        print(f"\nFORTALEZAS CLAVE:")
        for strength in strengths[:3]:
            print(f"  ✓ {strength}")
    
    risks = reasoning.get('key_risks', [])
    if risks:
        print(f"\nRIESGOS PRINCIPALES:")
        for risk in risks[:3]:
            print(f"  ⚠ {risk}")
    
    catalysts = reasoning.get('catalysts', [])
    if catalysts:
        print(f"\nCATALIZADORES POTENCIALES:")
        for catalyst in catalysts[:3]:
            print(f"  → {catalyst}")


if __name__ == "__main__":
    import pandas as pd
    main()
