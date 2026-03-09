from __future__ import annotations

from dataclasses import dataclass


YAHOO_FINANCE_RSS_URL = "https://finance.yahoo.com/news/rssindex"
DEFAULT_OUTPUT_DIR = "output"

MARKET_SYMBOLS: tuple[tuple[str, str, str], ...] = (
    ("S&P 500", "^GSPC", "US Index"),
    ("Nasdaq", "^IXIC", "US Index"),
    ("Dow Jones", "^DJI", "US Index"),
    ("KOSPI", "^KS11", "Asia Index"),
    ("Nikkei 225", "^N225", "Asia Index"),
    ("Hang Seng", "^HSI", "China/HK Index"),
    ("Shanghai Composite", "000001.SS", "China/HK Index"),
    ("STOXX Europe 600", "^STOXX", "Europe Index"),
    ("DAX", "^GDAXI", "Europe Index"),
    ("FTSE 100", "^FTSE", "Europe Index"),
    ("USD/KRW", "KRW=X", "FX"),
    ("VIX", "^VIX", "Volatility"),
    ("Gold Futures", "GC=F", "Commodity"),
    ("Bitcoin", "BTC-USD", "Crypto"),
    ("KODEX Korea Treasury 3Y", "114260.KS", "KRW Bond Proxy"),
    ("KOSEF Korea Treasury 10Y", "148070.KS", "KRW Bond Proxy"),
    ("KODEX Korea Gov Bond 10Y", "273130.KS", "KRW Bond Proxy"),
)

FUTURES_SYMBOLS: tuple[tuple[str, str, str], ...] = (
    ("S&P 500 Futures", "ES=F", "Index Futures"),
    ("Nasdaq Futures", "NQ=F", "Index Futures"),
    ("Dow Futures", "YM=F", "Index Futures"),
    ("Nikkei Futures", "NKD=F", "Index Futures"),
    ("WTI Crude Futures", "CL=F", "Commodity Futures"),
)

SHOCK_MAJOR_INDEX_THRESHOLD_PCT = 2.0
SHOCK_AVERAGE_MAJOR_INDEX_THRESHOLD_PCT = 1.5
SHOCK_CONFIRMING_MOVE_THRESHOLD_PCT = 1.0

CATEGORY_MOVE_BASELINES: dict[str, float] = {
    "US Index": 1.0,
    "Asia Index": 1.2,
    "China/HK Index": 1.2,
    "Europe Index": 1.0,
    "FX": 0.5,
    "Volatility": 8.0,
    "Commodity": 1.2,
    "Crypto": 2.5,
    "KRW Bond Proxy": 0.35,
    "Index Futures": 1.0,
    "Commodity Futures": 2.0,
}


@dataclass(frozen=True)
class HistoricalCase:
    event_date: str
    label: str
    note: str
    tickers: tuple[str, ...]
    korea_tickers: tuple[str, ...] = ()


@dataclass(frozen=True)
class EventDefinition:
    name: str
    display_name: str
    keywords: tuple[str, ...]
    impacted_sectors: tuple[str, ...]
    rationale: str
    ongoing_context: str
    historical_cases: tuple[HistoricalCase, ...]


@dataclass(frozen=True)
class StructuralThemeDefinition:
    name: str
    display_name: str
    keywords: tuple[str, ...]
    rationale: str
    watchlist_up: tuple[str, ...]
    watchlist_down: tuple[str, ...] = ()


