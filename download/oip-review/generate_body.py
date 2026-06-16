#!/usr/bin/env python3
"""
OIP Advanced Scraper Enhancement & Optimization Review
Body content generated via ReportLab
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch, mm, cm
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, CondPageBreak, Image, HRFlowable
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

# ─── Font Registration ──────────────────────────────────────
FONT_DIR = '/usr/share/fonts/truetype'

pdfmetrics.registerFont(TTFont('NotoSerifSC', f'{FONT_DIR}/noto-serif-sc/NotoSerifSC-Regular.ttf'))
pdfmetrics.registerFont(TTFont('NotoSerifSC-Bold', f'{FONT_DIR}/noto-serif-sc/NotoSerifSC-Bold.ttf'))
pdfmetrics.registerFont(TTFont('NotoSerifSC-Light', f'{FONT_DIR}/noto-serif-sc/NotoSerifSC-Light.ttf'))
pdfmetrics.registerFont(TTFont('NotoSerifSC-SemiBold', f'{FONT_DIR}/noto-serif-sc/NotoSerifSC-SemiBold.ttf'))
registerFontFamily('NotoSerifSC', normal='NotoSerifSC', bold='NotoSerifSC-Bold')

pdfmetrics.registerFont(TTFont('SarasaMono', f'{FONT_DIR}/chinese/SarasaMonoSC-Regular.ttf'))
pdfmetrics.registerFont(TTFont('SarasaMono-Bold', f'{FONT_DIR}/chinese/SarasaMonoSC-Bold.ttf'))

pdfmetrics.registerFont(TTFont('LiberationSans', f'{FONT_DIR}/chinese/LiberationSans-Regular.ttf'))
pdfmetrics.registerFont(TTFont('LiberationMono', f'{FONT_DIR}/chinese/LiberationMono-Regular.ttf'))

# ─── Cascade Palette ────────────────────────────────────────
PAGE_BG       = colors.HexColor('#f7f6f5')
SECTION_BG    = colors.HexColor('#f1f1f0')
CARD_BG       = colors.HexColor('#edebe8')
TABLE_STRIPE  = colors.HexColor('#f3f2f0')
HEADER_FILL   = colors.HexColor('#776c4b')
COVER_BLOCK   = colors.HexColor('#645e4a')
BORDER        = colors.HexColor('#d8d3c4')
ICON          = colors.HexColor('#887742')
ACCENT        = colors.HexColor('#8f7422')
ACCENT_2      = colors.HexColor('#7152cd')
TEXT_PRIMARY   = colors.HexColor('#151513')
TEXT_MUTED     = colors.HexColor('#8b8881')
SEM_SUCCESS   = colors.HexColor('#3d7c52')
SEM_WARNING   = colors.HexColor('#a28854')
SEM_ERROR     = colors.HexColor('#874a45')
SEM_INFO      = colors.HexColor('#45709b')

# ─── Page Setup ─────────────────────────────────────────────
PAGE_W, PAGE_H = A4
MARGIN = 1 * inch
CONTENT_W = PAGE_W - 2 * MARGIN

# ─── Styles ─────────────────────────────────────────────────
styles = getSampleStyleSheet()

sH1 = ParagraphStyle(
    'H1', fontName='NotoSerifSC-Bold', fontSize=18, leading=24,
    textColor=TEXT_PRIMARY, spaceAfter=10, spaceBefore=20,
    alignment=TA_LEFT,
)
sH2 = ParagraphStyle(
    'H2', fontName='NotoSerifSC-Bold', fontSize=13, leading=18,
    textColor=ACCENT, spaceAfter=6, spaceBefore=14,
    alignment=TA_LEFT,
)
sH3 = ParagraphStyle(
    'H3', fontName='NotoSerifSC-SemiBold', fontSize=11, leading=15,
    textColor=HEADER_FILL, spaceAfter=4, spaceBefore=10,
    alignment=TA_LEFT,
)
sBody = ParagraphStyle(
    'Body', fontName='NotoSerifSC', fontSize=9.5, leading=15,
    textColor=TEXT_PRIMARY, spaceAfter=6, alignment=TA_JUSTIFY,
    wordWrap='CJK',
)
sBodyMuted = ParagraphStyle(
    'BodyMuted', fontName='NotoSerifSC', fontSize=9, leading=14,
    textColor=TEXT_MUTED, spaceAfter=4, alignment=TA_LEFT,
    wordWrap='CJK',
)
sBullet = ParagraphStyle(
    'Bullet', fontName='NotoSerifSC', fontSize=9.5, leading=14,
    textColor=TEXT_PRIMARY, spaceAfter=3, leftIndent=18,
    bulletIndent=6, alignment=TA_LEFT, wordWrap='CJK',
)
sCode = ParagraphStyle(
    'Code', fontName='SarasaMono', fontSize=8, leading=11,
    textColor=colors.HexColor('#2d2d2d'), spaceAfter=4,
    leftIndent=12, backColor=colors.HexColor('#f0efed'),
    borderPadding=4, wordWrap='CJK',
)
sTableHead = ParagraphStyle(
    'TableHead', fontName='NotoSerifSC-Bold', fontSize=8.5, leading=12,
    textColor=colors.white, alignment=TA_CENTER, wordWrap='CJK',
)
sTableCell = ParagraphStyle(
    'TableCell', fontName='NotoSerifSC', fontSize=8, leading=11,
    textColor=TEXT_PRIMARY, alignment=TA_LEFT, wordWrap='CJK',
)
sTableCellC = ParagraphStyle(
    'TableCellC', fontName='NotoSerifSC', fontSize=8, leading=11,
    textColor=TEXT_PRIMARY, alignment=TA_CENTER, wordWrap='CJK',
)
sCaption = ParagraphStyle(
    'Caption', fontName='NotoSerifSC-Light', fontSize=8, leading=11,
    textColor=TEXT_MUTED, spaceAfter=8, spaceBefore=2, alignment=TA_LEFT,
    wordWrap='CJK',
)

# ─── Helpers ────────────────────────────────────────────────
story = []

def h1(text):
    story.append(CondPageBreak(PAGE_H * 0.25))
    story.append(Paragraph(text, sH1))
    story.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT, spaceAfter=8))

def h2(text):
    story.append(Paragraph(text, sH2))

def h3(text):
    story.append(Paragraph(text, sH3))

def p(text):
    story.append(Paragraph(text, sBody))

def p_muted(text):
    story.append(Paragraph(text, sBodyMuted))

def bullet(text):
    story.append(Paragraph(f'<bullet>&bull;</bullet> {text}', sBullet))

def code(text):
    story.append(Paragraph(text.replace('<', '&lt;').replace('>', '&gt;'), sCode))

def spacer(h=6):
    story.append(Spacer(1, h))

def make_table(headers, rows, col_widths=None):
    """Build a styled table with header row and alternating stripes."""
    avail = CONTENT_W
    if col_widths is None:
        n = len(headers)
        col_widths = [avail / n] * n

    # Wrap all cells in Paragraph
    head_row = [Paragraph(h, sTableHead) for h in headers]
    data = [head_row]
    for row in rows:
        data.append([Paragraph(str(c), sTableCell) for c in row])

    t = Table(data, colWidths=col_widths, repeatRows=1)
    style_cmds = [
        ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'NotoSerifSC-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8.5),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('TOPPADDING', (0, 0), (-1, 0), 6),
        ('FONTNAME', (0, 1), (-1, -1), 'NotoSerifSC'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
        ('TOPPADDING', (0, 1), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]
    # Alternating stripe
    for i in range(1, len(data)):
        if i % 2 == 0:
            style_cmds.append(('BACKGROUND', (0, i), (-1, i), TABLE_STRIPE))

    t.setStyle(TableStyle(style_cmds))
    return t


# ═══════════════════════════════════════════════════════════
# SECTION 1: TABLE OF CONTENTS
# ═══════════════════════════════════════════════════════════
story.append(PageBreak())

sTOC = ParagraphStyle(
    'TOC', fontName='NotoSerifSC', fontSize=10, leading=22,
    textColor=TEXT_PRIMARY, leftIndent=0, wordWrap='CJK',
)
sTOCSub = ParagraphStyle(
    'TOCSub', fontName='NotoSerifSC', fontSize=9, leading=20,
    textColor=TEXT_MUTED, leftIndent=20, wordWrap='CJK',
)

story.append(Paragraph('Table of Contents', sH1))
story.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT, spaceAfter=12))

toc_entries = [
    ("1", "Executive Summary"),
    ("2", "Current Architecture Assessment"),
    ("3", "Bottleneck Analysis"),
    ("4", "Reliability Analysis"),
    ("5", "Performance Optimization Plan"),
    ("6", "Crawl Strategy Enhancement"),
    ("7", "Data Quality Improvement Plan"),
    ("8", "Data Extraction Reliability"),
    ("9", "Fault Tolerance Design"),
    ("10", "Rate Limiting & Responsible Crawling"),
    ("11", "Scalability Roadmap"),
    ("12", "Storage & Pipeline Optimization"),
    ("13", "Monitoring & Observability"),
    ("14", "Technology Stack Recommendations"),
    ("15", "Priority-Ranked Implementation Roadmap"),
    ("16", "Quick Wins & Long-Term Improvements"),
]
for num, title in toc_entries:
    story.append(Paragraph(f'<b>{num}.</b>  {title}', sTOC))

story.append(PageBreak())

# ═══════════════════════════════════════════════════════════
# SECTION 1: EXECUTIVE SUMMARY
# ═══════════════════════════════════════════════════════════
h1('1. Executive Summary')

p('This document presents a comprehensive architectural review of the data collection and scraping subsystem within the Opportunity Intelligence Platform (OIP11). The OIP is designed as a personal AI-driven opportunity intelligence system that continuously gathers market intelligence from 25+ source types spanning the Turkey-Iraq-China-GCC trade corridor. The platform currently operates four collector implementations targeting Alibaba B2B marketplace, DGMarket tender platform, news intelligence sources, and the UN Comtrade API, feeding a six-phase pipeline that progresses from data collection through detection, profitability analysis, risk assessment, scoring, and daily briefing generation.')

p('The review reveals a system with a sound conceptual architecture but significant implementation gaps that severely compromise its operational reliability, data quality, and scalability. The most critical finding is that the base collector class (<font face="SarasaMono" size="8">data_collection.collectors.base.BaseCollector</font>) referenced by all four collectors does not exist on disk, rendering every collector non-functional at import time. This single missing file creates a complete system failure that would be discovered on any attempted production deployment. Beyond this critical issue, the analysis identifies eight major architectural gaps including the absence of database connectivity despite fully defined ORM models and SQL schemas, a configuration system that loads settings from YAML but never propagates them to any engine, and a dependency list where 22 of 28 declared packages remain completely unused.')

p('The error handling regime throughout the codebase is dangerously permissive. Bare <font face="SarasaMono" size="8">except: return []</font> patterns in the UN Comtrade collector and silent <font face="SarasaMono" size="8">except Exception: pass</font> blocks in the opportunity detector swallow all failures without logging or alerting. Despite including the <font face="SarasaMono" size="8">tenacity</font> library in requirements.txt for retry logic, no retry mechanism exists anywhere in the codebase. HTTP 429 rate-limit responses are not detected or handled, meaning the system will silently fail when target servers throttle requests. These reliability gaps make the platform unsuitable for continuous unattended operation.')

p('From a performance perspective, the pipeline exhibits significant bottlenecks after the collection phase. While collectors run concurrently via <font face="SarasaMono" size="8">asyncio.gather()</font>, the detection phase runs 14 detectors sequentially, the analysis phase processes opportunities one-by-one in a synchronous loop, and scoring follows the same sequential pattern. There is no concurrency control via semaphores, no connection pool limits configured in httpx, and no parallelism infrastructure for CPU-intensive engine computations. The estimated total scrape time per full run is approximately 137 seconds when collectors run concurrently, but detection, analysis, and scoring add unmeasured sequential overhead that compounds with data volume growth.')

p('The recommendations in this report are organized into a four-phase implementation roadmap spanning 20 weeks. Phase 1 (Weeks 1-2) addresses the five critical failures that prevent basic system operation: restoring the missing base class, wiring the PostgreSQL database, implementing tenacity-based retries, replacing silent error handling with structured logging, and activating the configuration system. Phase 2 (Weeks 3-6) focuses on reliability and performance improvements including circuit breakers, parallel detection and analysis, adaptive rate limiting, and data quality validation. Phase 3 (Weeks 7-12) introduces scalability infrastructure with Celery-based distributed execution, Redis queue management, and Kafka event streaming. Phase 4 (Weeks 13-20) delivers production hardening with comprehensive monitoring, alerting, and ML-assisted extraction resilience.')

spacer(10)
# Critical findings table
h2('Critical Findings at a Glance')
t = make_table(
    ['#', 'Finding', 'Severity', 'Impact', 'Effort'],
    [
        ['1', 'Base collector class missing - all collectors broken', 'CRITICAL', 'System non-functional', '2h'],
        ['2', 'No database connection - all data in-memory only', 'CRITICAL', 'No persistence or history', '1d'],
        ['3', 'Configuration never propagated to engines', 'CRITICAL', 'All values hardcoded', '4h'],
        ['4', 'No retry logic despite tenacity dependency', 'HIGH', 'Transient failures kill runs', '3h'],
        ['5', 'Silent error swallowing throughout codebase', 'HIGH', 'Invisible failures, no alerting', '1d'],
        ['6', 'No HTTP 429/503 rate limit handling', 'HIGH', 'Silent throttling by targets', '4h'],
        ['7', '22 of 28 dependencies unused', 'MEDIUM', 'Bloat, security surface', '2d'],
        ['8', 'Sequential detection/analysis/scoring', 'MEDIUM', '3-5x performance loss', '2d'],
        ['9', 'No concurrency control (semaphores/pool limits)', 'MEDIUM', 'Resource exhaustion risk', '4h'],
        ['10', 'No monitoring, alerting, or observability', 'HIGH', 'No operational visibility', '3d'],
    ],
    col_widths=[25, CONTENT_W*0.38, 65, CONTENT_W*0.22, 40]
)
story.append(t)
story.append(Paragraph('Table 1: Critical findings ranked by severity with estimated fix effort', sCaption))


# ═══════════════════════════════════════════════════════════
# SECTION 2: CURRENT ARCHITECTURE ASSESSMENT
# ═══════════════════════════════════════════════════════════
h1('2. Current Architecture Assessment')

h2('2.1 System Overview')
p('The Opportunity Intelligence Platform (OIP11) is a Python-based trade intelligence system designed to continuously collect, analyze, and act upon market opportunities in the Turkey-Iraq-China-GCC trade corridor. The system follows a six-phase pipeline architecture: Collection, Detection, Profitability Analysis, Risk Assessment, Scoring, and Daily Briefing generation. The entry point is <font face="SarasaMono" size="8">main.py</font> with CLI commands for demo execution, pipeline runs, capital allocation queries, top opportunity ranking, and briefing generation. The pipeline orchestrator (<font face="SarasaMono" size="8">pipeline/orchestrator.py</font>) coordinates all phases through the <font face="SarasaMono" size="8">OpportunityIntelligencePipeline</font> class with an async <font face="SarasaMono" size="8">run_full_pipeline()</font> method.')

p('The architecture demonstrates thoughtful design in its conceptual layering. The SQL schema defines 10 well-normalized tables including PostGIS geospatial support, pg_trgm fuzzy name search, materialized views for ranked opportunities, and auto-timestamp triggers. The SQLAlchemy ORM models provide both sync and async engine support with a repository pattern for common queries. The configuration system uses YAML with a typed dataclass hierarchy. However, these well-designed components remain completely disconnected from the runtime pipeline, which operates entirely in-memory with hardcoded values.')

h2('2.2 Collector Inventory')
p('The system currently implements four collector classes, each inheriting from a missing base class. The following table provides a detailed inventory of each collector, its target source, extraction mechanism, and operational characteristics.')

t = make_table(
    ['Collector', 'Source', 'Mechanism', 'Frequency', 'Delay', 'Requests/Run'],
    [
        ['AlibabaCollector', 'alibaba.com B2B marketplace', 'httpx + BeautifulSoup', 'Every 6h', '2.0s', '14 queries'],
        ['DGMarketCollector', 'dgmarket.com tenders', 'httpx + BeautifulSoup', 'Every 6h', '2.0s', '8 countries'],
        ['NewsCollector', '3 news sources', 'httpx + BeautifulSoup', 'Hourly', '1.0s', '3 sources'],
        ['UNComtradeCollector', 'UN Comtrade API', 'httpx (JSON API)', 'Daily', '1.5s', '60 combos'],
    ],
    col_widths=[90, 100, 95, 55, 35, 65]
)
story.append(t)
story.append(Paragraph('Table 2: Current collector inventory with operational parameters', sCaption))

h2('2.3 Pipeline Data Flow')
p('The pipeline follows a strict sequential flow after the concurrent collection phase. During collection, all four collectors execute in parallel via <font face="SarasaMono" size="8">asyncio.gather()</font> with <font face="SarasaMono" size="8">return_exceptions=True</font>, ensuring one collector failure does not prevent others from completing. However, every subsequent phase operates synchronously with no parallelism. The detection phase runs 14 opportunity detector methods sequentially against all collected data. The profitability analysis phase iterates through detected opportunities one-by-one, calculating shipping costs, customs duties, VAT, and margin projections for each. Risk assessment follows with 11-dimension evaluation per opportunity. Scoring applies 8 weighted dimensions to produce a 0-100 composite score with tier classification (S/A/B/C/D). Finally, the briefing phase generates a daily summary with capital allocation recommendations.')

p('When no collectors are registered (which is the current state due to the missing base class), the orchestrator falls back to <font face="SarasaMono" size="8">_generate_demo_data()</font>, a 350+ line method that produces hardcoded synthetic data representing 53 opportunities. This demo fallback has masked the collector failure during development and testing, as the dashboard appears functional with synthetic data while real data collection is entirely non-operational.')

h2('2.4 Storage Architecture Gap')
p('The most significant architectural disconnect exists between the designed storage layer and its actual usage. The <font face="SarasaMono" size="8">database/schema.sql</font> file defines 10 comprehensive tables with advanced PostgreSQL features including PostGIS for geospatial company locations, pg_trgm for fuzzy name matching across four writing scripts (Latin, Arabic, Kurdish, Turkish), materialized views for ranked opportunity queries, and automatic triggers for timestamp management and capital tier classification. The SQLAlchemy models in <font face="SarasaMono" size="8">database/models/models.py</font> implement a full ORM layer with async session support, a singleton Database class, and repository classes for common query patterns including <font face="SarasaMono" size="8">find_active()</font> and <font face="SarasaMono" size="8">find_new_since()</font> methods.')

p('Despite this comprehensive storage design, the actual pipeline uses none of it. All data flows through in-memory Python lists and dictionaries, with dataclasses like <font face="SarasaMono" size="8">DetectedOpportunity</font>, <font face="SarasaMono" size="8">ProfitabilityResult</font>, <font face="SarasaMono" size="8">RiskAssessment</font>, and <font face="SarasaMono" size="8">OpportunityScore</font> serving as transient containers. The <font face="SarasaMono" size="8">previous_opportunity_ids</font> set used for deduplication is stored in-memory and lost on restart, meaning the system cannot track opportunities across pipeline runs, cannot detect changes in opportunity status, and cannot maintain any historical record of market intelligence.')

h2('2.5 Dependency Utilization')
p('The requirements.txt file declares 28 dependencies, but analysis reveals that only 5 are actively used in the codebase. This represents a significant dependency bloat that increases the security surface area, slows installation, and creates maintenance burden. The following table summarizes the utilization status of all declared dependencies.')

t = make_table(
    ['Category', 'Packages', 'Status'],
    [
        ['Data Collection', 'httpx, beautifulsoup4, lxml', 'ACTIVELY USED'],
        ['Data Collection', 'requests, scrapy, selenium, playwright', 'UNUSED - declared but no imports'],
        ['AI APIs', 'anthropic', 'OPTIONALLY USED - decision engine fallback'],
        ['AI APIs', 'openai, google-generativeai', 'UNUSED - no imports found'],
        ['Data Processing', 'pandas, numpy, python-dateutil', 'UNUSED - no data processing code'],
        ['Database', 'sqlalchemy, asyncpg, psycopg2-binary, alembic', 'MODELS DEFINED - never connected'],
        ['Scheduling', 'apscheduler, celery, redis', 'UNUSED - manual while loop instead'],
        ['NLP', 'spacy, nltk', 'UNUSED - no NLP processing'],
        ['Geospatial', 'geopy, shapely, geoalchemy2', 'UNUSED - no geo queries'],
        ['CLI', 'rich, typer, tabulate', 'UNUSED - plain print() instead'],
        ['Config', 'pyyaml', 'USED - settings.yaml loading'],
        ['Config', 'pydantic, pydantic-settings', 'UNUSED - dataclasses instead'],
        ['Currency', 'forex-python', 'UNUSED - custom CurrencyConverter'],
        ['Utilities', 'tenacity', 'UNUSED - no retry logic exists'],
        ['Utilities', 'loguru', 'UNUSED - stdlib logging instead'],
        ['Utilities', 'python-dotenv', 'UNUSED - no .env loading'],
    ],
    col_widths=[80, CONTENT_W*0.42, CONTENT_W*0.35]
)
story.append(t)
story.append(Paragraph('Table 3: Dependency utilization analysis - only 5 of 28 packages are actively used', sCaption))


# ═══════════════════════════════════════════════════════════
# SECTION 3: BOTTLENECK ANALYSIS
# ═══════════════════════════════════════════════════════════
h1('3. Bottleneck Analysis')

h2('3.1 Critical Path Breakdown')
p('The pipeline execution time can be decomposed into five sequential phases. The collection phase benefits from concurrent execution via <font face="SarasaMono" size="8">asyncio.gather()</font>, but subsequent phases are entirely sequential. Based on the collector parameters, the estimated collection phase duration when all collectors run in parallel is approximately 90 seconds (dominated by the UN Comtrade collector with 60 requests at 1.5s intervals). The detection, analysis, and scoring phases lack any timing instrumentation, making their actual duration unknown, but their sequential nature means they scale linearly with data volume.')

p('The detection phase runs 14 distinct detector methods against all collected data. Each detector scans the entire dataset looking for specific opportunity patterns, creating an O(D x 14) complexity where D is the total number of data items. With the current demo data of 53 opportunities and approximately 200 underlying data items, this is manageable. However, at production scale with 10,000+ data items from 25+ sources, the sequential execution of 14 detectors becomes a significant bottleneck, especially since many detectors operate independently and could run in parallel.')

h2('3.2 Memory Architecture Bottleneck')
p('The entire pipeline operates on in-memory data structures with no streaming or chunking. All collected data, detected opportunities, profitability analyses, risk assessments, and scores exist simultaneously in memory during a pipeline run. With the current demo data, this is approximately 5-10 MB of Python objects. At production scale with 25+ sources collecting thousands of items per run, memory consumption could easily reach 500 MB to 1 GB per pipeline execution, particularly because Python objects carry significant overhead compared to raw data (a dict with 20 fields consumes approximately 10x the memory of the equivalent database row).')

p('The absence of streaming or chunking means that memory growth is unbounded. If a collector returns an unexpectedly large dataset, or if the system accumulates data across runs without database-backed deduplication, memory pressure will increase until the process is killed by the operating system. There is no mechanism to process data in batches, no ability to spill overflow to disk, and no memory monitoring to trigger graceful degradation.')

h2('3.3 Configuration Loading Overhead')
p('The configuration system presents an interesting bottleneck in a different dimension: it loads settings from YAML into a typed dataclass hierarchy but then ignores the loaded configuration entirely. Every engine that accepts a <font face="SarasaMono" size="8">config</font> parameter receives it but uses hardcoded values instead. This means that any operational change, such as adjusting scoring weights, modifying risk baselines for different countries, or changing collection frequencies, requires code modification rather than configuration changes. The YAML file documents the intended configuration structure but provides no runtime control.')

h2('3.4 Severity-Impact Matrix')
t = make_table(
    ['Bottleneck', 'Current Impact', 'Scale Impact (10x)', 'Scale Impact (100x)', 'Fix Priority'],
    [
        ['Missing base.py', 'Complete system failure', 'Same - no data', 'Same - no data', 'P0 - Immediate'],
        ['In-memory only', 'No persistence, no history', 'Memory pressure 500MB+', 'OOM crashes likely', 'P0 - Immediate'],
        ['Sequential detection', 'Negligible at demo scale', '2-5x slower than needed', '10-20x slower', 'P1 - Week 3'],
        ['No connection pooling', 'New TCP conn per request', 'Connection exhaustion', 'DNS/connection failures', 'P1 - Week 3'],
        ['Unused dependencies', 'Install bloat, security risk', 'Same but amplified', 'Same but amplified', 'P2 - Week 5'],
        ['Hardcoded values', 'No operational flexibility', 'Same + compliance risk', 'Same + compliance risk', 'P1 - Week 4'],
        ['Config not propagated', 'YAML is documentation only', 'Same', 'Same', 'P1 - Week 2'],
    ],
    col_widths=[85, 85, 85, 85, 70]
)
story.append(t)
story.append(Paragraph('Table 4: Bottleneck severity-impact matrix showing escalation at scale', sCaption))


# ═══════════════════════════════════════════════════════════
# SECTION 4: RELIABILITY ANALYSIS
# ═══════════════════════════════════════════════════════════
h1('4. Reliability Analysis')

h2('4.1 Error Handling Gap Assessment')
p('The current error handling regime is dangerously permissive and creates conditions where failures become invisible to operators. Every collector implements a pattern where exceptions are caught at the outermost level and either silently discarded or appended to a result errors list that is never acted upon. The most dangerous pattern appears in the UN Comtrade collector, which uses a bare <font face="SarasaMono" size="8">except: return []</font> that catches every possible exception including <font face="SarasaMono" size="8">KeyboardInterrupt</font> and <font face="SarasaMono" size="8">SystemExit</font>, swallowing them without any logging or notification. Similarly, the opportunity detector uses <font face="SarasaMono" size="8">except Exception: pass</font>, which means any detection failure is completely invisible.')

p('The Alibaba collector uses a slightly better pattern of <font face="SarasaMono" size="8">except Exception as e: result.errors.append(...)</font>, but this merely records the error in a data structure that is never checked, never logged to any external system, and never triggers any alert. The pipeline orchestrator uses <font face="SarasaMono" size="8">asyncio.gather(..., return_exceptions=True)</font> during collection, which prevents one collector failure from crashing others, but the returned exceptions are merely logged and skipped without any retry or escalation mechanism.')

h2('4.2 Error Handling Gap Table')
t = make_table(
    ['Component', 'Current Pattern', 'Risk', 'Recommended Fix'],
    [
        ['UNComtrade._fetch()', 'except: return []', 'Bare except swallows ALL exceptions including KeyboardInterrupt', 'Specific exception types + tenacity retry + logging'],
        ['Alibaba._search()', 'except Exception: return []', 'All search failures invisible', 'tenacity retry with max_attempts=3 + logging'],
        ['Detector.run_all()', 'except Exception: pass', 'Detection failures completely silent', 'Structured error reporting + alerting threshold'],
        ['Pipeline.run_analysis()', 'except Exception as e: logger.error()', 'Logged but no retry, opportunity lost', 'Retry + dead-letter queue for failed opportunities'],
        ['Pipeline.run_scoring()', 'except Exception as e: logger.error()', 'Scored item lost on failure', 'Fallback scoring + queue for retry'],
        ['All collectors', 'No HTTP 429 handling', 'Rate-limited requests silently fail', '429 detection + exponential backoff + adaptive delay'],
        ['All collectors', 'No timeout configuration', 'Hung requests block indefinitely', 'httpx timeout config (30s connect, 60s read)'],
    ],
    col_widths=[85, 105, 130, 130]
)
story.append(t)
story.append(Paragraph('Table 5: Error handling gap assessment with current patterns and recommended fixes', sCaption))

h2('4.3 Retry Strategy Gap')
p('Despite declaring <font face="SarasaMono" size="8">tenacity&gt;=8.3.0</font> in requirements.txt, no retry logic exists anywhere in the codebase. This is a critical reliability gap because HTTP requests to external services are inherently unreliable. Network timeouts, DNS resolution failures, server-side errors (5xx), and rate limiting (429) are expected operational conditions that require automated recovery. The absence of retry logic means that a single transient network glitch during an Alibaba search query permanently loses that product category for the entire collection cycle, creating blind spots in market intelligence coverage.')

p('The recommended approach is to implement tenacity retry decorators on all HTTP-critical methods with configuration-driven parameters. A base retry configuration should use exponential backoff starting at 1 second with a maximum of 3 attempts, jitter to prevent thundering herd effects, and retry condition logic that distinguishes between retryable errors (429, 5xx, network timeouts) and non-retryable errors (4xx client errors, authentication failures). The retry configuration should be externalized to settings.yaml so operators can adjust parameters without code changes.')

h2('4.4 Data Integrity Risks')
p('The in-memory architecture creates several data integrity risks that compound over time. Since there is no persistent storage, the <font face="SarasaMono" size="8">previous_opportunity_ids</font> set used for deduplication is lost on every process restart, meaning the system cannot distinguish between genuinely new opportunities and previously seen ones after a restart. This leads to duplicate opportunity notifications, inflated opportunity counts in dashboards, and unreliable trend analysis. The absence of database-backed change tracking means that price changes, demand signal updates, and market intelligence revisions cannot be detected or quantified.')

p('Additionally, there is no validation of collected data before it enters the pipeline. The Alibaba collector uses heuristic keyword matching for country detection (e.g., "china" or "guangdong" in supplier name maps to CN), which can produce false positives and false negatives. The DGMarket collector assigns a hardcoded confidence score of 0.65 to all tender signals regardless of extraction quality. The NewsCollector uses impact scoring based on keyword presence without considering source reliability, publication date proximity, or corroboration across multiple sources. These gaps mean that low-quality or erroneous data can propagate through the entire pipeline, contaminating profitability calculations, risk assessments, and ultimately investment decisions.')


# ═══════════════════════════════════════════════════════════
# SECTION 5: PERFORMANCE OPTIMIZATION PLAN
# ═══════════════════════════════════════════════════════════
h1('5. Performance Optimization Plan')

h2('5.1 Async Architecture Overhaul')
p('The current async architecture is limited to the collection phase, with all subsequent phases running synchronously. This represents the single largest performance optimization opportunity. The detection phase, which runs 14 independent detector methods against the entire dataset, is an ideal candidate for concurrent execution. Since each detector operates independently on the same input data without side effects, they can be parallelized using <font face="SarasaMono" size="8">asyncio.gather()</font> or a <font face="SarasaMono" size="8">ProcessPoolExecutor</font> for CPU-bound detectors. The expected speedup is approximately 5-8x for the detection phase alone, as most detectors have similar computational cost.')

p('The analysis and scoring phases present a different optimization opportunity. While each opportunity must be analyzed independently, the current sequential loop processes one opportunity at a time. By batching opportunities and processing them concurrently with a bounded semaphore (e.g., 10 concurrent analyses), the throughput can increase proportionally to the number of CPU cores available. For I/O-bound analysis steps (such as LLM calls in the decision engine), async concurrency with <font face="SarasaMono" size="8">asyncio.Semaphore</font> can achieve 10-50x throughput improvement over sequential execution.')

h2('5.2 Connection Pool Optimization')
p('The current httpx usage creates a new <font face="SarasaMono" size="8">AsyncClient</font> per collector instance without configuring connection pool limits, timeouts, or keep-alive settings. This means each collector independently manages its HTTP connections with default settings that may not be optimal for the specific target. The recommended configuration establishes a shared or per-collector connection pool with explicit limits, timeouts, and retry configuration.')

code('# Recommended httpx AsyncClient configuration')
code('client = httpx.AsyncClient(')
code('    limits=httpx.Limits(')
code('        max_connections=20,        # Total connection pool size')
code('        max_keepalive_connections=10,  # Persistent connections')
code('        keepalive_expiry=30,       # Seconds before idle connection close')
code('    ),')
code('    timeout=httpx.Timeout(')
code('        connect=10.0,   # DNS + TCP handshake')
code('        read=60.0,      # Waiting for response')
code('        write=10.0,     # Sending request body')
code('        pool=5.0,       # Waiting for connection from pool')
code('    ),')
code('    headers={"User-Agent": OIP_USER_AGENT},')
code('    follow_redirects=True,')
code('    max_redirects=3,')
code(')')

h2('5.3 Batch Processing for Detection')
p('The detection phase currently iterates through all collected data items for each of the 14 detectors, creating a nested loop with O(N x 14) complexity. By restructuring this into a batch-processing model where data items are partitioned and detectors are applied to batches concurrently, the effective throughput increases proportionally to the available parallelism. The implementation should use <font face="SarasaMono" size="8">asyncio.Semaphore</font> to bound concurrency and prevent resource exhaustion, with a configurable batch size that balances throughput against memory consumption.')

p('A concrete implementation strategy involves creating a <font face="SarasaMono" size="8">DetectionBatch</font> class that groups data items by type (companies, products, demand_signals, market_intel) and applies relevant detectors to each group concurrently. Detectors that operate on multiple data types (such as cross-reference detectors) can be scheduled after type-specific detectors complete. This approach reduces the detection phase from a sequential 14-step process to a parallelized 2-3 step process with significant throughput improvement.')

h2('5.4 Streaming Pipeline Architecture')
p('For long-running collection cycles with large data volumes, the current approach of collecting all data before processing any of it creates unnecessary latency. A streaming pipeline architecture would begin processing data as soon as the first collector returns results, overlapping collection and analysis phases. This can be implemented using Python async generators and <font face="SarasaMono" size="8">asyncio.Queue</font>, where each pipeline stage consumes from an input queue and produces to an output queue. The collection stage produces raw data items, the detection stage consumes them and produces detected opportunities, and so on through the pipeline.')

p('This streaming approach reduces end-to-end latency from the sum of all phase durations to approximately the duration of the longest phase plus queue overhead. For a pipeline where collection takes 90 seconds, detection takes 30 seconds, analysis takes 60 seconds, scoring takes 20 seconds, and briefing takes 10 seconds, the total latency drops from 210 seconds (sequential) to approximately 100 seconds (streaming with overlap). The streaming architecture also naturally handles variable data volumes, as slow collectors do not block the processing of data already collected by faster collectors.')


# ═══════════════════════════════════════════════════════════
# SECTION 6: CRAWL STRATEGY ENHANCEMENT
# ═══════════════════════════════════════════════════════════
h1('6. Crawl Strategy Enhancement')

h2('6.1 Smart Recrawl Policies')
p('The current crawl scheduling is rudimentary, with hardcoded frequencies (hourly, every 6 hours, daily) that do not adapt to source behavior. A smart recrawl policy should consider several factors: the observed change frequency of each source, the importance of the source to opportunity detection, the time since the last successful crawl, and the time since the last detected change. Sources that change frequently (news sites) should be crawled more often than sources that change rarely (UN Comtrade data, which is updated monthly). The recrawl policy should also prioritize sources that have previously yielded high-value opportunities.')

p('The recommended implementation uses a freshness scoring model where each source receives a composite score based on three dimensions: staleness (time since last crawl normalized by expected update frequency), importance (weighted by the number and quality of opportunities previously derived from this source), and volatility (observed change rate based on historical comparison of successive crawl results). Sources with high staleness, high importance, and high volatility should be crawled first and more frequently. This model naturally adapts to source behavior without requiring manual frequency adjustments.')

h2('6.2 Adaptive Crawl Intervals')
p('Rather than fixed intervals, each source should have an adaptive crawl interval that adjusts based on observed behavior. The initial interval is set from configuration, but the system should track the ratio of changed-content to total-content for each source. If a source consistently returns unchanged content (e.g., an API endpoint that updates weekly but is polled daily), the interval should automatically increase to reduce wasted requests. Conversely, if a source shows a high change rate, the interval should decrease to capture new content before it becomes stale.')

p('The adaptive interval algorithm should implement an additive-increase multiplicative-decrease (AIMD) approach similar to TCP congestion control. When a crawl returns unchanged content, the interval increases by a fixed step (e.g., +1 hour) up to a maximum. When a crawl returns new content, the interval decreases multiplicatively (e.g., interval *= 0.75) down to a minimum. This ensures rapid adaptation to changes in source behavior while maintaining a conservative baseline crawl rate for reliable change detection.')

h2('6.3 Event-Driven Crawling')
p('Beyond scheduled crawling, the system should support event-driven triggers that initiate immediate crawls in response to external signals. For example, a significant currency fluctuation in a target market should trigger immediate recrawling of price-sensitive sources. A political event in a corridor country should trigger news source crawling with expanded keyword filters. A tender deadline approaching within 48 hours should trigger recrawling of the tender platform for that country. Event-driven crawling ensures that the intelligence platform responds to market dynamics in near-real-time rather than waiting for the next scheduled crawl cycle.')

h2('6.4 Incremental Crawling and Change Detection')
p('The current collectors fetch and process entire result sets on each crawl, with no mechanism to detect what has changed since the last crawl. This wastes bandwidth on unchanged content and processing time on already-known data. Incremental crawling should use HTTP features (ETag, Last-Modified headers, conditional GET requests) to avoid downloading unchanged content entirely. For sources that do not support conditional requests, the system should compute content fingerprints (SHA-256 hashes of normalized content) and compare them against stored fingerprints from previous crawls to identify changed pages.')

p('Change detection should go beyond binary changed/unchanged to quantify the magnitude and type of change. A price change of 0.1% on a product listing is less significant than a new tender announcement. The change detection system should classify changes into categories (new item, price change, quantity change, status change, removed item) and assign significance scores that feed into the freshness and recrawl priority calculations. This classification enables the system to focus processing resources on high-significance changes while efficiently skipping trivial updates.')


# ═══════════════════════════════════════════════════════════
# SECTION 7: DATA QUALITY IMPROVEMENT PLAN
# ═══════════════════════════════════════════════════════════
h1('7. Data Quality Improvement Plan')

h2('7.1 Validation Framework')
p('Data validation should be implemented as a mandatory pipeline stage between collection and detection. Every data item entering the pipeline must pass through a validation layer that checks structural integrity, value ranges, and business rules. Structural validation ensures that required fields are present and non-empty (e.g., a product must have a name, a company must have a country code). Range validation checks that numeric values fall within plausible bounds (e.g., price must be positive, MOQ must be a positive integer). Business rule validation applies domain-specific constraints (e.g., an HS code must be a valid 4-6 digit code, a country code must be a valid ISO 3166-1 alpha-2 code).')

p('The validation framework should produce a validation report for each collection run, recording the number of items validated, the number that passed, the number that failed with specific failure reasons, and the number that were auto-corrected. Items that fail validation should not enter the detection pipeline but should be routed to a quarantine store for manual review or automated repair. This prevents garbage-in-garbage-out propagation where invalid data contaminates downstream analysis and scoring.')

h2('7.2 Deduplication Strategy')
p('The current system has no deduplication mechanism beyond the in-memory <font face="SarasaMono" size="8">previous_opportunity_ids</font> set, which is lost on restart and only tracks opportunity IDs, not underlying data items. A comprehensive deduplication strategy must operate at multiple levels. At the source level, the same product listing may appear on multiple B2B marketplaces (Alibaba, Made-in-China, Global Sources) with slight variations in description. At the entity level, the same company may appear with different name spellings, abbreviations, or transliterations. At the opportunity level, the same market opportunity may be detected from different signal sources.')

p('The recommended deduplication approach uses a multi-stage pipeline. Stage 1 performs exact deduplication using normalized content fingerprints (lowercase, whitespace-collapsed, punctuation-stripped text hashed with SHA-256). Stage 2 performs fuzzy matching using Jaro-Winkler similarity on company names and product descriptions, with a configurable threshold (default 0.85) for merge candidates. Stage 3 performs entity resolution using the existing pg_trgm trigram index on the companies table, matching new company mentions against known entities. Each merge decision should be logged with a confidence score and the evidence supporting the merge, enabling human review of low-confidence merges.')

h2('7.3 Confidence Scoring')
p('Every data item and derived entity should carry a confidence score that reflects the reliability of its source, the quality of its extraction, and the degree of corroboration across sources. The confidence score should be a composite of three components. Source reliability ranges from 0.0 to 1.0 based on the historical accuracy of data from that source, calibrated by comparing extracted data against known ground truth. Extraction quality ranges from 0.0 to 1.0 based on the specificity of the selectors that produced the data, the completeness of required fields, and the presence of validation flags. Cross-source corroboration ranges from 0.0 to 1.0 based on how many independent sources report the same or similar information.')

p('The composite confidence score should be weighted by the relative importance of each component for the specific data type. For trade flow data from UN Comtrade (a structured API), source reliability is high but cross-source corroboration is low (it is the sole source). For product pricing from B2B marketplaces, extraction quality may be lower (HTML scraping is fragile) but cross-source corroboration is higher (multiple B2B sites list similar products). The confidence score should propagate through the pipeline, influencing the final opportunity score and the capital allocation recommendations produced by the decision engine.')

h2('7.4 Multi-Source Verification')
p('For critical data points that influence investment decisions, the system should implement multi-source verification. A product price observed on Alibaba should be cross-referenced against prices on other B2B platforms, recent trade flow data from UN Comtrade, and any price information in demand signals. A company claiming ISO certification should be verified against certification databases. A tender announcement should be cross-referenced against government procurement portals. Multi-source verification increases confidence in data accuracy and provides early warning when sources disagree, which may indicate data errors, market anomalies, or emerging opportunities.')

p('The verification system should track agreement and disagreement across sources as a separate metric. When three independent sources report similar pricing for a product, the confidence score should increase. When sources diverge significantly, the system should flag the data point for review and potentially adjust the confidence score downward. The divergence itself may be an intelligence signal, indicating market volatility, regional price differences, or information asymmetry that represents an arbitrage opportunity.')


# ═══════════════════════════════════════════════════════════
# SECTION 8: DATA EXTRACTION RELIABILITY
# ═══════════════════════════════════════════════════════════
h1('8. Data Extraction Reliability')

h2('8.1 Selector Resilience')
p('The current collectors use CSS selectors that are tightly coupled to specific page layouts. For example, the Alibaba collector uses <font face="SarasaMono" size="8">[class*="search-card"]</font> and <font face="SarasaMono" size="8">[class*="product"]</font>, which rely on class name patterns that may change with site redesigns. When a target site changes its HTML structure, these selectors silently fail, returning empty result sets that are indistinguishable from genuine "no results found" responses. The system has no mechanism to detect selector breakage, no fallback to alternative extraction strategies, and no alerting when extraction rates drop unexpectedly.')

p('The recommended approach implements a multi-tier extraction strategy for each data point. The primary tier uses the current CSS selector. If the primary selector returns zero results for a source that historically returns non-zero results, the system automatically tries secondary selectors (XPath expressions, data attribute selectors, structured data extraction from JSON-LD or microdata embedded in the page). If all selectors fail, the system falls back to an LLM-assisted extraction that sends the page HTML to an AI model with extraction instructions. Each tier is logged with success rates, and the system periodically recalibrates selector priority based on observed reliability.')

h2('8.2 Automatic Layout Change Detection')
p('The system should implement automatic detection of target site layout changes by tracking extraction success rates over time. A sudden drop in extraction success rate from 90% to 10% for a specific source strongly indicates a layout change. More subtly, a gradual decline from 90% to 70% may indicate incremental design changes that are breaking individual selectors. The detection algorithm should maintain a rolling window of extraction statistics (success rate, field completeness, average items extracted per page) and trigger alerts when metrics deviate beyond configurable thresholds from their historical baseline.')

p('When a layout change is detected, the system should automatically enter a recalibration mode for the affected source. In recalibration mode, the collector fetches a sample page, renders it with Playwright (to handle JavaScript-generated content), and attempts extraction with all available selector strategies. The results are compared against the expected data schema, and the best-performing selector set is promoted to primary. If no existing selector works, the system queues the page for manual selector development and sends an alert to the operations team. This automated response reduces the mean time to recovery from layout changes from hours or days (current state) to minutes.')

h2('8.3 Dynamic Content Handling')
p('Two of the four current collectors (Alibaba and DGMarket) scrape websites that may use JavaScript rendering, infinite scrolling, and lazy loading. The current approach of using plain HTTP requests with httpx cannot execute JavaScript, meaning any content loaded dynamically after the initial page load is invisible to the collector. Alibaba product listings are particularly likely to use JavaScript for search results rendering, price display, and pagination, which means the current collector may be missing a significant portion of available data.')

p('The recommended approach uses a hybrid rendering strategy. For sources known to require JavaScript rendering, the collector should use Playwright with headless Chromium. For sources that serve static HTML, httpx remains the faster and more resource-efficient option. The decision between httpx and Playwright should be configurable per source in settings.yaml, with an auto-detection mode that compares extraction results from both methods and selects the one that yields more complete data. Playwright sessions should be pooled and reused to avoid the overhead of launching a new browser instance for each request, with a maximum session lifetime to prevent memory leaks in long-running processes.')

h2('8.4 Rendering Strategy Comparison')
t = make_table(
    ['Strategy', 'Speed', 'Resource Usage', 'JS Support', 'Best For'],
    [
        ['httpx (plain HTTP)', 'Very fast (50-100 req/s)', 'Low (10MB per client)', 'No', 'APIs, static sites, RSS feeds'],
        ['httpx + BeautifulSoup', 'Fast (20-50 req/s)', 'Low-Medium (50MB)', 'No', 'Static HTML with simple structure'],
        ['Playwright headless', 'Slow (2-5 req/s)', 'High (200-500MB per browser)', 'Full', 'SPAs, JS-heavy sites, infinite scroll'],
        ['Hybrid (auto-detect)', 'Variable', 'Medium', 'Adaptive', 'Mixed source portfolio'],
    ],
    col_widths=[90, 90, 100, 50, 120]
)
story.append(t)
story.append(Paragraph('Table 6: Rendering strategy comparison for extraction approaches', sCaption))


# ═══════════════════════════════════════════════════════════
# SECTION 9: FAULT TOLERANCE DESIGN
# ═══════════════════════════════════════════════════════════
h1('9. Fault Tolerance Design')

h2('9.1 Retry Strategies with Exponential Backoff')
p('Every HTTP request in the system must be wrapped with a retry strategy that handles transient failures gracefully. The recommended implementation uses the tenacity library, which is already declared as a dependency but currently unused. The retry configuration should be driven by settings.yaml with per-source override capability. The base configuration uses exponential backoff starting at 1 second with a multiplier of 2, a maximum wait of 60 seconds, and a maximum of 3 attempts. Jitter must be applied to prevent thundering herd effects when multiple collectors retry simultaneously.')

code('# Tenacity retry decorator configuration')
code('@retry(')
code('    stop=stop_after_attempt(3),')
code('    wait=wait_exponential(multiplier=1, min=1, max=60),')
code('    retry=retry_if_exception_type(')
code('        (httpx.TimeoutException, httpx.ConnectError, httpx.RemoteProtocolError)'),
code('    ),')
code('    before_sleep=before_sleep_log(logger, logging.WARNING),')
code(')')
code('async def fetch_with_retry(client: httpx.AsyncClient, url: str):')
code('    response = await client.get(url)')
code('    if response.status_code == 429:')
code('        retry_after = int(response.headers.get("Retry-After", 60))')
code('        await asyncio.sleep(retry_after)')
code('        raise httpx.RemoteProtocolError("Rate limited")')
code('    response.raise_for_status()')
code('    return response')

h2('9.2 Circuit Breaker Pattern')
p('The circuit breaker pattern prevents the system from repeatedly attempting requests to a failing or unavailable source, which wastes resources and can exacerbate the failure. Each source should have an associated circuit breaker that tracks recent failure rates. When the failure rate exceeds a threshold (e.g., 5 consecutive failures or 50% failure rate over the last 10 attempts), the circuit breaker opens, immediately rejecting all requests to that source for a cooldown period. After the cooldown, the circuit breaker enters a half-open state that allows a single probe request. If the probe succeeds, the circuit closes and normal operation resumes. If the probe fails, the circuit remains open for another cooldown period.')

p('The circuit breaker implementation should be integrated with the monitoring system so that operators are alerted when a circuit opens. The cooldown period should increase with each successive opening (1 minute, 5 minutes, 15 minutes, 1 hour) to prevent excessive retry pressure on recovering sources. When a circuit breaker opens, the system should attempt to use cached data from the last successful crawl for that source, with a staleness indicator that propagates through the pipeline to reduce confidence scores for data derived from stale sources.')

h2('9.3 Dead-Letter Queue')
p('When a data item fails processing at any pipeline stage and cannot be recovered through retry, it should be routed to a dead-letter queue (DLQ) rather than silently dropped. The DLQ stores the failed item along with its processing context: the stage where it failed, the exception that caused the failure, the number of retry attempts made, and the original input data. The DLQ serves three purposes: it prevents data loss by preserving failed items for later analysis or retry; it provides visibility into systemic issues when certain types of data consistently fail at the same stage; and it enables batch reprocessing after a bug fix or configuration change that might allow previously failing items to succeed.')

p('The recommended implementation uses a PostgreSQL table with a JSONB column for the failed item data, a varchar column for the failure reason, a timestamp for when the failure occurred, and a status column (pending, reprocessed, discarded). A scheduled maintenance job should periodically review the DLQ, attempting to reprocess items and generating reports on failure patterns that indicate systemic issues requiring attention. The DLQ should have a configurable retention policy (default 30 days) to prevent unbounded growth.')

h2('9.4 Recovery Workflows')
p('Beyond individual item recovery, the system needs recovery workflows for broader failure scenarios. If the pipeline process crashes mid-execution, a recovery workflow should identify the last completed phase from a checkpoint file and resume from that point rather than restarting from scratch. If the PostgreSQL database becomes unavailable, the system should switch to a degraded mode that writes data to local JSON files and queues database writes for later execution when the database recovers. If all collectors for a specific source type fail (e.g., both B2B marketplace collectors), the system should alert operators and continue operating with data from remaining sources, adjusting confidence scores downward to reflect reduced coverage.')


# ═══════════════════════════════════════════════════════════
# SECTION 10: RATE LIMITING & RESPONSIBLE CRAWLING
# ═══════════════════════════════════════════════════════════
h1('10. Rate Limiting & Responsible Crawling')

h2('10.1 Adaptive Request Throttling')
p('The current rate limiting implementation consists of fixed <font face="SarasaMono" size="8">asyncio.sleep()</font> delays between requests, with no awareness of server responses or target site capacity. This approach is both insufficient for maintaining long-term access to target sites and wasteful when servers can handle faster request rates. Adaptive request throttling should dynamically adjust request pacing based on server feedback, including HTTP 429 responses, Retry-After headers, response time trends, and error rate patterns.')

p('The recommended implementation uses a token bucket algorithm per target domain. Each domain has a configurable bucket capacity (maximum burst size) and refill rate (sustained requests per second). When a request succeeds, the bucket refills at the configured rate. When a request receives a 429 response, the bucket immediately empties and the refill rate is temporarily reduced by 50%. The system also monitors average response latency per domain; if latency increases by more than 2x from baseline, the refill rate is reduced proportionally. This approach naturally respects server capacity while maximizing throughput within safe bounds.')

h2('10.2 Per-Domain Rate Limits')
p('Each target domain should have independent rate limit configuration that reflects its known or observed capacity. Public APIs like UN Comtrade typically have documented rate limits (e.g., 1 request per second for the free tier). B2B marketplaces like Alibaba have undocumented but detectable limits that can be discovered through careful testing. News sites vary widely in their tolerance for automated access. The system should maintain a per-domain rate limit profile in settings.yaml that includes the maximum requests per second, the maximum concurrent connections, and the daily request budget.')

t = make_table(
    ['Source Domain', 'Recommended Rate', 'Max Concurrent', 'Daily Budget', 'Notes'],
    [
        ['alibaba.com', '0.5 req/s', '2', '500', 'B2B marketplace, aggressive anti-bot'],
        ['dgmarket.com', '0.3 req/s', '1', '200', 'Tender platform, smaller capacity'],
        ['tradearabia.com', '0.5 req/s', '2', '300', 'News source, moderate tolerance'],
        ['reuters.com', '0.3 req/s', '1', '200', 'Major news, strict rate limiting'],
        ['iraq-businessnews.com', '0.5 req/s', '2', '200', 'Regional news, moderate'],
        ['comtradeapi.un.org', '1.0 req/s', '3', '1000', 'Official API, documented limits'],
    ],
    col_widths=[95, 75, 70, 65, 145]
)
story.append(t)
story.append(Paragraph('Table 7: Recommended per-domain rate limit profiles', sCaption))

h2('10.3 Crawl Budgeting')
p('Crawl budgeting allocates a finite number of requests per source per time period, ensuring that the system does not exceed its allocated capacity and maintains sustainable long-term access. The crawl budget should be divided into categories: discovery budget for finding new content, monitoring budget for checking known pages for changes, and priority budget reserved for event-driven crawls triggered by external signals. The allocation between categories should be configurable and dynamically adjustable based on operational priorities.')

p('The budget system should track actual consumption against the allocated budget and provide dashboards showing budget utilization by source and category. When a source exhausts its budget, further requests are deferred to the next budget period unless they are priority requests from event-driven triggers. Budget allocation should automatically adjust based on source value: sources that consistently yield high-quality opportunities should receive larger budgets, while sources that consistently return low-value data should have their budgets reduced. This ensures that the system invests its crawling resources where they produce the most intelligence value.')

h2('10.4 Responsible Crawling Practices')
p('Maintaining long-term access to target websites requires a commitment to responsible crawling practices that respect site resources and terms of service. The system should always check and honor robots.txt directives before crawling any URL. The User-Agent header should clearly identify the crawler and provide contact information for the operator. Requests should be spread evenly across time rather than concentrated in bursts, even when the server appears to tolerate high request rates. The system should cache responses aggressively and avoid re-requesting unchanged content. When a site shows signs of stress (increased latency, intermittent errors), the system should proactively reduce its request rate before receiving an explicit 429 response.')


# ═══════════════════════════════════════════════════════════
# SECTION 11: SCALABILITY ROADMAP
# ═══════════════════════════════════════════════════════════
h1('11. Scalability Roadmap')

h2('11.1 Single-Node Limitations')
p('The current architecture is constrained to a single Python process running an asyncio event loop. This limits the system to approximately 100-500 pages per day with the current four collectors, as each collector is bound by its fixed request delay and sequential request pattern within the collector. The detection, analysis, and scoring phases are CPU-bound and run on a single core, creating a processing bottleneck that becomes critical at higher data volumes. Memory is unbounded as all data resides in-memory, and there is no mechanism to distribute load across multiple processes or machines.')

h2('11.2 Scaling Milestones')
t = make_table(
    ['Scale Target', 'Architecture', 'Key Changes', 'Infrastructure', 'Timeline'],
    [
        ['100 pages/day', 'Single process, asyncio', 'Fix critical bugs, add DB, retries', '1 VPS (2 vCPU, 4GB)', 'Week 2'],
        ['10,000 pages/day', 'Multi-process, Celery workers', 'Parallel detection/analysis, Redis queue', '1 server (8 vCPU, 16GB)', 'Week 6'],
        ['100,000 pages/day', 'Distributed, Celery + Kafka', 'Sharded collectors, event streaming', '3-5 servers cluster', 'Week 12'],
        ['1,000,000+ pages/day', 'Kubernetes, auto-scaling', 'Container orchestration, auto-scale', 'K8s cluster (10+ nodes)', 'Week 20'],
    ],
    col_widths=[75, 90, 120, 90, 55]
)
story.append(t)
story.append(Paragraph('Table 8: Scalability roadmap from 100 to 1M+ pages per day', sCaption))

h2('11.3 Distributed Crawling Architecture')
p('The transition from single-node to distributed crawling requires three key architectural changes. First, the task queue must move from in-process asyncio queues to a distributed system like Redis or RabbitMQ, enabling workers on different machines to consume and process crawl tasks independently. Second, the state management must move from in-memory Python objects to the PostgreSQL database, enabling any worker to access and update the current state of each source, URL, and data item. Third, the result aggregation must use a message broker like Apache Kafka to stream collection results from workers to the processing pipeline, ensuring that downstream systems receive data in near-real-time regardless of which worker produced it.')

p('The distributed architecture introduces new challenges that must be addressed. Task deduplication ensures that the same URL is not crawled simultaneously by multiple workers. Distributed locking prevents concurrent modifications to the same data items. Worker health monitoring detects and recovers from worker failures mid-task. Result ordering ensures that data is processed in the correct sequence even when produced by workers at different speeds. These concerns are addressed by the combination of Redis for distributed coordination, PostgreSQL for state management, and Kafka for ordered event streaming.')

h2('11.4 Worker Pool Design')
p('At the 10,000+ pages/day scale, the system needs a pool of Celery workers with different specializations. Crawler workers handle HTTP requests and HTML parsing, operating with high I/O wait and moderate CPU usage. Detector workers run opportunity detection algorithms, which are CPU-bound and benefit from dedicated cores. Analysis workers run profitability and risk calculations, which are both CPU and memory intensive. Scoring workers apply the scoring model, which is relatively lightweight. The worker pool should be configured with appropriate concurrency settings for each type: crawler workers use eventlet or gevent for high concurrency, while detector and analysis workers use prefork for CPU parallelism.')


# ═══════════════════════════════════════════════════════════
# SECTION 12: STORAGE & PIPELINE OPTIMIZATION
# ═══════════════════════════════════════════════════════════
h1('12. Storage & Pipeline Optimization')

h2('12.1 Efficient Schema Design')
p('The existing SQL schema in <font face="SarasaMono" size="8">database/schema.sql</font> is well-designed with appropriate normalization, PostGIS for geospatial queries, and pg_trgm for fuzzy matching. However, it needs several enhancements for production use. First, partitioning the opportunities table by date (monthly partitions) improves query performance for time-range queries and enables efficient archiving of old data. Second, adding JSONB columns for raw extraction data alongside structured columns preserves the original extraction output for debugging and reprocessing while keeping structured data efficient for queries. Third, implementing partial indexes for common query patterns (active opportunities, high-tier opportunities, opportunities by corridor) reduces query latency for dashboard and API endpoints.')

h2('12.2 Versioning and Change History')
p('Every data entity should maintain a complete change history that enables time-travel queries and audit trails. The recommended approach uses a temporal table pattern where each table has a companion history table that records every modification with timestamps, the field that changed, the old value, and the new value. PostgreSQL triggers automatically capture changes without requiring application-level tracking. This change history enables the system to answer questions like "How has this product price changed over the last 30 days?" and "When did this company first appear in our intelligence?" which are essential for trend analysis and opportunity detection.')

h2('12.3 Incremental Updates')
p('Rather than replacing entire datasets on each crawl, the system should perform incremental updates that insert new items, update changed items, and mark removed items. The upsert pattern (<font face="SarasaMono" size="8">INSERT ... ON CONFLICT UPDATE</font>) in PostgreSQL enables efficient incremental updates using unique constraints on source-specific identifiers (e.g., Alibaba product ID, DGMarket tender ID). Each incremental update should be wrapped in a transaction that ensures atomicity: either all changes for a collection run are committed, or none are. This prevents partial updates that could leave the database in an inconsistent state.')

h2('12.4 Data Lineage')
p('Data lineage tracks the origin and transformation history of every data item from collection through analysis to decision. Each data item should carry metadata including the source URL, the collector that produced it, the timestamp of collection, the extraction method used, and the processing stages applied. This lineage metadata enables traceability: when an investment decision is made based on an opportunity, the system can trace back through the lineage to identify exactly which source data and processing steps contributed to that decision. Data lineage is also essential for debugging extraction failures and measuring source quality over time.')


# ═══════════════════════════════════════════════════════════
# SECTION 13: MONITORING & OBSERVABILITY
# ═══════════════════════════════════════════════════════════
h1('13. Monitoring & Observability')

h2('13.1 Metrics Dashboard Design')
p('The monitoring system should expose key metrics through a Prometheus-compatible endpoint and visualize them in Grafana dashboards. The primary dashboard should display four categories of metrics: collection health, processing pipeline health, data quality indicators, and system resource utilization. Collection health metrics include crawl success rate per source, items extracted per source per run, crawl duration per source, and rate limit encounters. Processing pipeline metrics include detection rate (opportunities detected per data item), analysis throughput, scoring throughput, and end-to-end pipeline latency. Data quality metrics include validation pass rate, deduplication ratio, confidence score distribution, and cross-source agreement rate. Resource metrics include CPU usage per worker, memory consumption, database connection pool utilization, and disk I/O.')

h2('13.2 Key Metrics and Targets')
t = make_table(
    ['Metric', 'Target', 'Warning Threshold', 'Critical Threshold', 'Alert Channel'],
    [
        ['Crawl success rate', '>95%', '<90%', '<80%', 'PagerDuty + Slack'],
        ['Extraction success rate', '>90%', '<85%', '<75%', 'Slack'],
        ['Data freshness (median)', '<6h', '>12h', '>24h', 'Slack'],
        ['Pipeline end-to-end latency', '<5min', '>15min', '>30min', 'PagerDuty'],
        ['Error rate (4xx/5xx)', '<2%', '>5%', '>10%', 'Slack'],
        ['Queue depth', '<100', '>500', '>1000', 'PagerDuty'],
        ['Worker CPU utilization', '40-70%', '>85%', '>95%', 'Slack'],
        ['Database connections used', '<80% pool', '>90% pool', '>95% pool', 'PagerDuty'],
        ['DLQ items pending', '<50', '>200', '>500', 'Slack'],
        ['Confidence score (median)', '>0.7', '<0.5', '<0.3', 'Slack'],
    ],
    col_widths=[95, 65, 70, 70, 105]
)
story.append(t)
story.append(Paragraph('Table 9: Key monitoring metrics with warning/critical thresholds and alert channels', sCaption))

h2('13.3 Alerting Strategy')
p('The alerting system should follow a tiered approach that distinguishes between informational alerts, warning alerts, and critical alerts. Informational alerts are sent to Slack channels and include routine events like pipeline completion summaries, crawl statistics, and data quality reports. Warning alerts indicate degrading conditions that require attention but not immediate action, such as a source returning fewer items than expected or a gradual increase in extraction failures. Critical alerts indicate system failures or conditions that require immediate intervention, such as a circuit breaker opening for a primary source, the pipeline failing to complete, or the database becoming unreachable.')

p('All alerts should include sufficient context for the on-call operator to assess the situation without needing to access dashboards or logs. Critical alerts should include the affected component, the current metric value, the threshold that was exceeded, the time of detection, and a recommended remediation action. Alert fatigue should be prevented through intelligent deduplication (suppress repeated alerts for the same condition within a cooldown window), severity escalation (increase alert urgency if a warning condition persists for more than 1 hour), and automatic resolution notifications (send a follow-up when a previously alerted condition returns to normal).')


# ═══════════════════════════════════════════════════════════
# SECTION 14: TECHNOLOGY STACK RECOMMENDATIONS
# ═══════════════════════════════════════════════════════════
h1('14. Technology Stack Recommendations')

h2('14.1 Core Scraping Framework')
p('<b>Scrapy</b> should replace the current hand-rolled httpx + BeautifulSoup approach for structured site scraping. Scrapy provides built-in request scheduling, middleware for rate limiting and retries, item pipelines for data processing, and automatic throttling. Its spider architecture maps naturally to the current collector pattern, with each source implemented as a separate spider. Scrapy integrates with Playwright via scrapy-playwright for JavaScript-rendered pages, providing a unified framework for both static and dynamic content. The main advantage is the elimination of custom request management code, while the main limitation is the learning curve for developers unfamiliar with the Scrapy framework and its callback-based control flow.')

p('<b>Playwright</b> (already in requirements.txt but unused) should handle JavaScript-heavy sites that Scrapy cannot process with plain HTTP. Playwright provides reliable browser automation with headless Chromium, supports waiting for dynamic content rendering, and can handle infinite scrolling and lazy loading. The recommended integration pattern uses scrapy-playwright as a Scrapy middleware, allowing individual requests to opt into browser rendering when needed. Playwright sessions should be pooled with a maximum of 5 concurrent browsers to limit resource consumption. The main advantage is full JavaScript execution capability, while the main limitation is high resource usage (200-500 MB per browser instance) and slower execution compared to plain HTTP.')

h2('14.2 Task Queue and Scheduling')
p('<b>Celery</b> with <b>Redis</b> as the message broker should replace the current manual while-loop scheduling. Celery provides distributed task execution, automatic retry, task chaining, and scheduling via Celery Beat. Each collector becomes a Celery task with a periodic schedule defined in configuration. The detection, analysis, and scoring phases become task chains or groups that execute concurrently across multiple workers. Redis serves as both the message broker and the result backend, with the additional benefit of providing distributed locks and rate limiting via Redis data structures. The main advantage is production-proven distributed task execution, while the main limitation is the operational complexity of managing Redis and Celery workers.')

h2('14.3 Data Storage and Search')
p('<b>PostgreSQL 15+</b> (already designed but not connected) should be activated as the primary structured data store. PostgreSQL provides the required features including JSONB for semi-structured data, PostGIS for geospatial queries, pg_trgm for fuzzy matching, and row-level security for multi-tenant access. The existing schema.sql and SQLAlchemy models should be connected to the pipeline with asyncpg for async database access. Connection pooling should use SQLAlchemy async sessions with a pool size of 10 and overflow of 5.')

p('<b>Elasticsearch / OpenSearch</b> should be added as a secondary index for full-text search across collected intelligence. While PostgreSQL handles structured queries well, Elasticsearch excels at searching across multiple text fields with relevance ranking, which is essential for finding relevant market intelligence across thousands of collected items. The recommended pattern is dual-write: data is written to PostgreSQL as the source of truth, then asynchronously indexed into Elasticsearch for search. This decouples search from transactional processing and allows independent scaling of query capacity.')

h2('14.4 Event Streaming')
p('<b>Apache Kafka</b> should be introduced at the 100,000+ pages/day scale to decouple collection from processing. Kafka provides durable, ordered event streams that enable multiple consumers to process the same collection events independently. The collection phase produces events to topic partitions keyed by source, ensuring ordering within each source. The detection phase consumes from collection topics and produces to an opportunities topic. The analysis phase consumes opportunities and produces enriched opportunities. This event-driven architecture enables independent scaling and failure isolation between pipeline stages.')

h2('14.5 Monitoring Stack')
p('<b>Prometheus + Grafana</b> should provide the monitoring and visualization layer. The OIP pipeline should expose a /metrics endpoint in Prometheus format, instrumented with counters for requests, histograms for latency, and gauges for current state. Grafana dashboards should visualize the key metrics defined in Section 13 with appropriate aggregation windows and alerting rules. The Prometheus server should scrape the metrics endpoint every 15 seconds and retain data for 30 days for trend analysis. Alertmanager should route alerts based on severity to Slack channels and PagerDuty for critical issues.')

h2('14.6 Technology Summary')
t = make_table(
    ['Component', 'Tool', 'Role', 'Advantages', 'Limitations'],
    [
        ['Web Scraping', 'Scrapy', 'Primary scraping framework', 'Built-in scheduling, middleware, pipelines', 'Callback-based, learning curve'],
        ['JS Rendering', 'Playwright', 'Dynamic content handling', 'Full browser, reliable JS execution', 'High resource usage (500MB+)'],
        ['HTTP Client', 'httpx', 'API access, lightweight requests', 'Async, HTTP/2, connection pooling', 'No JS execution'],
        ['Task Queue', 'Celery + Redis', 'Distributed task execution', 'Production-proven, scheduling, retries', 'Operational complexity'],
        ['Primary DB', 'PostgreSQL 15+', 'Structured data, OLTP', 'JSONB, PostGIS, pg_trgm, proven', 'Single-node write limit'],
        ['Search Index', 'Elasticsearch', 'Full-text search, analytics', 'Relevance ranking, faceted search', 'Infrastructure overhead'],
        ['Event Streaming', 'Apache Kafka', 'Decoupling collection/processing', 'Durable, ordered, multi-consumer', 'Complex to operate at scale'],
        ['Monitoring', 'Prometheus + Grafana', 'Metrics and dashboards', 'De-facto standard, rich ecosystem', 'Pull-based, needs exporters'],
        ['Scheduling', 'Celery Beat', 'Periodic task scheduling', 'Integrated with Celery, dynamic schedules', 'Single point of failure'],
        ['Orchestration', 'Apache Airflow', 'Pipeline DAG orchestration', 'Visual DAGs, backfill, monitoring', 'Heavyweight, overkill for simple pipelines'],
    ],
    col_widths=[70, 70, 90, 110, 105]
)
story.append(t)
story.append(Paragraph('Table 10: Technology stack recommendations with roles, advantages, and limitations', sCaption))


# ═══════════════════════════════════════════════════════════
# SECTION 15: PRIORITY-RANKED IMPLEMENTATION ROADMAP
# ═══════════════════════════════════════════════════════════
h1('15. Priority-Ranked Implementation Roadmap')

h2('15.1 Phase 1: Critical Fixes (Weeks 1-2)')
p('Phase 1 addresses the five critical failures that prevent basic system operation. These are non-negotiable fixes that must be completed before any other enhancements can be meaningfully tested or deployed. The missing base collector class must be restored with proper abstract method definitions for <font face="SarasaMono" size="8">collect()</font>, <font face="SarasaMono" size="8">validate()</font>, and <font face="SarasaMono" size="8">normalize()</font>. The PostgreSQL database must be connected and the SQLAlchemy models activated with Alembic migrations. The tenacity retry decorator must be applied to all HTTP-critical methods. Silent error handling must be replaced with structured logging using loguru. The configuration system must propagate settings.yaml values to all engines.')

t = make_table(
    ['Task', 'Description', 'Effort', 'Depends On', 'Deliverable'],
    [
        ['1.1', 'Create BaseCollector with abstract methods', '2h', 'None', 'data_collection/collectors/base.py'],
        ['1.2', 'Connect PostgreSQL with Alembic migrations', '4h', 'None', 'Active DB with schema applied'],
        ['1.3', 'Implement tenacity retry on all collectors', '3h', '1.1', 'Retry decorators on HTTP methods'],
        ['1.4', 'Replace silent error handling with loguru', '4h', 'None', 'Structured logging throughout'],
        ['1.5', 'Wire config system to all engines', '4h', 'None', 'Engines read from OIPConfig'],
        ['1.6', 'Add httpx timeout and pool configuration', '2h', '1.1', 'Configurable HTTP client'],
        ['1.7', 'Implement 429 rate-limit detection', '3h', '1.3', 'Adaptive backoff on 429'],
    ],
    col_widths=[30, 180, 40, 55, 120]
)
story.append(t)
story.append(Paragraph('Table 11: Phase 1 critical fix tasks', sCaption))

h2('15.2 Phase 2: Reliability & Performance (Weeks 3-6)')
p('Phase 2 builds on the stable foundation from Phase 1 to add reliability mechanisms and performance optimizations. Circuit breakers prevent cascading failures when sources become unavailable. Parallel detection and analysis eliminate the sequential processing bottleneck. Adaptive rate limiting replaces fixed delays with intelligent request pacing. Data quality validation prevents garbage-in-garbage-out propagation. Dead-letter queues preserve failed items for recovery. This phase transforms the system from a fragile prototype into a resilient operational platform.')

t = make_table(
    ['Task', 'Description', 'Effort', 'Depends On', 'Deliverable'],
    [
        ['2.1', 'Implement circuit breaker per source', '1d', '1.3', 'CircuitBreaker class integrated'],
        ['2.2', 'Parallel detection with asyncio.gather', '2d', '1.1', '5-8x detection speedup'],
        ['2.3', 'Parallel analysis with bounded semaphore', '1d', '2.2', 'Concurrent opportunity analysis'],
        ['2.4', 'Adaptive rate limiting (token bucket)', '1d', '1.6', 'Per-domain rate profiles'],
        ['2.5', 'Data validation pipeline stage', '2d', '1.2', 'Validation before detection'],
        ['2.6', 'Dead-letter queue in PostgreSQL', '1d', '1.2', 'DLQ table + reprocessing job'],
        ['2.7', 'Content fingerprinting for change detection', '1d', '1.2', 'SHA-256 fingerprint storage'],
        ['2.8', 'Deduplication pipeline (exact + fuzzy)', '2d', '2.5', 'Multi-stage dedup system'],
    ],
    col_widths=[30, 180, 40, 55, 120]
)
story.append(t)
story.append(Paragraph('Table 12: Phase 2 reliability and performance tasks', sCaption))

h2('15.3 Phase 3: Scalability & Advanced Features (Weeks 7-12)')
p('Phase 3 introduces the distributed infrastructure needed to scale beyond single-node limitations. Celery workers enable horizontal scaling of crawl and processing tasks. Redis provides distributed coordination and rate limiting. Kafka decouples collection from processing for independent scaling. Playwright integration handles JavaScript-heavy sources. Multi-tier extraction with automatic fallback improves extraction resilience. This phase enables the system to process 100,000+ pages per day across multiple servers.')

h2('15.4 Phase 4: Production Hardening (Weeks 13-20)')
p('Phase 4 delivers the monitoring, alerting, and operational tooling needed for reliable production operation. Prometheus metrics expose system health indicators. Grafana dashboards provide operational visibility. Alerting ensures that failures are detected and addressed promptly. ML-assisted extraction resilience uses LLM models to automatically repair broken selectors. Full-text search via Elasticsearch enables efficient intelligence retrieval. Kubernetes orchestration enables auto-scaling based on load. This phase transforms the system into a production-grade intelligence platform capable of operating continuously with minimal human intervention.')


# ═══════════════════════════════════════════════════════════
# SECTION 16: QUICK WINS & LONG-TERM IMPROVEMENTS
# ═══════════════════════════════════════════════════════════
h1('16. Quick Wins & Long-Term Improvements')

h2('16.1 Quick Wins (High Impact, Low Effort)')
p('The following improvements can be implemented in less than one day each and deliver immediate, measurable impact on system reliability and operability. These should be prioritized as the first actions taken after this review.')

t = make_table(
    ['#', 'Quick Win', 'Effort', 'Impact', 'How to Implement'],
    [
        ['1', 'Create BaseCollector base class', '2h', 'CRITICAL - Restores all collectors', 'Define abstract methods collect(), validate(), normalize() with proper type hints'],
        ['2', 'Add tenacity retries to all HTTP methods', '3h', 'HIGH - Recovers from transient failures', 'Apply @retry decorator with exponential backoff to _fetch/_search methods'],
        ['3', 'Replace bare except with specific types', '2h', 'HIGH - Makes failures visible', 'Replace "except:" with specific exception types + logging'],
        ['4', 'Connect PostgreSQL database', '4h', 'CRITICAL - Enables persistence', 'Run schema.sql, wire SQLAlchemy session to pipeline'],
        ['5', 'Add structured logging with loguru', '3h', 'HIGH - Enables debugging', 'Replace all logger.error with loguru structured events'],
        ['6', 'Configure httpx timeouts', '1h', 'MEDIUM - Prevents hung requests', 'Add httpx.Timeout(connect=10, read=60) to all clients'],
        ['7', 'Wire config to engines', '4h', 'HIGH - Enables runtime tuning', 'Replace hardcoded values with config references'],
        ['8', 'Add 429 response handling', '2h', 'HIGH - Prevents silent rate-limiting', 'Check response.status_code == 429, extract Retry-After'],
        ['9', 'Remove unused dependencies', '2h', 'MEDIUM - Reduces attack surface', 'Audit imports, remove unused packages from requirements.txt'],
        ['10', 'Add pipeline timing instrumentation', '1h', 'MEDIUM - Enables performance monitoring', 'Add time.time() logging at each phase boundary'],
    ],
    col_widths=[20, 120, 35, 80, 185]
)
story.append(t)
story.append(Paragraph('Table 13: Quick wins ranked by effort-to-impact ratio', sCaption))

h2('16.2 Long-Term Improvements (High Impact, Higher Effort)')
p('The following improvements require significant development effort (1-4 weeks each) but deliver transformative impact on system capabilities and operational maturity. These should be planned as part of the phased roadmap rather than attempted as standalone projects.')

t = make_table(
    ['#', 'Long-Term Improvement', 'Effort', 'Impact', 'Dependencies'],
    [
        ['1', 'Distributed crawling with Celery + Redis', '2w', 'Scale to 10K+ pages/day', 'Phase 1 + 2 complete'],
        ['2', 'Kafka event streaming pipeline', '2w', 'Decoupled, real-time processing', 'Celery operational'],
        ['3', 'Playwright integration for JS-heavy sites', '1w', 'Full data coverage from dynamic sites', 'Base class + retry'],
        ['4', 'ML-assisted extraction resilience', '3w', 'Self-healing selectors, reduced maintenance', 'Playwright + DB'],
        ['5', 'Multi-source verification system', '2w', 'Higher data confidence scores', 'Dedup + DB'],
        ['6', 'Confidence scoring framework', '1w', 'Data quality transparency', 'Validation + dedup'],
        ['7', 'Elasticsearch full-text search', '1w', 'Intelligence retrieval at scale', 'PostgreSQL operational'],
        ['8', 'Kubernetes deployment with auto-scaling', '3w', 'Scale to 1M+ pages/day', 'All distributed infra'],
        ['9', 'Comprehensive monitoring + alerting', '2w', 'Operational visibility and reliability', 'All components stable'],
        ['10', 'Data lineage and audit trail', '1w', 'Decision traceability', 'DB + Kafka'],
    ],
    col_widths=[20, 155, 40, 130, 100]
)
story.append(t)
story.append(Paragraph('Table 14: Long-term improvements with dependencies and expected timeline', sCaption))

h2('16.3 Investment-Return Analysis')
p('The total estimated development effort for all recommended improvements is approximately 20 weeks of full-time development, distributed across four phases. Phase 1 requires approximately 22 hours of effort and delivers critical fixes that make the system functional for the first time. Phase 2 requires approximately 10 days and transforms the system from a fragile prototype into a resilient operational platform. Phase 3 requires approximately 6 weeks and enables scaling to 100,000+ pages per day. Phase 4 requires approximately 8 weeks and delivers production-grade reliability and observability.')

p('The return on investment for each phase is significant. Phase 1 alone transforms a non-functional system into a working one, unlocking the entire value of the platform. Phase 2 reduces operational incidents by an estimated 80% through retry logic, circuit breakers, and data validation. Phase 3 enables a 100x increase in data throughput, which directly translates to more opportunities detected and better intelligence coverage. Phase 4 reduces mean time to detection for operational issues from hours to minutes, enabling the platform to operate continuously with minimal human oversight. The cumulative effect of all four phases is a platform that can continuously collect, process, and act upon market intelligence across 25+ sources with high reliability, high data quality, and operational transparency.')


# ─── Build PDF ──────────────────────────────────────────────
def footer_handler(canvas, doc):
    """Add page number to footer, skip first page (cover is separate)."""
    canvas.saveState()
    canvas.setFont('NotoSerifSC', 8)
    canvas.setFillColor(TEXT_MUTED)
    page_num = doc.page
    canvas.drawCentredString(PAGE_W / 2, 0.5 * inch, str(page_num))
    canvas.restoreState()

output_path = '/home/z/my-project/download/oip-review/oip-scraper-review-body.pdf'
doc = SimpleDocTemplate(
    output_path,
    pagesize=A4,
    leftMargin=MARGIN,
    rightMargin=MARGIN,
    topMargin=MARGIN,
    bottomMargin=MARGIN,
)

doc.build(story, onFirstPage=footer_handler, onLaterPages=footer_handler)
print(f"Body PDF generated: {output_path}")
