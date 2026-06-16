'use client'

import { useEffect, useState, useCallback } from 'react'
import {
  Radar, TrendingUp, ShieldAlert, DollarSign, Zap, Clock, MapPin, RefreshCw,
  ArrowUpRight, ArrowDownRight, Target, Briefcase, Eye, ChevronDown, ChevronUp,
  Search, Filter, Globe, AlertTriangle, CheckCircle2, XCircle, BarChart3, Star
} from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Progress } from '@/components/ui/progress'
import { Separator } from '@/components/ui/separator'
import { ScrollArea } from '@/components/ui/scroll-area'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, ScatterChart, Scatter, ZAxis, Legend,
  RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar as RechartsRadar,
} from 'recharts'

interface Opportunity {
  title: string
  type: string
  sourceCountry: string
  targetCountry: string
  productCategory: string
  whyExists: string
  windowEstimate: string
  isRepeatable: boolean
  confidence: number
  urgency: string
  capitalRequired: number
  expectedProfit: number
  expectedROI: number
  riskScore: number
  opportunityScore: number
  tier: string
  recommendation: string
  recommendationMsg: string
  riskLevel: string
  keyRisks: string[]
  cashCycleDays: number
  suppliersFound: number
  buyersFound: number
}

interface Briefing {
  date: string
  totalOpportunities: number
  newIn24h: number
  totalPotentialProfit: number
  executiveSummary: string
  topRecommendation: string
  byCapitalTier: Record<string, { title: string; score: number; roi: number; risk: number }[]>
  byCategory: Record<string, { title: string; score: number }[]>
  forwardLooking: Record<string, { title: string }[]>
  marketCommentary: string
}

interface Stats {
  companiesCollected: number
  productsCollected: number
  demandSignalsCollected: number
  marketIntelCollected: number
  opportunitiesDetected: number
  opportunitiesAnalyzed: number
  duration: string
}

interface PipelineData {
  opportunities: Opportunity[]
  briefing: Briefing
  stats: Stats
}

const COUNTRY_FLAGS: Record<string, string> = {
  TR: '🇹🇷', IQ: '🇮🇶', SY: '🇸🇾', IR: '🇮🇷', CN: '🇨🇳',
  SA: '🇸🇦', AE: '🇦🇪', QA: '🇶🇦', KW: '🇰🇼', OM: '🇴🇲', BH: '🇧🇭',
  DE: '🇩🇪', GB: '🇬🇧', KZ: '🇰🇿', EG: '🇪🇬', LY: '🇱🇾', DZ: '🇩🇿',
}

const TIER_COLORS: Record<string, string> = {
  S: 'bg-yellow-500 text-yellow-950',
  A: 'bg-emerald-500 text-emerald-950',
  B: 'bg-blue-500 text-blue-950',
  C: 'bg-orange-500 text-orange-950',
  D: 'bg-red-500 text-red-950',
}

const TYPE_COLORS: Record<string, string> = {
  trade_arbitrage: '#f59e0b',
  information_arbitrage: '#8b5cf6',
  supply_gap: '#ef4444',
  demand_gap: '#f97316',
  inventory_liquidation: '#ec4899',
  project_procurement: '#14b8a6',
  tender_opportunity: '#06b6d4',
  reconstruction: '#6366f1',
  regional_shortage: '#dc2626',
  emerging_demand: '#22c55e',
  regulatory_change: '#a855f7',
  shipping_route_advantage: '#0ea5e9',
  supplier_buyer_match: '#84cc16',
  brokerage: '#10b981',
}

const RISK_COLORS: Record<string, string> = {
  low: 'bg-emerald-100 text-emerald-800 border-emerald-300',
  medium: 'bg-yellow-100 text-yellow-800 border-yellow-300',
  high: 'bg-orange-100 text-orange-800 border-orange-300',
  extreme: 'bg-red-100 text-red-800 border-red-300',
}

const RECOMMENDATION_ICONS: Record<string, React.ReactNode> = {
  execute_now: <Zap className="w-3.5 h-3.5" />,
  investigate: <Search className="w-3.5 h-3.5" />,
  monitor: <Eye className="w-3.5 h-3.5" />,
  pass: <XCircle className="w-3.5 h-3.5" />,
}

function formatCurrency(n: number): string {
  const num = typeof n === 'number' && isFinite(n) ? n : 0
  if (num >= 1e9) return `$${(num / 1e9).toFixed(1)}B`
  if (num >= 1e6) return `$${(num / 1e6).toFixed(1)}M`
  if (num >= 1e3) return `$${(num / 1e3).toFixed(1)}K`
  return `$${num.toFixed(0)}`
}