EVENT_DEFINITIONS: tuple[EventDefinition, ...] = (
    EventDefinition(
        name="fed_rates",
        display_name="Fed Rates",
        keywords=("federal reserve", "fed", "powell", "fomc", "rate cut", "rate hike", "dot plot"),
        impacted_sectors=("banks", "regional banks", "long-duration tech", "homebuilders", "utilities"),
        rationale="Fed policy resets discount rates, funding costs and curve expectations across nearly every asset class.",
        ongoing_context="연준 경로 변화는 하루짜리 재료가 아니라 수 주간 밸류에이션과 자금흐름을 재조정하는 핵심 거시축입니다.",
        historical_cases=(
            HistoricalCase(
                event_date="2022-06-15",
                label="Fed delivered a 75bp hike",
                note="Terminal-rate repricing hit duration-sensitive assets immediately.",
                tickers=("QQQ", "KRE", "XLU", "ITB"),
                korea_tickers=("105560.KS", "055550.KS", "000660.KS", "035420.KS"),
            ),
            HistoricalCase(
                event_date="2023-12-13",
                label="Fed pivoted dovish via dot plot",
                note="Rate-cut expectations sparked a broad duration rally.",
                tickers=("QQQ", "IWM", "XLU", "TLT"),
                korea_tickers=("005930.KS", "035420.KS", "000660.KS", "323410.KS"),
            ),
        ),
    ),
    EventDefinition(
        name="inflation_macro",
        display_name="Inflation Macro",
        keywords=("cpi", "ppi", "inflation", "core inflation", "consumer prices", "producer prices"),
        impacted_sectors=("long-duration tech", "consumer discretionary", "bonds", "banks", "gold"),
        rationale="Inflation surprises reprice real yields, policy expectations and household demand assumptions in one shot.",
        ongoing_context="물가 지표는 단일 발표보다 이후 금리 기대와 실질금리 경로를 통해 며칠 이상 시장 해석을 끌고 갑니다.",
        historical_cases=(
            HistoricalCase(
                event_date="2022-09-13",
                label="US CPI surprised to the upside",
                note="Stocks and bonds both sold off on higher-for-longer fears.",
                tickers=("QQQ", "SPY", "TLT", "GLD"),
                korea_tickers=("005930.KS", "105560.KS", "000660.KS", "051910.KS"),
            ),
            HistoricalCase(
                event_date="2023-11-14",
                label="US CPI cooled more than expected",
                note="Real yields fell and growth assets rallied sharply.",
                tickers=("QQQ", "ARKK", "TLT", "IWM"),
                korea_tickers=("000660.KS", "035420.KS", "005930.KS", "247540.KQ"),
            ),
        ),
    ),
    EventDefinition(
        name="war_conflict",
        display_name="War / Conflict",
        keywords=("war", "missile", "attack", "ceasefire", "conflict", "invasion", "drone strike"),
        impacted_sectors=("energy", "defense", "airlines", "shipping", "semiconductors"),
        rationale="Energy and logistics react to supply shock, while defense names often move on demand expectations.",
        ongoing_context="전쟁과 지정학 쇼크는 하루 뉴스보다 유가, 운송로, 제재, 공급망 이슈를 통해 연속적인 정세 변수로 봐야 합니다.",
        historical_cases=(
            HistoricalCase(
                event_date="2022-02-24",
                label="Russia invaded Ukraine",
                note="Oil spike and broad risk-off move.",
                tickers=("XOM", "LMT", "DAL", "NVDA"),
                korea_tickers=("012450.KS", "047810.KS", "011200.KS", "000660.KS", "010950.KS"),
            ),
            HistoricalCase(
                event_date="2023-10-09",
                label="Israel-Hamas war market open",
                note="Oil, defense and airline sensitivity rose together.",
                tickers=("CVX", "RTX", "UAL", "ZIM"),
                korea_tickers=("012450.KS", "047810.KS", "011200.KS", "010950.KS", "003490.KS"),
            ),
        ),
    ),
    EventDefinition(
        name="tariffs_trade",
        display_name="Tariffs / Trade",
        keywords=("tariff", "trade war", "duties", "import tax", "export controls", "sanction"),
        impacted_sectors=("industrials", "autos", "retail", "semiconductors", "shipping"),
        rationale="Trade barriers reprice supply chains, margins and export demand.",
        ongoing_context="관세와 수출통제는 발표 당일보다 후속 협상, 보복조치, 공급망 재편까지 이어지는 중기 정세 변수입니다.",
        historical_cases=(
            HistoricalCase(
                event_date="2018-06-15",
                label="US announced tariffs on Chinese goods",
                note="Cyclicals and China-exposed names sold off first.",
                tickers=("CAT", "AAPL", "F", "FDX"),
                korea_tickers=("005930.KS", "000660.KS", "005380.KS", "011790.KS", "066570.KS"),
            ),
            HistoricalCase(
                event_date="2019-08-23",
                label="US-China tariff escalation",
                note="Market reacted through manufacturing and freight names.",
                tickers=("DE", "MU", "UPS", "NKE"),
                korea_tickers=("005930.KS", "000660.KS", "005380.KS", "011790.KS", "028260.KS"),
            ),
        ),
    ),
    EventDefinition(
        name="boj_rates",
        display_name="BOJ Rates",
        keywords=("bank of japan", "boj", "japan rate", "yield curve control", "yen", "ueda"),
        impacted_sectors=("japanese banks", "global growth", "carry trade", "exporters", "long-duration tech"),
        rationale="BOJ rate or YCC changes can move global rates, FX carry trades and valuation-sensitive equities.",
        ongoing_context="BOJ 정책 변화는 일본 자금의 역류, 엔화, 글로벌 장기금리와 연결돼 며칠 이상 후속 반응이 이어질 수 있습니다.",
        historical_cases=(
            HistoricalCase(
                event_date="2023-07-28",
                label="BOJ adjusted YCC flexibility",
                note="Global yield sensitivity rose immediately.",
                tickers=("EWJ", "JPM", "QQQ", "TM"),
                korea_tickers=("005380.KS", "005930.KS", "105560.KS", "323410.KS"),
            ),
            HistoricalCase(
                event_date="2024-03-19",
                label="BOJ ended negative rates",
                note="Japanese financials and rate-sensitive assets repriced.",
                tickers=("EWJ", "SMFG", "TLT", "NVDA"),
                korea_tickers=("105560.KS", "055550.KS", "000660.KS", "005930.KS"),
            ),
        ),
    ),
    EventDefinition(
        name="energy_supply",
        display_name="Energy Supply",
        keywords=("oil spike", "opec", "crude", "strait of hormuz", "refinery", "supply disruption", "brent"),
        impacted_sectors=("energy", "airlines", "chemicals", "shipping", "emerging markets"),
        rationale="Energy supply shocks hit inflation, transport costs and margin expectations at the same time.",
        ongoing_context="에너지 공급 차질은 유가 급등 이후에도 운송비와 기대인플레이션을 통해 며칠에서 수 주간 파급됩니다.",
        historical_cases=(
            HistoricalCase(
                event_date="2019-09-16",
                label="Saudi oil facilities attack aftermath",
                note="Oil surged and transport-sensitive sectors repriced quickly.",
                tickers=("XOM", "DAL", "LYB", "XLE"),
                korea_tickers=("010950.KS", "267250.KS", "003490.KS", "011200.KS"),
            ),
            HistoricalCase(
                event_date="2022-03-07",
                label="Oil spiked on Russia supply fears",
                note="Inflation hedges outperformed while fuel-sensitive names lagged.",
                tickers=("CVX", "UAL", "XLE", "GLD"),
                korea_tickers=("010950.KS", "267250.KS", "003490.KS", "011200.KS"),
            ),
        ),
    ),
    EventDefinition(
        name="banking_stress",
        display_name="Banking Stress",
        keywords=("bank run", "deposit flight", "liquidity facility", "credit suisse", "svb", "regional bank"),
        impacted_sectors=("regional banks", "money center banks", "fintech", "real estate", "gold"),
        rationale="Banking stress rapidly propagates through funding markets, credit spreads and confidence-sensitive equities.",
        ongoing_context="금융시스템 불안은 헤드라인 하나보다 예금 흐름, 유동성 지원, 신용스프레드 변화로 연속 추적해야 하는 이벤트입니다.",
        historical_cases=(
            HistoricalCase(
                event_date="2023-03-10",
                label="SVB collapse",
                note="Regional banks and risk assets repriced around liquidity and contagion risk.",
                tickers=("KRE", "JPM", "SCHW", "GLD"),
                korea_tickers=("105560.KS", "055550.KS", "086790.KS", "323410.KS"),
            ),
            HistoricalCase(
                event_date="2023-03-20",
                label="Credit Suisse rescue weekend",
                note="Systemic-risk premium eased but bank equity dispersion stayed high.",
                tickers=("CS", "JPM", "KRE", "XLF"),
                korea_tickers=("105560.KS", "055550.KS", "086790.KS", "138930.KS"),
            ),
        ),
    ),
)

