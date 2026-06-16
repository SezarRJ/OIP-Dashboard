import { NextResponse } from 'next/server';
import { execSync } from 'child_process';
import { writeFileSync, mkdirSync, existsSync, readFileSync } from 'fs';
import { join } from 'path';

const CACHE_DIR = join(process.cwd(), '.oip-cache');
const OIP_PATH = '/home/z/my-project/OIP11';

export async function GET() {
  try {
    const pythonCode = `
import sys, json, os
sys.path.insert(0, "${OIP_PATH}")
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
`;

    if (!existsSync(CACHE_DIR)) mkdirSync(CACHE_DIR, { recursive: true });
    const tmpFile = join(CACHE_DIR, 'run_reliability.py');
    writeFileSync(tmpFile, pythonCode);

    const output = execSync(`cd "${OIP_PATH}" && python3 "${tmpFile}"`, {
      encoding: 'utf-8',
      timeout: 15000,
    });

    return NextResponse.json(JSON.parse(output.trim()));
  } catch (error: unknown) {
    console.error('Reliability API error:', error);
    const message = error instanceof Error ? error.message : 'Unknown error';
    return NextResponse.json({ error: message }, { status: 500 });
  }
}
