
import sys, json
sys.path.insert(0, "/home/z/my-project/OIP11")
import asyncio
from pipeline.orchestrator import OpportunityIntelligencePipeline

def register_collectors(pipeline):
    """Register all available collectors with the pipeline."""
    collectors = [
        ("collectors.alibaba", "AlibabaCollector"),
        ("collectors.dgmarket", "DGMarketCollector"),
        ("collectors.news", "NewsCollector"),
        ("collectors.uncomtrade", "UNComtradeCollector"),
    ]
    for module_name, class_name in collectors:
        try:
            mod = __import__(module_name, fromlist=[class_name])
            cls = getattr(mod, class_name)
            instance = cls()
            pipeline.register_collector(instance)
            # Set expected frequency in reliability engine
            pipeline.reliability_engine.set_expected_frequency(
                instance.source_name, instance.frequency
            )
        except Exception as e:
            pass  # Collector not available, skip silently

async def main():
    pipeline = OpportunityIntelligencePipeline()
    register_collectors(pipeline)
    result = await pipeline.run_full_pipeline()

    opportunities = []
    for opp, profit, risk, score in result.scored_opportunities:
        rec_type, rec_msg = pipeline.decision_engine.recommend_action(opp, score, risk)
        opportunities.append({
            "title": opp.title,
            "type": opp.opportunity_type.value,
            "sourceCountry": opp.source_country,
            "targetCountry": opp.target_country,
            "productCategory": opp.product_category or "N/A",
            "whyExists": opp.why_exists,
            "windowEstimate": opp.window_estimate or "Unknown",
            "isRepeatable": opp.is_repeatable,
            "confidence": opp.confidence,
            "urgency": opp.urgency,
            "capitalRequired": profit.cost_breakdown.total_cost_usd,
            "expectedProfit": profit.expected_net_profit_usd,
            "expectedROI": profit.expected_roi_pct,
            "riskScore": risk.composite_risk_score,
            "opportunityScore": score.final_score,
            "tier": score.tier,
            "recommendation": rec_type.value,
            "recommendationMsg": rec_msg,
            "riskLevel": risk.risk_level,
            "keyRisks": risk.key_risks[:5],
            "cashCycleDays": profit.cash_conversion_cycle_days,
            "suppliersFound": len(opp.suppliers_found),
            "buyersFound": len(opp.buyers_found),
        })

    opportunities.sort(key=lambda x: x["opportunityScore"], reverse=True)

    briefing_data = {}
    if result.briefing:
        b = result.briefing
        briefing_data = {
            "date": str(b.briefing_date),
            "totalOpportunities": b.total_opportunities,
            "newIn24h": b.new_opportunities_24h,
            "totalPotentialProfit": b.total_potential_profit,
            "executiveSummary": b.executive_summary,
            "topRecommendation": b.top_recommendation,
            "byCapitalTier": {
                "zeroCapital": [{"title": o["title"], "score": o["opportunity_score"], "roi": o["expected_roi"], "risk": o["risk_score"]} for o in b.top_zero_capital],
                "under10k": [{"title": o["title"], "score": o["opportunity_score"], "roi": o["expected_roi"], "risk": o["risk_score"]} for o in b.top_under_10k],
                "under50k": [{"title": o["title"], "score": o["opportunity_score"], "roi": o["expected_roi"], "risk": o["risk_score"]} for o in b.top_under_50k],
                "under100k": [{"title": o["title"], "score": o["opportunity_score"], "roi": o["expected_roi"], "risk": o["risk_score"]} for o in b.top_under_100k],
                "under500k": [{"title": o["title"], "score": o["opportunity_score"], "roi": o["expected_roi"], "risk": o["risk_score"]} for o in b.top_under_500k],
                "under1m": [{"title": o["title"], "score": o["opportunity_score"], "roi": o["expected_roi"], "risk": o["risk_score"]} for o in b.top_under_1m],
            },
            "byCategory": {
                "brokerage": [{"title": o["title"], "score": o["opportunity_score"]} for o in b.top_brokerage],
                "trading": [{"title": o["title"], "score": o["opportunity_score"]} for o in b.top_trading],
                "lowRisk": [{"title": o["title"], "score": o["opportunity_score"]} for o in b.top_low_risk],
                "highMargin": [{"title": o["title"], "score": o["opportunity_score"]} for o in b.top_high_margin],
                "repeatable": [{"title": o["title"], "score": o["opportunity_score"]} for o in b.top_repeatable],
                "longTerm": [{"title": o["title"], "score": o["opportunity_score"]} for o in b.top_long_term],
            },
            "forwardLooking": {
                "3mo": [{"title": o["title"]} for o in b.emerging_3mo],
                "6mo": [{"title": o["title"]} for o in b.emerging_6mo],
                "12mo": [{"title": o["title"]} for o in b.emerging_12mo],
                "24mo": [{"title": o["title"]} for o in b.emerging_24mo],
            },
            "marketCommentary": b.market_commentary,
        }

    stats = {
        "companiesCollected": result.companies_collected,
        "productsCollected": result.products_collected,
        "demandSignalsCollected": result.demand_signals_collected,
        "marketIntelCollected": result.market_intel_collected,
        "opportunitiesDetected": result.opportunities_detected,
        "opportunitiesAnalyzed": result.opportunities_analyzed,
        "duration": "0.0s",
        "sourceReliability": {
            "sources": result.source_reliability.get("sources", []) if isinstance(result.source_reliability, dict) else [],
            "overallComposite": result.avg_source_composite,
        },
    }

    print(json.dumps({"opportunities": opportunities, "briefing": briefing_data, "stats": stats}))

asyncio.run(main())
