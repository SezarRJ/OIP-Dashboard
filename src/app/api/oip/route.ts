import { NextResponse } from 'next/server';
import { readFileSync, existsSync } from 'fs';
import { join } from 'path';

const CACHE_DIR = join(process.cwd(), '.oip-cache');
const PIPELINE_DATA_FILE = join(CACHE_DIR, 'pipeline-data.json');
const RELIABILITY_DATA_FILE = join(CACHE_DIR, 'reliability-data.json');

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

export async function GET(request: Request) {
  try {
    const { searchParams } = new URL(request.url);
    const action = searchParams.get('action') || 'pipeline';

    if (action === 'capital') {
      return NextResponse.json({ error: 'Capital query requires active collectors.' }, { status: 503 });
    }

    // Serve pre-generated pipeline data from JSON file
    if (existsSync(PIPELINE_DATA_FILE)) {
      try {
        const data = JSON.parse(readFileSync(PIPELINE_DATA_FILE, 'utf-8'));
        return NextResponse.json(data);
      } catch {
        // Corrupt file, fall through
      }
    }

    // Also try to include source reliability if available
    if (existsSync(RELIABILITY_DATA_FILE)) {
      try {
        const reliabilityData = JSON.parse(readFileSync(RELIABILITY_DATA_FILE, 'utf-8'));
        const response = { ...EMPTY_RESPONSE };
        response.stats.sourceReliability = {
          sources: reliabilityData.sources || [],
          overallComposite: reliabilityData.overall_composite || 0,
        };
        return NextResponse.json(response);
      } catch {
        // Corrupt file, fall through
      }
    }

    return NextResponse.json(EMPTY_RESPONSE);
  } catch (error: unknown) {
    console.error('OIP API error:', error);
    return NextResponse.json(EMPTY_RESPONSE);
  }
}
