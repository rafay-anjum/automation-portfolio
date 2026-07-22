"""
Article Propositional Logic Engine
===================================
Reads the 120 PSX company articles, converts each into 5 boolean propositions,
computes a majority-vote BOOLEAN_OUTPUT per article, then aggregates per company
to derive ARTICLE_SENTIMENT_SCORE (0-100) and ARTICLE_RECOMMENDATION.

Propositions evaluated for every article
-----------------------------------------
P1  PROFIT_POSITIVE    : Primary signal is a profit / earnings INCREASE
P2  REVENUE_GROWTH     : Revenue / business activity is growing or positive
P3  STRATEGIC_EXPAND   : Company is making positive strategic investments /
                         expansions / acquisitions / new-market entries
P4  OPERATIONS_STABLE  : Operations are running normally (no unplanned halts /
                         shutdowns / regulatory sanctions)
P5  MARKET_POSITION    : Company's market standing, brand, or competitive
                         advantage is being maintained or improved

BOOLEAN_OUTPUT = True  if  (P1 + P2 + P3 + P4 + P5) >= 3  (majority ≥ 3/5)
               = False otherwise

Company-level:
  ARTICLE_SENTIMENT_SCORE  = (true_count / total_articles) × 100   [0–100]
  ARTICLE_RECOMMENDATION   = "RECOMMENDED"     if true_count > false_count
                           = "NOT_RECOMMENDED" otherwise
"""

import csv
import os

# ─── Article propositional data ───────────────────────────────────────────────
# Each tuple: (company_symbol, article_num, title, source, date,
#              P1, P2, P3, P4, P5, reasoning)
#   P1-P5 are bool values derived from article content.

