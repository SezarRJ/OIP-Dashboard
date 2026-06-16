
import sys, json
sys.path.insert(0, "/home/z/my-project/OIP11")
import asyncio
from pipeline.orchestrator import OpportunityIntelligencePipeline

async def main():
    pipeline = OpportunityIntelligencePipeline()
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

        response = pipeline.decision_engine.answer_capital_question(100000, opp_list, score_map)
        print(json.dumps(response, default=str))
    else:
        print(json.dumps({"error": "No opportunities found"}))

asyncio.run(main())