STRUCTURAL_THEME_DEFINITIONS: tuple[StructuralThemeDefinition, ...] = (
    StructuralThemeDefinition(
        name="ai_infra",
        display_name="AI Infra / AI Capex",
        keywords=("ai", "artificial intelligence", "gpu", "datacenter", "data center", "semiconductor", "server", "cloud", "inference"),
        rationale="AI 테마는 단일 이벤트보다 GPU, 서버, 전력, 클라우드 capex의 연쇄 투자 사이클로 추적하는 편이 맞습니다.",
        watchlist_up=("NVIDIA", "SK하이닉스", "삼성전자", "Nasdaq Futures"),
        watchlist_down=("KODEX Korea Gov Bond 10Y", "USD/KRW"),
    ),
    StructuralThemeDefinition(
        name="obesity_drugs",
        display_name="Obesity / GLP-1",
        keywords=("obesity", "weight-loss", "weight loss", "glp-1", "wegovy", "zepbound", "ozempic", "eli lilly", "novo nordisk"),
        rationale="비만 치료제는 신약 이벤트를 넘어서 처방 확대, 보험 적용, 공급 증설, 경쟁사 진입을 함께 봐야 하는 장기 테마입니다.",
        watchlist_up=("Eli Lilly", "Novo Nordisk", "DexCom"),
        watchlist_down=("PepsiCo", "United Airlines"),
    ),
    StructuralThemeDefinition(
        name="robotics_automation",
        display_name="Robotics / Automation",
        keywords=("robot", "robotics", "automation", "factory automation", "humanoid"),
        rationale="로보틱스는 단발 뉴스보다 설비투자와 제조 자동화 capex 사이클로 이어지는지 확인해야 합니다.",
        watchlist_up=("ABB", "Rockwell Automation", "현대차"),
        watchlist_down=(),
    ),
    StructuralThemeDefinition(
        name="power_grid",
        display_name="Power Grid / Electrification",
        keywords=("power grid", "electricity demand", "transformer", "utility capex", "nuclear", "electrification"),
        rationale="전력 인프라 테마는 AI 전력 수요, 유틸리티 capex, 송배전 병목과 연결되는 구조적 테마입니다.",
        watchlist_up=("GE Vernova", "LS ELECTRIC", "HD Hyundai Electric"),
        watchlist_down=(),
    ),
)