ARTICLE_DATA = [
    # ── INDU – Indus Motor Company ─────────────────────────────────────────
    ("INDU", 1,
     "Indus Motors Company Limited – BR Research",
     "Business Recorder", "2024",
     True,  True,  False, True,  True,
     "FY24 PAT Rs15.07bn confirms profit growth; diversified income from deposits adds to revenue; "
     "no expansion announcement; operations running; strong market cap ($587mn) confirms position."),

    ("INDU", 2,
     "Indus Motor to invest another Rs1.1bn 'for additional localization'",
     "Business Recorder", "2024",
     True,  True,  True,  True,  True,
     "Localisation investment implies cost-savings & margin uplift (P1/P2 positive); board-approved "
     "capex is clear expansion (P3); plant operating normally (P4); strategic market-maker status (P5)."),

    ("INDU", 3,
     "Indus Motor to invest another Rs1bn for 'localisation of parts'",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "Continuation of localisation capex series – each tranche improves margins (P1/P2); explicit "
     "board-approved expansion (P3); operations stable (P4); reinforces INDU as policy-compliant leader (P5)."),

    ("INDU", 4,
     "Indus Motor temporarily halts production citing material shortage",
     "Business Recorder", "2024",
     False, False, False, False, False,
     "Production halt → no profit generation (P1 F); no revenue accrual during shutdown (P2 F); "
     "no expansion during crisis (P3 F); operations NOT stable – halted (P4 F); "
     "supply-chain failure signals market weakness (P5 F)."),

    ("INDU", 5,
     "Indus Motor Company to invest Rs3bn 'for additional localization' of parts, components",
     "Business Recorder", "2024",
     True,  True,  True,  True,  True,
     "Rs3bn localisation capex – largest in series – clearly signals profit/margin improvement (P1); "
     "revenue trajectory positive (P2); major strategic expansion (P3); no operational disruption (P4); "
     "compliance with auto-dev policy strengthens market position (P5)."),

    ("INDU", 6,
     "Top 5 automobile assemblers at Pakistan Stock Exchange as of July 2025",
     "Business Recorder", "July 2025",
     True,  True,  False, True,  True,
     "Inclusion in top-5 list with $587mn market cap reflects strong profitability (P1) and revenue "
     "base (P2); no new expansion reported (P3 F); operations are stable (P4); "
     "competitive position confirmed as top-5 (P5)."),

    ("INDU", 7,
     "Indus Motor profit after tax jumps 28% in 1HFY26",
     "Business Recorder", "2026",
     True,  True,  False, True,  True,
     "28% YoY PAT increase to Rs12.7bn is direct profit evidence (P1); higher volumes & ASP confirm "
     "revenue growth (P2); no expansion announced (P3 F); plant running, results reported (P4); "
     "sustained outperformance maintains top-tier market position (P5)."),

    ("INDU", 8,
     "Indus Motor again temporarily shuts production citing low inventory",
     "Business Recorder", "2024",
     False, False, False, False, False,
     "Second consecutive shutdown – no profit accrual (P1 F); zero revenue from idle plant (P2 F); "
     "no strategic expansion during crisis (P3 F); operations explicitly NOT stable (P4 F); "
     "repeated disruptions damage brand/market credibility (P5 F)."),

    ("INDU", 9,
     "Indus Motor's profit jumps 179% to Rs4.9bn in 2QFY25",
     "Business Recorder", "2025",
     True,  True,  False, True,  True,
     "179% PAT jump to Rs4.87bn – unambiguous profit positive (P1); revenue surge (P2); "
     "no new expansion (P3 F); full operations, results filed (P4); "
     "outsized earnings growth reinforces market leadership (P5)."),

    ("INDU", 10,
     "From local roads to international highways: Indus Motor exports 'Make in Pakistan' Toyota vehicles",
     "Dawn", "2025",
     True,  True,  True,  True,  True,
     "Export revenue → profit diversification (P1); new export revenue stream (P2); "
     "entering international markets is clear strategic expansion (P3); "
     "plant operational – producing export-quality units (P4); "
     "export status elevates brand from domestic to global player (P5)."),

    ("INDU", 11,
     "Indus Motor Company raises prices of Yaris facelift",
     "Dawn", "2024",
     True,  True,  False, True,  True,
     "Higher ASP directly improves per-unit profitability (P1); revenue per vehicle rises (P2); "
     "no new market expansion (P3 F); production running – model actively sold (P4); "
     "pricing power demonstrates strong consumer demand and brand strength (P5)."),

    ("INDU", 12,
     "Indus Motor Company begins export of vehicles",
     "Dawn", "2025",
     True,  True,  True,  True,  True,
     "Export revenues improve profit mix (P1); direct new revenue stream (P2); "
     "entering export markets = strategic expansion (P3); plant at full capacity for export (P4); "
     "first-mover in vehicle exports elevates PSX stature (P5)."),

    ("INDU", 13,
     "Indus Motor Company gears up for vehicles and labour exports",
     "Dawn", "2024",
     True,  True,  True,  True,  True,
     "Export pipeline implies future profit uplift (P1); diversified revenue sources (P2); "
     "concrete expansion into export and skilled-labour markets (P3); "
     "preparation requires stable ongoing operations (P4); "
     "export-readiness positions INDU as national champion (P5)."),

    ("INDU", 14,
     "Indus Motor Company temporarily shuts operations",
     "Dawn", "2025",
     False, False, False, False, False,
     "Production halt → no profitability during shutdown (P1 F); zero revenue (P2 F); "
     "no expansion during operational crisis (P3 F); explicit operational failure (P4 F); "
     "recurring halt pattern damages competitive reputation (P5 F)."),

    ("INDU", 15,
     "Indus Motor unveils Rs1.1bn localisation plan",
     "Dawn", "2025",
     True,  True,  True,  True,  True,
     "Localisation reduces import costs → direct margin improvement (P1); "
     "supports revenue growth via competitive pricing (P2); board-approved capex = expansion (P3); "
     "operational capacity intact to execute plan (P4); "
     "policy-compliant investment strengthens sector leadership (P5)."),

    # ── ABL – Allied Bank Limited ──────────────────────────────────────────
    ("ABL", 16,
     "Allied Bank posts Rs44.4bn profit in 2024",
     "Business Recorder", "2025",
     True,  True,  False, True,  True,
     "Rs44.4bn PAT (+7% YoY) – direct profit positive (P1); NII Rs115.4bn + fee Rs16.2bn = revenue "
     "growth (P2); no expansion news (P3 F); bank operational, results filed (P4); "
     "consistent profitability maintains top-bank position (P5)."),

    ("ABL", 17,
     "Allied Bank's profit jumps 25% in 2QCY24",
     "Business Recorder", "2024",
     True,  True,  False, True,  True,
     "25% YoY quarterly profit jump confirms upward trajectory (P1); NII and fee income both growing "
     "(P2); no expansion events (P3 F); operations running, quarterly results filed (P4); "
     "sustained outperformance maintains tier-1 banking status (P5)."),

    ("ABL", 18,
     "Allied Bank: Earnings fall – BR Research",
     "Business Recorder", "2025",
     False, False, False, True,  False,
     "Earnings decline as interest rates fall → profit negative (P1 F); NIM compression = revenue "
     "pressure (P2 F); no expansion (P3 F); bank operational (P4 T); "
     "declining margins weaken competitive positioning vs peers (P5 F)."),

    ("ABL", 19,
     "ABL strengthens position via risk management, strategic capital allocation and diversification",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "Assets cross Rs3 trillion (+20%), underpinned by profitability (P1); "
     "diversified income streams = broad revenue growth (P2); "
     "exchange company + digital expansion = clear strategic growth (P3); "
     "fully operational across all channels (P4); "
     "Rs3tn asset milestone sets new competitive benchmark (P5)."),

    ("ABL", 20,
     "Bank AL Habib, Allied Bank receive central bank's nod to commence Exchange Company operations",
     "Business Recorder", "2024",
     True,  True,  True,  True,  True,
     "Forex business approval opens new fee income → profit uplift (P1); "
     "new remittance revenue stream (P2); entering FX market = explicit strategic expansion (P3); "
     "SBP approval confirms regulatory compliance (P4); "
     "exchange company licence enhances product breadth vs peers (P5)."),

    ("ABL", 21,
     "ABL reports strong growth in assets, profitability",
     "Business Recorder", "2025",
     True,  True,  False, True,  True,
     "Record profitability confirmed (P1); asset and deposit growth = revenue expansion (P2); "
     "no new expansion event (P3 F); bank fully operational (P4); "
     "NPL recovery + digital growth improve competitive standing (P5)."),

    ("ABL", 22,
     "Top 10 commercial banks at Pakistan Stock Exchange as of September 2025",
     "Business Recorder", "September 2025",
     True,  True,  False, True,  True,
     "Top-10 ranking reflects profit strength (P1) and revenue scale (P2); "
     "no expansion specifically reported (P3 F); operations stable (P4); "
     "official top-10 status confirms premium market position (P5)."),

    ("ABL", 23,
     "Allied Bank: ADR slips to new lows – BR Research",
     "Business Recorder", "2025",
     False, False, False, True,  False,
     "Low ADR signals over-reliance on government securities, limiting lending-driven profit (P1 F); "
     "private sector credit revenue declining (P2 F); no expansion (P3 F); bank operational (P4 T); "
     "ADR at lows signals reduced lending competitiveness (P5 F)."),

    ("ABL", 24,
     "Moody's upgrades ratings of 5 Pakistani banks including Allied Bank",
     "Dawn", "2025",
     True,  True,  False, True,  True,
     "Rating upgrade typically lowers cost of funds → profit improvement (P1); "
     "cheaper borrowing enables revenue expansion (P2); no expansion news (P3 F); "
     "bank operationally stable (P4); Moody's upgrade is strongest market-position signal (P5)."),

    ("ABL", 25,
     "Four Pakistani banks in S&P's Asia-Pacific top 10 list",
     "Dawn", "2025",
     True,  True,  False, True,  True,
     "S&P recognition implies strong capital adequacy and profitability (P1); "
     "international recognition validates revenue/earnings quality (P2); "
     "no expansion (P3 F); operations stable (P4); "
     "Asia-Pacific top-10 is highest international market position indicator (P5)."),

    ("ABL", 26,
     "Allied Bank promotes warehouse facility as a financing solution to support agricultural businesses",
     "Dawn", "2025",
     True,  True,  True,  True,  True,
     "New product generates fee income → profit uplift (P1); "
     "warehouse-receipt financing opens new revenue stream (P2); "
     "agricultural finance product = strategic market expansion (P3); "
     "product launched = operationally stable (P4); "
     "financial inclusion product enhances brand equity (P5)."),

    # ── HBL – Habib Bank Limited ───────────────────────────────────────────
    ("HBL", 27,
     "HBL 9M 2024 PBT rises to record Rs85.9bn",
     "Business Recorder", "2024",
     True,  True,  False, True,  True,
     "Record 9M PBT of Rs85.9bn (+3% YoY) – unambiguous profit positive (P1); "
     "NII and fee income both growing (P2); no expansion (P3 F); "
     "bank operational, interim results filed (P4); record PBT cements top-bank status (P5)."),

    ("HBL", 28,
     "HBL to inject up to Rs6bn equity in its microfinance bank",
     "Business Recorder", "2024",
     True,  True,  True,  True,  True,
     "Equity injection in subsidiary → group-level profit expansion (P1); "
     "microfinance revenue will grow (P2); subsidiary expansion = strategic growth (P3); "
     "board approval confirms stable governance (P4); "
     "microfinance leadership builds unassailable diversification (P5)."),

    ("HBL", 29,
     "SBP clears Nassir Salim's appointment as HBL President & CEO",
     "Business Recorder", "2024",
     True,  True,  False, True,  True,
     "Leadership clarity removes uncertainty → positive for profitability (P1); "
     "strategic continuity supports revenue plans (P2); no expansion event (P3 F); "
     "regulatory approval = stable governance (P4); "
     "SBP-approved CEO strengthens institutional credibility (P5)."),

    ("HBL", 30,
     "Nassir Salim to continue as HBL President & CEO",
     "Business Recorder", "2026",
     True,  True,  False, True,  True,
     "Leadership continuity removes succession risk → profit stability (P1); "
     "strategic roadmap stays on track → revenue targets maintained (P2); "
     "no new expansion (P3 F); fully operational, re-appointment demonstrates stability (P4); "
     "two-year term renewal signals board confidence in positioning (P5)."),

    ("HBL", 31,
     "HBL extends title sponsorship of Pakistan Super League for two more seasons",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "PSL sponsorship drives brand-linked deposit inflows → revenue/profit positive (P1/P2); "
     "extending a decade-long partnership = strategic brand expansion (P3); "
     "sponsorship deal signed = operations stable (P4); "
     "national PSL title = unmatched brand visibility vs all banking peers (P5)."),

    ("HBL", 32,
     "PSX takes HBL on board as market maker for debt securities",
     "Business Recorder", "2024",
     True,  True,  True,  True,  True,
     "Market-making generates spread income → direct profit benefit (P1); "
     "new fixed-income revenue line (P2); entering PSX debt market = strategic expansion (P3); "
     "new licence granted = operationally cleared (P4); "
     "PSX designation positions HBL as systemic fixed-income anchor (P5)."),

    ("HBL", 33,
     "HBL declares consolidated H1 2025 profit after tax up 19% to Rs34.4bn",
     "Business Recorder", "2025",
     True,  True,  False, True,  True,
     "19% YoY PAT to Rs34.4bn – direct profit positive (P1); PBT +30% drives revenue (P2); "
     "no expansion (P3 F); interim results filed, bank operational (P4); "
     "19% PAT growth in declining-rate environment demonstrates market strength (P5)."),

    ("HBL", 34,
     "HBL to inject Rs6bn in subsidiary",
     "Dawn", "2024",
     True,  True,  True,  True,  True,
     "Subsidiary capital injection → group-level earnings expansion (P1); "
     "microfinance revenue scales up (P2); explicit equity expansion (P3); "
     "board has capacity to allocate capital = stable (P4); "
     "microfinance leadership differentiates HBL in financial-inclusion space (P5)."),

    ("HBL", 35,
     "HBL chief tapped for incoming finance team",
     "Dawn", "2024",
     True,  True,  False, True,  True,
     "Government recognition of CEO implies macro-level policy influence → positive for profitability "
     "(P1); institutional access signals future revenue advantages (P2); "
     "no direct expansion (P3 F); bank running smoothly (P4); "
     "CEO's national-level stature elevates HBL's market credibility (P5)."),

    ("HBL", 36,
     "HBL earnings jump – consolidating digital leadership",
     "Dawn", "2024",
     True,  True,  False, True,  True,
     "Sharp earnings jump confirmed (P1); NII + digital fees drive revenue growth (P2); "
     "no expansion event (P3 F); operations fully stable – results filed (P4); "
     "digital leadership gap over competitors continues to widen (P5)."),

    # ── DGKC – D.G. Khan Cement Company ───────────────────────────────────
    ("DGKC", 37,
     "DG Khan Cement to build Pakistan's largest single clinker production line",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "11,000 tpd clinker addition → future volume/profit uplift (P1); "
     "capacity expansion directly grows revenue base (P2); "
     "LC established for Pakistan's largest single line = major strategic expansion (P3); "
     "existing plant operational while expansion under construction (P4); "
     "largest-in-Pakistan capacity claim anchors market leadership (P5)."),

    ("DGKC", 38,
     "Top 10 cement companies at Pakistan Stock Exchange as of August 2025",
     "Business Recorder", "August 2025",
     True,  True,  False, True,  True,
     "Top-10 status implies strong profitability (P1) and revenue scale (P2); "
     "no new expansion (P3 F); plant operational (P4); "
     "official market-ranking confirms competitive standing (P5)."),

    ("DGKC", 39,
     "Pakistan's DG Khan Cement to establish subsidiary in US",
     "Business Recorder", "2024",
     True,  True,  True,  True,  True,
     "US export revenue is incremental profit (P1); new international sales channel (P2); "
     "US subsidiary establishment = explicit strategic geographic expansion (P3); "
     "board approved, operations stable (P4); "
     "US market entry elevates DGKC from domestic to international cement player (P5)."),

    ("DGKC", 40,
     "DGKC's long game? – BR Research",
     "Business Recorder", "2024",
     False, False, True,  True,  True,
     "Near-term earnings pressured (P1 F); near-term revenue headwinds (P2 F); "
     "long-game capex plans reflect forward-looking strategic expansion (P3 T); "
     "plant operational amid sector headwinds (P4 T); "
     "strategic clarity vs competitors shows long-term market vision (P5 T)."),

    ("DGKC", 41,
     "DG Khan Cement's profit plunges 35% in 2QFY24",
     "Business Recorder", "2024",
     False, False, False, True,  False,
     "35% PAT decline to Rs515.5mn – unambiguous profit negative (P1 F); "
     "margins compressed by energy and finance costs (P2 F); no expansion (P3 F); "
     "plant operational – results filed (P4 T); "
     "deep earnings decline relative to peers signals weakened position (P5 F)."),

    ("DGKC", 42,
     "DG Khan Cement successfully installs 7MW solar power plant",
     "Business Recorder", "2024",
     True,  True,  True,  True,  True,
     "Solar reduces energy cost per tonne → directly improves profit (P1); "
     "lower input cost enhances revenue quality (P2); "
     "7MW renewable installation = strategic cost-reduction expansion (P3); "
     "commissioning = operations stable (P4); "
     "renewable leadership differentiates DGKC in energy-constrained cement sector (P5)."),

    ("DGKC", 43,
     "BR Research: Cement – Crowding at the top",
     "Business Recorder", "2025",
     False, False, False, True,  False,
     "Overcapacity/price-war dynamics compress margins (P1 F); volume growth stalling (P2 F); "
     "no expansion signalled (P3 F); plants operational (P4 T); "
     "competitive crowding at the top threatens DGKC's pricing power (P5 F)."),

    ("DGKC", 44,
     "DGKC: Slow but steady? – BR Research",
     "Business Recorder", "2024",
     False, True,  True,  True,  False,
     "Profits still under pressure (P1 F); gradual revenue recovery anticipated (P2 T); "
     "cost-optimisation and capex are strategic (P3 T); plant operational (P4 T); "
     "sector-wide weakness limits near-term competitive differentiation (P5 F)."),

    ("DGKC", 45,
     "DG Khan Cement profit rises",
     "Dawn", "2024",
     True,  True,  False, True,  True,
     "Profit uptick confirmed (P1); volume recovery drives revenue (P2); "
     "no new expansion (P3 F); plant running (P4); "
     "profit recovery strengthens relative competitive position (P5)."),

    ("DGKC", 46,
     "16 cement factories to generate Rs600bn investment: minister",
     "Dawn", "2024",
     True,  True,  True,  True,  True,
     "Industry capex of Rs600bn implies long-term demand/profit growth for DGKC (P1); "
     "expanded capacity = expanded revenue base (P2); "
     "participation in national investment wave = strategic expansion (P3); "
     "DGKC plant operational amid the expansion cycle (P4); "
     "being part of a government-endorsed investment round validates market position (P5)."),

    # ── EFERT – Engro Fertilizers Limited ─────────────────────────────────
    ("EFERT", 47,
     "Engro Fertilizer posts Rs28.3bn profit in 2024",
     "Business Recorder", "2025",
     True,  True,  False, True,  True,
     "Rs28.26bn PAT (+8% YoY) – direct profit positive (P1); revenue quality sustained (P2); "
     "no expansion announcement (P3 F); plant fully operational – results filed (P4); "
     "sector-leading PAT at $1,028mn market cap confirms dominance (P5)."),

    ("EFERT", 48,
     "Top 3 fertiliser companies at Pakistan Stock Exchange as of September 2025",
     "Business Recorder", "September 2025",
     True,  True,  False, True,  True,
     "Top-3 ranking at $1,028mn market cap reflects profit strength (P1) and revenue scale (P2); "
     "no expansion (P3 F); operations stable (P4); "
     "confirmed sector leader status (P5)."),

    ("EFERT", 49,
     "Engro Fertilizers' earnings stand at Rs8.6bn in 3QCY24, down 11% YoY",
     "Business Recorder", "2024",
     False, False, False, True,  False,
     "Earnings down 11% YoY (P1 F); urea offtake lower → revenue pressure (P2 F); "
     "no expansion (P3 F); plant operational – results filed (P4 T); "
     "11% earnings decline vs peers weakens relative competitive position (P5 F)."),

    ("EFERT", 50,
     "Engro Fertilizers' earnings stand at Rs1.6bn in 2QCY24, up 57% YoY",
     "Business Recorder", "2024",
     True,  True,  False, True,  True,
     "57% YoY earnings jump – strong profit recovery (P1); volume and price improvement "
     "drive revenue (P2); no expansion (P3 F); plant running at capacity (P4); "
     "57% recovery outpaces sector peers (P5)."),

    ("EFERT", 51,
     "Ali Rathore set to take charge as CEO Engro Fertilizers Limited",
     "Business Recorder", "2024",
     True,  True,  True,  True,  True,
     "New CEO typically brings fresh cost-efficiency drives → profit positive (P1); "
     "leadership transition with growth mandate → revenue targets set (P2); "
     "new CEO charter includes capacity/efficiency expansion (P3); "
     "orderly succession confirms organisational stability (P4); "
     "within-group CEO appointment signals confident long-term positioning (P5)."),

    ("EFERT", 52,
     "Engro Fertilizers resumes operations of EnVen plant",
     "Business Recorder", "2025",
     True,  True,  False, True,  True,
     "Plant restart → full production restores profit run-rate (P1); "
     "urea output fully resumed = revenue back on track (P2); no expansion (P3 F); "
     "EnVen operational again – explicit operations stable (P4); "
     "full-capacity resumption restores competitive supply position (P5)."),

    ("EFERT", 53,
     "Engro Fertilizers shuts down EnVen plant for unscheduled maintenance",
     "Business Recorder", "2025",
     False, False, False, False, False,
     "Unplanned shutdown → profit loss during downtime (P1 F); urea output curtailed → "
     "revenue foregone (P2 F); no strategic expansion (P3 F); "
     "operations UNSTABLE – unscheduled halt (P4 F); "
     "production disruption allows competitors to capture market share (P5 F)."),

    ("EFERT", 54,
     "Engro Fertilizers profit plunges 63% to Rs2.9bn in Jan-Mar 2025",
     "Business Recorder", "2025",
     False, False, False, True,  False,
     "63% PAT crash to Rs2.9bn – severe profit negative (P1 F); volume and revenue collapse (P2 F); "
     "no expansion (P3 F); plant operational after EnVen restart (P4 T); "
     "dramatic underperformance vs prior year severely weakens relative position (P5 F)."),

    ("EFERT", 55,
     "Urea makers plan $300m investment to ensure gas",
     "Dawn", "2024",
     True,  True,  True,  True,  True,
     "$300m gas-field investment secures production inputs → long-term profit certainty (P1); "
     "gas security enables sustained urea revenue (P2); "
     "joining industry consortium for energy = strategic resource expansion (P3); "
     "investment in gas supply = stable long-term operations (P4); "
     "self-sufficient gas supply creates durable competitive advantage (P5)."),

    ("EFERT", 56,
     "CCP issues notices to urea makers including Engro Fertilizers",
     "Dawn", "2024",
     False, False, False, True,  False,
     "Regulatory notice signals potential penalties → profit risk (P1 F); "
     "price-fixing inquiry may force urea price reductions → revenue risk (P2 F); "
     "no expansion (P3 F); plant operational (P4 T); "
     "competition-law exposure damages corporate governance reputation (P5 F)."),

    ("EFERT", 57,
     "Urea sales hit three-year low amid high prices and weak farm incomes",
     "Dawn", "2024",
     False, False, False, True,  False,
     "Low sales volumes compress profitability (P1 F); three-year revenue low (P2 F); "
     "no expansion (P3 F); plant operational (P4 T); "
     "volume at three-year low signals serious demand-side weakness (P5 F)."),

    # ── OGDC – Oil & Gas Development Company ──────────────────────────────
    ("OGDC", 58,
     "OGDCL enhances oil and gas production",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "Higher output from Pasakhi-7 and Kunnar West = profit positive (P1); "
     "incremental barrels = direct revenue (P2); "
     "well-enhancement and new production = strategic operational expansion (P3); "
     "wells operational, production commenced (P4); "
     "production growth maintains OGDCL's E&P market leadership (P5)."),

    ("OGDC", 59,
     "Oil and Gas Development Company Limited – performance and outlook – BR Research",
     "Business Recorder", "2025",
     False, False, True,  True,  True,
     "9MFY25 earnings down 24% YoY – near-term profit negative (P1 F); "
     "net sales down 11% (P2 F); record highest-ever dividend (Rs15.05/share) = "
     "strategic capital return to shareholders (P3 T); "
     "fields operational, dividend paid (P4 T); "
     "highest-ever dividend demonstrates long-term financial strength (P5 T)."),

    ("OGDC", 60,
     "OGDC revitalises oil & gas well in KPK",
     "Business Recorder", "2024",
     True,  True,  True,  True,  True,
     "Revitalised well adds incremental oil/gas → profit improvement (P1); "
     "new production = direct revenue (P2); workover = strategic field development (P3); "
     "well operational after workover (P4); "
     "technical well revival demonstrates operational excellence (P5)."),

    ("OGDC", 61,
     "OGDCL begins oil & gas production from Hyderabad",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "New production from Hyderabad adds profit (P1); new field revenue (P2); "
     "new production start = strategic expansion (P3); "
     "well operational – production commenced (P4); "
     "portfolio diversification across Sindh basins (P5)."),

    ("OGDC", 62,
     "OGDC: Softer quarter, stronger signals – BR Research",
     "Business Recorder", "2025",
     False, False, True,  True,  True,
     "Softer quarterly earnings (P1 F); near-term sales dip (P2 F); "
     "discovery pipeline and dividend policy = strong strategic signals (P3 T); "
     "fields operational (P4 T); "
     "long-term discovery momentum outweighs short-term softness (P5 T)."),

    ("OGDC", 63,
     "OGDCL begins oil & gas production from Sindh",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "Sindh production adds to profit (P1); new revenue stream (P2); "
     "new field production start = expansion (P3); well operational (P4); "
     "Lower Indus Basin diversification strengthens reserve base (P5)."),

    ("OGDC", 64,
     "OGDCL discovers oil & gas reserves in Khyber Pakhtunkhwa",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "Baragzai X-01: 3,100 BOPD + 8.15 MMscfd = major reserve value addition (P1/P2); "
     "new commercial discovery = strategic reserve expansion (P3); "
     "well drilled and flowing (P4); "
     "Nashpa Block discovery cements OGDCL as Pakistan's best E&P explorer (P5)."),

    ("OGDC", 65,
     "OGDCL makes significant oil, gas discovery in Sindh's Sanghar district",
     "Dawn", "2026",
     True,  True,  True,  True,  True,
     "Bobi Deep-1: 2,000 BOPD and 1.1MMscfd – high-value profit addition (P1/P2); "
     "Sanghar district discovery = geographic expansion of reserve base (P3); "
     "well drilled and production tested (P4); "
     "consecutive Sindh discoveries build formidable E&P portfolio (P5)."),

    ("OGDC", 66,
     "Pakistan's OGDCL ramps up unconventional gas plans",
     "Dawn", "2025",
     True,  True,  True,  True,  True,
     "Tight/shale gas plans unlock future revenue and profit (P1/P2); "
     "study-area tripling to 4,500km² = major strategic resource expansion (P3); "
     "technical programmes ongoing (P4); "
     "unconventional gas plan positions OGDCL as pioneer of Pakistan's energy transition (P5)."),

    ("OGDC", 67,
     "OGDCL signs MoU with Chinese firm for gas development",
     "Dawn", "2024",
     True,  True,  True,  True,  True,
     "Partnership brings capital and technology → accelerates profit generation (P1); "
     "joint development increases gas revenue (P2); "
     "Chinese JV = international strategic partnership (P3); "
     "MoU signed, programme underway (P4); "
     "China JV gives OGDCL access to world-class E&P technology (P5)."),

    ("OGDC", 68,
     "OGDCL to begin output in ADNOC's block by 2027",
     "Dawn", "2025",
     True,  True,  True,  True,  True,
     "ADNOC block production → hard currency export revenue → profit boost (P1/P2); "
     "entering Abu Dhabi = international expansion (P3); "
     "block awarded, development schedule confirmed (P4); "
     "operating alongside ADNOC elevates OGDCL's global stature (P5)."),

    ("OGDC", 69,
     "OGDCL makes another discovery in Kohat",
     "Dawn", "2025",
     True,  True,  True,  True,  True,
     "Additional Kohat discovery adds proven reserves → long-term profit (P1/P2); "
     "second consecutive Kohat find = systematic basin expansion (P3); "
     "well drilled and discovered (P4); "
     "Kohat as a repeatable discovery frontier strengthens reserve-replacement narrative (P5)."),

    # ── PSO – Pakistan State Oil ───────────────────────────────────────────
    ("PSO", 70,
     "PSO's profit doubles, clocks in at Rs19.6bn in FY24",
     "Business Recorder", "2024",
     True,  True,  False, True,  True,
     "PAT doubles to Rs19.65bn – unambiguous profit positive (P1); "
     "higher volumes + inventory gains = strong revenue (P2); no expansion (P3 F); "
     "OMC operations fully running (P4); dominant OMC with Rs19.65bn PAT (P5)."),

    ("PSO", 71,
     "PSO earns Rs15.9bn profit after tax in FY23-24",
     "Business Recorder", "2024",
     True,  True,  False, True,  True,
     "Rs15.9bn PAT in the fiscal year = profitable performance (P1); "
     "fuel volumes and product margins drive revenue (P2); no expansion (P3 F); "
     "operations running across 3,500+ outlets (P4); "
     "Rs15.9bn PAT maintains top-OMC profitability (P5)."),

    ("PSO", 72,
     "PSO profit declines 42% to Rs10.67bn in 9 months of FY25",
     "Business Recorder", "2025",
     False, False, False, True,  False,
     "42% PAT decline – clear profit negative (P1 F); volumes and margins compressed (P2 F); "
     "no expansion (P3 F); OMC operations running (P4 T); "
     "42% decline relative to peers signals competitive weakening (P5 F)."),

    ("PSO", 73,
     "Pakistan State Oil – BR Research",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "Strong profitability across the cycle confirmed (P1); "
     "LNG + renewables + fintech diversification = multi-stream revenue (P2); "
     "NBFC + renewable energy = clear strategic expansion (P3); "
     "3,649 outlets operational (P4); "
     "diversification beyond fuel maintains OMC leadership (P5)."),

    ("PSO", 74,
     "Pakistan State Oil: performance and outlook – BR Research",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "1QFY26 profits more than double YoY (P1); inventory gains + lower finance costs (P2); "
     "circular debt recovery = strategic financial restructuring (P3); "
     "all outlets and terminals operational (P4); "
     "profit doubling resets investor confidence in market leader (P5)."),

    ("PSO", 75,
     "PSO stays strong in tough market – BR Research",
     "Business Recorder", "2025",
     True,  True,  False, True,  True,
     "Market-share retention despite competition = profit maintained (P1); "
     "infrastructure scale sustains revenue (P2); no expansion (P3 F); "
     "operations stable across all terminals (P4); "
     "market-leader resilience confirmed (P5)."),

    ("PSO", 76,
     "Ogra, PSO come under fire for poor monitoring of oil stocks",
     "Dawn", "2025",
     False, False, False, False, False,
     "Regulatory scrutiny may impose compliance costs → profit risk (P1 F); "
     "monitoring failure signals supply-chain inefficiency (P2 F); no expansion (P3 F); "
     "operations flagged as inadequately monitored (P4 F); "
     "regulatory criticism erodes PSO's public-sector credibility (P5 F)."),

    ("PSO", 77,
     "Pakistan State Oil earns Rs20.9bn",
     "Dawn", "2025",
     True,  True,  False, True,  True,
     "Rs20.9bn full-year PAT = strong annual profit (P1); "
     "fuel volumes and margins underpin revenue (P2); no expansion (P3 F); "
     "company fully operational, results published (P4); "
     "PAT of Rs20.9bn maintains PSO's dominance among OMCs (P5)."),

    ("PSO", 78,
     "PSO proposes swapping debt for stake in public sector companies",
     "Dawn", "2024",
     True,  True,  True,  True,  True,
     "Debt-to-equity swap reduces finance costs → profit uplift (P1); "
     "equity stakes in power sector generate investment income (P2); "
     "entering energy-sector equity = strategic portfolio expansion (P3); "
     "board has capacity to propose creative restructuring (P4); "
     "proactive circular-debt solution positions PSO as financial innovator (P5)."),

    ("PSO", 79,
     "Effective Oct 16: Substantial increase in fuel prices likely",
     "Business Recorder", "2024",
     False, False, False, True,  False,
     "Price hike reduces volumes → short-term revenue/profit pressure on OMC (P1 F/P2 F); "
     "no expansion (P3 F); operations continuing (P4 T); "
     "higher retail prices may accelerate switching to EVs/alternatives (P5 F)."),

    # ── ABOT – Abbott Laboratories Pakistan ───────────────────────────────
    ("ABOT", 80,
     "Abbott Laboratories Pakistan Limited – BR Research",
     "Business Recorder", "2025",
     True,  True,  False, True,  True,
     "1,899.50% YoY PAT surge to Rs5,234mn in 2024 – unambiguous profit positive (P1); "
     "revenue and margin expansion confirmed (P2); no expansion (P3 F); "
     "plant operational, results filed (P4); "
     "$371mn market cap and 21% sector share confirms leadership (P5)."),

    ("ABOT", 81,
     "Abbott Laboratories: performance and outlook – BR Research",
     "Business Recorder", "2025",
     True,  True,  False, True,  True,
     "2025 PAT +52.20% to Rs7,966mn – continued profit acceleration (P1); "
     "NP margin improving to 10.57% (P2); no expansion (P3 F); "
     "production running, results filed (P4); "
     "sustained double-digit profit growth strengthens pharma leadership (P5)."),

    ("ABOT", 82,
     "Top 10 pharma companies at Pakistan Stock Exchange as of July 2025",
     "Business Recorder", "July 2025",
     True,  True,  False, True,  True,
     "Top-10 ranking at $371mn market cap reflects profit quality (P1) and revenue scale (P2); "
     "no expansion (P3 F); operations stable (P4); "
     "21% of sector annual sales = dominant market position (P5)."),

    ("ABOT", 83,
     "Abbott Laboratories sustains Rs580mn in losses amid inflation, currency devaluation",
     "Business Recorder", "2023",
     False, False, False, True,  False,
     "Rs580mn loss – explicit profit negative (P1 F); "
     "devaluation and inflation compressed revenue quality (P2 F); no expansion (P3 F); "
     "operations running but loss-making (P4 T); "
     "loss-making period weakened competitive position vs local pharma (P5 F)."),

    ("ABOT", 84,
     "Pharma sector posts record earnings in 2025",
     "Business Recorder", "2025",
     True,  True,  False, True,  True,
     "Record sector earnings benefit ABOT as major constituent (P1); "
     "sector-wide revenue at all-time highs (P2); no ABOT-specific expansion (P3 F); "
     "production at record levels (P4); "
     "contributing to record sector earnings → prime market position (P5)."),

    ("ABOT", 85,
     "SHC rejects pharma firms' pleas seeking hike in drug prices",
     "Business Recorder", "2025",
     False, False, False, True,  False,
     "Court rejection limits pricing power → profit growth constrained (P1 F); "
     "revenue growth ceiling imposed by court order (P2 F); no expansion (P3 F); "
     "ABOT operational, litigation ongoing (P4 T); "
     "judicial price controls weaken pharma's regulatory negotiating position (P5 F)."),

    ("ABOT", 86,
     "Abbott profits soar – BR Research",
     "Business Recorder", "2024",
     True,  True,  False, True,  True,
     "Profits soaring – positive profit momentum (P1); revenue and margin recovery underway (P2); "
     "no expansion (P3 F); plant operational (P4); "
     "soaring profits recover ABOT's premium valuation gap (P5)."),

    ("ABOT", 87,
     "Pakistan eyes regulatory authority to boost pharma exports",
     "Dawn", "2025",
     True,  True,  True,  True,  True,
     "Export accreditation opens new revenue and profit streams (P1/P2); "
     "export-enabling regulatory framework = strategic sector expansion (P3); "
     "sector operating and engaging with policy makers (P4); "
     "international-standard regulatory body enhances ABOT's global pharma standing (P5)."),

    ("ABOT", 88,
     "First vaccine policy finalised to shift from imports",
     "Dawn", "2025",
     True,  True,  True,  True,  True,
     "Local vaccine production policy creates new profitable product category (P1/P2); "
     "entering vaccine manufacturing = strategic product expansion (P3); "
     "policy-ready environment supports operational planning (P4); "
     "vaccine-self-sufficiency policy elevates domestic pharma to strategic national asset (P5)."),

    ("ABOT", 89,
     "Corporate window: The need for vision in pharma",
     "Dawn", "2024",
     False, False, False, True,  False,
     "Article highlights strategic challenges in profit growth (P1 F); "
     "revenue growth requires significant structural reform (P2 F); "
     "no concrete expansion (P3 F); operations continuing (P4 T); "
     "competitive gap vs India/Bangladesh pharma signals market position risk (P5 F)."),

    # ── HUBC – Hub Power Company ───────────────────────────────────────────
    ("HUBC", 90,
     "Hub Power Company Limited – BR Research",
     "Business Recorder", "2024",
     True,  True,  False, True,  True,
     "FY24 earnings Rs75bn (+22% YoY) – direct profit positive (P1); "
     "capacity payments + Thar revenue drive revenue (P2); no new expansion (P3 F); "
     "all plants operational (P4); "
     "Rs75bn earnings and 3,581 MW capacity = Pakistan's largest IPP (P5)."),

    ("HUBC", 91,
     "HUBC – transitioning beyond power – BR Research",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "EV revenue (BYD) + Thar coal = diversified profit base (P1); "
     "multiple new income streams (P2); "
     "CKD plant, BYD JV, mineral exploration = multiple strategic expansions (P3); "
     "all existing plants running, new ventures launched (P4); "
     "transformation from single-sector IPP to multi-sector conglomerate (P5)."),

    ("HUBC", 92,
     "HUBC – earnings slide post base plant exit – BR Research",
     "Business Recorder", "2025",
     False, False, False, True,  False,
     "FY25 PAT Rs46.1bn (–34% YoY) – profit decline confirmed (P1 F); "
     "Hub base plant exit reduces power revenue (P2 F); no new expansion event (P3 F); "
     "remaining plants operational (P4 T); "
     "34% earnings decline is a structural step-down in competitive scale (P5 F)."),

    ("HUBC", 93,
     "HUBCO reaches 'negotiated settlement' with govt for early termination of power agreements",
     "Business Recorder", "2024",
     True,  True,  True,  True,  True,
     "Settlement resolves uncertainty → capital freed for profitable redeployment (P1); "
     "settlement payment is defined income event (P2); "
     "voluntary PPA termination = strategic capital reallocation (P3); "
     "orderly negotiated settlement demonstrates operational governance (P4); "
     "proactive contract resolution improves government relations (P5)."),

    ("HUBC", 94,
     "Hub Power Holdings enters JV for mineral exploration in Pakistan",
     "Business Recorder", "2024",
     True,  True,  True,  True,  True,
     "Mineral JV creates new profit potential (P1); new revenue from natural resources (P2); "
     "mineral exploration JV = explicit strategic diversification (P3); "
     "JV executed, programme underway (P4); "
     "multi-sector diversification beyond power is structural strength (P5)."),

    ("HUBC", 95,
     "HUBCO's CPEC-linked Thar power projects reach completion",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "PCD achieved → full contracted revenue and profit from Thar plants (P1/P2); "
     "project completion = successful capital deployment (P3); "
     "both 330MW plants operational at PCD (P4); "
     "CPEC project completion cements HUBC's role as national energy cornerstone (P5)."),

    ("HUBC", 96,
     "Hub powering forward – BR Research",
     "Business Recorder", "2024",
     True,  True,  True,  True,  True,
     "Diversified project pipeline → multi-year profit visibility (P1/P2); "
     "Thar + renewable + EV = strategic multi-frontier expansion (P3); "
     "all existing projects operational (P4); "
     "proactive multi-sector strategy is unique among PSX-listed power companies (P5)."),

    ("HUBC", 97,
     "PM says 5 IPPs to revisit contracts as Hub Power's govt deal ends prematurely",
     "Business Recorder", "2024",
     False, False, False, True,  False,
     "Contract renegotiation pressure threatens capacity payment revenue (P1 F/P2 F); "
     "no expansion (P3 F); HUBC operational (P4 T); "
     "government pressure on IPP contracts undermines sector-wide pricing stability (P5 F)."),

    ("HUBC", 98,
     "Hub Power sees falling power demand on high tariffs",
     "Dawn", "2024",
     False, False, False, True,  False,
     "Lower dispatch → lower variable revenue and profit (P1 F/P2 F); no expansion (P3 F); "
     "plants operational but under-dispatched (P4 T); "
     "structural demand destruction due to tariffs weakens all IPPs' competitive moat (P5 F)."),

    ("HUBC", 99,
     "BYD gambles on Pakistan's EV market via Hub Power venture",
     "Dawn", "2025",
     True,  True,  True,  True,  True,
     "BYD JV creates new auto revenue and profit stream (P1/P2); "
     "EV market entry = explicit strategic expansion (P3); "
     "JV launched, showrooms open (P4); "
     "first-mover with global EV leader positions HUBC uniquely among PSX companies (P5)."),

    ("HUBC", 100,
     "Sales of BYD cars cross 2,000 in six months via Hub Power joint venture",
     "Dawn", "2025",
     True,  True,  True,  True,  True,
     "2,000+ EV sales → validated incremental profit stream (P1); "
     "Rs1bn+ cumulative auto revenue in 6 months (P2); "
     "2,000 sales milestone validates EV expansion thesis (P3); "
     "CKD plant construction and showrooms operational (P4); "
     "BYD JV sales milestone gives HUBC media visibility beyond power sector (P5)."),

    # ── SYS – Systems Limited ──────────────────────────────────────────────
    ("SYS", 101,
     "Systems Limited: performance and outlook – BR Research",
     "Business Recorder", "2025",
     False, True,  False, True,  True,
     "2025 margins recovering but still below historic highs (P1 F); "
     "revenue grew 10% to Rs44.2bn (P2 T); no expansion (P3 F); operations stable (P4 T); "
     "revenue growth with margin recovery → positive trajectory vs sector (P5 T)."),

    ("SYS", 102,
     "Systems Limited announces 5-for-1 stock split",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "Stock split signals management confidence in profit trajectory (P1); "
     "retail liquidity improvement broadens shareholder base → revenue of confidence (P2); "
     "capital structure action = strategic market expansion (P3); "
     "operationally stable enough to execute split (P4); "
     "share split improves PSX liquidity rankings (P5)."),

    ("SYS", 103,
     "Pakistan's Systems Limited explores acquisition in IT and ITES sector",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "Acquisition targets add immediate profit (P1); revenue diversification (P2); "
     "exploring acquisition = explicit strategic expansion (P3); "
     "board capacity to pursue M&A = stable operations (P4); "
     "M&A activity positions SYS as sector consolidator (P5)."),

    ("SYS", 104,
     "Systems Limited eyes potential acquisition in IT services business",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "Targeted acquisition will add earnings (P1); new revenue from acquired entity (P2); "
     "acquisition intent = strategic growth move (P3); board engaged in M&A = stable (P4); "
     "IT services acquisition broadens client base and market reach (P5)."),

    ("SYS", 105,
     "Pakistan's Systems Limited acquires British American Tobacco's IT arm",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "BAT IT arm acquisition adds Rs multi-billion revenue and PAT (P1/P2); "
     "completed acquisition = executed strategic expansion (P3); "
     "acquisition completed = strong operational capacity (P4); "
     "BAT acquisition gives SYS a Fortune-500-client base in one step (P5)."),

    ("SYS", 106,
     "Systems Limited mulling setting up new company in UK",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "UK entity enables European contracts → profit uplift (P1); "
     "new European market revenue (P2); UK subsidiary = geographic expansion (P3); "
     "operationally stable enough to open offshore entity (P4); "
     "UK presence alongside US and ME gives SYS true multi-continental footprint (P5)."),

    ("SYS", 107,
     "Systems Limited 2024 revenue grows 20% despite profit pressure",
     "Business Recorder", "2025",
     False, True,  False, True,  False,
     "PAT fell 28.55% to Rs6.12bn despite revenue growth (P1 F); "
     "revenue +20% to Rs38.53bn is clear growth (P2 T); no expansion (P3 F); "
     "operations running, results filed (P4 T); "
     "declining profits in a revenue-growth year signals cost discipline failure (P5 F)."),

    ("SYS", 108,
     "IT exports hit record $3.8bn in 2024-25",
     "Dawn", "2025",
     True,  True,  True,  True,  True,
     "Record IT exports benefit SYS directly as major exporter (P1/P2); "
     "sector record = strategic macro expansion opportunity captured (P3); "
     "exports flowing = sector operational (P4); "
     "SYS participates in record-setting export milestone (P5)."),

    ("SYS", 109,
     "IT exports expected to reach $4bn during current fiscal year",
     "Dawn", "2025",
     True,  True,  True,  True,  True,
     "Projected $4bn sector will further boost SYS revenue and profit (P1/P2); "
     "policy targets = enabling strategic expansion environment (P3); "
     "sector on trajectory (P4); "
     "SYS is positioned to capture a growing share of expanding IT export pie (P5)."),

    ("SYS", 110,
     "Pakistan becoming regional IT hub",
     "Dawn", "2025",
     True,  True,  True,  True,  True,
     "Hub status drives new client inflows → profit for SYS (P1/P2); "
     "ecosystem expansion = strategic opportunity (P3); "
     "sector operating at scale (P4); "
     "regional hub narrative elevates valuation of all listed IT companies including SYS (P5)."),

    # ── NML – Nishat Mills Limited ─────────────────────────────────────────
    ("NML", 111,
     "Nishat Mills Limited – BR Research",
     "Business Recorder", "2025",
     False, True,  False, True,  False,
     "PAT fell 5.58% to Rs6.01bn despite 11% revenue growth – profit declining (P1 F); "
     "topline +11% to Rs178bn (P2 T); no expansion (P3 F); operations running (P4 T); "
     "profit decline despite revenue growth = worsening cost competitiveness (P5 F)."),

    ("NML", 112,
     "Nishat Mills' profit falls 30% in 1HFY24 as rising costs bite",
     "Business Recorder", "2024",
     False, False, False, True,  False,
     "30% PAT decline (P1 F); margins compressed → revenue quality falls (P2 F); "
     "no expansion (P3 F); plant operational (P4 T); "
     "30% decline significantly underperforms sector peers (P5 F)."),

    ("NML", 113,
     "Nishat Mills Limited to establish company in UK",
     "Business Recorder", "2024",
     True,  True,  True,  True,  True,
     "UK entity enables premium market access → profit improvement (P1); "
     "new European export revenue channel (P2); UK company = geographic expansion (P3); "
     "board capacity to approve = stable (P4); "
     "UK presence elevates NML beyond domestic textile exporter status (P5)."),

    ("NML", 114,
     "Nishat Mills looks to sell hospitality business, will establish subsidiary in Türkiye",
     "Business Recorder", "2024",
     True,  True,  True,  True,  True,
     "Divesting non-core hospitality → capital deployed into core textile = profit (P1); "
     "Türkiye subsidiary opens new revenue corridor (P2); "
     "multi-geography restructuring = strategic expansion (P3); "
     "board executing structured plan = stable governance (P4); "
     "Bangladesh liaison + Türkiye sub = multi-hub textile strategy (P5)."),

    ("NML", 115,
     "Nishat Group entities eye control of Rafhan Maize with plan to acquire up to 75.69% shares",
     "Business Recorder", "2025",
     True,  True,  True,  True,  True,
     "Rafhan Maize acquisition adds agro-processing profit stream (P1/P2); "
     "entering food ingredients sector = strategic diversification (P3); "
     "acquisition plan formally announced = operationally stable board (P4); "
     "food-sector diversification reduces NML's textile cyclicality risk (P5)."),

    ("NML", 116,
     "NML 2024 net profit erodes 47.65% amid high costs",
     "Business Recorder", "2024",
     False, False, False, True,  False,
     "47.65% PAT crash to Rs6.37bn (P1 F); finance costs +50.74% squeeze margins (P2 F); "
     "no expansion (P3 F); plant operational (P4 T); "
     "47.65% profit erosion is among worst in the textile sector (P5 F)."),

    ("NML", 117,
     "Textile exports post paltry growth in FY24",
     "Dawn", "2024",
     False, False, False, True,  False,
     "Paltry export growth → low profit growth (P1 F); sector-wide revenue stagnation (P2 F); "
     "no expansion (P3 F); plant operational (P4 T); "
     "Bangladesh/India competition is structural headwind to NML's market share (P5 F)."),

    ("NML", 118,
     "Trump tariffs could pose '$1.4bn risk to Pakistan exports'",
     "Dawn", "2025",
     False, False, False, True,  False,
     "Tariff risk directly threatens profit on US-bound exports (P1 F); "
     "$1.4bn export risk = revenue risk (P2 F); no expansion (P3 F); plant operational (P4 T); "
     "NML among most exposed → competitive risk vs Bangladesh rivals (P5 F)."),

    ("NML", 119,
     "Textile exports rise 18pc in September on improved demand",
     "Dawn", "2024",
     True,  True,  False, True,  True,
     "18% monthly export jump → profit uplift (P1); revenue acceleration (P2); "
     "no expansion (P3 F); plant fully utilised to capture demand (P4); "
     "NML leads September recovery as largest exporter (P5)."),

    ("NML", 120,
     "'Textile exports struggling due to high costs' – Nishat and peers",
     "Dawn", "2025",
     False, False, False, True,  False,
     "High-cost environment compresses profit per kg exported (P1 F); "
     "revenue growth constrained by uncompetitive energy tariffs (P2 F); no expansion (P3 F); "
     "plant operational, management engaging government (P4 T); "
     "12 cents/kWh tariff vs 5-9 cents for competitors = structural disadvantage (P5 F)."),
]

