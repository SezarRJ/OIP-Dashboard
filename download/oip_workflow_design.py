#!/usr/bin/env python3
"""
Opportunity Intelligence Platform — Complete Application Workflow Design
Generated via ReportLab PDF pipeline
"""
import hashlib
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
    KeepTogether, HRFlowable, ListFlowable, ListItem, Frame, PageTemplate
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.platypus.tableofcontents import TableOfContents

# ─── Font Registration ───
FONT_DIR = '/usr/share/fonts'
pdfmetrics.registerFont(TTFont('NotoSerifSC', f'{FONT_DIR}/truetype/noto-serif-sc/NotoSerifSC-Regular.ttf'))
pdfmetrics.registerFont(TTFont('NotoSerifSC-Bold', f'{FONT_DIR}/truetype/noto-serif-sc/NotoSerifSC-Bold.ttf'))
registerFontFamily('NotoSerifSC', normal='NotoSerifSC', bold='NotoSerifSC-Bold')
pdfmetrics.registerFont(TTFont('NotoSansSC', f'{FONT_DIR}/truetype/chinese/SarasaMonoSC-Regular.ttf'))
pdfmetrics.registerFont(TTFont('NotoSansSC-Bold', f'{FONT_DIR}/truetype/chinese/SarasaMonoSC-Bold.ttf'))
registerFontFamily('NotoSansSC', normal='NotoSansSC', bold='NotoSansSC-Bold')

# ─── Palette ───
PAGE_BG       = colors.HexColor('#f2f2f0')
SECTION_BG    = colors.HexColor('#ededeb')
CARD_BG       = colors.HexColor('#efeeec')
TABLE_STRIPE  = colors.HexColor('#f5f5f3')
HEADER_FILL   = colors.HexColor('#62583c')
COVER_BLOCK   = colors.HexColor('#6b6143')
BORDER        = colors.HexColor('#d7d2c4')
ICON          = colors.HexColor('#a38d4b')
ACCENT        = colors.HexColor('#a68628')
ACCENT_2      = colors.HexColor('#6441ce')
TEXT_PRIMARY   = colors.HexColor('#252421')
TEXT_MUTED     = colors.HexColor('#85837b')
SEM_SUCCESS   = colors.HexColor('#42905c')
SEM_WARNING   = colors.HexColor('#ad8c4c')
SEM_ERROR     = colors.HexColor('#8e4a44')
SEM_INFO      = colors.HexColor('#4c6d8f')

# ─── Page Setup ───
PAGE_W, PAGE_H = A4
MARGIN = 2.2 * cm
CONTENT_W = PAGE_W - 2 * MARGIN

# ─── Styles ───
styles = getSampleStyleSheet()

s_h1 = ParagraphStyle('H1', parent=styles['Normal'], fontName='NotoSansSC-Bold', fontSize=18,
    leading=24, textColor=HEADER_FILL, spaceAfter=12, spaceBefore=20)
s_h2 = ParagraphStyle('H2', parent=styles['Normal'], fontName='NotoSansSC-Bold', fontSize=14,
    leading=19, textColor=ACCENT, spaceAfter=8, spaceBefore=14)
s_h3 = ParagraphStyle('H3', parent=styles['Normal'], fontName='NotoSansSC-Bold', fontSize=11,
    leading=15, textColor=TEXT_PRIMARY, spaceAfter=6, spaceBefore=10)
s_body = ParagraphStyle('Body', parent=styles['Normal'], fontName='NotoSerifSC', fontSize=9.5,
    leading=15, textColor=TEXT_PRIMARY, alignment=TA_JUSTIFY, spaceAfter=6)
s_body_sm = ParagraphStyle('BodySm', parent=s_body, fontSize=8.5, leading=13)
s_bullet = ParagraphStyle('Bullet', parent=s_body, fontSize=9, leading=13.5, leftIndent=18, bulletIndent=6)
s_label = ParagraphStyle('Label', parent=styles['Normal'], fontName='NotoSansSC-Bold', fontSize=8.5,
    leading=12, textColor=ACCENT, spaceAfter=3)
s_toc0 = ParagraphStyle('TOC0', fontName='NotoSansSC-Bold', fontSize=11, leading=20, leftIndent=0, textColor=HEADER_FILL)
s_toc1 = ParagraphStyle('TOC1', fontName='NotoSansSC', fontSize=9.5, leading=16, leftIndent=20, textColor=TEXT_PRIMARY)
s_table_head = ParagraphStyle('TH', fontName='NotoSansSC-Bold', fontSize=8.5, leading=11, textColor=colors.white, alignment=TA_CENTER)
s_table_cell = ParagraphStyle('TC', fontName='NotoSerifSC', fontSize=8.2, leading=11.5, textColor=TEXT_PRIMARY)
s_table_cell_c = ParagraphStyle('TCC', parent=s_table_cell, alignment=TA_CENTER)
s_caption = ParagraphStyle('Caption', parent=styles['Normal'], fontName='NotoSerifSC', fontSize=8,
    leading=11, textColor=TEXT_MUTED, alignment=TA_CENTER, spaceAfter=10, spaceBefore=4)

# ─── Helpers ───
def h1(text):
    key = f'h_{hashlib.md5(text.encode()).hexdigest()[:8]}'
    p = Paragraph(f'<a name="{key}"/>{text}', s_h1)
    p.bookmark_name = key; p.bookmark_level = 0; p.bookmark_text = text; p.bookmark_key = key
    return p

def h2(text):
    key = f'h_{hashlib.md5(text.encode()).hexdigest()[:8]}'
    p = Paragraph(f'<a name="{key}"/>{text}', s_h2)
    p.bookmark_name = key; p.bookmark_level = 1; p.bookmark_text = text; p.bookmark_key = key
    return p

def h3(text): return Paragraph(text, s_h3)
def p(text): return Paragraph(text, s_body)
def psm(text): return Paragraph(text, s_body_sm)
def lbl(text): return Paragraph(text, s_label)
def bul(items):
    return ListFlowable([ListItem(Paragraph(i, s_body_sm), bulletColor=ACCENT) for i in items],
        bulletType='bullet', start='')

def make_table(headers, rows, col_widths=None):
    cw = col_widths or [CONTENT_W / len(headers)] * len(headers)
    th = [Paragraph(h, s_table_head) for h in headers]
    trs = [th]
    for row in rows:
        trs.append([Paragraph(str(c), s_table_cell) for c in row])
    t = Table(trs, colWidths=cw, repeatRows=1)
    style_cmds = [
        ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'NotoSansSC-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8.5),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ]
    for i in range(1, len(trs)):
        if i % 2 == 0:
            style_cmds.append(('BACKGROUND', (0, i), (-1, i), TABLE_STRIPE))
    t.setStyle(TableStyle(style_cmds))
    return t

def divider():
    return HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=8, spaceBefore=8)

