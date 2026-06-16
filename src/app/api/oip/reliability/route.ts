import { NextResponse } from 'next/server';
import { readFileSync, existsSync } from 'fs';
import { join } from 'path';

const CACHE_DIR = join(process.cwd(), '.oip-cache');
const RELIABILITY_DATA_FILE = join(CACHE_DIR, 'reliability-data.json');

const EMPTY_RELIABILITY = {
  sources: [],
  overall_composite: 0,
  total_sources: 0,
  high_reliability: 0,
  medium_reliability: 0,
  low_reliability: 0,
};

export async function GET() {
  try {
    // Serve pre-generated reliability data from JSON file
    if (existsSync(RELIABILITY_DATA_FILE)) {
      try {
        const data = JSON.parse(readFileSync(RELIABILITY_DATA_FILE, 'utf-8'));
        return NextResponse.json(data);
      } catch {
        // Corrupt file, fall through
      }
    }

    return NextResponse.json(EMPTY_RELIABILITY);
  } catch (error: unknown) {
    console.error('Reliability API error:', error);
    return NextResponse.json(EMPTY_RELIABILITY);
  }
}
