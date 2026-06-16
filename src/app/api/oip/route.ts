import { NextResponse } from 'next/server';
import { readFileSync, existsSync } from 'fs';
import { join } from 'path';

const CACHE_DIR = join(process.cwd(), '.oip-cache');
const PIPELINE_DATA_FILE = join(CACHE_DIR, 'pipeline-data.json');
const SUPPLEMENTARY_DATA_FILE = join(CACHE_DIR, 'supplementary-data.json');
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
  dataSources: [],
  rawData: [],
  cleanedData: [],
  entities: [],
  signals: [],
};

function readJsonFile(filePath: string): Record<string, unknown> | null {
  if (!existsSync(filePath)) return null;
  try {
    return JSON.parse(readFileSync(filePath, 'utf-8'));
  } catch {
    return null;
  }
}

export async function GET(request: Request) {
  try {
    const { searchParams } = new URL(request.url);
    const action = searchParams.get('action') || 'pipeline';

    if (action === 'capital') {
      return NextResponse.json({ error: 'Capital query requires active collectors.' }, { status: 503 });
    }

    // Serve pre-generated pipeline data from JSON file
    const pipelineData = readJsonFile(PIPELINE_DATA_FILE);
    const supplementaryData = readJsonFile(SUPPLEMENTARY_DATA_FILE);

    if (pipelineData) {
      // Merge pipeline data with supplementary data
      const response = { ...pipelineData };

      // Add supplementary tab data if available
      if (supplementaryData) {
        (response as Record<string, unknown>).dataSources = supplementaryData.dataSources || [];
        (response as Record<string, unknown>).rawData = supplementaryData.rawData || [];
        (response as Record<string, unknown>).cleanedData = supplementaryData.cleanedData || [];
        (response as Record<string, unknown>).entities = supplementaryData.entities || [];
        (response as Record<string, unknown>).signals = supplementaryData.signals || [];
        (response as Record<string, unknown>).marketIntel = supplementaryData.marketIntel || [];
        (response as Record<string, unknown>).demandSignals = supplementaryData.demandSignals || [];
        (response as Record<string, unknown>).companies = supplementaryData.companies || [];
        (response as Record<string, unknown>).products = supplementaryData.products || [];
      }

      return NextResponse.json(response);
    }

    // Fallback: try to include source reliability if available
    const reliabilityData = readJsonFile(RELIABILITY_DATA_FILE);
    if (reliabilityData) {
      const response = { ...EMPTY_RESPONSE };
      response.stats.sourceReliability = {
        sources: (reliabilityData.sources as unknown[]) || [],
        overallComposite: (reliabilityData.overall_composite as number) || 0,
      };
      return NextResponse.json(response);
    }

    return NextResponse.json(EMPTY_RESPONSE);
  } catch (error: unknown) {
    console.error('OIP API error:', error);
    return NextResponse.json(EMPTY_RESPONSE);
  }
}