# ─── Compute boolean output and build records ─────────────────────────────────

COMPANY_META = {
    "INDU": "Indus Motor Company",
    "ABL":  "Allied Bank Limited",
    "HBL":  "Habib Bank Limited",
    "DGKC": "D.G. Khan Cement Company",
    "EFERT":"Engro Fertilizers Limited",
    "OGDC": "Oil & Gas Development Company",
    "PSO":  "Pakistan State Oil",
    "ABOT": "Abbott Laboratories Pakistan",
    "HUBC": "Hub Power Company",
    "SYS":  "Systems Limited",
    "NML":  "Nishat Mills Limited",
}

proposition_rows = []
summary_counts   = {s: {"true": 0, "false": 0} for s in COMPANY_META}

for row in ARTICLE_DATA:
    sym, num, title, source, date, p1, p2, p3, p4, p5, reasoning = row

    true_props  = sum([p1, p2, p3, p4, p5])
    false_props = 5 - true_props
    bool_out    = true_props >= 3          # majority vote
    signal      = "POSITIVE" if bool_out else "NEGATIVE"

    if bool_out:
        summary_counts[sym]["true"]  += 1
    else:
        summary_counts[sym]["false"] += 1

    proposition_rows.append({
        "COMPANY_SYMBOL":   sym,
        "COMPANY_NAME":     COMPANY_META[sym],
        "ARTICLE_NUM":      num,
        "ARTICLE_TITLE":    title,
        "SOURCE":           source,
        "DATE":             date,
        "P1_PROFIT_POSITIVE":  p1,
        "P2_REVENUE_GROWTH":   p2,
        "P3_STRATEGIC_EXPAND": p3,
        "P4_OPERATIONS_STABLE":p4,
        "P5_MARKET_POSITION":  p5,
        "TRUE_PROPS":       true_props,
        "FALSE_PROPS":      false_props,
        "BOOLEAN_OUTPUT":   bool_out,
        "SIGNAL":           signal,
        "REASONING":        reasoning,
    })

