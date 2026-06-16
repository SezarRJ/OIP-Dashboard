'use client'

import { useEffect, useState, useCallback } from 'react'
import {
  Database, Layers, ScanSearch, GitBranch, Activity, Briefcase,
  Search, Download, Plus, ChevronDown, RefreshCw, Radar, Target,
  ArrowUpRight, Clock, MapPin, CheckCircle2, XCircle, AlertTriangle,
  Eye, ShieldAlert, TrendingUp, DollarSign, Zap, Star, BarChart3,
  Filter, Globe, ExternalLink
} from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Progress } from '@/components/ui/progress'
import { Separator } from '@/components/ui/separator'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, ScatterChart, Scatter, ZAxis,
} from 'recharts'

// ─── Types ───
interface Opportunity {
  title: string; type: string; sourceCountry: string; targetCountry: string
  productCategory: string; whyExists: string; windowEstimate: string
  isRepeatable: boolean; confidence: number; urgency: string
  capitalRequired: number; expectedProfit: number; expectedROI: number
  riskScore: number; opportunityScore: number; tier: string
  recommendation: string; recommendationMsg: string; riskLevel: string
  keyRisks: string[]; cashCycleDays: number; suppliersFound: number; buyersFound: number
}

interface Briefing {
  date: string; totalOpportunities: number; newIn24h: number
  totalPotentialProfit: number; executiveSummary: string; topRecommendation: string
  byCapitalTier: Record<string, { title: string; score: number; roi: number; risk: number }[]>
  byCategory: Record<string, { title: string; score: number }[]>
  forwardLooking: Record<string, { title: string }[]>
  marketCommentary: string
}

interface Stats {
  companiesCollected: number; productsCollected: number
  demandSignalsCollected: number; marketIntelCollected: number
  opportunitiesDetected: number; opportunitiesAnalyzed: number; duration: string
}

interface PipelineData {
  opportunities: Opportunity[]; briefing: Briefing; stats: Stats
}

// ─── Constants ───
const COUNTRY_FLAGS: Record<string, string> = {
  TR: '🇹🇷', IQ: '🇮🇶', SY: '🇸🇾', IR: '🇮🇷', CN: '🇨🇳',
  SA: '🇸🇦', AE: '🇦🇪', QA: '🇶🇦', KW: '🇰🇼', OM: '🇴🇲', BH: '🇧🇭',
}

const TYPE_COLORS: Record<string, string> = {
  trade_arbitrage: '#f59e0b', information_arbitrage: '#8b5cf6', supply_gap: '#ef4444',
  demand_gap: '#f97316', inventory_liquidation: '#ec4899', project_procurement: '#14b8a6',
  tender_opportunity: '#06b6d4', reconstruction: '#6366f1', regional_shortage: '#dc2626',
  emerging_demand: '#22c55e', regulatory_change: '#a855f7', shipping_route_advantage: '#0ea5e9',
  supplier_buyer_match: '#84cc16', brokerage: '#10b981',
}

const TIER_BADGE: Record<string, string> = {
  S: 'bg-yellow-500 text-white', A: 'bg-emerald-500 text-white',
  B: 'bg-sky-500 text-white', C: 'bg-orange-500 text-white', D: 'bg-red-500 text-white',
}

const RISK_BADGE: Record<string, string> = {
  low: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  medium: 'bg-amber-50 text-amber-700 border-amber-200',
  high: 'bg-orange-50 text-orange-700 border-orange-200',
  extreme: 'bg-red-50 text-red-700 border-red-200',
}

const VALIDATION_STATUS: Record<string, { label: string; color: string }> = {
  verified: { label: 'Verified', color: 'bg-emerald-50 text-emerald-700 border-emerald-200' },
  partially_verified: { label: 'Partially Verified', color: 'bg-amber-50 text-amber-700 border-amber-200' },
  speculative: { label: 'Speculative', color: 'bg-gray-50 text-gray-700 border-gray-200' },
}

function fmt(n: number): string {
  const v = typeof n === 'number' && isFinite(n) ? n : 0
  if (v >= 1e9) return `$${(v / 1e9).toFixed(1)}B`
  if (v >= 1e6) return `$${(v / 1e6).toFixed(1)}M`
  if (v >= 1e3) return `$${(v / 1e3).toFixed(1)}K`
  return `$${v.toFixed(0)}`
}

function fmtROI(n: number): string {
  const v = typeof n === 'number' && isFinite(n) ? n : 0
  if (v >= 1e6) return `${(v / 1e6).toFixed(1)}M%`
  if (v >= 1e3) return `${(v / 1e3).toFixed(1)}K%`
  return `${v.toFixed(1)}%`
}

// ─── Mock Data Sources ───
const DATA_SOURCES = [
  { name: 'Alibaba B2B Marketplace', type: 'B2B Marketplace', country: 'CN', reliability: 82, status: 'active' },
  { name: 'UN Comtrade', type: 'Trade Database', country: 'UN', reliability: 95, status: 'active' },
  { name: 'Iraq Tenders Portal', type: 'Tender Platform', country: 'IQ', reliability: 78, status: 'active' },
  { name: 'DG Market', type: 'Tender Platform', country: 'Global', reliability: 85, status: 'active' },
  { name: 'Reuters News Feed', type: 'News Source', country: 'Global', reliability: 92, status: 'active' },
  { name: 'Turkish Export Registry', type: 'Government DB', country: 'TR', reliability: 88, status: 'active' },
  { name: 'Made-in-China', type: 'B2B Marketplace', country: 'CN', reliability: 75, status: 'paused' },
  { name: 'Saudi Etimad', type: 'Tender Platform', country: 'SA', reliability: 90, status: 'active' },
  { name: 'UAE Tenders', type: 'Tender Platform', country: 'AE', reliability: 87, status: 'active' },
  { name: 'Bloomberg Commodities', type: 'News Source', country: 'Global', reliability: 94, status: 'active' },
  { name: 'TradeKey', type: 'B2B Marketplace', country: 'Global', reliability: 70, status: 'paused' },
  { name: 'TurkExim', type: 'B2B Marketplace', country: 'TR', reliability: 80, status: 'active' },
]

