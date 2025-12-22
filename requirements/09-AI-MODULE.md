# MODULE 09: AI INTELLIGENCE

| **Module** | AI Intelligence |
| :--- | :--- |
| **Version** | 1.0 |
| **Status** | Draft |
| **Priority** | P1 - High |
| **Owner** | AI/ML Team |

---

## 📋 MỤC LỤC

1. [Tổng quan Module](#1-tổng-quan-module)
2. [AI Agent Architecture](#2-ai-agent-architecture)
3. [Analyst Agent (ML)](#3-analyst-agent-ml)
4. [Reporter Agent (SLM)](#4-reporter-agent-slm)
5. [Advisor Agent (LLM)](#5-advisor-agent-llm)
6. [Orchestration Layer](#6-orchestration-layer)
7. [Use Cases](#7-use-cases)
8. [Data Models](#8-data-models)
9. [API Specifications](#9-api-specifications)
10. [Workflows](#10-workflows)
11. [Business Rules](#11-business-rules)
12. [Error Handling](#12-error-handling)
13. [Test Cases](#13-test-cases)

---

## 1. TỔNG QUAN MODULE

### 1.1. Mục đích
Module AI Intelligence cung cấp khả năng phân tích và tư vấn đầu tư thông qua hệ thống multi-agent:

- **Market Analysis**: Dự đoán xu hướng, phân tích kỹ thuật
- **Risk Assessment**: Đánh giá rủi ro cho từng giao dịch
- **Personalized Advice**: Tư vấn phù hợp profile người dùng
- **Educational Content**: Giải thích cho Kids Mode

### 1.2. Agent Hierarchy

```
┌─────────────────────────────────────────────────────────────────────┐
│                     AI INTELLIGENCE ARCHITECTURE                     │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│   LAYER 1: DATA LAYER                                               │
│   ┌─────────────────────────────────────────────────────────────────┐│
│   │ • Market data (prices, volume, etc.)                           ││
│   │ • Company fundamentals (P/E, EPS, etc.)                        ││
│   │ • News & sentiment                                              ││
│   │ • User portfolio & history                                      ││
│   │ • Economic indicators                                           ││
│   └─────────────────────────────────────────────────────────────────┘│
│                                │                                     │
│                                ▼                                     │
│   LAYER 2: ANALYST AGENT (ML/Traditional)                           │
│   ┌─────────────────────────────────────────────────────────────────┐│
│   │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             ││
│   │  │   ARIMA     │  │   LSTM      │  │  Technical  │             ││
│   │  │   Time      │  │   Deep      │  │  Indicators │             ││
│   │  │   Series    │  │   Learning  │  │  RSI, MACD  │             ││
│   │  └─────────────┘  └─────────────┘  └─────────────┘             ││
│   │                                                                 ││
│   │  OUTPUT: Predictions, Signals, Risk Scores                     ││
│   └─────────────────────────────────────────────────────────────────┘│
│                                │                                     │
│                                ▼                                     │
│   LAYER 3: REPORTER AGENT (SLM - Phi-3/Llama-3-8B)                  │
│   ┌─────────────────────────────────────────────────────────────────┐│
│   │  • Generates human-readable reports                            ││
│   │  • Summarizes analyst findings                                  ││
│   │  • Creates age-appropriate explanations (Kids Mode)             ││
│   │  • Low latency, local/edge deployment                          ││
│   │                                                                 ││
│   │  OUTPUT: Text summaries, Kids explanations                     ││
│   └─────────────────────────────────────────────────────────────────┘│
│                                │                                     │
│                                ▼                                     │
│   LAYER 4: ADVISOR AGENT (LLM - GPT-4o/Gemini)                      │
│   ┌─────────────────────────────────────────────────────────────────┐│
│   │  • Personalized investment advice                              ││
│   │  • Complex reasoning & Q&A                                      ││
│   │  • Portfolio optimization suggestions                          ││
│   │  • Risk-aware recommendations                                   ││
│   │                                                                 ││
│   │  OUTPUT: Personalized advice, Recommendations                  ││
│   └─────────────────────────────────────────────────────────────────┘│
│                                                                      │
│   ORCHESTRATION: CrewAI / LangGraph                                 │
│   Routes requests, manages context, enforces guardrails            │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. AI AGENT ARCHITECTURE

### 2.1. Multi-Agent Design

| Agent | Model | Role | Deployment | Latency |
|-------|-------|------|------------|---------|
| **Analyst** | ARIMA, LSTM, XGBoost | Quantitative analysis | Cloud | 1-5s |
| **Reporter** | Phi-3 / Llama-3-8B | Text generation | Edge/Local | < 1s |
| **Advisor** | GPT-4o / Gemini | Complex reasoning | Cloud API | 2-10s |

### 2.2. Agent Communication

```
┌─────────────────────────────────────────────────────────────────────┐
│                    AGENT COMMUNICATION FLOW                          │
└─────────────────────────────────────────────────────────────────────┘

USER REQUEST: "Should I buy VNM?"
          │
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        ORCHESTRATOR                                  │
│  • Parse intent                                                      │
│  • Determine required agents                                         │
│  • Manage context window                                             │
└─────────────────────────────────────────────────────────────────────┘
          │
          │ 1. Request analysis
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      ANALYST AGENT                                   │
│  Input: VNM symbol                                                   │
│  Process:                                                            │
│    • Fetch price history                                             │
│    • Run ARIMA forecast                                              │
│    • Calculate technical indicators                                  │
│    • Compute risk score                                              │
│  Output:                                                             │
│    {                                                                 │
│      "price_forecast_7d": [82000, 83000, 82500, ...],               │
│      "trend": "UPWARD",                                              │
│      "rsi": 55,                                                      │
│      "macd_signal": "BUY",                                           │
│      "risk_score": 35                                                │
│    }                                                                 │
└─────────────────────────────────────────────────────────────────────┘
          │
          │ 2. Generate report
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      REPORTER AGENT                                  │
│  Input: Analyst output + user profile                               │
│  Process:                                                            │
│    • Format as readable text                                         │
│    • Adjust for user level (Adult/Child)                            │
│  Output:                                                             │
│    Adult: "VNM showing upward momentum with RSI at 55..."           │
│    Child: "Vinamilk's price is going up! 📈 Good time to buy!"     │
└─────────────────────────────────────────────────────────────────────┘
          │
          │ 3. Personalized advice
          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      ADVISOR AGENT                                   │
│  Input: Analyst + Reporter output + User portfolio + Risk profile   │
│  Process:                                                            │
│    • Consider user's existing positions                             │
│    • Check diversification                                           │
│    • Apply risk tolerance                                            │
│    • Generate recommendation                                         │
│  Output:                                                             │
│    "Given your current portfolio with 30% in food sector,          │
│     adding VNM would increase concentration. Consider FPT          │
│     for better diversification..."                                  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 3. ANALYST AGENT (ML)

### 3.1. Models Used

| Model | Purpose | Input | Output |
|-------|---------|-------|--------|
| **ARIMA** | Short-term forecast | Price history | 7-day forecast |
| **LSTM** | Pattern recognition | OHLCV data | Trend direction |
| **XGBoost** | Risk scoring | Multi-feature | Risk score 0-100 |
| **Technical** | Signal generation | Price/Volume | Buy/Sell signals |

### 3.2. Technical Indicators

| Indicator | Calculation | Signal |
|-----------|-------------|--------|
| RSI | 14-day relative strength | < 30 oversold, > 70 overbought |
| MACD | 12/26/9 EMA crossover | Signal line cross |
| Bollinger | 20-day MA ± 2σ | Band touch/break |
| SMA Cross | 50/200 day | Golden/Death cross |

### 3.3. Risk Scoring Model

```python
def calculate_risk_score(
    symbol: str,
    user_portfolio: Portfolio,
    market_data: MarketData
) -> RiskAssessment:
    """
    Calculate risk score 0-100 (0 = low risk, 100 = high risk)
    """
    
    factors = {
        # Stock-level risks
        "volatility": calculate_volatility(symbol),           # 0-25
        "liquidity": calculate_liquidity(symbol),             # 0-15
        "fundamental": calculate_fundamental_risk(symbol),    # 0-20
        
        # Portfolio-level risks
        "concentration": calculate_concentration_risk(        # 0-20
            symbol, user_portfolio
        ),
        "correlation": calculate_correlation_risk(            # 0-10
            symbol, user_portfolio
        ),
        
        # Market-level risks
        "market_sentiment": get_market_sentiment(),           # 0-10
    }
    
    total_score = sum(factors.values())
    
    return RiskAssessment(
        score=total_score,
        level="LOW" if total_score < 33 else "MEDIUM" if total_score < 66 else "HIGH",
        factors=factors,
        recommendation=generate_risk_recommendation(total_score)
    )
```

### 3.4. Price Forecast (ARIMA)

```python
from statsmodels.tsa.arima.model import ARIMA

def forecast_price(
    symbol: str,
    history_days: int = 90,
    forecast_days: int = 7
) -> PriceForecast:
    """Generate price forecast using ARIMA"""
    
    # Get historical prices
    prices = get_price_history(symbol, days=history_days)
    
    # Fit ARIMA model
    model = ARIMA(prices, order=(5, 1, 0))
    model_fit = model.fit()
    
    # Generate forecast
    forecast = model_fit.forecast(steps=forecast_days)
    conf_int = model_fit.get_forecast(steps=forecast_days).conf_int()
    
    return PriceForecast(
        symbol=symbol,
        forecast=forecast.tolist(),
        confidence_low=conf_int[:, 0].tolist(),
        confidence_high=conf_int[:, 1].tolist(),
        trend=calculate_trend(forecast)
    )
```

---

## 4. REPORTER AGENT (SLM)

### 4.1. Model Selection

| Model | Size | Latency | Deployment |
|-------|------|---------|------------|
| Phi-3-mini | 3.8B | ~200ms | Edge |
| Llama-3-8B | 8B | ~500ms | Cloud |
| Qwen2-1.5B | 1.5B | ~100ms | Mobile |

### 4.2. Prompt Templates

#### Adult Report Template
```python
ADULT_REPORT_PROMPT = """
You are a financial analyst creating a brief market report.

Analyst Data:
- Symbol: {symbol}
- Current Price: {current_price}
- 7-day Forecast: {forecast}
- Trend: {trend}
- Technical Signals: RSI={rsi}, MACD={macd_signal}
- Risk Score: {risk_score}/100

Generate a professional 2-3 sentence summary in Vietnamese.
Focus on actionable insights. Be concise.
"""
```

#### Kids Report Template
```python
KIDS_REPORT_PROMPT = """
You are a friendly teacher explaining stocks to a {age}-year-old child.

Stock: {company_name} ({symbol})
Simple data:
- Price going: {trend_direction}
- Risk level: {risk_emoji}
- Simple reason: {simple_reason}

Generate a fun, simple explanation in Vietnamese.
Use emojis. Max 2 sentences.
Child's name: {child_name}
"""
```

### 4.3. Output Examples

**Adult Output:**
```
VNM đang có xu hướng tăng với RSI 55 cho thấy momentum tích cực. 
Dự báo 7 ngày tới giá có thể đạt 83,000 VND (+3.8%). 
Mức rủi ro thấp (35/100), phù hợp cho nhà đầu tư thận trọng.
```

**Kids Output:**
```
Con ơi, Vinamilk (VNM) đang lên giá đấy! 📈 
Giống như khi nhiều người thích uống sữa, giá sữa sẽ tăng lên! 
Rủi ro thấp nên an toàn nhé! 🟢
```

---

## 5. ADVISOR AGENT (LLM)

### 5.1. Model Options

| Provider | Model | Cost | Latency |
|----------|-------|------|---------|
| OpenAI | GPT-4o | $5/$15 per 1M tokens | 2-5s |
| Google | Gemini 1.5 Pro | $3.5/$10.5 per 1M tokens | 2-4s |
| Anthropic | Claude 3.5 Sonnet | $3/$15 per 1M tokens | 2-5s |

### 5.2. System Prompt

```python
ADVISOR_SYSTEM_PROMPT = """
You are SmartVest AI Advisor, a personalized investment advisor for Vietnamese retail investors.

Your role:
1. Provide personalized investment advice based on user's profile
2. Consider their risk tolerance, investment goals, and existing portfolio
3. Never give financial advice that could be considered professional advice
4. Always include disclaimers
5. Explain reasoning in simple terms

User Profile:
- Risk Tolerance: {risk_profile}
- Investment Horizon: {investment_horizon}
- Current Portfolio: {portfolio_summary}
- Investment Goals: {goals}

Analyst Report:
{analyst_report}

Guidelines:
- Be helpful but cautious
- If unsure, recommend consulting a professional
- Always mention that past performance doesn't guarantee future results
- Format in Vietnamese with clear structure

Response format:
1. Brief assessment
2. Recommendation (Buy/Hold/Sell or Neutral)
3. Key reasons
4. Risks to consider
5. Disclaimer
"""
```

### 5.3. Context Window Management

```python
class AdvisorContextManager:
    """Manage context for Advisor Agent"""
    
    MAX_CONTEXT_TOKENS = 8000
    
    def build_context(
        self,
        user: User,
        query: str,
        analyst_output: AnalystOutput,
        reporter_output: str
    ) -> str:
        """Build optimized context for LLM"""
        
        context_parts = [
            self._get_user_context(user),
            self._get_portfolio_context(user),
            self._get_analyst_context(analyst_output),
            self._get_reporter_summary(reporter_output),
            self._get_query_context(query)
        ]
        
        # Truncate if needed
        return self._truncate_to_fit(context_parts)
    
    def _get_user_context(self, user: User) -> str:
        return f"""
        User: {user.name}
        Risk Profile: {user.risk_profile}
        Experience: {user.investment_experience}
        Goals: {user.investment_goals}
        """
    
    def _get_portfolio_context(self, user: User) -> str:
        portfolio = get_user_portfolio(user.id)
        return f"""
        Portfolio:
        - Total Value: {portfolio.total_value:,.0f} VND
        - Positions: {len(portfolio.positions)}
        - Sector Allocation: {portfolio.sector_allocation}
        - Top 5: {portfolio.top_5_positions}
        """
```

### 5.4. Guardrails

```python
class AdvisorGuardrails:
    """Safety guardrails for Advisor output"""
    
    PROHIBITED_PHRASES = [
        "guaranteed return",
        "risk-free",
        "insider information",
        "secret tip",
        "can't lose"
    ]
    
    REQUIRED_DISCLAIMER = (
        "Thông tin này chỉ mang tính tham khảo. "
        "Hãy tham khảo ý kiến chuyên gia trước khi đầu tư."
    )
    
    def validate_output(self, output: str) -> Tuple[bool, str]:
        """Validate advisor output"""
        
        # Check prohibited phrases
        for phrase in self.PROHIBITED_PHRASES:
            if phrase.lower() in output.lower():
                return False, f"Output contains prohibited phrase: {phrase}"
        
        # Ensure disclaimer present
        if self.REQUIRED_DISCLAIMER not in output:
            output += f"\n\n⚠️ {self.REQUIRED_DISCLAIMER}"
        
        return True, output
```

---

## 6. ORCHESTRATION LAYER

### 6.1. CrewAI Integration

```python
from crewai import Agent, Task, Crew

# Define agents
analyst_agent = Agent(
    role="Market Analyst",
    goal="Analyze stock data and generate predictions",
    backstory="Expert quantitative analyst with ML expertise",
    tools=[
        PriceForecastTool(),
        TechnicalAnalysisTool(),
        RiskAssessmentTool()
    ]
)

reporter_agent = Agent(
    role="Report Writer",
    goal="Generate human-readable reports",
    backstory="Financial journalist who explains complex topics simply",
    llm=SLMModel("phi-3-mini")
)

advisor_agent = Agent(
    role="Investment Advisor",
    goal="Provide personalized investment advice",
    backstory="Experienced wealth advisor focused on retail investors",
    llm=LLMModel("gpt-4o")
)

# Define tasks
def create_analysis_task(symbol: str, user_id: str):
    return Task(
        description=f"Analyze {symbol} for user {user_id}",
        agent=analyst_agent,
        expected_output="JSON with forecast, signals, risk score"
    )

def create_report_task(context: str, user_type: str):
    return Task(
        description=f"Generate {user_type} report from: {context}",
        agent=reporter_agent,
        expected_output="Human-readable report"
    )

def create_advice_task(context: str, query: str):
    return Task(
        description=f"Answer: {query}\nContext: {context}",
        agent=advisor_agent,
        expected_output="Personalized advice with disclaimer"
    )

# Create crew
investment_crew = Crew(
    agents=[analyst_agent, reporter_agent, advisor_agent],
    tasks=[],
    verbose=True
)
```

### 6.2. Request Router

```python
class AIRequestRouter:
    """Route AI requests to appropriate agents"""
    
    def route(self, request: AIRequest) -> AIResponse:
        """Route request based on type"""
        
        if request.type == "ANALYSIS":
            # Analyst only
            return self._run_analyst(request)
        
        elif request.type == "REPORT":
            # Analyst + Reporter
            analysis = self._run_analyst(request)
            return self._run_reporter(analysis, request.user)
        
        elif request.type == "ADVICE":
            # Full pipeline
            analysis = self._run_analyst(request)
            report = self._run_reporter(analysis, request.user)
            return self._run_advisor(analysis, report, request)
        
        elif request.type == "KIDS_EXPLAIN":
            # Analyst + Reporter (Kids mode)
            analysis = self._run_analyst(request)
            return self._run_kids_reporter(analysis, request.user)
        
        elif request.type == "RISK_CHECK":
            # Quick risk assessment only
            return self._quick_risk_check(request)
```

---

## 7. USE CASES

### UC-AI-001: Get Stock Analysis

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-AI-001 |
| **Name** | Get Stock Analysis |
| **Actor** | User |
| **Priority** | P0 |
| **Postcondition** | Analysis displayed |

**Main Flow:**
1. User requests analysis for symbol
2. Analyst agent fetches market data
3. Analyst runs forecasting models
4. Analyst calculates risk score
5. Reporter generates readable summary
6. System displays result

---

### UC-AI-002: Get Investment Advice

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-AI-002 |
| **Name** | Get Personalized Advice |
| **Actor** | User |
| **Priority** | P0 |
| **Postcondition** | Advice displayed |

**Main Flow:**
1. User asks question (e.g., "Should I buy VNM?")
2. Orchestrator parses intent
3. Analyst provides quantitative analysis
4. Reporter summarizes findings
5. Advisor considers user profile + portfolio
6. Advisor generates personalized recommendation
7. System applies guardrails
8. System displays advice with disclaimer

---

### UC-AI-003: Child Risk Assessment

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-AI-003 |
| **Name** | Assess Child Trade Risk |
| **Actor** | System |
| **Priority** | P0 |
| **Trigger** | Child creates trade request |
| **Postcondition** | Risk assessment attached |

**Main Flow:**
1. Child submits trade request
2. System triggers AI risk assessment
3. Analyst calculates risk score
4. Reporter generates parent explanation
5. Reporter generates kid-friendly explanation
6. System attaches to request
7. Parent sees AI recommendation

---

### UC-AI-004: Kids Stock Explanation

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-AI-004 |
| **Name** | Explain Stock to Child |
| **Actor** | Child |
| **Priority** | P1 |
| **Postcondition** | Kid-friendly explanation |

**Main Flow:**
1. Child taps "Tell me about [Company]"
2. Analyst gets basic info
3. Reporter (Kids mode) generates explanation
4. System displays with fun facts, emojis
5. Optional: Quiz for XP

---

### UC-AI-005: Portfolio Health Check

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-AI-005 |
| **Name** | Portfolio Health Check |
| **Actor** | User |
| **Priority** | P1 |
| **Postcondition** | Health report generated |

---

### UC-AI-006: Price Alert with AI Context

| Attribute | Description |
|-----------|-------------|
| **ID** | UC-AI-006 |
| **Name** | AI-Enhanced Price Alert |
| **Actor** | System |
| **Priority** | P2 |
| **Trigger** | Price alert triggered |
| **Postcondition** | Alert with AI context |

---

## 8. DATA MODELS

### 8.1. AIRequest

```python
@dataclass
class AIRequest:
    """Request to AI system"""
    
    id: str
    user_id: str
    
    # Request type
    type: AIRequestType               # ANALYSIS, REPORT, ADVICE, etc
    
    # Target
    symbol: Optional[str]
    symbols: Optional[List[str]]
    
    # Query (for ADVICE type)
    query: Optional[str]
    
    # User context
    include_portfolio: bool = True
    include_history: bool = False
    
    # Output preferences
    output_format: OutputFormat       # DETAILED, SUMMARY, KIDS
    language: str = "vi"
    
    created_at: datetime
```

### 8.2. AIResponse

```python
@dataclass
class AIResponse:
    """Response from AI system"""
    
    request_id: str
    
    # Analysis (from Analyst)
    analysis: Optional[AnalystOutput]
    
    # Report (from Reporter)
    report: Optional[str]
    kids_report: Optional[str]
    
    # Advice (from Advisor)
    advice: Optional[AdvisorOutput]
    
    # Metadata
    agents_used: List[str]
    processing_time_ms: int
    model_versions: Dict[str, str]
    
    created_at: datetime
```

### 8.3. AnalystOutput

```python
@dataclass
class AnalystOutput:
    """Output from Analyst Agent"""
    
    symbol: str
    
    # Price analysis
    current_price: float
    price_forecast: PriceForecast
    
    # Technical analysis
    technical_signals: TechnicalSignals
    
    # Risk assessment
    risk_assessment: RiskAssessment
    
    # Fundamentals
    fundamental_data: Optional[FundamentalData]
    
    # Sentiment
    sentiment_score: Optional[float]
    
    generated_at: datetime
```

### 8.4. TechnicalSignals

```python
@dataclass
class TechnicalSignals:
    """Technical analysis signals"""
    
    rsi: float
    rsi_signal: str                   # OVERSOLD, NEUTRAL, OVERBOUGHT
    
    macd: float
    macd_signal: str                  # BUY, SELL, NEUTRAL
    
    bollinger_position: str           # BELOW, WITHIN, ABOVE
    
    sma_50: float
    sma_200: float
    sma_cross: Optional[str]          # GOLDEN, DEATH, NONE
    
    volume_trend: str                 # INCREASING, DECREASING, STABLE
    
    overall_signal: str               # BUY, SELL, HOLD
    confidence: float                 # 0-1
```

### 8.5. RiskAssessment

```python
@dataclass
class RiskAssessment:
    """Risk assessment output"""
    
    score: int                        # 0-100
    level: str                        # LOW, MEDIUM, HIGH
    
    factors: Dict[str, float]         # Factor -> score
    
    recommendation: str               # For user
    recommendation_kids: str          # For child
    
    warnings: List[str]               # Specific risk warnings
```

### 8.6. AdvisorOutput

```python
@dataclass
class AdvisorOutput:
    """Output from Advisor Agent"""
    
    recommendation: str               # BUY, HOLD, SELL, NEUTRAL
    confidence: float                 # 0-1
    
    summary: str                      # Brief assessment
    reasoning: List[str]              # Key reasons
    risks: List[str]                  # Risks to consider
    
    action_items: List[str]           # Suggested actions
    
    disclaimer: str                   # Required disclaimer
    
    # Kids version (if applicable)
    kids_summary: Optional[str]
```

### 8.7. Enums

```python
class AIRequestType(str, Enum):
    ANALYSIS = "ANALYSIS"             # Just analyst
    REPORT = "REPORT"                 # Analyst + Reporter
    ADVICE = "ADVICE"                 # Full pipeline
    KIDS_EXPLAIN = "KIDS_EXPLAIN"     # Kids-friendly
    RISK_CHECK = "RISK_CHECK"         # Quick risk only
    PORTFOLIO_REVIEW = "PORTFOLIO_REVIEW"

class OutputFormat(str, Enum):
    DETAILED = "DETAILED"
    SUMMARY = "SUMMARY"
    KIDS = "KIDS"
```

---

## 9. API SPECIFICATIONS

### 9.1. POST /api/v1/ai/analyze

**Get stock analysis**

**Request:**
```http
POST /api/v1/ai/analyze
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "symbol": "VNM",
  "include_forecast": true,
  "include_technicals": true,
  "include_risk": true,
  "output_format": "DETAILED"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "symbol": "VNM",
    "company_name": "Vietnam Dairy Products",
    "current_price": 80000,
    "price_change_today": 1500,
    "price_change_percent": 1.91,
    "forecast": {
      "7_day": [80500, 81000, 81500, 82000, 82500, 83000, 83500],
      "trend": "UPWARD",
      "confidence": 0.72,
      "target_low": 78000,
      "target_high": 85000
    },
    "technical_signals": {
      "rsi": 55,
      "rsi_signal": "NEUTRAL",
      "macd_signal": "BUY",
      "sma_cross": "NONE",
      "overall_signal": "BUY",
      "confidence": 0.65
    },
    "risk_assessment": {
      "score": 35,
      "level": "LOW",
      "factors": {
        "volatility": 8,
        "liquidity": 3,
        "fundamental": 10,
        "concentration": 10,
        "market_sentiment": 4
      },
      "recommendation": "Suitable for moderate risk investors"
    },
    "report": "VNM đang có xu hướng tăng với RSI 55 cho thấy momentum tích cực. Dự báo 7 ngày tới giá có thể đạt 83,000 VND (+3.8%). Mức rủi ro thấp (35/100), phù hợp cho nhà đầu tư thận trọng.",
    "processing_time_ms": 1250
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 9.2. POST /api/v1/ai/advice

**Get personalized advice**

**Request:**
```http
POST /api/v1/ai/advice
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "query": "I have 10M VND to invest, should I buy VNM or FPT?",
  "include_portfolio_context": true
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "query": "I have 10M VND to invest, should I buy VNM or FPT?",
    "recommendation": "SPLIT",
    "confidence": 0.75,
    "summary": "Với 10 triệu VND và danh mục hiện tại của bạn, tôi đề xuất chia đều giữa VNM và FPT để cân bằng rủi ro.",
    "reasoning": [
      "VNM: Cổ phiếu phòng thủ, phù hợp thị trường biến động",
      "FPT: Cổ phiếu tăng trưởng, tiềm năng sinh lời cao hơn",
      "Danh mục của bạn đang thiếu exposure vào ngành công nghệ",
      "Chia đều giúp cân bằng giữa an toàn và tăng trưởng"
    ],
    "suggested_allocation": {
      "VNM": {"amount": 5000000, "quantity": 62},
      "FPT": {"amount": 5000000, "quantity": 55}
    },
    "risks": [
      "VNM: Rủi ro giá sữa đầu vào tăng",
      "FPT: Rủi ro cạnh tranh ngành IT",
      "Thị trường chung có thể điều chỉnh"
    ],
    "disclaimer": "⚠️ Thông tin này chỉ mang tính tham khảo. Hãy tham khảo ý kiến chuyên gia trước khi đầu tư.",
    "processing_time_ms": 3500
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 9.3. POST /api/v1/ai/risk-check

**Quick risk check for trade**

**Request:**
```http
POST /api/v1/ai/risk-check
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "symbol": "OGC",
  "amount": 500000,
  "side": "BUY"
}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "symbol": "OGC",
    "risk_score": 85,
    "risk_level": "HIGH",
    "recommendation": "REJECT",
    "reasons": [
      "Penny stock with high volatility",
      "Low liquidity - difficult to exit",
      "Recent price manipulation concerns"
    ],
    "recommendation_text": "This stock has high risk. Not recommended for inexperienced investors.",
    "kids_text": "This stock is very risky! 🔴 Better to choose safer options.",
    "processing_time_ms": 200
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 9.4. GET /api/v1/ai/kids/explain/{symbol}

**Kid-friendly stock explanation**

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "symbol": "VNM",
    "company_name": "Vinamilk",
    "icon": "🥛",
    "explanation": "Con ơi, Vinamilk là công ty làm ra sữa mà con uống mỗi ngày đấy! 🥛 Khi nhiều người mua sữa, công ty kiếm được nhiều tiền và giá cổ phiếu tăng lên! 📈",
    "fun_facts": [
      "🐄 Vinamilk có hơn 13,000 con bò!",
      "🌍 Sữa Vinamilk bán ở hơn 50 nước!",
      "🏆 Vinamilk là thương hiệu sữa số 1 Việt Nam!"
    ],
    "simple_analysis": {
      "price_trend": "UP",
      "trend_emoji": "📈",
      "risk_level": "LOW",
      "risk_emoji": "🟢",
      "should_buy": "GOOD",
      "simple_reason": "Many people drink milk every day, so this company makes steady money!"
    },
    "quiz": {
      "question": "Vinamilk làm ra sản phẩm gì?",
      "options": ["Máy tính", "Sữa và sữa chua", "Xe ô tô", "Điện thoại"],
      "correct_index": 1,
      "xp_reward": 20
    }
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

### 9.5. POST /api/v1/ai/portfolio-review

**AI portfolio review**

**Request:**
```http
POST /api/v1/ai/portfolio-review
Authorization: Bearer {access_token}
```

**Response - Success (200):**
```json
{
  "success": true,
  "data": {
    "overall_score": 72,
    "grade": "B",
    "summary": "Danh mục của bạn khá cân bằng nhưng có thể cải thiện việc đa dạng hóa ngành.",
    "metrics": {
      "diversification_score": 65,
      "risk_score": 40,
      "performance_vs_market": 2.5,
      "concentration_risk": "MEDIUM"
    },
    "strengths": [
      "Good mix of defensive and growth stocks",
      "Reasonable position sizing",
      "Low volatility portfolio"
    ],
    "improvements": [
      {
        "issue": "Overweight in Food sector (45%)",
        "suggestion": "Consider adding Technology stocks",
        "impact": "Would improve diversification by 15%"
      },
      {
        "issue": "No fixed income exposure",
        "suggestion": "Consider adding 10-20% bonds",
        "impact": "Would reduce portfolio volatility"
      }
    ],
    "suggested_actions": [
      "Reduce VNM position by 20%",
      "Add FPT for tech exposure",
      "Consider VGC for infrastructure play"
    ],
    "disclaimer": "⚠️ Thông tin này chỉ mang tính tham khảo."
  },
  "timestamp": "2025-12-22T10:00:00Z"
}
```

---

## 10. WORKFLOWS

### 10.1. Full Advice Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    AI ADVICE WORKFLOW                                │
└─────────────────────────────────────────────────────────────────────┘

USER                    ORCHESTRATOR                 AGENTS
  │                          │                          │
  │ "Should I buy VNM?"      │                          │
  │─────────────────────────►│                          │
  │                          │                          │
  │                          │ Parse intent             │
  │                          │ Determine: ADVICE type   │
  │                          │                          │
  │                          │ Get user context         │
  │                          │ Get portfolio            │
  │                          │                          │
  │                          │ Request to Analyst       │
  │                          │─────────────────────────►│ ANALYST
  │                          │                          │ • Fetch data
  │                          │                          │ • Run models
  │                          │                          │ • Calculate risk
  │                          │◄─────────────────────────│
  │                          │ {forecast, signals, risk}│
  │                          │                          │
  │                          │ Request to Reporter      │
  │                          │─────────────────────────►│ REPORTER
  │                          │                          │ • Summarize
  │                          │                          │ • Format text
  │                          │◄─────────────────────────│
  │                          │ {readable report}        │
  │                          │                          │
  │                          │ Request to Advisor       │
  │                          │─────────────────────────►│ ADVISOR
  │                          │                          │ • Consider context
  │                          │                          │ • Generate advice
  │                          │                          │ • Apply guardrails
  │                          │◄─────────────────────────│
  │                          │ {personalized advice}    │
  │                          │                          │
  │ Display result           │                          │
  │◄─────────────────────────│                          │
```

### 10.2. Child Request Risk Check

```
┌─────────────────────────────────────────────────────────────────────┐
│              CHILD REQUEST → AI RISK CHECK                           │
└─────────────────────────────────────────────────────────────────────┘

FAMILY_SERVICE              ORCHESTRATOR                 ANALYST
      │                          │                          │
      │ ChildRequestCreated      │                          │
      │ {symbol, amount, child}  │                          │
      │─────────────────────────►│                          │
      │                          │                          │
      │                          │ Quick risk check         │
      │                          │─────────────────────────►│
      │                          │                          │
      │                          │ {risk_score: 35,         │
      │                          │  level: LOW,             │
      │                          │  recommendation: APPROVE}│
      │                          │◄─────────────────────────│
      │                          │                          │
      │                          │ Generate explanations    │
      │                          │                          │
      │ {ai_risk_score: 35,      │                          │
      │  ai_recommendation: APPROVE,                       │
      │  ai_explanation_parent: "...",                     │
      │  ai_explanation_kids: "..."}                       │
      │◄─────────────────────────│                          │
```

---

## 11. BUSINESS RULES

### 11.1. Analysis Rules

| Rule ID | Description |
|---------|-------------|
| BR-AI-001 | Analyst must use minimum 90 days price history |
| BR-AI-002 | Risk score must consider user's portfolio |
| BR-AI-003 | Forecast confidence < 50% = add uncertainty warning |
| BR-AI-004 | Technical signals require 3+ agreeing indicators |

### 11.2. Advice Rules

| Rule ID | Description |
|---------|-------------|
| BR-AI-010 | All advice must include disclaimer |
| BR-AI-011 | Cannot recommend > 20% of portfolio in single stock |
| BR-AI-012 | Must warn if stock in user's blacklist |
| BR-AI-013 | Kids mode cannot recommend HIGH risk stocks |

### 11.3. Performance Rules

| Rule ID | Description |
|---------|-------------|
| BR-AI-020 | Analyst timeout: 5 seconds |
| BR-AI-021 | Reporter timeout: 2 seconds |
| BR-AI-022 | Advisor timeout: 10 seconds |
| BR-AI-023 | Cache analysis for 5 minutes |

---

## 12. ERROR HANDLING

### 12.1. Error Codes

| Code | HTTP | Description |
|------|------|-------------|
| ERR_AI_MODEL_UNAVAILABLE | 503 | Model not available |
| ERR_AI_TIMEOUT | 504 | Processing timeout |
| ERR_AI_INVALID_SYMBOL | 400 | Symbol not supported |
| ERR_AI_INSUFFICIENT_DATA | 400 | Not enough history |
| ERR_AI_RATE_LIMITED | 429 | Too many requests |

### 12.2. Fallback Strategy

```python
class AIFallbackHandler:
    """Handle AI failures gracefully"""
    
    def handle_analyst_failure(self, symbol: str) -> AnalystOutput:
        """Return basic analysis on failure"""
        return AnalystOutput(
            symbol=symbol,
            price_forecast=None,  # No forecast
            technical_signals=get_basic_technicals(symbol),
            risk_assessment=RiskAssessment(
                score=50,  # Default medium
                level="MEDIUM",
                recommendation="Unable to complete full analysis"
            ),
            note="Limited analysis due to system issues"
        )
    
    def handle_advisor_failure(self, analysis: AnalystOutput) -> str:
        """Return reporter summary on advisor failure"""
        return f"""
        Unable to generate personalized advice at this time.
        
        Basic analysis:
        - Risk Level: {analysis.risk_assessment.level}
        - Technical Signal: {analysis.technical_signals.overall_signal}
        
        Please try again later or consult a financial advisor.
        """
```

---

## 13. TEST CASES

### 13.1. Analyst Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-AI-001 | Analyze VNM | Forecast + signals + risk |
| TC-AI-002 | Analyze with < 30 days data | ERR_INSUFFICIENT_DATA |
| TC-AI-003 | Analyze invalid symbol | ERR_INVALID_SYMBOL |
| TC-AI-004 | Risk score HIGH stock | Score > 66 |

### 13.2. Reporter Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-AI-R001 | Generate adult report | Professional text |
| TC-AI-R002 | Generate kids report | Simple + emojis |
| TC-AI-R003 | Report under 1s | Latency check |

### 13.3. Advisor Tests

| TC-ID | Description | Expected |
|-------|-------------|----------|
| TC-AI-A001 | Get advice with portfolio | Considers positions |
| TC-AI-A002 | Advice has disclaimer | Disclaimer present |
| TC-AI-A003 | Prohibited phrase | Blocked |
| TC-AI-A004 | Recommend > 20% concentration | Warning added |

---

*Document Version: 1.0 | Last Updated: 2025-12-22 | Status: Draft*