# ─── Write article_propositions.csv ──────────────────────────────────────────

prop_fields = [
    "COMPANY_SYMBOL", "COMPANY_NAME", "ARTICLE_NUM", "ARTICLE_TITLE",
    "SOURCE", "DATE",
    "P1_PROFIT_POSITIVE", "P2_REVENUE_GROWTH", "P3_STRATEGIC_EXPAND",
    "P4_OPERATIONS_STABLE", "P5_MARKET_POSITION",
    "TRUE_PROPS", "FALSE_PROPS", "BOOLEAN_OUTPUT", "SIGNAL", "REASONING",
]

PROP_CSV = "article_propositions.csv"
with open(PROP_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=prop_fields)
    writer.writeheader()
    writer.writerows(proposition_rows)

print(f"✓ {PROP_CSV} written  ({len(proposition_rows)} rows)")

# ─── Write article_summary.csv ────────────────────────────────────────────────

summary_rows = []
for sym, name in COMPANY_META.items():
    tc = summary_counts[sym]["true"]
    fc = summary_counts[sym]["false"]
    total = tc + fc
    score = round((tc / total) * 100, 2) if total else 0.0
    rec   = "RECOMMENDED" if tc > fc else "NOT_RECOMMENDED"
    summary_rows.append({
        "COMPANY_SYMBOL":          sym,
        "COMPANY_NAME":            name,
        "TOTAL_ARTICLES":          total,
        "TRUE_COUNT":              tc,
        "FALSE_COUNT":             fc,
        "ARTICLE_SENTIMENT_SCORE": score,
        "ARTICLE_RECOMMENDATION":  rec,
    })