function formatROI(n: number): string {
  const num = typeof n === 'number' && isFinite(n) ? n : 0
  if (num >= 1e6) return `${(num / 1e6).toFixed(1)}M%`
  if (num >= 1e3) return `${(num / 1e3).toFixed(1)}K%`
  return `${num.toFixed(1)}%`
}

function ScoreBadge({ score, tier }: { score: number; tier: string }) {
  return (
    <div className="flex items-center gap-1.5">
      <span className={`inline-flex items-center justify-center w-7 h-7 rounded-md text-xs font-bold ${TIER_COLORS[tier] || TIER_COLORS.C}`}>
        {tier}
      </span>
      <span className="text-sm font-semibold text-foreground">{score.toFixed(1)}</span>
    </div>
  )
}

function RiskBadge({ riskLevel, riskScore }: { riskLevel: string; riskScore: number }) {
  return (
    <Badge variant="outline" className={`${RISK_COLORS[riskLevel] || ''} text-xs font-medium`}>
      {riskLevel.charAt(0).toUpperCase() + riskLevel.slice(1)} {riskScore.toFixed(0)}
    </Badge>
  )
}

function OpportunityCard({ opp, rank }: { opp: Opportunity; rank: number }) {
  const [expanded, setExpanded] = useState(false)

  return (
    <Card className="group hover:shadow-md transition-all duration-200 border-l-4"
      style={{ borderLeftColor: TYPE_COLORS[opp.type] || '#6b7280' }}>
      <CardContent className="p-4">
        <div className="flex items-start justify-between gap-3">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-1.5">
              <span className="text-xs font-mono text-muted-foreground">#{rank}</span>
              <ScoreBadge score={opp.opportunityScore} tier={opp.tier} />
              <Badge variant="secondary" className="text-xs">
                {opp.type.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
              </Badge>
              {opp.urgency === 'critical' && (
                <Badge variant="destructive" className="text-xs">Urgent</Badge>
              )}
            </div>
            <h3 className="font-semibold text-sm leading-tight mb-1 truncate">{opp.title}</h3>
            <div className="flex items-center gap-3 text-xs text-muted-foreground mb-2">
              <span className="flex items-center gap-1">
                <MapPin className="w-3 h-3" />
                {COUNTRY_FLAGS[opp.sourceCountry] || ''} {opp.sourceCountry}
                <ArrowUpRight className="w-3 h-3" />
                {COUNTRY_FLAGS[opp.targetCountry] || ''} {opp.targetCountry}
              </span>
              <span className="flex items-center gap-1">
                <Clock className="w-3 h-3" />
                {opp.cashCycleDays}d cycle
              </span>
            </div>
          </div>
          <Button variant="ghost" size="sm" onClick={() => setExpanded(!expanded)} className="shrink-0">
            {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </Button>
        </div>

        <div className="grid grid-cols-4 gap-3 mb-2">
          <div className="text-center">
            <p className="text-xs text-muted-foreground">Capital</p>
            <p className="text-sm font-semibold">{formatCurrency(opp.capitalRequired)}</p>
          </div>
          <div className="text-center">
            <p className="text-xs text-muted-foreground">Profit</p>
            <p className="text-sm font-semibold text-emerald-600">{formatCurrency(opp.expectedProfit)}</p>
          </div>
          <div className="text-center">
            <p className="text-xs text-muted-foreground">ROI</p>
            <p className="text-sm font-semibold text-emerald-600">{formatROI(opp.expectedROI)}</p>
          </div>
          <div className="text-center">
            <p className="text-xs text-muted-foreground">Risk</p>
            <RiskBadge riskLevel={opp.riskLevel} riskScore={opp.riskScore} />
          </div>
        </div>

        {expanded && (
          <div className="mt-3 pt-3 border-t space-y-2">
            <div>
              <p className="text-xs font-medium text-muted-foreground mb-1">Why This Exists</p>
              <p className="text-xs text-foreground">{opp.whyExists}</p>
            </div>
            <div className="flex items-center gap-4 text-xs">
              <span>Window: <strong>{opp.windowEstimate}</strong></span>
              <span>Repeatable: <strong>{opp.isRepeatable ? 'Yes' : 'No'}</strong></span>
              <span>Confidence: <strong>{(opp.confidence * 100).toFixed(0)}%</strong></span>
            </div>
            {opp.keyRisks.length > 0 && (
              <div>
                <p className="text-xs font-medium text-muted-foreground mb-1">Key Risks</p>
                <div className="flex flex-wrap gap-1">
                  {opp.keyRisks.map((r, i) => (
                    <Badge key={i} variant="outline" className="text-xs text-red-700 border-red-300">
                      <AlertTriangle className="w-2.5 h-2.5 mr-1" />{r}
                    </Badge>
                  ))}
                </div>
              </div>
            )}
            <div className="flex items-center gap-2">
              <span className="text-xs font-medium text-muted-foreground">Recommendation:</span>
              <Badge className={`text-xs ${
                opp.recommendation === 'execute_now' ? 'bg-emerald-500' :
                opp.recommendation === 'investigate' ? 'bg-amber-500' :
                opp.recommendation === 'monitor' ? 'bg-blue-500' : 'bg-gray-500'
              }`}>
                {RECOMMENDATION_ICONS[opp.recommendation]}
                <span className="ml-1">{opp.recommendation.replace(/_/g, ' ').toUpperCase()}</span>
              </Badge>
            </div>
            <p className="text-xs text-muted-foreground italic">{opp.recommendationMsg}</p>
          </div>
        )}
      </CardContent>
    </Card>
  )
}

export default function Home() {
  const [data, setData] = useState<PipelineData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [capitalInput, setCapitalInput] = useState('50000')
  const [capitalResult, setCapitalResult] = useState<unknown>(null)
  const [capitalLoading, setCapitalLoading] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')
  const [filterType, setFilterType] = useState('all')
  const [filterTier, setFilterTier] = useState('all')

  const fetchData = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await fetch('/api/oip')
      if (!res.ok) throw new Error('Failed to fetch data')
      const json = await res.json()
      if (json.error) throw new Error(json.error)
      setData(json)
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to load pipeline data')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { fetchData() }, [fetchData])

  const handleCapitalQuery = async () => {
    setCapitalLoading(true)
    try {
      const res = await fetch(`/api/oip?action=capital&capital=${capitalInput}`)
      const json = await res.json()
      setCapitalResult(json)
    } catch {
      setCapitalResult({ error: 'Failed to calculate' })
    } finally {
      setCapitalLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="flex flex-col items-center gap-4">
          <div className="relative">
            <Radar className="w-16 h-16 text-primary animate-pulse" />
            <div className="absolute inset-0 flex items-center justify-center">
              <Target className="w-8 h-8 text-primary/60 animate-spin" style={{ animationDuration: '3s' }} />
            </div>
          </div>
          <div className="text-center">
            <p className="text-lg font-semibold">OIP Radar Scanning...</p>
            <p className="text-sm text-muted-foreground">Collecting data, detecting opportunities, analyzing risk</p>
          </div>
          <Progress className="w-64 h-2" />
        </div>
      </div>
    )
  }

  if (error || !data) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <Card className="max-w-md w-full mx-4">
          <CardHeader>
            <CardTitle className="text-red-600 flex items-center gap-2">
              <AlertTriangle className="w-5 h-5" /> Pipeline Error
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-muted-foreground mb-4">{error || 'Unknown error'}</p>
            <Button onClick={fetchData} className="w-full">
              <RefreshCw className="w-4 h-4 mr-2" /> Retry
            </Button>
          </CardContent>
        </Card>
      </div>
    )
  }

  const { opportunities, briefing, stats } = data

  // Filter opportunities
  const filtered = opportunities.filter(o => {
    const matchSearch = !searchTerm ||
      o.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
      o.type.toLowerCase().includes(searchTerm.toLowerCase()) ||
      o.productCategory.toLowerCase().includes(searchTerm.toLowerCase()) ||
      o.sourceCountry.toLowerCase().includes(searchTerm.toLowerCase()) ||
      o.targetCountry.toLowerCase().includes(searchTerm.toLowerCase())
    const matchType = filterType === 'all' || o.type === filterType
    const matchTier = filterTier === 'all' || o.tier === filterTier
    return matchSearch && matchType && matchTier
  })

  // Chart data
  const typeCounts = opportunities.reduce<Record<string, number>>((acc, o) => {
    acc[o.type] = (acc[o.type] || 0) + 1
    return acc
  }, {})
  const typeChartData = Object.entries(typeCounts).map(([name, value]) => ({
    name: name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
    value,
    color: TYPE_COLORS[name] || '#6b7280',
  }))

  const tierCounts = opportunities.reduce<Record<string, number>>((acc, o) => {
    acc[o.tier] = (acc[o.tier] || 0) + 1
    return acc
  }, {})
  const tierChartData = Object.entries(tierCounts)
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([name, value]) => ({ name: `Tier ${name}`, value }))

  const scatterData = opportunities.map(o => ({
    x: o.riskScore,
    y: o.opportunityScore,
    z: Math.max(Math.log10(Math.abs(o.expectedProfit) + 1) * 5, 20),
    name: o.title.substring(0, 30),
    profit: o.expectedProfit,
  }))

  const corridorCounts: Record<string, number> = {}
  opportunities.forEach(o => {
    const key = `${o.sourceCountry} → ${o.targetCountry}`
    corridorCounts[key] = (corridorCounts[key] || 0) + 1
  })
  const corridorData = Object.entries(corridorCounts)
    .sort(([, a], [, b]) => b - a)
    .slice(0, 10)
    .map(([name, count]) => ({ name, count }))

  const uniqueTypes = [...new Set(opportunities.map(o => o.type))].sort()

  // Stats for top cards
  const avgScore = opportunities.length > 0
    ? opportunities.reduce((sum, o) => sum + o.opportunityScore, 0) / opportunities.length : 0
  const avgRisk = opportunities.length > 0
    ? opportunities.reduce((sum, o) => sum + o.riskScore, 0) / opportunities.length : 0
  const tierAPlus = opportunities.filter(o => o.tier === 'S' || o.tier === 'A').length

  // Radar chart for top opportunity dimensions
  const topOpp = opportunities[0]
  const radarData = topOpp ? [
    { dimension: 'Score', value: topOpp.opportunityScore },
    { dimension: 'Profit', value: Math.min(100, Math.log10(Math.abs(topOpp.expectedProfit) + 1) * 15) },
    { dimension: 'ROI', value: Math.min(100, topOpp.expectedROI > 100 ? 90 : topOpp.expectedROI) },
    { dimension: 'Confidence', value: topOpp.confidence * 100 },
    { dimension: 'Low Risk', value: 100 - topOpp.riskScore },
    { dimension: 'Speed', value: topOpp.cashCycleDays <= 7 ? 100 : topOpp.cashCycleDays <= 30 ? 75 : topOpp.cashCycleDays <= 60 ? 50 : 25 },
  ] : []

  const capitalData = capitalResult as {
    available_capital?: number
    recommended_allocation?: number
    remaining_capital?: number
    num_opportunities?: number
    total_expected_profit?: number
    blended_roi?: number
    recommendations?: {
      opportunity: { title: string; source_country: string; target_country: string; product_category: string }
      score: number
      tier: string
      capital_required: number
      expected_profit: number
      expected_roi: number
      risk_score: number
    }[]
    error?: string
  } | null

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="sticky top-0 z-50 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60 border-b">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="relative">
              <Radar className="w-8 h-8 text-primary" />
              <Target className="w-4 h-4 text-primary/60 absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2" />
            </div>
            <div>
              <h1 className="text-lg font-bold tracking-tight">Opportunity Intelligence Platform</h1>
              <p className="text-xs text-muted-foreground">AI-Powered Opportunity Radar • v1.0.0</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <Badge variant="outline" className="text-xs">
              <Globe className="w-3 h-3 mr-1" />
              {stats.companiesCollected}C / {stats.productsCollected}P / {stats.demandSignalsCollected}D / {stats.marketIntelCollected}I
            </Badge>
            <Button variant="outline" size="sm" onClick={fetchData}>
              <RefreshCw className="w-3.5 h-3.5 mr-1.5" /> Refresh
            </Button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-6 space-y-6">
        {/* Stats Row */}
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3">
          <Card>
            <CardContent className="p-3 text-center">
              <p className="text-xs text-muted-foreground">Opportunities</p>
              <p className="text-2xl font-bold">{opportunities.length}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-3 text-center">
              <p className="text-xs text-muted-foreground">S/A Tier</p>
              <p className="text-2xl font-bold text-emerald-600">{tierAPlus}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-3 text-center">
              <p className="text-xs text-muted-foreground">Avg Score</p>
              <p className="text-2xl font-bold">{avgScore.toFixed(1)}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-3 text-center">
              <p className="text-xs text-muted-foreground">Avg Risk</p>
              <p className="text-2xl font-bold text-amber-600">{avgRisk.toFixed(1)}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-3 text-center">
              <p className="text-xs text-muted-foreground">Potential Profit</p>
              <p className="text-2xl font-bold text-emerald-600">{formatCurrency(briefing?.totalPotentialProfit || 0)}</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-3 text-center">
              <p className="text-xs text-muted-foreground">New (24h)</p>
              <p className="text-2xl font-bold">{briefing?.newIn24h || 0}</p>
            </CardContent>
          </Card>
        </div>

        {/* Top Recommendation + Radar Chart */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          <Card className="lg:col-span-2 border-l-4 border-l-emerald-500">
            <CardHeader className="pb-2">
              <CardTitle className="text-base flex items-center gap-2">
                <Star className="w-5 h-5 text-yellow-500" /> Top Recommendation
              </CardTitle>
            </CardHeader>
            <CardContent>
              {topOpp && (
                <div className="space-y-3">
                  <div className="flex items-center gap-3">
                    <ScoreBadge score={topOpp.opportunityScore} tier={topOpp.tier} />
                    <h2 className="text-lg font-semibold">{topOpp.title}</h2>
                  </div>
                  <div className="grid grid-cols-2 md:grid-cols-5 gap-3 text-sm">
                    <div><span className="text-muted-foreground">Corridor</span><p className="font-medium">{COUNTRY_FLAGS[topOpp.sourceCountry]} {topOpp.sourceCountry} → {COUNTRY_FLAGS[topOpp.targetCountry]} {topOpp.targetCountry}</p></div>
                    <div><span className="text-muted-foreground">Type</span><p className="font-medium">{topOpp.type.replace(/_/g, ' ')}</p></div>
                    <div><span className="text-muted-foreground">Capital</span><p className="font-medium">{formatCurrency(topOpp.capitalRequired)}</p></div>
                    <div><span className="text-muted-foreground">Profit</span><p className="font-medium text-emerald-600">{formatCurrency(topOpp.expectedProfit)}</p></div>
                    <div><span className="text-muted-foreground">ROI</span><p className="font-medium text-emerald-600">{formatROI(topOpp.expectedROI)}</p></div>
                  </div>
                  <p className="text-sm text-muted-foreground">{topOpp.whyExists}</p>
                  <Badge className={`${
                    topOpp.recommendation === 'execute_now' ? 'bg-emerald-500' :
                    topOpp.recommendation === 'investigate' ? 'bg-amber-500' : 'bg-blue-500'
                  }`}>
                    {RECOMMENDATION_ICONS[topOpp.recommendation]}
                    <span className="ml-1">{topOpp.recommendation.replace(/_/g, ' ').toUpperCase()}</span>
                  </Badge>
                </div>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-base">Top Opportunity Profile</CardTitle>
            </CardHeader>
            <CardContent>
              {radarData.length > 0 && (
                <ResponsiveContainer width="100%" height={220}>
                  <RadarChart data={radarData}>
                    <PolarGrid />
                    <PolarAngleAxis dataKey="dimension" tick={{ fontSize: 10 }} />
                    <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 8 }} />
                    <RechartsRadar name="Score" dataKey="value" stroke="#10b981" fill="#10b981" fillOpacity={0.3} />
                  </RadarChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Charts */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">By Opportunity Type</CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={250}>
                <PieChart>
                  <Pie data={typeChartData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80}
                    label={({ name, percent }) => `${name.substring(0, 12)} ${(percent * 100).toFixed(0)}%`}
                    labelLine={false} fontSize={9}>
                    {typeChartData.map((entry, i) => <Cell key={i} fill={entry.color} />)}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">Risk vs Score</CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={250}>
                <ScatterChart>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="x" name="Risk" tick={{ fontSize: 9 }} label={{ value: 'Risk', position: 'bottom', fontSize: 9 }} />
                  <YAxis dataKey="y" name="Score" tick={{ fontSize: 9 }} label={{ value: 'Score', angle: -90, position: 'insideLeft', fontSize: 9 }} />
                  <ZAxis dataKey="z" range={[20, 400]} />
                  <Tooltip cursor={{ strokeDasharray: '3 3' }} content={({ payload }) => {
                    if (!payload?.length) return null
                    const d = payload[0].payload
                    return <div className="bg-popover border rounded p-2 text-xs"><p className="font-medium">{d.name}</p><p>Risk: {d.x?.toFixed(1)} | Score: {d.y?.toFixed(1)}</p><p>Profit: {formatCurrency(d.profit)}</p></div>
                  }} />
                  <Scatter data={scatterData} fill="#10b981" fillOpacity={0.6} />
                </ScatterChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">Top Trade Corridors</CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={250}>
                <BarChart data={corridorData} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" tick={{ fontSize: 9 }} />
                  <YAxis dataKey="name" type="category" tick={{ fontSize: 9 }} width={80} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#10b981" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </div>

        {/* Capital Deployment Calculator */}
        <Card className="border-l-4 border-l-primary">
          <CardHeader className="pb-2">
            <CardTitle className="text-base flex items-center gap-2">
              <DollarSign className="w-5 h-5" /> Capital Deployment Calculator
            </CardTitle>
            <CardDescription>&quot;If I had $X today, where should I deploy it?&quot;</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-3 mb-4">
              <div className="relative flex-1 max-w-xs">
                <span className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground">$</span>
                <Input
                  type="number"
                  value={capitalInput}
                  onChange={(e) => setCapitalInput(e.target.value)}
                  placeholder="Enter capital amount"
                  className="pl-7"
                />
              </div>
              <Button onClick={handleCapitalQuery} disabled={capitalLoading}>
                {capitalLoading ? <RefreshCw className="w-4 h-4 mr-2 animate-spin" /> : <Target className="w-4 h-4 mr-2" />}
                Calculate
              </Button>
            </div>

            {capitalData && !capitalData.error && (
              <div className="space-y-4">
                <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
                  <div className="text-center p-3 bg-muted/50 rounded-lg">
                    <p className="text-xs text-muted-foreground">Available</p>
                    <p className="text-lg font-bold">{formatCurrency(capitalData.available_capital || 0)}</p>
                  </div>
                  <div className="text-center p-3 bg-emerald-50 dark:bg-emerald-950/20 rounded-lg">
                    <p className="text-xs text-muted-foreground">Allocated</p>
                    <p className="text-lg font-bold text-emerald-600">{formatCurrency(capitalData.recommended_allocation || 0)}</p>
                  </div>
                  <div className="text-center p-3 bg-muted/50 rounded-lg">
                    <p className="text-xs text-muted-foreground">Remaining</p>
                    <p className="text-lg font-bold">{formatCurrency(capitalData.remaining_capital || 0)}</p>
                  </div>
                  <div className="text-center p-3 bg-muted/50 rounded-lg">
                    <p className="text-xs text-muted-foreground">Expected Profit</p>
                    <p className="text-lg font-bold text-emerald-600">{formatCurrency(capitalData.total_expected_profit || 0)}</p>
                  </div>
                  <div className="text-center p-3 bg-muted/50 rounded-lg">
                    <p className="text-xs text-muted-foreground">Blended ROI</p>
                    <p className="text-lg font-bold text-emerald-600">{(typeof capitalData.blended_roi === 'number' && isFinite(capitalData.blended_roi) ? capitalData.blended_roi : 0).toFixed(1)}%</p>
                  </div>
                </div>

                {capitalData.recommendations && capitalData.recommendations.length > 0 && (
                  <div className="space-y-2">
                    <h4 className="text-sm font-semibold">Recommended Portfolio</h4>
                    {capitalData.recommendations.map((rec, i) => (
                      <div key={i} className="flex items-center justify-between p-3 border rounded-lg text-sm">
                        <div className="flex items-center gap-2 min-w-0">
                          <span className="text-xs font-mono">#{i + 1}</span>
                          <span className={`inline-flex items-center justify-center w-6 h-6 rounded text-xs font-bold ${TIER_COLORS[rec.tier] || TIER_COLORS.C}`}>{rec.tier}</span>
                          <span className="truncate font-medium">{rec.opportunity.title}</span>
                        </div>
                        <div className="flex items-center gap-4 shrink-0">
                          <span className="text-muted-foreground">{formatCurrency(rec.capital_required)}</span>
                          <span className="text-emerald-600 font-semibold">{formatCurrency(rec.expected_profit)}</span>
                          <span className="text-emerald-600">{formatROI(rec.expected_roi)}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}

                {capitalData.recommendations && capitalData.recommendations.length > 0 && (
                  <ResponsiveContainer width="100%" height={200}>
                    <BarChart data={capitalData.recommendations.map((r, i) => ({
                      name: `#${i + 1} ${r.opportunity.title.substring(0, 20)}`,
                      profit: r.expected_profit,
                      capital: r.capital_required,
                    }))}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="name" tick={{ fontSize: 8 }} />
                      <YAxis tick={{ fontSize: 9 }} />
                      <Tooltip />
                      <Legend />
                      <Bar dataKey="capital" fill="#6366f1" name="Capital Required" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="profit" fill="#10b981" name="Expected Profit" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                )}
              </div>
            )}

            {capitalData?.error && (
              <p className="text-sm text-red-500">{capitalData.error}</p>
            )}
          </CardContent>
        </Card>

        {/* Main Tabs */}
        <Tabs defaultValue="opportunities" className="w-full">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="opportunities" className="text-xs sm:text-sm">
              <Briefcase className="w-3.5 h-3.5 mr-1" /> Opportunities
            </TabsTrigger>
            <TabsTrigger value="briefing" className="text-xs sm:text-sm">
              <BarChart3 className="w-3.5 h-3.5 mr-1" /> Briefing
            </TabsTrigger>
            <TabsTrigger value="tiers" className="text-xs sm:text-sm">
              <ShieldAlert className="w-3.5 h-3.5 mr-1" /> Tiers
            </TabsTrigger>
            <TabsTrigger value="forward" className="text-xs sm:text-sm">
              <TrendingUp className="w-3.5 h-3.5 mr-1" /> Forward
            </TabsTrigger>
          </TabsList>

          {/* Opportunities Tab */}
          <TabsContent value="opportunities" className="mt-4 space-y-4">
            <div className="flex flex-col sm:flex-row items-start sm:items-center gap-3">
              <div className="relative flex-1 w-full sm:max-w-sm">
                <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                <Input
                  placeholder="Search opportunities..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-8"
                />
              </div>
              <div className="flex items-center gap-2">
                <Filter className="w-4 h-4 text-muted-foreground" />
                <select
                  value={filterType}
                  onChange={(e) => setFilterType(e.target.value)}
                  className="text-xs border rounded-md px-2 py-1.5 bg-background"
                >
                  <option value="all">All Types</option>
                  {uniqueTypes.map(t => (
                    <option key={t} value={t}>{t.replace(/_/g, ' ')}</option>
                  ))}
                </select>
                <select
                  value={filterTier}
                  onChange={(e) => setFilterTier(e.target.value)}
                  className="text-xs border rounded-md px-2 py-1.5 bg-background"
                >
                  <option value="all">All Tiers</option>
                  {['S', 'A', 'B', 'C', 'D'].map(t => (
                    <option key={t} value={t}>Tier {t}</option>
                  ))}
                </select>
              </div>
              <span className="text-xs text-muted-foreground">{filtered.length} results</span>
            </div>

            <ScrollArea className="max-h-[800px]">
              <div className="space-y-3 pr-3">
                {filtered.map((opp, i) => (
                  <OpportunityCard key={i} opp={opp} rank={i + 1} />
                ))}
                {filtered.length === 0 && (
                  <div className="text-center py-12 text-muted-foreground">
                    <Search className="w-12 h-12 mx-auto mb-3 opacity-30" />
                    <p>No opportunities match your filters</p>
                  </div>
                )}
              </div>
            </ScrollArea>
          </TabsContent>

          {/* Briefing Tab */}
          <TabsContent value="briefing" className="mt-4 space-y-4">
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Executive Summary — {briefing?.date}</CardTitle>
              </CardHeader>
              <CardContent>
                <pre className="text-sm whitespace-pre-wrap font-sans leading-relaxed">
                  {briefing?.executiveSummary}
                </pre>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-base">Top Recommendation</CardTitle>
              </CardHeader>
              <CardContent>
                <pre className="text-sm whitespace-pre-wrap font-sans leading-relaxed">
                  {briefing?.topRecommendation}
                </pre>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-base">Market Commentary</CardTitle>
              </CardHeader>
              <CardContent>
                <pre className="text-sm whitespace-pre-wrap font-sans leading-relaxed">
                  {briefing?.marketCommentary}
                </pre>
              </CardContent>
            </Card>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm">By Capital Tier</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {briefing?.byCapitalTier && Object.entries(briefing.byCapitalTier).map(([tier, items]) => (
                      <div key={tier}>
                        <p className="text-xs font-semibold text-muted-foreground mb-1 uppercase">{tier.replace(/([A-Z])/g, ' $1').replace(/under/g, 'Under ')}</p>
                        {items.length > 0 ? items.map((item, i) => (
                          <p key={i} className="text-xs ml-2">
                            <span className="font-medium">{item.title.substring(0, 50)}</span>
                            <span className="text-muted-foreground"> — Score: {item.score?.toFixed(0)}, ROI: {item.roi?.toFixed(0)}%</span>
                          </p>
                        )) : <p className="text-xs text-muted-foreground ml-2">(none)</p>}
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm">By Category</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {briefing?.byCategory && Object.entries(briefing.byCategory).map(([cat, items]) => (
                      <div key={cat}>
                        <p className="text-xs font-semibold text-muted-foreground uppercase">{cat}</p>
                        {items.length > 0 ? items.map((item, i) => (
                          <p key={i} className="text-xs ml-2">
                            <span className="font-medium">{item.title.substring(0, 50)}</span>
                            <span className="text-muted-foreground"> — Score: {item.score?.toFixed(0)}</span>
                          </p>
                        )) : <p className="text-xs text-muted-foreground ml-2">(none)</p>}
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* Tiers Tab */}
          <TabsContent value="tiers" className="mt-4 space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm">Tier Distribution</CardTitle>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={250}>
                    <PieChart>
                      <Pie data={tierChartData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80}
                        label={({ name, value }) => `${name}: ${value}`} fontSize={11}>
                        <Cell fill="#eab308" /> {/* S */}
                        <Cell fill="#10b981" /> {/* A */}
                        <Cell fill="#3b82f6" /> {/* B */}
                        <Cell fill="#f97316" /> {/* C */}
                        <Cell fill="#ef4444" /> {/* D */}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm">Tier Breakdown</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {['S', 'A', 'B', 'C', 'D'].map(tier => {
                      const tierOpps = opportunities.filter(o => o.tier === tier)
                      if (tierOpps.length === 0) return null
                      const avgProfit = tierOpps.reduce((s, o) => s + o.expectedProfit, 0) / tierOpps.length
                      const avgROI = tierOpps.reduce((s, o) => s + o.expectedROI, 0) / tierOpps.length
                      return (
                        <div key={tier} className="flex items-center gap-3">
                          <span className={`inline-flex items-center justify-center w-8 h-8 rounded text-sm font-bold ${TIER_COLORS[tier]}`}>
                            {tier}
                          </span>
                          <div className="flex-1">
                            <div className="flex items-center justify-between">
                              <span className="text-sm font-medium">{tierOpps.length} opportunities</span>
                              <span className="text-xs text-muted-foreground">Avg Profit: {formatCurrency(avgProfit)}</span>
                            </div>
                            <Progress value={(tierOpps.length / opportunities.length) * 100} className="h-1.5 mt-1" />
                          </div>
                        </div>
                      )
                    })}
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Tier detail lists */}
            {['S', 'A', 'B', 'C', 'D'].map(tier => {
              const tierOpps = opportunities.filter(o => o.tier === tier)
              if (tierOpps.length === 0) return null
              return (
                <Card key={tier}>
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm flex items-center gap-2">
                      <span className={`inline-flex items-center justify-center w-6 h-6 rounded text-xs font-bold ${TIER_COLORS[tier]}`}>{tier}</span>
                      Tier {tier} — {tierOpps.length} Opportunities
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                      {tierOpps.map((opp, i) => (
                        <div key={i} className="flex items-center gap-2 p-2 border rounded-lg text-xs">
                          <span className="font-medium truncate flex-1">{opp.title.substring(0, 45)}</span>
                          <span className="text-muted-foreground shrink-0">{formatCurrency(opp.expectedProfit)}</span>
                          <RiskBadge riskLevel={opp.riskLevel} riskScore={opp.riskScore} />
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              )
            })}
          </TabsContent>

          {/* Forward-Looking Tab */}
          <TabsContent value="forward" className="mt-4 space-y-4">
            <Card>
              <CardHeader>
                <CardTitle className="text-base flex items-center gap-2">
                  <TrendingUp className="w-5 h-5" /> Forward-Looking Opportunities
                </CardTitle>
                <CardDescription>Emerging opportunities by time horizon</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                  {briefing?.forwardLooking && Object.entries(briefing.forwardLooking).map(([horizon, items]) => (
                    <Card key={horizon}>
                      <CardHeader className="pb-2">
                        <CardTitle className="text-sm">{horizon === '3mo' ? '3 Months' : horizon === '6mo' ? '6 Months' : horizon === '12mo' ? '12 Months' : '24 Months'}</CardTitle>
                      </CardHeader>
                      <CardContent>
                        {items.length > 0 ? items.map((item, i) => (
                          <p key={i} className="text-xs mb-1.5 flex items-center gap-1.5">
                            <ArrowUpRight className="w-3 h-3 text-emerald-500 shrink-0" />
                            <span className="truncate">{item.title.substring(0, 45)}</span>
                          </p>
                        )) : <p className="text-xs text-muted-foreground">No emerging opportunities detected</p>}
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Emerging trends analysis */}
            <Card>
              <CardHeader>
                <CardTitle className="text-sm">Opportunity Pipeline Trend</CardTitle>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={250}>
                  <BarChart data={[
                    { horizon: '3 Months', count: briefing?.forwardLooking?.['3mo']?.length || 0 },
                    { horizon: '6 Months', count: briefing?.forwardLooking?.['6mo']?.length || 0 },
                    { horizon: '12 Months', count: briefing?.forwardLooking?.['12mo']?.length || 0 },
                    { horizon: '24 Months', count: briefing?.forwardLooking?.['24mo']?.length || 0 },
                  ]}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="horizon" tick={{ fontSize: 10 }} />
                    <YAxis tick={{ fontSize: 10 }} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#10b981" radius={[4, 4, 0, 0]} name="Emerging Opportunities" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </main>

      {/* Footer */}
      <footer className="border-t mt-auto">
        <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between text-xs text-muted-foreground">
          <span>OIP v1.0.0 • Solo Operator • Not SaaS</span>
          <span>Last updated: {new Date().toLocaleString()}</span>
        </div>
      </footer>
    </div>
  )
}
