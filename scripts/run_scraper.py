#!/usr/bin/env python3
"""
Run OIP collectors and save results as JSON for the Next.js dashboard.
Runs each collector with a timeout and aggregates all data.
"""
import asyncio
import json
import sys
import os
import logging
from datetime import datetime, timezone
from pathlib import Path

# Add project root
sys.path.insert(0, str(Path(__file__).parent.parent / "OIP11"))

logging.basicConfig(level=logging.INFO, format="[%(name)s] %(message)s")
logger = logging.getLogger("oip_runner")

OUTPUT_DIR = Path(__file__).parent.parent / ".oip-cache"


async def run_collector(collector_cls, name, timeout=30):
    """Run a single collector with timeout."""
    try:
        collector = collector_cls()
        logger.info(f"Starting {name} collector (timeout={timeout}s)...")
        result = await asyncio.wait_for(collector.run(), timeout=timeout)
        items = result.items_collected
        errors = len(result.errors)
        logger.info(f"  {name}: {items} items, {errors} errors, {result.collection_duration_seconds:.1f}s")
        if result.errors[:3]:
            for e in result.errors[:3]:
                logger.warning(f"  {name} error: {e[:120]}")
        return {"name": name, "success": True, "result": result}
    except asyncio.TimeoutError:
        logger.warning(f"  {name}: TIMEOUT after {timeout}s")
        return {"name": name, "success": False, "error": "timeout"}
    except Exception as e:
        logger.error(f"  {name}: FAILED - {e}")
        return {"name": name, "success": False, "error": str(e)}