const RAW_DATA_ENTRIES = [
  { id: 'RD-001', source: 'Alibaba', type: 'Product Listing', country: 'CN', records: 1247, ingestedAt: '2026-06-16 04:32', status: 'processed' },
  { id: 'RD-002', source: 'Iraq Tenders', type: 'Tender', country: 'IQ', records: 23, ingestedAt: '2026-06-16 03:15', status: 'processed' },
  { id: 'RD-003', source: 'UN Comtrade', type: 'Trade Stats', country: 'UN', records: 856, ingestedAt: '2026-06-16 02:00', status: 'processed' },
  { id: 'RD-004', source: 'Reuters', type: 'News Article', country: 'Global', records: 42, ingestedAt: '2026-06-16 04:45', status: 'processed' },
  { id: 'RD-005', source: 'TurkExim', type: 'Company Profile', country: 'TR', records: 189, ingestedAt: '2026-06-16 01:30', status: 'processed' },
  { id: 'RD-006', source: 'Saudi Etimad', type: 'Tender', country: 'SA', records: 15, ingestedAt: '2026-06-16 00:00', status: 'pending' },
]

const CLEANED_ENTRIES = [
  { id: 'CD-001', originalRecords: 1247, deduplicated: 1089, normalized: 1089, trustScore: 82, completedAt: '2026-06-16 04:35' },
  { id: 'CD-002', originalRecords: 23, deduplicated: 23, normalized: 23, trustScore: 78, completedAt: '2026-06-16 03:20' },
  { id: 'CD-003', originalRecords: 856, deduplicated: 812, normalized: 812, trustScore: 95, completedAt: '2026-06-16 02:15' },
  { id: 'CD-004', originalRecords: 42, deduplicated: 38, normalized: 38, trustScore: 92, completedAt: '2026-06-16 04:50' },
  { id: 'CD-005', originalRecords: 189, deduplicated: 175, normalized: 175, trustScore: 80, completedAt: '2026-06-16 01:35' },
]

const ENTITY_ENTRIES = [
  { id: 'ENT-001', name: 'Ankara Steel Industries', type: 'Company', country: 'TR', sources: 3, resolved: true, reliability: 85 },
  { id: 'ENT-002', name: 'Steel Rebar 12mm', type: 'Product', country: 'CN', sources: 4, resolved: true, reliability: 90 },
  { id: 'ENT-003', name: 'Basra Hospital Reconstruction', type: 'Project', country: 'IQ', sources: 2, resolved: true, reliability: 75 },
  { id: 'ENT-004', name: 'Istanbul Textile Group', type: 'Company', country: 'TR', sources: 2, resolved: true, reliability: 88 },
  { id: 'ENT-005', name: 'Saudi NEOM Extension', type: 'Project', country: 'SA', sources: 3, resolved: true, reliability: 95 },
  { id: 'ENT-006', name: 'Medical Scrubs', type: 'Product', country: 'CN', sources: 2, resolved: false, reliability: 70 },
]

const SIGNAL_ENTRIES = [
  { id: 'SIG-001', type: 'Demand Spike', product: 'Diesel Generators', country: 'IQ', magnitude: 90, direction: 'positive', detectedAt: '2026-06-16 04:00' },
  { id: 'SIG-002', type: 'Regulatory Change', product: 'Steel Products', country: 'IQ', magnitude: 85, direction: 'positive', detectedAt: '2026-06-16 02:30' },
  { id: 'SIG-003', type: 'Currency Change', product: 'All', country: 'TR', magnitude: 70, direction: 'positive', detectedAt: '2026-06-15 18:00' },
  { id: 'SIG-004', type: 'Supply Shortage', product: 'Medical Equipment', country: 'IQ', magnitude: 88, direction: 'positive', detectedAt: '2026-06-16 03:15' },
  { id: 'SIG-005', type: 'New Project', product: 'Construction Materials', country: 'SA', magnitude: 95, direction: 'positive', detectedAt: '2026-06-16 01:00' },
  { id: 'SIG-006', type: 'New Tender', product: 'Pipeline Materials', country: 'KW', magnitude: 80, direction: 'positive', detectedAt: '2026-06-16 00:30' },
]

