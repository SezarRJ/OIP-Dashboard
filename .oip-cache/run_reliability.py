
import sys, json, os
sys.path.insert(0, "/home/z/my-project/OIP11")
from engines.reliability.engine import SourceReliabilityEngine

engine = SourceReliabilityEngine()
summary = engine.get_summary()

# Also include history for each source
sources_with_history = []
for source in summary.get("sources", []):
    name = source["source_name"]
    history = {}
    for dim in ["reliability", "freshness", "accuracy", "update_frequency", "commercial_relevance"]:
        hist = engine.get_score_history(name, dim)
        history[dim] = hist[-20:] if hist else []  # Last 20 data points
    source["history"] = history
    sources_with_history.append(source)

summary["sources"] = sources_with_history

print(json.dumps(summary, default=str))