async def run_pipeline():
    """Run all collectors and generate pipeline data for the dashboard."""
    from pipeline.orchestrator import OpportunityIntelligencePipeline
    from collectors.alibaba import AlibabaCollector
    from collectors.dgmarket import DGMarketCollector
    from collectors.news import NewsCollector
    from collectors.uncomtrade import UNComtradeCollector

    logger.info("=" * 60)
    logger.info("OIP SCRAPER RUN - Collecting live market data")
    logger.info("=" * 60)

    pipeline = OpportunityIntelligencePipeline()

    # Register collectors
    collectors_to_run = [
        (AlibabaCollector, "alibaba", 40),
        (DGMarketCollector, "dgmarket", 40),
        (NewsCollector, "news_intelligence", 25),
        (UNComtradeCollector, "un_comtrade", 40),
    ]

    for cls, name, _ in collectors_to_run:
        try:
            instance = cls()
            pipeline.register_collector(instance)
            pipeline.reliability_engine.set_expected_frequency(instance.source_name, instance.frequency)
        except Exception as e:
            logger.warning(f"Could not register {name}: {e}")

    # Run collectors concurrently with individual timeouts
    tasks = [run_collector(cls, name, timeout) for cls, name, timeout in collectors_to_run]
    results = await asyncio.gather(*tasks)

    # Aggregate collected data
    all_companies = []
    all_products = []
    all_demand_signals = []
    all_market_intel = []

    for r in results:
        if r["success"] and r.get("result"):
            res = r["result"]
            all_companies.extend(res.companies)
            all_products.extend(res.products)
            all_demand_signals.extend(res.demand_signals)
            all_market_intel.extend(res.market_intel)

    logger.info(f"\nCollection Summary:")
    logger.info(f"  Companies: {len(all_companies)}")
    logger.info(f"  Products: {len(all_products)}")
    logger.info(f"  Demand Signals: {len(all_demand_signals)}")
    logger.info(f"  Market Intel: {len(all_market_intel)}")

    # Run the pipeline's detection/scoring with collected data
    pipeline_result = await pipeline.run_full_pipeline()

    # Build the pipeline data JSON for the dashboard
    opportunities = []
    for opp, profit, risk, score in pipeline_result.scored_opportunities:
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
    if pipeline_result.briefing:
        b = pipeline_result.briefing
        briefing_data = {
            "date": str(b.briefing_date),
            "totalOpportunities": b.total_opportunities,
            "newIn24h": b.new_opportunities_24h,
            "totalPotentialProfit": b.total_potential_profit,
            "executiveSummary": b.executive_summary,
            "topRecommendation": b.top_recommendation,
            "byCapitalTier": {},
            "byCategory": {},
            "forwardLooking": {},
            "marketCommentary": b.market_commentary,
        }

    stats = {
        "companiesCollected": max(len(all_companies), pipeline_result.companies_collected),
        "productsCollected": max(len(all_products), pipeline_result.products_collected),
        "demandSignalsCollected": max(len(all_demand_signals), pipeline_result.demand_signals_collected),
        "marketIntelCollected": max(len(all_market_intel), pipeline_result.market_intel_collected),
        "opportunitiesDetected": pipeline_result.opportunities_detected,
        "opportunitiesAnalyzed": pipeline_result.opportunities_analyzed,
        "duration": f"{pipeline_result.duration_seconds:.1f}s",
        "sourceReliability": {
            "sources": pipeline_result.source_reliability.get("sources", []) if isinstance(pipeline_result.source_reliability, dict) else [],
            "overallComposite": pipeline_result.avg_source_composite,
        },
    }

    pipeline_data = {
        "opportunities": opportunities,
        "briefing": briefing_data,
        "stats": stats,
    }

    # Build supplementary data for the dashboard tabs
    data_sources = []
    for r in results:
        if r["success"] and r.get("result"):
            res = r["result"]
            data_sources.append({
                "name": res.source_name,
                "type": res.source_type.value,
                "country": "ME",
                "reliability": round(res.reliability_score.composite * 100),
                "status": "active" if res.items_collected > 0 else "paused",
                "items": res.items_collected,
                "lastRun": res.collected_at.isoformat(),
            })
        else:
            data_sources.append({
                "name": r["name"],
                "type": "unknown",
                "country": "N/A",
                "reliability": 0,
                "status": "error",
                "items": 0,
                "lastRun": datetime.now(timezone.utc).isoformat(),
            })

    raw_data = []
    for intel in all_market_intel[:50]:
        raw_data.append({
            "id": f"MI-{len(raw_data)+1:04d}",
            "source": intel.get("source_name", "unknown"),
            "type": intel.get("intel_type", "news"),
            "country": ", ".join(intel.get("countries_affected", ["N/A"])),
            "records": 1,
            "ingestedAt": intel.get("published_at", datetime.now(timezone.utc).isoformat()),
            "status": "processed",
        })
    for sig in all_demand_signals[:50]:
        raw_data.append({
            "id": f"DS-{len(raw_data)+1:04d}",
            "source": sig.get("source_name", "unknown"),
            "type": sig.get("signal_type", "demand"),
            "country": sig.get("buyer_country", "N/A"),
            "records": 1,
            "ingestedAt": datetime.now(timezone.utc).isoformat(),
            "status": "processed",
        })

    signals = []
    for intel in all_market_intel[:50]:
        signals.append({
            "id": f"S-{len(signals)+1:04d}",
            "type": intel.get("intel_type", "news"),
            "product": ", ".join(intel.get("products_affected", ["N/A"])),
            "country": ", ".join(intel.get("countries_affected", ["N/A"])),
            "magnitude": intel.get("impact_score", 50),
            "direction": "positive" if intel.get("sentiment") == "opportunity" else "neutral",
            "detectedAt": intel.get("published_at", datetime.now(timezone.utc).isoformat()),
        })

    entities = []
    seen_names = set()
    for company in all_companies:
        name = company.get("name", "")
        if name and name not in seen_names:
            seen_names.add(name)
            entities.append({
                "id": f"E-{len(entities)+1:04d}",
                "name": name,
                "type": "company",
                "country": company.get("country_code", "N/A"),
                "sources": 1,
                "resolved": True,
                "reliability": 70,
            })

    cleaned = []
    if all_market_intel or all_demand_signals:
        cleaned.append({
            "id": f"CL-{datetime.now().strftime('%Y%m%d%H%M')}",
            "originalRecords": len(all_market_intel) + len(all_demand_signals) + len(all_products) + len(all_companies),
            "deduplicated": len(all_market_intel) + len(all_demand_signals),
            "normalized": len(all_market_intel) + len(all_demand_signals),
            "trustScore": 65,
            "completedAt": datetime.now(timezone.utc).isoformat(),
        })

    # Save all data
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_DIR / "pipeline-data.json", "w") as f:
        json.dump(pipeline_data, f, default=str, indent=2)
    logger.info(f"Saved pipeline-data.json ({len(opportunities)} opportunities)")

    supplementary = {
        "dataSources": data_sources,
        "rawData": raw_data,
        "cleanedData": cleaned,
        "entities": entities,
        "signals": signals,
        "marketIntel": all_market_intel[:100],
        "demandSignals": all_demand_signals[:100],
        "companies": all_companies[:100],
        "products": all_products[:100],
    }
    with open(OUTPUT_DIR / "supplementary-data.json", "w") as f:
        json.dump(supplementary, f, default=str, indent=2)
    logger.info("Saved supplementary-data.json")

    # Reliability data
    reliability = pipeline.reliability_engine.get_summary()
    sources_with_history = []
    for source in reliability.get("sources", []):
        name = source["source_name"]
        history = {}
        for dim in ["reliability", "freshness", "accuracy", "update_frequency", "commercial_relevance"]:
            hist = pipeline.reliability_engine.get_score_history(name, dim)
            history[dim] = hist[-20:] if hist else []
        source["history"] = history
        sources_with_history.append(source)
    reliability["sources"] = sources_with_history

    with open(OUTPUT_DIR / "reliability-data.json", "w") as f:
        json.dump(reliability, f, default=str, indent=2)
    logger.info(f"Saved reliability-data.json ({reliability['total_sources']} sources)")

    logger.info("\n" + "=" * 60)
    logger.info("SCRAPER RUN COMPLETE")
    logger.info(f"  Market Intel: {len(all_market_intel)}")
    logger.info(f"  Demand Signals: {len(all_demand_signals)}")
    logger.info(f"  Companies: {len(all_companies)}")
    logger.info(f"  Products: {len(all_products)}")
    logger.info(f"  Opportunities: {len(opportunities)}")
    logger.info("=" * 60)

    return pipeline_data


if __name__ == "__main__":
    asyncio.run(run_pipeline())