# ─── TOC DocTemplate ───
class TocDocTemplate(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        if hasattr(flowable, 'bookmark_name'):
            self.notify('TOCEntry', (flowable.bookmark_level, flowable.bookmark_text,
                self.page, flowable.bookmark_key))

# ─── Build Document ───
def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont('NotoSerifSC', 8)
    canvas.setFillColor(TEXT_MUTED)
    page_num = canvas.getPageNumber()
    if page_num > 2:
        canvas.drawCentredString(PAGE_W / 2, 1.2 * cm, f'{page_num}')
    canvas.restoreState()

doc = TocDocTemplate(
    '/home/z/my-project/download/OIP_Complete_Workflow_Design.pdf',
    pagesize=A4,
    leftMargin=MARGIN, rightMargin=MARGIN,
    topMargin=MARGIN, bottomMargin=MARGIN,
    title='Opportunity Intelligence Platform - Complete Application Workflow Design',
    author='Z.ai',
    subject='OIP Architecture & Workflow Specification',
)

# Override the default page template to include page numbers
from reportlab.platypus import PageTemplate, Frame, NextPageTemplate
frame = Frame(MARGIN, MARGIN, CONTENT_W, PAGE_H - 2*MARGIN, id='normal')
pt = PageTemplate(id='Later', frames=[frame], onPage=add_page_number)
doc.addPageTemplates([pt])

story = []

# ════════════════════════════════════════════════════════════════════════
# COVER PAGE
# ════════════════════════════════════════════════════════════════════════
story.append(Spacer(1, 4*cm))
story.append(HRFlowable(width="100%", thickness=3, color=HEADER_FILL, spaceAfter=20))
story.append(Paragraph('OPPORTUNITY INTELLIGENCE PLATFORM', ParagraphStyle('CoverTitle',
    fontName='NotoSansSC-Bold', fontSize=28, leading=34, textColor=HEADER_FILL, alignment=TA_CENTER)))
story.append(Spacer(1, 8))
story.append(Paragraph('Complete Application Workflow Design', ParagraphStyle('CoverSub',
    fontName='NotoSerifSC', fontSize=16, leading=22, textColor=ACCENT, alignment=TA_CENTER)))
story.append(Spacer(1, 20))
story.append(HRFlowable(width="60%", thickness=1, color=BORDER, spaceAfter=20))
story.append(Paragraph('Personal AI-Powered Opportunity Radar', ParagraphStyle('CoverTag',
    fontName='NotoSerifSC', fontSize=11, leading=16, textColor=TEXT_MUTED, alignment=TA_CENTER)))
story.append(Paragraph('v1.0 Architecture Specification', ParagraphStyle('CoverTag2',
    fontName='NotoSerifSC', fontSize=11, leading=16, textColor=TEXT_MUTED, alignment=TA_CENTER)))
story.append(Spacer(1, 3*cm))
story.append(Paragraph('"If I had $X available today, where should I deploy it<br/>for the highest probability-adjusted profit?"', ParagraphStyle('CoverQuote',
    fontName='NotoSerifSC', fontSize=12, leading=18, textColor=ACCENT, alignment=TA_CENTER)))
story.append(Spacer(1, 3*cm))
story.append(Paragraph('June 2026', ParagraphStyle('CoverDate',
    fontName='NotoSerifSC', fontSize=10, leading=14, textColor=TEXT_MUTED, alignment=TA_CENTER)))
story.append(NextPageTemplate('Later'))
story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════
# TABLE OF CONTENTS
# ════════════════════════════════════════════════════════════════════════
story.append(Paragraph('Table of Contents', s_h1))
story.append(Spacer(1, 8))
toc = TableOfContents()
toc.levelStyles = [s_toc0, s_toc1]
story.append(toc)
story.append(PageBreak())

# ════════════════════════════════════════════════════════════════════════
# 1. PLATFORM OVERVIEW & CORE OBJECTIVE
# ════════════════════════════════════════════════════════════════════════
story.append(h1('1. Platform Overview & Core Objective'))
story.append(p('The Opportunity Intelligence Platform (OIP) is a personal AI-powered opportunity discovery system designed for a single operator. Unlike conventional market dashboards, supplier databases, or product search engines, the OIP functions as an intelligence and decision-making system whose sole operational objective is to continuously answer one question: "If I had $0, $10,000, $50,000, $100,000, $500,000, or $1,000,000 available today, where should I deploy it for the highest probability-adjusted profit?" This platform operates on the principle that the most valuable opportunities are not found in catalogs or listings, but in the gaps, asymmetries, and disconnections between markets, suppliers, buyers, and information flows.'))

story.append(h2('1.1 Guiding Principles'))
story.append(bul([
    '<b>Opportunity-First, Not Product-First</b> — The radar scans for gaps, inefficiencies, and disconnections, not catalogs of existing products. It detects where demand is unmet, where supply is constrained, and where information asymmetry creates exploitable margins.',
    '<b>Multi-Source Intelligence Fusion</b> — The platform ingests data from B2B marketplaces, government procurement systems, trade statistics, news feeds, logistics providers, and industry directories, fusing them into a unified intelligence picture that no single source can provide alone.',
    '<b>Geography-Optimized</b> — The system is purpose-built for the Turkey-Iraq-China-GCC corridor, with deep knowledge of shipping routes, customs regimes, currency risks, and political dynamics specific to these markets.',
    '<b>Capital-Tier Thinking</b> — Every opportunity is evaluated across six capital tiers ($0 through $1M), ensuring that the operator always has actionable recommendations regardless of available capital. Brokerage opportunities at $0 capital are as important as trade arbitrage at $500K.',
    '<b>Risk-Adjusted</b> — Every opportunity carries a composite risk score derived from eleven risk dimensions. High-return opportunities with extreme risk are ranked below moderate-return opportunities with manageable risk, ensuring that recommendations are survivable, not just aspirational.',
    '<b>Forward-Looking</b> — The platform detects emerging opportunities 3-24 months before they become obvious to competitors, providing a first-mover advantage that compounds over time.',
    '<b>Personal Tool</b> — No users, no billing, no SaaS complexity. The entire system is designed for one operator who thinks, decides, and executes alone.',
]))

story.append(h2('1.2 Target Geography'))
story.append(p('The platform covers three concentric geographic rings. The primary sourcing markets are Turkey, Iraq, Syria, Iran, and China, which serve as the main origins for goods and materials. The primary demand markets are Iraq, Syria, Iran, Saudi Arabia, UAE, Qatar, Kuwait, Oman, and Bahrain, representing the major consumption and construction markets. Secondary markets include Germany, United Kingdom, Kazakhstan, Egypt, Libya, and Algeria, providing additional sourcing and demand signals for niche opportunities.'))

story.append(h2('1.3 Core Output'))
story.append(p('The platform generates one daily output: a ranked list of the highest-probability opportunities available today, organized by capital tier, along with a clear action plan for execution. This output includes the best brokerage opportunities, the best trading opportunities, the best low-risk and high-margin opportunities, and the best repeatable and long-term opportunities for each capital level. Every recommendation comes with a complete financial profile, risk assessment, and next-action plan.'))

# ════════════════════════════════════════════════════════════════════════
# 2. SYSTEM ARCHITECTURE OVERVIEW
# ════════════════════════════════════════════════════════════════════════
story.append(h1('2. System Architecture Overview'))
story.append(p('The OIP operates as a 14-stage sequential pipeline that transforms raw market information into ranked, validated, and actionable business opportunities. Each stage has defined inputs, processing logic, AI agents, outputs, data structures, and storage requirements. The pipeline runs continuously, with each stage feeding its outputs into the next, creating a self-reinforcing intelligence cycle that improves with every iteration.'))

story.append(h2('2.1 Pipeline Architecture'))
story.append(p('The fourteen stages are organized into four logical groups. The Collection Group (Stages 1-3) handles raw data acquisition, cleaning, and entity resolution. The Intelligence Group (Stages 4-6) builds the knowledge graph, detects signals, and identifies opportunities. The Analysis Group (Stages 7-10) validates, calculates profitability, assesses risk, and scores opportunities. The Decision Group (Stages 11-14) debates opportunities, generates recommendations, creates action plans, and learns from outcomes.'))

story.append(make_table(
    ['Stage', 'Name', 'Group', 'Primary Output'],
    [
        ['1', 'Continuous Data Collection', 'Collection', 'Raw Market Intelligence'],
        ['2', 'Data Cleaning & Normalization', 'Collection', 'Trusted Structured Intelligence'],
        ['3', 'Entity Resolution', 'Collection', 'Unified Entity Database'],
        ['4', 'Knowledge Graph Creation', 'Intelligence', 'Market Knowledge Graph'],
        ['5', 'Signal Detection', 'Intelligence', 'Market Signals'],
        ['6', 'Opportunity Detection', 'Intelligence', 'Potential Opportunities'],
        ['7', 'Validation Engine', 'Analysis', 'Validated Opportunities'],
        ['8', 'Profitability Engine', 'Analysis', 'Financial Opportunity Profile'],
        ['9', 'Risk Engine', 'Analysis', 'Risk Profile'],
        ['10', 'Opportunity Scoring', 'Analysis', 'Ranked Opportunities'],
        ['11', 'AI Investment Committee', 'Decision', 'Final Decision Package'],
        ['12', 'Decision Engine', 'Decision', 'Daily Capital Allocation Report'],
        ['13', 'Action Engine', 'Decision', 'Daily Action Plan'],
        ['14', 'Feedback & Learning', 'Decision', 'Self-Improving System'],
    ],
    [CONTENT_W*0.07, CONTENT_W*0.35, CONTENT_W*0.20, CONTENT_W*0.38]
))

story.append(h2('2.2 Technology Stack'))
story.append(p('The platform uses Python as its primary language, with asyncio for concurrent data collection, PostgreSQL for relational data storage, Neo4j for the knowledge graph, Redis for caching and queuing, and LangChain for AI agent orchestration. The LLM layer supports Claude Sonnet for deep analysis, GPT-4 for classification tasks, and local models for latency-sensitive operations. The web dashboard is built with Next.js 16, TypeScript, and Tailwind CSS, providing real-time visualization of the pipeline state and outputs.'))

# ════════════════════════════════════════════════════════════════════════
# 3-14: STAGE DETAILS
# ════════════════════════════════════════════════════════════════════════

# STAGE 1
story.append(h1('3. Stage 1 — Continuous Data Collection'))
story.append(p('The data collection stage is the foundation of the entire intelligence platform. It continuously gathers information from over twenty-eight source categories, converting the open internet into a structured feed of raw market intelligence. The system operates on a tiered schedule: high-frequency sources (B2B marketplaces, tender portals, news) are polled every 1-4 hours; medium-frequency sources (trade databases, government reports) are polled daily; and low-frequency sources (economic reports, trade association publications) are polled weekly. Each collector is designed as an independent, fault-tolerant module that can fail without affecting other collectors.'))

story.append(h2('3.1 Purpose'))
story.append(p('Transform the open internet into a continuous, structured feed of raw market intelligence covering products, prices, companies, tenders, projects, regulations, logistics, and market dynamics across the target geography. The collection system must be comprehensive enough that no significant market signal is missed, yet efficient enough to run on a single operator budget.'))

story.append(h2('3.2 Source Categories & Collectors'))
story.append(make_table(
    ['Source Category', 'Examples', 'Frequency', 'Priority'],
    [
        ['B2B Marketplaces', 'Alibaba, Made-in-China, TradeKey, TurkExim', '1-4 hours', 'High'],
        ['Government Procurement', 'Iraq Tenders, UAE Tenders, Saudi Etimad', '1-4 hours', 'High'],
        ['Trade Statistics', 'UN Comtrade, ITC Trade Map', 'Daily', 'High'],
        ['Tender Platforms', 'DG Market, local tender portals', '1-4 hours', 'High'],
        ['News Sources', 'Reuters, Bloomberg, Trade Arabia', '1-2 hours', 'High'],
        ['Manufacturer/Factory Sites', 'Turkish, Chinese, Iranian manufacturers', 'Daily', 'Medium'],
        ['Distributor/Wholesaler Sites', 'Regional distributors, importers', 'Daily', 'Medium'],
        ['Customs Databases', 'Iraq, Turkey, UAE customs data', 'Weekly', 'Medium'],
        ['Construction Projects', 'NEOM, Baghdad residential, Erbil projects', 'Daily', 'High'],
        ['Infrastructure Projects', 'Port, road, energy projects', 'Daily', 'High'],
        ['Logistics Providers', 'Freight marketplaces, shipping lines', 'Daily', 'Medium'],
        ['Industry Directories', 'Kompass, local business directories', 'Weekly', 'Low'],
        ['Social Media', 'LinkedIn, industry forums, Telegram channels', '2-4 hours', 'Medium'],
        ['Economic Reports', 'World Bank, IMF, regional central banks', 'Weekly', 'Low'],
    ],
    [CONTENT_W*0.20, CONTENT_W*0.38, CONTENT_W*0.17, CONTENT_W*0.15]
))

story.append(h2('3.3 Processing Logic'))
story.append(p('Each collector follows a five-step workflow. First, the scheduler determines which collectors should run based on their frequency configuration and the current time. Second, the collector authenticates if necessary and makes the HTTP request or API call to the source. Third, the response is parsed using source-specific extractors (HTML parsers, JSON parsers, PDF extractors). Fourth, the extracted data is standardized into the raw intelligence schema. Fifth, the standardized data is written to the ingestion queue for the cleaning stage. If any step fails, the collector logs the error and schedules a retry with exponential backoff.'))

story.append(h2('3.4 AI Agents'))
story.append(bul([
    '<b>Scheduler Agent</b> — Determines optimal collection timing based on source patterns, rate limits, and data freshness requirements. Balances thoroughness against cost.',
    '<b>Extraction Agent</b> — Uses LLM-assisted extraction for unstructured sources (news articles, PDF reports, forum posts) where rule-based parsers fail.',
    '<b>Anti-Detection Agent</b> — Manages proxy rotation, user-agent cycling, and request throttling to avoid being blocked by source websites.',
]))

story.append(h2('3.5 Output: Raw Market Intelligence'))
story.append(make_table(
    ['Field', 'Type', 'Description'],
    [
        ['source_type', 'String', 'Category of the source (b2b, tender, news, etc.)'],
        ['source_name', 'String', 'Specific source identifier (alibaba, un_comtrade, etc.)'],
        ['collected_at', 'Timestamp', 'When the data was collected'],
        ['raw_data', 'JSON', 'Original extracted data before cleaning'],
        ['url', 'String', 'Source URL for verification and re-scraping'],
        ['entity_type', 'String', 'Type of entity: company, product, tender, project, news'],
        ['country_codes', 'Array', 'Countries mentioned or implied'],
    ],
    [CONTENT_W*0.18, CONTENT_W*0.15, CONTENT_W*0.67]
))

# STAGE 2
story.append(h1('4. Stage 2 — Data Cleaning & Normalization'))
story.append(p('Raw market intelligence is inherently noisy, duplicative, and inconsistent. The cleaning and normalization stage transforms this raw feed into trusted structured intelligence by removing duplicates, filtering spam and inactive entities, detecting fraudulent sources, and normalizing all values into consistent formats. This stage is critical because downstream analysis quality depends entirely on data quality. A single uncorrected currency error can render a profitability calculation meaningless, and a duplicate company record can inflate market concentration estimates.'))

story.append(h2('4.1 Processing Logic'))
story.append(p('The cleaning pipeline operates in seven sequential steps. First, exact and near-duplicate detection uses MinHash and LSH (Locality-Sensitive Hashing) to identify records that represent the same entity or event. Second, spam detection uses a trained classifier to identify and remove promotional content, fake reviews, and bot-generated listings. Third, activity verification checks whether companies and listings are still active by examining last-updated timestamps, website availability, and response rates. Fourth, fraud detection flags sources with suspicious patterns such as unusually low prices, inconsistent contact information, or blacklisted domains. Fifth, currency normalization converts all prices to USD using daily exchange rates from the forex-python library, preserving the original currency for reference. Sixth, unit normalization standardizes measurements (tons vs tonnes, pieces vs units, square meters vs square feet). Seventh, name normalization uses fuzzy matching and LLM-assisted disambiguation to standardize company names, addresses, and product specifications across sources.'))

story.append(h2('4.2 Normalization Rules'))
story.append(make_table(
    ['Dimension', 'Input Example', 'Normalized Output', 'Method'],
    [
        ['Currency', 'IQD 15,000,000', 'USD 11,538', 'Daily forex rate'],
        ['Units', '1000 MT', '1,000 metric tons', 'Unit dictionary'],
        ['Company Name', 'Ankara Celik San. A.S.', 'Ankara Steel Industries', 'Fuzzy + LLM'],
        ['Country', 'United Arab Emirates', 'AE', 'ISO 3166-1 alpha-2'],
        ['Product Spec', 'Rebar 12mm', 'Steel Rebar D12, HS:72142000', 'HS code lookup'],
        ['Address', 'Baghdad, Iraq', 'Baghdad, IQ (33.31, 44.36)', 'Geocoding API'],
    ],
    [CONTENT_W*0.15, CONTENT_W*0.25, CONTENT_W*0.30, CONTENT_W*0.20]
))

story.append(h2('4.3 Output: Trusted Structured Intelligence'))
story.append(p('The output of this stage is a clean, deduplicated, and normalized dataset where every record has a trust score (0-100), a freshness timestamp, and provenance metadata. Records below the trust threshold of 40 are quarantined for manual review rather than deleted, since some legitimate opportunities appear in low-trust sources.'))

# STAGE 3
story.append(h1('5. Stage 3 — Entity Resolution'))
story.append(p('Entity resolution is the process of identifying when multiple records from different sources represent the same real-world entity. A single company may appear as "Ankara Steel" on Alibaba, "Ankara Celik Sanayi" on a Turkish directory, and "ANKARA CELIK SAN. A.S." on a customs database. Without entity resolution, the platform would treat these as three separate companies, leading to inaccurate market analysis, duplicate opportunities, and flawed risk assessments.'))

story.append(h2('5.1 Resolution Targets'))
story.append(bul([
    '<b>Companies</b> — Unify manufacturer, distributor, and trader records across all sources into unique company entities with verified contact information, certification status, and reliability scores.',
    '<b>Products</b> — Merge product listings that describe the same physical item using different names, specifications, or categorizations. Link to HS codes and standardize specifications.',
    '<b>Buyers</b> — Resolve buyer identities across tender platforms, RFQ systems, and project announcements to build complete demand profiles.',
    '<b>Projects</b> — Track construction, infrastructure, and procurement projects across announcements, tender releases, and news reports, identifying phase transitions and requirement changes.',
    '<b>Suppliers</b> — Build unified supplier profiles that combine marketplace listings, factory website information, customs records, and trade directory entries.',
]))

story.append(h2('5.2 Matching Algorithm'))
story.append(p('The entity resolution engine uses a three-tier matching approach. Block-level matching uses deterministic rules (exact tax ID, exact website domain, exact phone number) to create initial candidate pairs. Feature-level matching computes similarity scores across multiple attributes (name similarity via Jaro-Winkler, address proximity via geocoding, product overlap via HS codes) and combines them using a weighted scoring model. LLM-assisted matching handles ambiguous cases where rule-based matching is insufficient, using prompt-based reasoning to determine whether two records represent the same entity. All matches above the confidence threshold of 0.85 are automatically merged; matches between 0.65 and 0.85 are flagged for manual review; matches below 0.65 are rejected.'))

story.append(h2('5.3 Output: Unified Entity Database'))
story.append(p('The master entity database contains unique records for every resolved entity, with full provenance linking back to the original source records. Each entity has a composite reliability score derived from verification status, years in business, certifications, and cross-source consistency. The database schema supports entity types (company, product, buyer, project, supplier, location), each with type-specific attributes and relationship links to the knowledge graph.'))

# STAGE 4
story.append(h1('6. Stage 4 — Knowledge Graph Creation'))
story.append(p('The knowledge graph is the platform central intelligence structure. It connects all resolved entities into a network of relationships that reveals hidden market dynamics, supply chain dependencies, and opportunity pathways that are invisible in tabular data. The graph enables the platform to answer questions like "Which Turkish steel suppliers are connected to Iraqi reconstruction projects?" or "What products are demanded by UAE hospitals but not currently supplied by any verified manufacturer in our database?"'))

story.append(h2('6.1 Graph Schema'))
story.append(make_table(
    ['Relationship', 'Source Entity', 'Target Entity', 'Properties'],
    [
        ['SUPPLIES', 'Company', 'Product', 'price, MOQ, lead_time, verified'],
        ['DEMANDS', 'Buyer', 'Product', 'quantity, budget, deadline, urgency'],
        ['LOCATED_IN', 'Company/Buyer', 'Country', 'city, address, geo_coords'],
        ['SERVES', 'Project', 'Country', 'phase, budget, start_date'],
        ['REQUIRES', 'Project', 'Product', 'quantity, specification, deadline'],
        ['SHIPPED_VIA', 'Product', 'Route', 'mode, cost, transit_time'],
        ['CLASSIFIED_AS', 'Product', 'HS_Code', 'duty_rate, restrictions'],
        ['REGULATED_BY', 'Product', 'Customs_Rule', 'tariff, ban_status, cert_required'],
        ['COMPETES_WITH', 'Company', 'Company', 'overlap_score, category'],
        ['BELONGS_TO', 'Product', 'Brand', 'exclusive, license_required'],
    ],
    [CONTENT_W*0.17, CONTENT_W*0.17, CONTENT_W*0.17, CONTENT_W*0.39]
))

story.append(h2('6.2 Query Patterns'))
story.append(p('The knowledge graph supports three categories of queries essential to opportunity detection. Path-finding queries discover supply chains between source and destination markets, identifying where intermediaries can be bypassed or where new connections can be forged. Gap queries find products demanded in target markets with no verified supplier in sourcing markets, directly revealing supply-gap opportunities. Centrality queries identify the most connected entities in the graph, which often represent the highest-leverage brokerage opportunities. The graph is stored in Neo4j and updated incrementally after each collection cycle, ensuring that it always reflects the latest market state.'))

# STAGE 5
story.append(h1('7. Stage 5 — Signal Detection'))
story.append(p('Signal detection is the platform early warning system. It continuously monitors the cleaned data and knowledge graph for sixteen categories of market signals that indicate changing conditions. A signal is a measurable deviation from the established baseline that suggests an opportunity may be forming or dissolving. The system does not wait for opportunities to be obvious; instead, it detects the precursors and leading indicators that precede market shifts by days, weeks, or months.'))

story.append(h2('7.1 Signal Types & Detection Methods'))
story.append(make_table(
    ['Signal Type', 'Detection Method', 'Threshold', 'AI Agent'],
    [
        ['Demand Spike', 'Time-series anomaly (3-sigma)', '>200% of 30-day avg', 'Trend Analyzer'],
        ['Demand Collapse', 'Time-series anomaly', '<30% of 30-day avg', 'Trend Analyzer'],
        ['Supply Shortage', 'Stockout rate + price surge', 'Availability <20%', 'Supply Monitor'],
        ['Supply Surplus', 'Inventory buildup + price drop', 'Inventory >150% avg', 'Supply Monitor'],
        ['Price Increase', 'Rate of change detection', '>15% in 7 days', 'Price Tracker'],
        ['Price Decrease', 'Rate of change detection', '>15% in 7 days', 'Price Tracker'],
        ['New Supplier', 'Entity creation event', 'New verified entity', 'Market Scout'],
        ['New Buyer', 'Entity creation event', 'New verified entity', 'Market Scout'],
        ['New Project', 'Project announcement NER', 'New project entity', 'Project Tracker'],
        ['New Tender', 'Tender platform monitoring', 'Status=open/announced', 'Tender Monitor'],
        ['New Regulation', 'Government gazette monitoring', 'Regulatory keywords', 'Policy Monitor'],
        ['Tariff Change', 'Customs database diff', 'Duty rate change >5%', 'Policy Monitor'],
        ['Shipping Cost Change', 'Freight index monitoring', '>10% in 7 days', 'Logistics Monitor'],
        ['Currency Change', 'Forex rate monitoring', '>5% in 30 days', 'Currency Monitor'],
        ['Market Anomaly', 'Multi-signal correlation', '3+ simultaneous signals', 'Anomaly Detector'],
    ],
    [CONTENT_W*0.18, CONTENT_W*0.30, CONTENT_W*0.22, CONTENT_W*0.20]
))

story.append(h2('7.2 Output: Market Signals'))
story.append(p('Each signal includes the signal type, affected entities, affected countries, affected product categories, magnitude score (0-100), direction (positive/negative/neutral), confidence score, and the underlying data points that triggered the detection. Signals are timestamped and stored for retrospective analysis, enabling the feedback loop in Stage 14 to evaluate signal quality and refine detection thresholds over time.'))

# STAGE 6
story.append(h1('8. Stage 6 — Opportunity Detection'))
story.append(p('Opportunity detection is the creative engine of the platform. It takes market signals, resolved entities, and knowledge graph relationships as inputs and converts them into concrete business opportunities. Each of the twelve opportunity detectors implements a specific pattern-recognition algorithm that identifies a particular type of market inefficiency or disconnection. The detectors are designed to be complementary: a single signal might trigger multiple detectors, and the resulting opportunities are deduplicated and merged in later stages.'))

story.append(h2('8.1 Opportunity Types'))
story.append(make_table(
    ['Type', 'Detection Logic', 'Key Signals', 'Typical Capital'],
    [
        ['Trade Arbitrage', 'Price gap >30% between source and destination markets', 'Price Increase/Decrease', '$5K-$500K'],
        ['Brokerage', 'Disconnected suppliers and buyers with matching products', 'New Supplier, New Buyer', '$0 (commission)'],
        ['Supply Gap', 'Local demand with no local supply', 'Supply Shortage, Demand Spike', '$1K-$100K'],
        ['Demand Gap', 'Product available but unknown in target market', 'New Product, New Market', '$5K-$50K'],
        ['Inventory Liquidation', 'Price 2+ standard deviations below category average', 'Supply Surplus, Price Decrease', '$1K-$50K'],
        ['Project Procurement', 'Large project with specific material requirements', 'New Project, New Tender', '$10K-$1M'],
        ['Tender Opportunity', 'Open tender with matching supply', 'New Tender', '$5K-$500K'],
        ['Reconstruction', 'Post-conflict rebuilding with material needs', 'New Project (reconstruction)', '$10K-$1M'],
        ['Regional Shortage', 'Geographic supply disruption with alternative sources', 'Supply Shortage', '$5K-$200K'],
        ['Emerging Demand', 'Multiple buyers seeking same product', 'Demand Spike (3+ buyers)', '$1K-$100K'],
        ['Regulatory Change', 'New regulation creating market inefficiency', 'New Regulation, Tariff Change', '$0-$50K'],
        ['Shipping Route Advantage', 'Land border advantage for urgent goods', 'Shipping Cost Change', '$2K-$100K'],
    ],
    [CONTENT_W*0.17, CONTENT_W*0.35, CONTENT_W*0.25, CONTENT_W*0.15]
))

story.append(h2('8.2 Opportunity Enrichment'))
story.append(p('For every detected opportunity, the system generates five critical attributes. First, <b>why it exists</b> — the structural market inefficiency or information asymmetry that creates the opportunity. Second, <b>why competitors may miss it</b> — the specific barrier (information gap, geographic distance, regulatory complexity) that prevents others from acting on it. Third, <b>capital required</b> — an initial estimate of the financial commitment needed. Fourth, <b>estimated timeline</b> — the expected window of opportunity from immediate to 2+ years. Fifth, <b>expected profitability</b> — a preliminary margin estimate based on comparable historical transactions. These attributes are refined in subsequent stages as more data becomes available.'))

# STAGE 7
story.append(h1('9. Stage 7 — Validation Engine'))
story.append(p('Not every detected opportunity is real. The validation engine verifies the key assumptions underlying each opportunity before significant analytical resources are invested in profitability and risk analysis. Validation operates on a three-tier classification system: Verified opportunities have all key claims confirmed by at least two independent sources; Partially Verified opportunities have some claims confirmed but others unverified; Speculative opportunities are based on inference and pattern matching without direct confirmation. Only Verified and Partially Verified opportunities proceed to the profitability engine; Speculative opportunities are retained for monitoring but not scored or recommended.'))

story.append(h2('9.1 Validation Checks'))
story.append(make_table(
    ['Check', 'Method', 'Data Source', 'Pass Threshold'],
    [
        ['Supplier Legitimacy', 'Registration verification + cross-reference', 'Company registry, customs DB', 'Registered + verified contact'],
        ['Buyer Legitimacy', 'Entity existence + project verification', 'Government gazette, press', 'Confirmed entity + active project'],
        ['Project Legitimacy', 'Budget confirmation + timeline check', 'Official announcements', 'Budget confirmed + phase active'],
        ['Demand Authenticity', 'Multiple demand signals + buyer contact', 'Tender platforms, RFQs', '2+ independent signals'],
        ['Inventory Availability', 'Stock verification + lead time check', 'Supplier direct contact', 'Confirmed stock + feasible lead time'],
        ['Price Accuracy', 'Market comparison + historical analysis', 'Competitive listings, trade DB', 'Within 20% of market average'],
        ['Contact Accuracy', 'Email/phone verification', 'SMTP check, dial test', 'Deliverable email OR reachable phone'],
        ['Operational Feasibility', 'Logistics + regulatory + financial check', 'Shipping DB, customs rules', 'No blocking constraints'],
    ],
    [CONTENT_W*0.17, CONTENT_W*0.30, CONTENT_W*0.28, CONTENT_W*0.20]
))

story.append(h2('9.2 Output: Validated Opportunities'))
story.append(p('Each validated opportunity carries three scores: a Validation Score (0-100) reflecting the proportion of checks passed, a Confidence Score (0-100) reflecting the reliability of the underlying data sources, and a Source Reliability Score (0-100) reflecting the historical accuracy of the sources that contributed to the opportunity. The classification as Verified, Partially Verified, or Speculative is determined by the Validation Score: Verified requires a score of 80+, Partially Verified requires 50-79, and Speculative is below 50. Opportunities that fail critical checks (supplier fraud, sanction violations) are immediately rejected regardless of their overall score.'))

# STAGE 8
story.append(h1('10. Stage 8 — Profitability Engine'))
story.append(p('The profitability engine builds a complete financial model for every validated opportunity, calculating the full cost structure from purchase to sale, the expected revenue, and the resulting profit and ROI. The engine uses real shipping rates, customs duty tables, VAT rates, and corridor-specific margin estimates to produce accurate financial projections rather than simplistic percentage-based calculations. Each profitability calculation includes optimistic, expected, and pessimistic scenarios to account for uncertainty.'))

story.append(h2('10.1 Cost Model'))
story.append(make_table(
    ['Cost Component', 'Calculation Method', 'Data Source'],
    [
        ['Purchase Cost', 'Unit price x quantity', 'Supplier quote / marketplace'],
        ['Shipping Cost', 'Route-specific: sea container or land truck + per-kg', 'Shipping rate table by corridor'],
        ['Insurance Cost', 'CIF value x 1%', 'Standard insurance rate'],
        ['Customs Duty', 'CIF value x corridor-specific duty rate', 'Bilateral duty table'],
        ['VAT / Import Tax', '(CIF + duty) x country-specific VAT rate', 'VAT table by country'],
        ['Handling Cost', 'Purchase cost x 2%', 'Standard handling rate'],
        ['Warehousing Cost', 'Purchase cost x 1%', 'Standard warehousing rate'],
        ['Financing Cost', 'Purchase cost x 12% annual x (cycle/365)', 'Annual financing rate'],
        ['Brokerage Fee', 'Deal size x 3% (commission-based only)', 'Standard commission rate'],
        ['Contingency', 'Purchase cost x 2%', 'Buffer for unexpected costs'],
    ],
    [CONTENT_W*0.22, CONTENT_W*0.40, CONTENT_W*0.30]
))

story.append(h2('10.2 Revenue Model'))
story.append(p('The selling price is calculated as the total cost multiplied by a corridor-specific market margin. The margin is not a flat 25%; it varies by trade corridor (Turkey-to-Iraq averages 18%, China-to-Iraq averages 28%), by deal size (smaller deals carry higher margins to compensate fixed costs), and by product category (medical and reconstruction materials carry premium margins). For brokerage opportunities, the revenue model is commission-based: 3% of the deal size with zero capital requirement. The engine calculates gross profit, net profit, ROI percentage, cash conversion cycle, break-even point, and profit-per-dollar-invested for every opportunity.'))

# STAGE 9
story.append(h1('11. Stage 9 — Risk Engine'))
story.append(p('The risk engine evaluates every opportunity across eleven risk dimensions, producing a composite risk score that enables informed decision-making. Unlike simplistic pass/fail risk assessments, the OIP risk engine provides a nuanced profile that identifies the specific risk factors that matter most for each opportunity and suggests targeted mitigations. The composite score uses weighted dimensions where supplier risk and buyer risk carry the highest weights because counterparty failure is the most common cause of opportunity loss in the target geography.'))

story.append(h2('11.1 Risk Dimensions'))
story.append(make_table(
    ['Dimension', 'Weight', 'Key Factors', 'Data Source'],
    [
        ['Supplier Risk', '20%', 'Verification, reliability, years in business, certifications', 'Entity DB, marketplace data'],
        ['Buyer Risk', '15%', 'Verification, entity type, payment history', 'Entity DB, tender records'],
        ['Country Risk', '15%', 'Political stability, regulatory environment, sanctions', 'Country risk index'],
        ['Political Risk', '8%', 'Conflict zones, regime changes, border closures', 'Political risk database'],
        ['Currency Risk', '10%', 'Exchange rate volatility, convertibility', 'Forex data, volatility index'],
        ['Logistics Risk', '10%', 'Route complexity, infrastructure, port congestion', 'Shipping data, route analysis'],
        ['Customs Risk', '10%', 'Duty changes, import bans, clearance delays', 'Customs database, regulations'],
        ['Payment Risk', '10%', 'Payment method, banking infrastructure, sanctions', 'Payment method analysis'],
        ['Fraud Risk', '5%', 'Unverified entities, suspicious patterns, scam indicators', 'Fraud detection system'],
        ['Execution Risk', '7%', 'Distance, complexity, language barriers, regulations', 'Operational assessment'],
    ],
    [CONTENT_W*0.17, CONTENT_W*0.08, CONTENT_W*0.40, CONTENT_W*0.27]
))

story.append(h2('11.2 Risk Output'))
story.append(p('The composite risk score is computed as the weighted sum of all dimension scores, producing a value from 0 (no risk) to 100 (extreme risk). The risk level classification uses four tiers: Low (0-24), Medium (25-49), High (50-74), and Extreme (75-100). In addition to the composite score, the engine generates a list of key risks (any dimension scoring above 60), a list of recommended mitigations (specific actions to reduce each high-risk dimension), and a list of red flags (critical risks that may warrant automatic rejection, such as sanction-corridor trading or supplier fraud scores above 70).'))

# STAGE 10
story.append(h1('12. Stage 10 — Opportunity Scoring'))
story.append(p('The scoring engine synthesizes all prior analysis into a single 0-100 score that enables direct comparison and ranking of opportunities across different types, capital requirements, and risk profiles. The scoring model uses eight weighted dimensions that capture both the financial attractiveness and the operational feasibility of each opportunity. The weights reflect the operator priorities: expected profit and probability of success together account for 45% of the score, while risk (inverse) and scalability account for smaller but significant portions.'))

story.append(h2('12.1 Scoring Dimensions'))
story.append(make_table(
    ['Dimension', 'Weight', 'Calculation Method'],
    [
        ['Expected Profit', '25%', 'min(100, (profit / 1000) ^ 0.6 x 8)'],
        ['Probability of Success', '20%', 'Confidence score x 100'],
        ['Capital Efficiency', '15%', 'min(100, ROI %), bonus for low-capital high-ROI'],
        ['Execution Ease', '10%', '(10 - complexity) / 10 x 100'],
        ['Speed to Revenue', '10%', '100 if <=7 days, 85 if <=30 days, 65 if <=60 days, 15 otherwise'],
    ['Repeatability', '8%', '90 if repeatable, 20 otherwise'],
    ['Risk (Inverse)', '7%', '100 - composite_risk_score'],
    ['Scalability', '5%', 'scalability_rating / 10 x 100'],
    ],
    [CONTENT_W*0.22, CONTENT_W*0.12, CONTENT_W*0.58]
))

story.append(h2('12.2 Tier Assignment'))
story.append(p('Based on the final score, each opportunity is assigned to a tier that provides an at-a-glance quality indicator. Tier S (Exceptional) requires a score of 85 or above and represents the rarest, most compelling opportunities that warrant immediate action. Tier A (Strong) requires 70-84 and represents solid opportunities that deserve serious investigation. Tier B (Solid) requires 50-69 and represents worthwhile opportunities that should be monitored and executed when conditions align. Tier C (Marginal) requires 30-49 and represents weak opportunities that should only be pursued if no better options exist. Tier D (Weak) is below 30 and represents opportunities that should be archived and revisited only if market conditions change dramatically.'))

# STAGE 11
story.append(h1('13. Stage 11 — AI Investment Committee'))
story.append(p('The AI Investment Committee is the platform most innovative feature. Before any opportunity reaches the final decision stage, it must survive a structured debate among seven specialized AI agents, each representing a different perspective on risk, reward, and feasibility. This multi-agent architecture prevents the common failure mode of single-model systems that tend to overestimate opportunity quality or overlook critical risks. Each agent is required to articulate both the case for and against the opportunity, identify assumptions that may be wrong, and specify what evidence is missing. The debate transcript becomes part of the opportunity permanent record and informs the final decision package.'))

story.append(h2('13.1 Committee Members'))
story.append(make_table(
    ['Agent', 'Perspective', 'Key Questions', 'Bias Direction'],
    [
        ['Trader Agent', 'Buy low, sell high', 'Is the margin real? Can we execute?', 'Favor execution'],
        ['Broker Agent', 'Connect parties, earn commission', 'Are both sides reachable? Is the deal size meaningful?', 'Favor zero-capital deals'],
        ['Risk Agent', 'What can go wrong?', 'What is the worst case? Can we survive it?', 'Favor caution'],
        ['Logistics Agent', 'Can we physically move the goods?', 'Route viable? Time realistic? Documents possible?', 'Favor proven routes'],
        ['Market Analyst', 'Is the market real and growing?', 'Trend confirmed? Competition rising? Window closing?', 'Favor data-backed trends'],
        ['Financial Analyst', 'Is the math correct?', 'Hidden costs? Currency exposure? Cash flow timing?', 'Favor conservative estimates'],
        ['Contrarian Agent', 'Why is everyone wrong?', 'What if the signal is noise? What if we are the mark?', 'Favor rejection'],
    ],
    [CONTENT_W*0.14, CONTENT_W*0.22, CONTENT_W*0.38, CONTENT_W*0.18]
))

story.append(h2('13.2 Debate Protocol'))
story.append(p('Each opportunity goes through a three-round debate. In Round 1, each agent independently evaluates the opportunity and produces a position (FOR/AGAINST/WATCH) with supporting reasoning. In Round 2, agents are shown the positions of all other agents and may revise their position based on arguments they had not considered. In Round 3, the Contrarian Agent presents the strongest possible case against the opportunity, and each agent must explicitly address or rebut the contrarian argument. The final output is a Decision Package containing all agent positions, the strongest arguments for and against, the identified assumptions and missing evidence, and a consensus recommendation (EXECUTE / INVESTIGATE / MONITOR / PASS).'))

# STAGE 12
story.append(h1('14. Stage 12 — Decision Engine'))
story.append(p('The decision engine is the culmination of the entire pipeline. It takes the scored, validated, and debated opportunities and generates the platform primary output: a daily capital allocation report that answers the core question for each of six capital tiers. The engine does not simply sort by score; it constructs an optimal portfolio of opportunities for each capital level, considering diversification across opportunity types, geographic corridors, and risk profiles. The result is a set of actionable recommendations that the operator can immediately act upon.'))

story.append(h2('14.1 Capital Tier Recommendations'))
story.append(p('For each of the six capital tiers ($0, $10K, $50K, $100K, $500K, $1M), the decision engine produces six sub-reports. The Best Brokerage Opportunities sub-report identifies commission-based opportunities that require zero or minimal capital. The Best Trading Opportunities sub-report identifies buy-sell opportunities that fit within the capital constraint. The Best Low-Risk Opportunities sub-report filters for risk scores below 30. The Best High-Margin Opportunities sub-report filters for ROI above 50%. The Best Repeatable Opportunities sub-report filters for repeatable deals that can generate recurring income. The Best Long-Term Opportunities sub-report filters for strategic opportunities with longer windows but higher compounding potential.'))

story.append(h2('14.2 Portfolio Construction'))
story.append(p('The portfolio construction algorithm allocates available capital across the top-scoring opportunities using a greedy approach with diversification constraints. No more than 40% of capital is allocated to a single opportunity, no more than 60% to a single country corridor, and no more than 70% to a single opportunity type. The algorithm maximizes the expected total profit subject to these constraints, producing a recommended allocation that balances return maximization with risk diversification. The output includes the total recommended allocation, remaining capital, expected profit, blended ROI, and individual opportunity details.'))

# STAGE 13
story.append(h1('15. Stage 13 — Action Engine'))
story.append(p('The action engine converts abstract recommendations into concrete, executable tasks. An opportunity that scores 85/100 but has no clear next action is less valuable than one that scores 70/100 with a detailed execution plan. The action engine bridges the gap between analysis and execution by generating a daily action plan that tells the operator exactly what to do, who to contact, what to ask, and what to prepare for every recommended opportunity.'))

story.append(h2('15.1 Action Plan Components'))
story.append(make_table(
    ['Component', 'Description', 'Example'],
    [
        ['Who to Contact', 'Specific person or role at the counterparty', 'Export Manager at Ankara Steel Industries'],
        ['What to Ask', 'Key questions that confirm or refute assumptions', 'Confirm stock availability for 500 tons D12 rebar'],
        ['Missing Data', 'Information needed before commitment', 'Actual shipping cost quote for TR-IQ land route'],
        ['Documents Needed', 'Contracts, certifications, or permits required', 'ISO 9001 certificate, origin certificate, LC terms'],
        ['Negotiations Required', 'Terms that need discussion', 'Payment method (LC vs TT), delivery timeline, MOQ flexibility'],
        ['Validations Remaining', 'Outstanding verification tasks', 'Confirm buyer is registered with Iraq Ministry of Health'],
        ['Next Actions', 'Ordered list of immediate tasks', '1. Email supplier 2. Call buyer 3. Request freight quote'],
        ['Deadlines', 'Time-critical dates', 'Tender closing: Aug 15, 2026 / Supplier quote valid: 7 days'],
        ['Priority Level', 'Urgency classification', 'CRITICAL / HIGH / MEDIUM / LOW'],
    ],
    [CONTENT_W*0.18, CONTENT_W*0.37, CONTENT_W*0.37]
))

# STAGE 14
story.append(h1('16. Stage 14 — Feedback & Learning'))
story.append(p('The feedback and learning stage closes the intelligence cycle, transforming the platform from a static analysis engine into a self-improving system. Every opportunity that is executed, failed, or missed provides valuable data that can be used to recalibrate scoring weights, refine detection thresholds, and improve the accuracy of profitability and risk models. Without this feedback loop, the platform would gradually drift from reality as market conditions change while its parameters remain static.'))

story.append(h2('16.1 Outcome Tracking'))
story.append(p('The system tracks four categories of outcomes. Executed Opportunities records the actual profit, actual timeline, actual risk encountered, and actual conversion rate for every opportunity that was acted upon. Failed Opportunities records why the opportunity failed (supplier default, buyer withdrawal, logistics failure, regulatory block, payment failure, or fraud), enabling the risk engine to refine its dimension weights. Missed Opportunities records opportunities that were detected but not recommended, along with what actually happened to them, enabling the scoring engine to identify systematic under- or over-scoring. Outcome Variance tracks the difference between predicted and actual values for profit, ROI, risk, and timeline, providing a direct measure of model accuracy.'))

story.append(h2('16.2 Model Retraining'))
story.append(p('The retraining pipeline operates on three timescales. Weekly recalibration adjusts scoring weights and risk dimension weights based on the most recent 90 days of outcome data using a Bayesian updating approach. Monthly feature review examines whether new data sources, signals, or entity attributes should be incorporated into the detection and scoring models. Quarterly architecture review evaluates whether entirely new opportunity types, risk dimensions, or analytical approaches are needed based on accumulated evidence of systematic blind spots. The retraining process is fully automated for weekly recalibration, semi-automated for monthly feature review, and human-supervised for quarterly architecture review.'))

# DATA ARCHITECTURE
story.append(h1('17. Data Architecture & Storage Design'))
story.append(p('The OIP data architecture is designed for a single-operator deployment, balancing analytical power against operational simplicity. The system uses three complementary storage engines: PostgreSQL for relational data (companies, products, opportunities, outcomes), Neo4j for the knowledge graph (entity relationships, path queries, centrality analysis), and Redis for caching (pipeline state, scoring results, API responses). Time-series data (prices, exchange rates, shipping costs) is stored in PostgreSQL with time-partitioned tables for efficient range queries.'))

story.append(h2('17.1 Database Schema Overview'))
story.append(p('The PostgreSQL schema contains ten core tables and two materialized views. The companies table stores unified company entities with verification status and reliability scores. The products table stores standardized product entities with HS code links and specification data. The opportunities table is the central table that stores detected opportunities through all pipeline stages, from initial detection to final outcome. The profitability_results, risk_assessments, and opportunity_scores tables store the outputs of Stages 8-10 respectively. The daily_briefings table stores generated briefing reports. The opportunity_outcomes table tracks actual results. The signals table stores detected market signals. Two materialized views provide common analytical queries: opportunity_summary aggregates scoring and profitability data for dashboard rendering, and outcome_analysis aggregates feedback data for model retraining.'))

# AI AGENT FRAMEWORK
story.append(h1('18. AI Agent Framework'))
story.append(p('The AI agent framework orchestrates all LLM-powered tasks across the pipeline, ensuring consistent behavior, cost management, and graceful fallback when API services are unavailable. The framework is built on three principles: every LLM call must have a rule-based fallback; no single LLM provider is a single point of failure; and token usage is tracked and optimized at the agent level.'))

story.append(h2('18.1 Agent Architecture'))
story.append(p('Each AI agent follows a four-layer architecture. The Deterministic Layer contains rule-based logic that handles the common case without any LLM call, providing instant results and zero cost. The LLM Layer handles ambiguous cases that require reasoning, using Claude Sonnet for deep analysis tasks (opportunity debate, entity resolution) and GPT-4 for classification tasks (spam detection, sentiment analysis). The Validation Layer checks LLM outputs against known constraints (no negative prices, no impossible shipping routes) and retries if constraints are violated. The Logging Layer records all inputs, outputs, token counts, and latency for each agent invocation, enabling cost analysis and quality monitoring.'))

story.append(h2('18.2 Cost Management'))
story.append(p('The platform targets a monthly LLM cost of under $200 by implementing three cost-control strategies. First, caching ensures that identical or near-identical queries reuse previous LLM responses stored in Redis with a 24-hour TTL. Second, model routing directs simple classification tasks to smaller, cheaper models while reserving expensive frontier models for complex reasoning. Third, budget enforcement sets daily and monthly token limits per agent, with automatic fallback to rule-based logic when limits are approached. The system monitors cost per opportunity detected and adjusts collection and analysis intensity to maintain a target cost-efficiency ratio.'))

# DEPLOYMENT
story.append(h1('19. Deployment & Operations'))
story.append(p('The OIP is designed for deployment on a single VPS or local server, reflecting its personal-use, single-operator design philosophy. The minimum deployment requires 4 CPU cores, 16GB RAM, 200GB SSD, and a stable internet connection. The recommended deployment doubles these specifications to support concurrent collection and analysis without pipeline bottlenecks. The system runs as a set of systemd services managed by a central orchestrator process that monitors pipeline health and restarts failed components automatically.'))

story.append(h2('19.1 Scheduling & Monitoring'))
story.append(p('The pipeline runs on a continuous cycle managed by APScheduler. High-frequency collection stages run every 1-4 hours, analysis stages run after each collection cycle completes, and the daily briefing is generated at 07:00 Baghdad time. The monitoring system tracks pipeline health through three mechanisms: process heartbeat checks every 60 seconds, data freshness alerts that trigger when any source has not been updated within its expected interval, and anomaly alerts that trigger when the number of detected opportunities deviates more than 50% from the rolling seven-day average, indicating either a data collection failure or a significant market shift.'))

story.append(h2('19.2 Error Handling & Resilience'))
story.append(p('The platform implements a comprehensive error handling strategy across four levels. Collector-level errors (network timeouts, API rate limits, authentication failures) are handled by automatic retry with exponential backoff and circuit-breaker patterns that prevent cascading failures. Pipeline-level errors (database connection losses, queue saturation) trigger automatic failover to cached data and deferred processing. Agent-level errors (LLM API timeouts, malformed responses) fall back to rule-based logic without interrupting the pipeline. System-level errors (disk full, memory exhaustion) trigger alerts and graceful degradation that preserves the most critical pipeline functions while non-critical stages are suspended.'))

# ════════════════════════════════════════════════════════════════════════
# BUILD
# ════════════════════════════════════════════════════════════════════════
doc.multiBuild(story)
print('PDF generated successfully!')