// ─── Table Component ───
function DataTable({ headers, rows, emptyMessage = 'No results found.' }: {
  headers: { key: string; label: string; render?: (val: unknown, row: Record<string, unknown>) => React.ReactNode }[]
  rows: Record<string, unknown>[]
  emptyMessage?: string
}) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="bg-gray-50 border-b">
            {headers.map(h => (
              <th key={h.key} className="text-left px-4 py-3 text-gray-600 font-medium text-xs uppercase tracking-wider">
                {h.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.length === 0 ? (
            <tr><td colSpan={headers.length} className="text-center py-12 text-gray-400">{emptyMessage}</td></tr>
          ) : rows.map((row, i) => (
            <tr key={i} className="border-b border-gray-100 hover:bg-gray-50/50 transition-colors">
              {headers.map(h => (
                <td key={h.key} className="px-4 py-3 text-gray-700">
                  {h.render ? h.render(row[h.key], row) : String(row[h.key] ?? '')}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function StatusBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    active: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    paused: 'bg-amber-50 text-amber-700 border-amber-200',
    processed: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    pending: 'bg-amber-50 text-amber-700 border-amber-200',
    error: 'bg-red-50 text-red-700 border-red-200',
  }
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium border ${styles[status] || styles.pending}`}>
      <span className={`w-1.5 h-1.5 rounded-full mr-1.5 ${status === 'active' || status === 'processed' ? 'bg-emerald-500' : 'bg-amber-500'}`} />
      {status.charAt(0).toUpperCase() + status.slice(1)}
    </span>
  )
}

function ReliabilityBar({ score }: { score: number }) {
  const color = score >= 85 ? 'bg-emerald-500' : score >= 70 ? 'bg-amber-500' : 'bg-red-500'
  return (
    <div className="flex items-center gap-2">
      <div className="flex-1 h-1.5 bg-gray-100 rounded-full overflow-hidden">
        <div className={`h-full rounded-full ${color}`} style={{ width: `${score}%` }} />
      </div>
      <span className="text-xs text-gray-500 w-8 text-right">{score}%</span>
    </div>
  )
}

// ─── Source Reliability Panel ───
interface ReliabilitySource {
  source_name: string
  reliability: number
  freshness: number
  historical_accuracy: number
  update_frequency: number
  commercial_relevance: number
  composite: number
  history?: Record<string, { timestamp: string; value: number }[]>
}

function ScoreGauge({ value, label, size = 'md' }: { value: number; label: string; size?: 'sm' | 'md' }) {
  const pct = Math.round(value * 100)
  const color = pct >= 70 ? 'text-emerald-600' : pct >= 40 ? 'text-amber-600' : 'text-red-600'
  const ringColor = pct >= 70 ? 'stroke-emerald-500' : pct >= 40 ? 'stroke-amber-500' : 'stroke-red-500'
  const radius = size === 'sm' ? 28 : 36
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (pct / 100) * circumference

  return (
    <div className="flex flex-col items-center gap-1">
      <svg width={radius * 2 + 12} height={radius * 2 + 12} className="transform -rotate-90">
        <circle cx={(radius * 2 + 12) / 2} cy={(radius * 2 + 12) / 2} r={radius} fill="none" stroke="#f3f4f6" strokeWidth={4} />
        <circle cx={(radius * 2 + 12) / 2} cy={(radius * 2 + 12) / 2} r={radius} fill="none" className={ringColor} strokeWidth={4}
          strokeDasharray={circumference} strokeDashoffset={offset} strokeLinecap="round" />
      </svg>
      <div className="absolute flex flex-col items-center justify-center" style={{ width: radius * 2 + 12, height: radius * 2 + 12 }}>
        <span className={`font-bold ${color} ${size === 'sm' ? 'text-sm' : 'text-lg'}`}>{pct}</span>
      </div>
      <span className="text-xs text-gray-500 text-center leading-tight mt-0.5">{label}</span>
    </div>
  )
}

function SourceReliabilityPanel() {
  const [reliability, setReliability] = useState<{ sources: ReliabilitySource[]; overall_composite: number; total_sources: number; high_reliability: number; medium_reliability: number; low_reliability: number } | null>(null)
  const [loading, setLoading] = useState(true)

  const fetchReliability = useCallback(async () => {
    setLoading(true)
    try {
      const res = await fetch('/api/oip/reliability')
      const data = await res.json()
      setReliability(data)
    } catch (err) {
      console.error('Failed to fetch reliability:', err)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { fetchReliability() }, [fetchReliability])

  if (loading) {
    return (
      <Card>
        <CardContent className="py-16 flex flex-col items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-amber-100 flex items-center justify-center">
            <ShieldAlert className="w-5 h-5 text-amber-600 animate-pulse" />
          </div>
          <p className="text-sm text-gray-500">Loading Source Reliability Engine...</p>
        </CardContent>
      </Card>
    )
  }

  if (!reliability || !reliability.sources || reliability.sources.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><ShieldAlert className="w-5 h-5 text-amber-600" /> Source Reliability Engine</CardTitle>
          <CardDescription>No reliability data yet. Run the pipeline to generate scores.</CardDescription>
        </CardHeader>
        <CardContent className="py-8 text-center">
          <p className="text-sm text-gray-400 mb-4">Source reliability scores are generated automatically after each collection cycle.</p>
          <Button onClick={fetchReliability} variant="outline" size="sm"><RefreshCw className="w-4 h-4 mr-1.5" /> Refresh</Button>
        </CardContent>
      </Card>
    )
  }

  const radarData = reliability.sources.map(s => ({
    name: s.source_name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
    reliability: Math.round(s.reliability * 100),
    freshness: Math.round(s.freshness * 100),
    accuracy: Math.round(s.historical_accuracy * 100),
    frequency: Math.round(s.update_frequency * 100),
    commercial: Math.round(s.commercial_relevance * 100),
  }))

  return (
    <div className="space-y-6">
      {/* Overview Cards */}
      <div className="grid grid-cols-4 gap-4">
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-emerald-100 flex items-center justify-center"><ShieldAlert className="w-5 h-5 text-emerald-600" /></div>
              <div>
                <p className="text-2xl font-bold text-gray-900">{Math.round(reliability.overall_composite * 100)}</p>
                <p className="text-xs text-gray-500">Overall Composite</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-emerald-50 flex items-center justify-center"><CheckCircle2 className="w-5 h-5 text-emerald-500" /></div>
              <div>
                <p className="text-2xl font-bold text-emerald-600">{reliability.high_reliability}</p>
                <p className="text-xs text-gray-500">High Reliability</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-amber-50 flex items-center justify-center"><AlertTriangle className="w-5 h-5 text-amber-500" /></div>
              <div>
                <p className="text-2xl font-bold text-amber-600">{reliability.medium_reliability}</p>
                <p className="text-xs text-gray-500">Medium Reliability</p>
              </div>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-red-50 flex items-center justify-center"><XCircle className="w-5 h-5 text-red-500" /></div>
              <div>
                <p className="text-2xl font-bold text-red-600">{reliability.low_reliability}</p>
                <p className="text-xs text-gray-500">Low Reliability</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Source Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {reliability.sources.map((source) => (
          <Card key={source.source_name} className="overflow-hidden">
            <div className={`h-1 ${source.composite >= 0.7 ? 'bg-emerald-500' : source.composite >= 0.4 ? 'bg-amber-500' : 'bg-red-500'}`} />
            <CardHeader className="pb-3">
              <div className="flex items-center justify-between">
                <CardTitle className="text-base">{source.source_name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}</CardTitle>
                <Badge className={`${source.composite >= 0.7 ? 'bg-emerald-50 text-emerald-700' : source.composite >= 0.4 ? 'bg-amber-50 text-amber-700' : 'bg-red-50 text-red-700'}`}>
                  {Math.round(source.composite * 100)}%
                </Badge>
              </div>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-5 gap-2">
                <div className="flex flex-col items-center">
                  <div className={`text-lg font-bold ${source.reliability >= 0.7 ? 'text-emerald-600' : source.reliability >= 0.4 ? 'text-amber-600' : 'text-red-600'}`}>
                    {Math.round(source.reliability * 100)}
                  </div>
                  <div className="text-[10px] text-gray-500 text-center leading-tight">Reliability</div>
                </div>
                <div className="flex flex-col items-center">
                  <div className={`text-lg font-bold ${source.freshness >= 0.7 ? 'text-emerald-600' : source.freshness >= 0.4 ? 'text-amber-600' : 'text-red-600'}`}>
                    {Math.round(source.freshness * 100)}
                  </div>
                  <div className="text-[10px] text-gray-500 text-center leading-tight">Freshness</div>
                </div>
                <div className="flex flex-col items-center">
                  <div className={`text-lg font-bold ${source.historical_accuracy >= 0.7 ? 'text-emerald-600' : source.historical_accuracy >= 0.4 ? 'text-amber-600' : 'text-red-600'}`}>
                    {Math.round(source.historical_accuracy * 100)}
                  </div>
                  <div className="text-[10px] text-gray-500 text-center leading-tight">Accuracy</div>
                </div>
                <div className="flex flex-col items-center">
                  <div className={`text-lg font-bold ${source.update_frequency >= 0.7 ? 'text-emerald-600' : source.update_frequency >= 0.4 ? 'text-amber-600' : 'text-red-600'}`}>
                    {Math.round(source.update_frequency * 100)}
                  </div>
                  <div className="text-[10px] text-gray-500 text-center leading-tight">Update Freq</div>
                </div>
                <div className="flex flex-col items-center">
                  <div className={`text-lg font-bold ${source.commercial_relevance >= 0.7 ? 'text-emerald-600' : source.commercial_relevance >= 0.4 ? 'text-amber-600' : 'text-red-600'}`}>
                    {Math.round(source.commercial_relevance * 100)}
                  </div>
                  <div className="text-[10px] text-gray-500 text-center leading-tight">Commercial</div>
                </div>
              </div>
              {/* Composite bar */}
              <div className="mt-3 flex items-center gap-2">
                <span className="text-xs text-gray-500 w-20">Composite</span>
                <div className="flex-1 h-2 bg-gray-100 rounded-full overflow-hidden">
                  <div className={`h-full rounded-full transition-all ${source.composite >= 0.7 ? 'bg-emerald-500' : source.composite >= 0.4 ? 'bg-amber-500' : 'bg-red-500'}`}
                    style={{ width: `${Math.round(source.composite * 100)}%` }} />
                </div>
                <span className="text-xs text-gray-600 font-medium w-8 text-right">{Math.round(source.composite * 100)}%</span>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Comparison Chart */}
      <Card>
        <CardHeader>
          <CardTitle className="text-base">Source Reliability Comparison</CardTitle>
          <CardDescription>Five-dimensional reliability scores across all sources (0-100)</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={radarData} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
                <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 11 }} />
                <YAxis dataKey="name" type="category" width={120} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="reliability" fill="#10b981" name="Reliability" barSize={8} />
                <Bar dataKey="freshness" fill="#06b6d4" name="Freshness" barSize={8} />
                <Bar dataKey="accuracy" fill="#8b5cf6" name="Accuracy" barSize={8} />
                <Bar dataKey="frequency" fill="#f59e0b" name="Update Freq" barSize={8} />
                <Bar dataKey="commercial" fill="#ef4444" name="Commercial" barSize={8} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

// ─── Main Page ───
export default function Home() {
  const [data, setData] = useState<PipelineData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState('opportunities')
  const [searchTerm, setSearchTerm] = useState('')
  const [statusFilter, setStatusFilter] = useState('all')

  const fetchData = useCallback(async () => {
    setLoading(true); setError(null)
    try {
      const res = await fetch('/api/oip')
      if (!res.ok) throw new Error('Failed to fetch')
      const json = await res.json()
      if (json.error) throw new Error(json.error)
      setData(json)
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to load')
    } finally { setLoading(false) }
  }, [])

  useEffect(() => { fetchData() }, [fetchData])

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="flex flex-col items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-emerald-500 flex items-center justify-center">
            <Radar className="w-7 h-7 text-white animate-pulse" />
          </div>
          <div className="text-center">
            <p className="text-base font-semibold text-gray-800">Loading Pipeline Data...</p>
            <p className="text-sm text-gray-500">Collecting, detecting, scoring opportunities</p>
          </div>
          <Progress className="w-56 h-1.5" />
        </div>
      </div>
    )
  }

  if (error || !data) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <Card className="max-w-md w-full mx-4">
          <CardHeader><CardTitle className="text-red-600 flex items-center gap-2"><AlertTriangle className="w-5 h-5" /> Pipeline Error</CardTitle></CardHeader>
          <CardContent>
            <p className="text-sm text-gray-500 mb-4">{error || 'Unknown error'}</p>
            <Button onClick={fetchData} className="w-full bg-emerald-500 hover:bg-emerald-600"><RefreshCw className="w-4 h-4 mr-2" /> Retry</Button>
          </CardContent>
        </Card>
      </div>
    )
  }

  const { opportunities, briefing, stats } = data
  const filtered = opportunities.filter(o => {
    const matchSearch = !searchTerm || o.title.toLowerCase().includes(searchTerm.toLowerCase()) || o.type.toLowerCase().includes(searchTerm.toLowerCase()) || o.productCategory.toLowerCase().includes(searchTerm.toLowerCase())
    const matchStatus = statusFilter === 'all' || o.riskLevel === statusFilter
    return matchSearch && matchStatus
  })

  // Chart data
  const typeCounts = opportunities.reduce<Record<string, number>>((acc, o) => { acc[o.type] = (acc[o.type] || 0) + 1; return acc }, {})
  const typeChartData = Object.entries(typeCounts).map(([name, value]) => ({ name: name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()), value, color: TYPE_COLORS[name] || '#6b7280' }))
  const corridorCounts: Record<string, number> = {}
  opportunities.forEach(o => { const key = `${o.sourceCountry} → ${o.targetCountry}`; corridorCounts[key] = (corridorCounts[key] || 0) + 1 })
  const corridorData = Object.entries(corridorCounts).sort(([, a], [, b]) => b - a).slice(0, 8).map(([name, count]) => ({ name, count }))
  const tierCounts = opportunities.reduce<Record<string, number>>((acc, o) => { acc[o.tier] = (acc[o.tier] || 0) + 1; return acc }, {})
  const tierData = Object.entries(tierCounts).sort(([a], [b]) => a.localeCompare(b)).map(([name, value]) => ({ name: `Tier ${name}`, value }))

  const navItems = [
    { id: 'sources', label: 'Sources', icon: Database },
    { id: 'reliability', label: 'Reliability', icon: ShieldAlert },
    { id: 'raw', label: 'Raw Data', icon: Layers },
    { id: 'cleaned', label: 'Cleaned', icon: ScanSearch },
    { id: 'entities', label: 'Entities', icon: Database },
    { id: 'graph', label: 'Graph', icon: GitBranch },
    { id: 'signals', label: 'Signals', icon: Activity },
    { id: 'opportunities', label: 'Opportunities', icon: Briefcase, primary: true },
  ]

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* ─── Header ─── */}
      <header className="sticky top-0 z-50 bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-emerald-500 flex items-center justify-center">
              <Radar className="w-5 h-5 text-white" />
            </div>
            <span className="text-lg font-bold text-gray-900 tracking-tight">OIP Pipeline</span>
          </div>
          <nav className="flex items-center gap-1">
            {navItems.map(item => (
              <button key={item.id} onClick={() => setActiveTab(item.id)}
                className={`flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                  activeTab === item.id
                    ? item.primary ? 'bg-emerald-500 text-white' : 'bg-emerald-50 text-emerald-700'
                    : 'text-gray-500 hover:text-gray-700 hover:bg-gray-50'
                }`}>
                <item.icon className="w-4 h-4" />
                <span className="hidden sm:inline">{item.label}</span>
              </button>
            ))}
          </nav>
          <Button variant="outline" size="sm" onClick={fetchData} className="text-gray-500">
            <RefreshCw className="w-3.5 h-3.5 mr-1.5" /> Refresh
          </Button>
        </div>
      </header>

      {/* ─── Main Content ─── */}
      <main className="flex-1 max-w-7xl mx-auto w-full px-6 py-8">
        {/* ─── Sources Tab ─── */}
        {activeTab === 'sources' && (
          <Card>
            <CardHeader className="flex flex-row items-start justify-between">
              <div>
                <CardTitle className="text-xl">Data Sources</CardTitle>
                <CardDescription>Manage external connections and scrapers.</CardDescription>
              </div>
              <div className="flex items-center gap-2">
                <Button variant="outline" size="sm" className="text-gray-600"><Download className="w-4 h-4 mr-1.5" /> Export CSV</Button>
                <Button size="sm" className="bg-emerald-500 hover:bg-emerald-600"><Plus className="w-4 h-4 mr-1.5" /> Add Source</Button>
              </div>
            </CardHeader>
            <CardContent>
              <div className="flex items-center gap-3 mb-4">
                <div className="relative flex-1">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                  <Input placeholder="Search sources..." className="pl-9" />
                </div>
                <select className="border rounded-lg px-3 py-2 text-sm text-gray-600 bg-white">
                  <option>All Statuses</option>
                  <option>Active</option>
                  <option>Paused</option>
                </select>
              </div>
              <DataTable
                headers={[
                  { key: 'name', label: 'Source Name', render: (v: unknown) => <span className="font-medium text-gray-900">{String(v)}</span> },
                  { key: 'type', label: 'Type' },
                  { key: 'country', label: 'Country', render: (v: unknown) => <span>{COUNTRY_FLAGS[String(v)] || ''} {String(v)}</span> },
                  { key: 'reliability', label: 'Reliability', render: (v: unknown) => <ReliabilityBar score={Number(v)} /> },
                  { key: 'status', label: 'Status', render: (v: unknown) => <StatusBadge status={String(v)} /> },
                  { key: 'actions', label: 'Actions', render: () => <Button variant="ghost" size="sm" className="text-gray-400 h-8 w-8 p-0"><ExternalLink className="w-4 h-4" /></Button> },
                ]}
                rows={DATA_SOURCES as unknown as Record<string, unknown>[]}
              />
            </CardContent>
          </Card>
        )}

        {/* ─── Source Reliability Tab ─── */}
        {activeTab === 'reliability' && (
          <SourceReliabilityPanel />
        )}

        {/* ─── Raw Data Tab ─── */}
        {activeTab === 'raw' && (
          <Card>
            <CardHeader className="flex flex-row items-start justify-between">
              <div>
                <CardTitle className="text-xl">Raw Market Intelligence</CardTitle>
                <CardDescription>Ingested data from all connected sources before cleaning.</CardDescription>
              </div>
              <Button variant="outline" size="sm" className="text-gray-600"><Download className="w-4 h-4 mr-1.5" /> Export CSV</Button>
            </CardHeader>
            <CardContent>
              <div className="flex items-center gap-3 mb-4">
                <div className="relative flex-1"><Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" /><Input placeholder="Search raw data..." className="pl-9" /></div>
                <select className="border rounded-lg px-3 py-2 text-sm text-gray-600 bg-white"><option>All Statuses</option><option>Processed</option><option>Pending</option></select>
              </div>
              <DataTable
                headers={[
                  { key: 'id', label: 'ID', render: (v: unknown) => <span className="font-mono text-xs text-gray-500">{String(v)}</span> },
                  { key: 'source', label: 'Source', render: (v: unknown) => <span className="font-medium text-gray-900">{String(v)}</span> },
                  { key: 'type', label: 'Type' },
                  { key: 'country', label: 'Country', render: (v: unknown) => <span>{COUNTRY_FLAGS[String(v)] || ''} {String(v)}</span> },
                  { key: 'records', label: 'Records', render: (v: unknown) => <span className="font-mono">{Number(v).toLocaleString()}</span> },
                  { key: 'ingestedAt', label: 'Ingested At' },
                  { key: 'status', label: 'Status', render: (v: unknown) => <StatusBadge status={String(v)} /> },
                ]}
                rows={RAW_DATA_ENTRIES as unknown as Record<string, unknown>[]}
              />
            </CardContent>
          </Card>
        )}

        {/* ─── Cleaned Tab ─── */}
        {activeTab === 'cleaned' && (
          <Card>
            <CardHeader className="flex flex-row items-start justify-between">
              <div>
                <CardTitle className="text-xl">Cleaned & Normalized Data</CardTitle>
                <CardDescription>Deduplicated, normalized, and trusted structured intelligence.</CardDescription>
              </div>
              <Button variant="outline" size="sm" className="text-gray-600"><Download className="w-4 h-4 mr-1.5" /> Export CSV</Button>
            </CardHeader>
            <CardContent>
              <DataTable
                headers={[
                  { key: 'id', label: 'Batch ID', render: (v: unknown) => <span className="font-mono text-xs text-gray-500">{String(v)}</span> },
                  { key: 'originalRecords', label: 'Original', render: (v: unknown) => <span className="font-mono">{Number(v).toLocaleString()}</span> },
                  { key: 'deduplicated', label: 'Deduplicated', render: (v: unknown) => <span className="font-mono">{Number(v).toLocaleString()}</span> },
                  { key: 'normalized', label: 'Normalized', render: (v: unknown) => <span className="font-mono">{Number(v).toLocaleString()}</span> },
                  { key: 'trustScore', label: 'Trust Score', render: (v: unknown) => <ReliabilityBar score={Number(v)} /> },
                  { key: 'completedAt', label: 'Completed At' },
                ]}
                rows={CLEANED_ENTRIES as unknown as Record<string, unknown>[]}
              />
            </CardContent>
          </Card>
        )}

        {/* ─── Entities Tab ─── */}
        {activeTab === 'entities' && (
          <Card>
            <CardHeader className="flex flex-row items-start justify-between">
              <div>
                <CardTitle className="text-xl">Unified Entity Database</CardTitle>
                <CardDescription>Resolved and unified entities across all sources.</CardDescription>
              </div>
              <Button variant="outline" size="sm" className="text-gray-600"><Download className="w-4 h-4 mr-1.5" /> Export CSV</Button>
            </CardHeader>
            <CardContent>
              <div className="flex items-center gap-3 mb-4">
                <div className="relative flex-1"><Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" /><Input placeholder="Search entities..." className="pl-9" /></div>
                <select className="border rounded-lg px-3 py-2 text-sm text-gray-600 bg-white"><option>All Types</option><option>Company</option><option>Product</option><option>Project</option></select>
              </div>
              <DataTable
                headers={[
                  { key: 'id', label: 'ID', render: (v: unknown) => <span className="font-mono text-xs text-gray-500">{String(v)}</span> },
                  { key: 'name', label: 'Entity Name', render: (v: unknown) => <span className="font-medium text-gray-900">{String(v)}</span> },
                  { key: 'type', label: 'Type', render: (v: unknown) => <Badge variant="outline" className="text-xs font-normal">{String(v)}</Badge> },
                  { key: 'country', label: 'Country', render: (v: unknown) => <span>{COUNTRY_FLAGS[String(v)] || ''} {String(v)}</span> },
                  { key: 'sources', label: 'Sources', render: (v: unknown) => <span className="font-mono">{Number(v)}</span> },
                  { key: 'resolved', label: 'Resolved', render: (v: unknown) => v ? <CheckCircle2 className="w-4 h-4 text-emerald-500" /> : <XCircle className="w-4 h-4 text-gray-300" /> },
                  { key: 'reliability', label: 'Reliability', render: (v: unknown) => <ReliabilityBar score={Number(v)} /> },
                ]}
                rows={ENTITY_ENTRIES as unknown as Record<string, unknown>[]}
              />
            </CardContent>
          </Card>
        )}

        {/* ─── Graph Tab ─── */}
        {activeTab === 'graph' && (
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="text-xl">Market Knowledge Graph</CardTitle>
                <CardDescription>Relationships between companies, products, buyers, countries, and projects.</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-6">
                  <div className="text-center p-4 bg-gray-50 rounded-xl">
                    <p className="text-2xl font-bold text-gray-900">{stats.companiesCollected}</p>
                    <p className="text-xs text-gray-500 mt-1">Companies</p>
                  </div>
                  <div className="text-center p-4 bg-gray-50 rounded-xl">
                    <p className="text-2xl font-bold text-gray-900">{stats.productsCollected}</p>
                    <p className="text-xs text-gray-500 mt-1">Products</p>
                  </div>
                  <div className="text-center p-4 bg-gray-50 rounded-xl">
                    <p className="text-2xl font-bold text-gray-900">{stats.demandSignalsCollected}</p>
                    <p className="text-xs text-gray-500 mt-1">Demand Signals</p>
                  </div>
                  <div className="text-center p-4 bg-gray-50 rounded-xl">
                    <p className="text-2xl font-bold text-gray-900">{stats.marketIntelCollected}</p>
                    <p className="text-xs text-gray-500 mt-1">Intel Items</p>
                  </div>
                  <div className="text-center p-4 bg-gray-50 rounded-xl">
                    <p className="text-2xl font-bold text-emerald-600">{stats.opportunitiesDetected}</p>
                    <p className="text-xs text-gray-500 mt-1">Opportunities</p>
                  </div>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <h4 className="text-sm font-medium text-gray-700 mb-3">Top Trade Corridors</h4>
                    <ResponsiveContainer width="100%" height={250}>
                      <BarChart data={corridorData} layout="vertical">
                        <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                        <XAxis type="number" tick={{ fontSize: 10 }} />
                        <YAxis dataKey="name" type="category" tick={{ fontSize: 10 }} width={90} />
                        <Tooltip />
                        <Bar dataKey="count" fill="#10b981" radius={[0, 4, 4, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                  <div>
                    <h4 className="text-sm font-medium text-gray-700 mb-3">Opportunity Types</h4>
                    <ResponsiveContainer width="100%" height={250}>
                      <PieChart>
                        <Pie data={typeChartData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label={({ name, percent }) => `${name.substring(0, 10)} ${(percent * 100).toFixed(0)}%`} labelLine={false} fontSize={8}>
                          {typeChartData.map((entry, i) => <Cell key={i} fill={entry.color} />)}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {/* ─── Signals Tab ─── */}
        {activeTab === 'signals' && (
          <Card>
            <CardHeader className="flex flex-row items-start justify-between">
              <div>
                <CardTitle className="text-xl">Market Signals</CardTitle>
                <CardDescription>Detected market anomalies and changes across all monitored sources.</CardDescription>
              </div>
              <Button variant="outline" size="sm" className="text-gray-600"><Download className="w-4 h-4 mr-1.5" /> Export CSV</Button>
            </CardHeader>
            <CardContent>
              <DataTable
                headers={[
                  { key: 'id', label: 'ID', render: (v: unknown) => <span className="font-mono text-xs text-gray-500">{String(v)}</span> },
                  { key: 'type', label: 'Signal Type', render: (v: unknown) => <Badge variant="outline" className="text-xs font-normal">{String(v).replace(/_/g, ' ')}</Badge> },
                  { key: 'product', label: 'Product', render: (v: unknown) => <span className="font-medium text-gray-900">{String(v)}</span> },
                  { key: 'country', label: 'Country', render: (v: unknown) => <span>{COUNTRY_FLAGS[String(v)] || ''} {String(v)}</span> },
                  { key: 'magnitude', label: 'Magnitude', render: (v: unknown) => <ReliabilityBar score={Number(v)} /> },
                  { key: 'direction', label: 'Direction', render: (v: unknown) => <Badge className={`text-xs ${String(v) === 'positive' ? 'bg-emerald-50 text-emerald-700' : 'bg-red-50 text-red-700'}`}>{String(v)}</Badge> },
                  { key: 'detectedAt', label: 'Detected At' },
                ]}
                rows={SIGNAL_ENTRIES as unknown as Record<string, unknown>[]}
              />
            </CardContent>
          </Card>
        )}

        {/* ─── Opportunities Tab ─── */}
        {activeTab === 'opportunities' && (
          <div className="space-y-6">
            {/* Stats Row */}
            <div className="grid grid-cols-2 md:grid-cols-6 gap-3">
              {[
                { label: 'Opportunities', value: opportunities.length, color: '' },
                { label: 'S/A Tier', value: opportunities.filter(o => o.tier === 'S' || o.tier === 'A').length, color: 'text-emerald-600' },
                { label: 'Avg Score', value: (opportunities.reduce((s, o) => s + o.opportunityScore, 0) / opportunities.length).toFixed(1), color: '' },
                { label: 'Avg Risk', value: (opportunities.reduce((s, o) => s + o.riskScore, 0) / opportunities.length).toFixed(1), color: 'text-amber-600' },
                { label: 'Potential Profit', value: fmt(briefing?.totalPotentialProfit || 0), color: 'text-emerald-600' },
                { label: 'New (24h)', value: briefing?.newIn24h || 0, color: '' },
              ].map((s, i) => (
                <div key={i} className="bg-white rounded-xl p-4 text-center border border-gray-100">
                  <p className="text-xs text-gray-500">{s.label}</p>
                  <p className={`text-xl font-bold ${s.color}`}>{s.value}</p>
                </div>
              ))}
            </div>

            {/* Top Recommendation */}
            {opportunities[0] && (
              <Card className="border-l-4 border-l-emerald-500">
                <CardContent className="p-5">
                  <div className="flex items-center gap-2 mb-2">
                    <Star className="w-5 h-5 text-amber-500" />
                    <span className="text-sm font-semibold text-gray-500 uppercase tracking-wider">Top Recommendation</span>
                  </div>
                  <div className="flex items-center gap-3 mb-3">
                    <span className={`inline-flex items-center justify-center w-8 h-8 rounded text-xs font-bold ${TIER_BADGE[opportunities[0].tier] || TIER_BADGE.C}`}>{opportunities[0].tier}</span>
                    <h2 className="text-lg font-semibold text-gray-900">{opportunities[0].title}</h2>
                  </div>
                  <div className="grid grid-cols-2 md:grid-cols-6 gap-3 text-sm">
                    <div><span className="text-gray-500">Corridor</span><p className="font-medium">{COUNTRY_FLAGS[opportunities[0].sourceCountry]} {opportunities[0].sourceCountry} → {COUNTRY_FLAGS[opportunities[0].targetCountry]} {opportunities[0].targetCountry}</p></div>
                    <div><span className="text-gray-500">Type</span><p className="font-medium">{opportunities[0].type.replace(/_/g, ' ')}</p></div>
                    <div><span className="text-gray-500">Capital</span><p className="font-medium">{fmt(opportunities[0].capitalRequired)}</p></div>
                    <div><span className="text-gray-500">Profit</span><p className="font-medium text-emerald-600">{fmt(opportunities[0].expectedProfit)}</p></div>
                    <div><span className="text-gray-500">ROI</span><p className="font-medium text-emerald-600">{fmtROI(opportunities[0].expectedROI)}</p></div>
                    <div><span className="text-gray-500">Score</span><p className="font-medium">{opportunities[0].opportunityScore.toFixed(1)}/100</p></div>
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Validated Opportunities Table */}
            <Card>
              <CardHeader className="flex flex-row items-start justify-between">
                <div>
                  <CardTitle className="text-xl">Validated Opportunities</CardTitle>
                  <CardDescription>Market opportunities that passed stringent validation checks.</CardDescription>
                </div>
                <Button variant="outline" size="sm" className="text-gray-600"><Download className="w-4 h-4 mr-1.5" /> Export CSV</Button>
              </CardHeader>
              <CardContent>
                <div className="flex items-center gap-3 mb-4">
                  <div className="relative flex-1">
                    <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                    <Input placeholder="Search opportunities..." value={searchTerm} onChange={(e) => setSearchTerm(e.target.value)} className="pl-9" />
                  </div>
                  <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} className="border rounded-lg px-3 py-2 text-sm text-gray-600 bg-white">
                    <option value="all">All Statuses</option>
                    <option value="low">Low Risk</option>
                    <option value="medium">Medium Risk</option>
                    <option value="high">High Risk</option>
                  </select>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="bg-gray-50 border-b">
                        <th className="text-left px-4 py-3 text-gray-600 font-medium text-xs uppercase tracking-wider">Tier</th>
                        <th className="text-left px-4 py-3 text-gray-600 font-medium text-xs uppercase tracking-wider">Opportunity</th>
                        <th className="text-left px-4 py-3 text-gray-600 font-medium text-xs uppercase tracking-wider">Corridor</th>
                        <th className="text-left px-4 py-3 text-gray-600 font-medium text-xs uppercase tracking-wider">Type</th>
                        <th className="text-right px-4 py-3 text-gray-600 font-medium text-xs uppercase tracking-wider">Score</th>
                        <th className="text-right px-4 py-3 text-gray-600 font-medium text-xs uppercase tracking-wider">Capital</th>
                        <th className="text-right px-4 py-3 text-gray-600 font-medium text-xs uppercase tracking-wider">Profit</th>
                        <th className="text-right px-4 py-3 text-gray-600 font-medium text-xs uppercase tracking-wider">ROI</th>
                        <th className="text-left px-4 py-3 text-gray-600 font-medium text-xs uppercase tracking-wider">Risk</th>
                        <th className="text-left px-4 py-3 text-gray-600 font-medium text-xs uppercase tracking-wider">Validation</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filtered.slice(0, 20).map((opp, i) => {
                        const valStatus = opp.opportunityScore >= 70 && opp.riskScore < 50 ? 'verified' : opp.opportunityScore >= 50 ? 'partially_verified' : 'speculative'
                        return (
                          <tr key={i} className="border-b border-gray-100 hover:bg-gray-50/50 transition-colors">
                            <td className="px-4 py-3"><span className={`inline-flex items-center justify-center w-6 h-6 rounded text-xs font-bold ${TIER_BADGE[opp.tier] || TIER_BADGE.C}`}>{opp.tier}</span></td>
                            <td className="px-4 py-3"><span className="font-medium text-gray-900 text-xs">{opp.title.substring(0, 45)}</span></td>
                            <td className="px-4 py-3 text-xs">{COUNTRY_FLAGS[opp.sourceCountry]}{opp.sourceCountry} → {COUNTRY_FLAGS[opp.targetCountry]}{opp.targetCountry}</td>
                            <td className="px-4 py-3"><Badge variant="outline" className="text-xs font-normal">{opp.type.replace(/_/g, ' ')}</Badge></td>
                            <td className="px-4 py-3 text-right font-mono text-xs">{opp.opportunityScore.toFixed(1)}</td>
                            <td className="px-4 py-3 text-right text-xs">{fmt(opp.capitalRequired)}</td>
                            <td className="px-4 py-3 text-right text-xs text-emerald-600 font-medium">{fmt(opp.expectedProfit)}</td>
                            <td className="px-4 py-3 text-right text-xs text-emerald-600">{fmtROI(opp.expectedROI)}</td>
                            <td className="px-4 py-3"><Badge variant="outline" className={`text-xs ${RISK_BADGE[opp.riskLevel] || ''}`}>{opp.riskLevel} {opp.riskScore.toFixed(0)}</Badge></td>
                            <td className="px-4 py-3"><Badge variant="outline" className={`text-xs ${VALIDATION_STATUS[valStatus]?.color || ''}`}>{VALIDATION_STATUS[valStatus]?.label || 'Unknown'}</Badge></td>
                          </tr>
                        )
                      })}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>

            {/* Charts */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card>
                <CardHeader className="pb-2"><CardTitle className="text-sm">Tier Distribution</CardTitle></CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={220}>
                    <PieChart>
                      <Pie data={tierData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={70} label={({ name, value }) => `${name}: ${value}`} fontSize={10}>
                        <Cell fill="#eab308" /><Cell fill="#10b981" /><Cell fill="#3b82f6" /><Cell fill="#f97316" /><Cell fill="#ef4444" />
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
              <Card>
                <CardHeader className="pb-2"><CardTitle className="text-sm">Risk vs Score</CardTitle></CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={220}>
                    <ScatterChart>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                      <XAxis dataKey="x" name="Risk" tick={{ fontSize: 9 }} label={{ value: 'Risk', position: 'bottom', fontSize: 9 }} />
                      <YAxis dataKey="y" name="Score" tick={{ fontSize: 9 }} label={{ value: 'Score', angle: -90, position: 'insideLeft', fontSize: 9 }} />
                      <ZAxis dataKey="z" range={[20, 200]} />
                      <Tooltip />
                      <Scatter data={opportunities.map(o => ({ x: o.riskScore, y: o.opportunityScore, z: Math.max(Math.log10(Math.abs(o.expectedProfit) + 1) * 5, 20) }))} fill="#10b981" fillOpacity={0.5} />
                    </ScatterChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          </div>
        )}
      </main>

      {/* ─── Footer ─── */}
      <footer className="border-t border-gray-200 bg-white mt-auto">
        <div className="max-w-7xl mx-auto px-6 py-6">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <div className="w-7 h-7 rounded-md bg-emerald-500 flex items-center justify-center">
                <Radar className="w-4 h-4 text-white" />
              </div>
              <span className="text-sm font-semibold text-gray-800">Opportunity Intelligence Platform</span>
            </div>
            <div className="flex items-center gap-4 text-xs text-gray-400">
              <span>Privacy Policy</span>
              <span>Terms of Service</span>
            </div>
          </div>
          <p className="text-center text-xs text-gray-400">Personal AI-Powered Opportunity Radar — Solo Operator — Not SaaS</p>
          <p className="text-center text-xs text-gray-300 mt-1">&copy; 2026 OIP v1.0.0</p>
        </div>
      </footer>
    </div>
  )
}
