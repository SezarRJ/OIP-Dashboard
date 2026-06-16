import { NextResponse } from 'next/server';
import { execSync } from 'child_process';
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'fs';
import { join } from 'path';

const CACHE_DIR = join(process.cwd(), '.oip-cache');
const CACHE_FILE = join(CACHE_DIR, 'pipeline-result.json');
const CACHE_TTL = 5 * 60 * 1000; // 5 min
const OIP_PATH = '/home/z/my-project/OIP11';

const EMPTY_RESPONSE = {
  opportunities: [],
  briefing: {},
  stats: {
    companiesCollected: 0,
    productsCollected: 0,
    demandSignalsCollected: 0,
    marketIntelCollected: 0,
    opportunitiesDetected: 0,
    opportunitiesAnalyzed: 0,
    duration: '0.0s',
    sourceReliability: { sources: [], overallComposite: 0.0 },
  },
};

function runPipeline() {

  const pythonCode = `
import sys, json
sys.path.insert(0, "${OIP_PATH}")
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
            pipeline.reliability_engine.set_expected_frequency(
                instance.source_name, instance.frequency
            )
        except Exception:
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
`;

  const tmpFile = join(CACHE_DIR, 'run_pipeline.py');
  if (!existsSync(CACHE_DIR)) mkdirSync(CACHE_DIR, { recursive: true });
  writeFileSync(tmpFile, pythonCode);

  const output = execSync(`cd "${OIP_PATH}" && timeout 20 python3 "${tmpFile}"`, {
    encoding: 'utf-8',
    timeout: 25000,
    maxBuffer: 5 * 1024 * 1024,
  });

  return JSON.parse(output.trim());
}

function runCapitalQuery(capital: number) {

  const pythonCode = `
import sys, json
sys.path.insert(0, "${OIP_PATH}")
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
            pipeline.reliability_engine.set_expected_frequency(
                instance.source_name, instance.frequency
            )
        except Exception:
            pass

async def main():
    pipeline = OpportunityIntelligencePipeline()
    register_collectors(pipeline)
    result = await pipeline.run_full_pipeline()

    if result.scored_opportunities:
        score_map = {}
        opp_list = []
        for opp, profitability, risk_assessment, score in result.scored_opportunities:
            opp_id = str(opp.title)
            score_map[opp_id] = score
            opp.expected_net_profit = profitability.expected_net_profit_usd
            opp.expected_roi_pct = profitability.expected_roi_pct
            opp.risk_score = risk_assessment.composite_risk_score
            opp.capital_required_usd = profitability.cost_breakdown.total_cost_usd
            opp_list.append(opp)

        response = pipeline.decision_engine.answer_capital_question(${capital}, opp_list, score_map)
        print(json.dumps(response, default=str))
    else:
        print(json.dumps({"error": "No opportunities detected. Run the pipeline with active collectors first."}))

asyncio.run(main())
`;

  const tmpFile = join(CACHE_DIR, 'run_capital.py');
  if (!existsSync(CACHE_DIR)) mkdirSync(CACHE_DIR, { recursive: true });
  writeFileSync(tmpFile, pythonCode);

  const output = execSync(`cd "${OIP_PATH}" && timeout 20 python3 "${tmpFile}"`, {
    encoding: 'utf-8',
    timeout: 25000,
    maxBuffer: 5 * 1024 * 1024,
  });

  return JSON.parse(output.trim());
}

export async function GET(request: Request) {
  try {
    const { searchParams } = new URL(request.url);
    const action = searchParams.get('action') || 'pipeline';
    const capital = searchParams.get('capital');

    if (action === 'capital' && capital) {
      try {
        const result = runCapitalQuery(parseFloat(capital));
        return NextResponse.json(result);
      } catch (err) {
        console.error('Capital query error:', err);
        return NextResponse.json({ error: 'Capital query failed. Pipeline may be busy or collectors unavailable.' }, { status: 503 });
      }
    }

    // Check cache
    if (existsSync(CACHE_FILE)) {
      try {
        const cached = JSON.parse(readFileSync(CACHE_FILE, 'utf-8'));
        if (Date.now() - cached.timestamp < CACHE_TTL) {
          return NextResponse.json(cached.data);
        }
      } catch {
        // Corrupt cache, regenerate
      }
    }

    try {
      const data = runPipeline();
      // Cache result
      writeFileSync(CACHE_FILE, JSON.stringify({ timestamp: Date.now(), data }));
      return NextResponse.json(data);
    } catch (pipelineError) {
      console.error('Pipeline execution error:', pipelineError);
      // Return empty data rather than crashing
      return NextResponse.json(EMPTY_RESPONSE);
    }
  } catch (error: unknown) {
    console.error('OIP API error:', error);
    const message = error instanceof Error ? error.message : 'Unknown error';
    return NextResponse.json({ error: message }, { status: 500 });
  }
}