SUMMARY_CSV = "article_summary.csv"
sum_fields = [
    "COMPANY_SYMBOL", "COMPANY_NAME", "TOTAL_ARTICLES",
    "TRUE_COUNT", "FALSE_COUNT", "ARTICLE_SENTIMENT_SCORE", "ARTICLE_RECOMMENDATION",
]
with open(SUMMARY_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=sum_fields)
    writer.writeheader()
    writer.writerows(summary_rows)

print(f"✓ {SUMMARY_CSV} written  ({len(summary_rows)} companies)")
for r in summary_rows:
    print(f"   {r['COMPANY_SYMBOL']:6s}  {r['ARTICLE_RECOMMENDATION']:18s}  "
          f"TRUE={r['TRUE_COUNT']:2d}  FALSE={r['FALSE_COUNT']:2d}  "
          f"SCORE={r['ARTICLE_SENTIMENT_SCORE']:.1f}")

# ─── Update psx_stock_profiles.csv ───────────────────────────────────────────

import csv as _csv

PROFILES_CSV = "psx_stock_profiles.csv"
score_map = {r["COMPANY_SYMBOL"]: r for r in summary_rows}

updated_rows  = []
existing_hdrs = []

with open(PROFILES_CSV, newline="", encoding="utf-8") as f:
    reader = _csv.DictReader(f)
    existing_hdrs = list(reader.fieldnames)
    for row in reader:
        sym  = row["SYMBOL"]
        meta = score_map.get(sym, {})
        row["ARTICLE_SENTIMENT_SCORE"] = meta.get("ARTICLE_SENTIMENT_SCORE", "")
        row["ARTICLE_RECOMMENDATION"]  = meta.get("ARTICLE_RECOMMENDATION",  "")
        updated_rows.append(row)

new_hdrs = existing_hdrs + ["ARTICLE_SENTIMENT_SCORE", "ARTICLE_RECOMMENDATION"]

with open(PROFILES_CSV, "w", newline="", encoding="utf-8") as f:
    writer = _csv.DictWriter(f, fieldnames=new_hdrs)
    writer.writeheader()
    writer.writerows(updated_rows)

print(f"\n✓ {PROFILES_CSV} updated with ARTICLE_SENTIMENT_SCORE + ARTICLE_RECOMMENDATION")