TICKER_DISPLAY_NAMES: dict[str, str] = {
    "QQQ": "Invesco QQQ",
    "KRE": "SPDR Regional Banking ETF",
    "XLU": "Utilities Select Sector SPDR",
    "ITB": "iShares US Home Construction ETF",
    "IWM": "iShares Russell 2000 ETF",
    "TLT": "iShares 20+ Year Treasury Bond ETF",
    "SPY": "SPDR S&P 500 ETF",
    "GLD": "SPDR Gold Shares",
    "ARKK": "ARK Innovation ETF",
    "XOM": "Exxon Mobil",
    "LMT": "Lockheed Martin",
    "DAL": "Delta Air Lines",
    "NVDA": "NVIDIA",
    "LLY": "Eli Lilly",
    "NVO": "Novo Nordisk",
    "DXCM": "DexCom",
    "PEP": "PepsiCo",
    "ABB": "ABB",
    "ROK": "Rockwell Automation",
    "GEV": "GE Vernova",
    "CVX": "Chevron",
    "RTX": "RTX",
    "UAL": "United Airlines",
    "ZIM": "ZIM Integrated Shipping",
    "CAT": "Caterpillar",
    "AAPL": "Apple",
    "F": "Ford",
    "FDX": "FedEx",
    "DE": "Deere",
    "MU": "Micron",
    "UPS": "UPS",
    "NKE": "Nike",
    "EWJ": "iShares MSCI Japan ETF",
    "JPM": "JPMorgan Chase",
    "TM": "Toyota Motor",
    "SMFG": "Sumitomo Mitsui Financial",
    "LYB": "LyondellBasell",
    "XLE": "Energy Select Sector SPDR",
    "CS": "Credit Suisse ADR",
    "SCHW": "Charles Schwab",
    "007570.KS": "일양약품",
    "010120.KS": "LS ELECTRIC",
    "267260.KS": "HD Hyundai Electric",
    "XLF": "Financial Select Sector SPDR",
    "005930.KS": "Samsung Electronics",
    "000660.KS": "SK hynix",
    "005380.KS": "Hyundai Motor",
    "105560.KS": "KB Financial",
    "055550.KS": "Shinhan Financial",
    "035420.KS": "NAVER",
    "012450.KS": "Hanwha Aerospace",
    "047810.KS": "Korea Aerospace Industries",
    "011200.KS": "HMM",
    "010950.KS": "S-Oil",
    "003490.KS": "Korean Air",
    "011790.KS": "SKC",
    "028260.KS": "Samsung C&T",
    "051910.KS": "LG Chem",
    "066570.KS": "LG Electronics",
    "086790.KS": "Hana Financial",
    "138930.KS": "BNK Financial",
    "247540.KQ": "EcoPro BM",
    "267250.KS": "HD Hyundai",
    "323410.KS": "KakaoBank",
}
