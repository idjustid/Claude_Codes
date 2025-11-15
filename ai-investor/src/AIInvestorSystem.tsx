import React, { useState } from 'react';
import { PlayCircle, TrendingUp, Shield, DollarSign, BarChart3, Users, Target, Calendar, RefreshCw } from 'lucide-react';

const AIInvestorSystem = () => {
  const [running, setRunning] = useState(false);
  const [agentStatus, setAgentStatus] = useState({});
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  const updateAgentStatus = (agentId, status, data = null) => {
    setAgentStatus(prev => ({
      ...prev,
      [agentId]: { status, data, timestamp: new Date().toISOString() }
    }));
  };

  // Agent 1: Sector Researcher
  const runSectorResearcher = async () => {
    updateAgentStatus('sector', 'running');
    try {
      const prompt = `You are a Sector Researcher for Korean (KRX) stocks. Analyze the current Korean market and provide:

1. Top 5 promising sectors in KRX for investment
2. For each sector, list 3-5 specific company ticker symbols (use .KS for KOSPI or .KQ for KOSDAQ format)
3. Brief rationale for each sector

Focus on major liquid companies. Include sectors like: Technology, Manufacturing, Finance, Bio/Pharma, E-commerce, Entertainment.

Respond ONLY with valid JSON in this exact format:
{
  "sectors": [
    {
      "name": "Technology",
      "rationale": "AI boom driving growth",
      "companies": [
        {"ticker": "005930.KS", "name": "Samsung Electronics"},
        {"ticker": "000660.KS", "name": "SK Hynix"}
      ]
    }
  ]
}`;

      const response = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: "claude-sonnet-4-20250514",
          max_tokens: 2000,
          messages: [{ role: "user", content: prompt }]
        })
      });

      const data = await response.json();
      let result = data.content[0].text.replace(/```json\n?/g, "").replace(/```\n?/g, "").trim();
      const parsed = JSON.parse(result);
      
      updateAgentStatus('sector', 'complete', parsed);
      return parsed;
    } catch (err) {
      updateAgentStatus('sector', 'error');
      throw new Error(`Sector Researcher failed: ${err.message}`);
    }
  };

  // Agent 2: Ticker Screener
  const runTickerScreener = async (sectorData) => {
    updateAgentStatus('ticker', 'running');
    try {
      const allTickers = sectorData.sectors.flatMap(s => 
        s.companies.map(c => c.ticker)
      );

      const prompt = `You are a Ticker Screener. Validate these Korean stock tickers: ${allTickers.join(', ')}

For each ticker:
1. Verify it's properly formatted (.KS or .KQ suffix)
2. Confirm it's a major liquid stock
3. Check it's currently tradable (not suspended/delisted)

Respond ONLY with valid JSON:
{
  "validated": [
    {"ticker": "005930.KS", "name": "Samsung Electronics", "exchange": "KOSPI", "status": "active", "valid": true}
  ]
}`;

      const response = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: "claude-sonnet-4-20250514",
          max_tokens: 2000,
          messages: [{ role: "user", content: prompt }]
        })
      });

      const data = await response.json();
      let result = data.content[0].text.replace(/```json\n?/g, "").replace(/```\n?/g, "").trim();
      const parsed = JSON.parse(result);
      
      updateAgentStatus('ticker', 'complete', parsed);
      return parsed;
    } catch (err) {
      updateAgentStatus('ticker', 'error');
      throw new Error(`Ticker Screener failed: ${err.message}`);
    }
  };

  // Agent 3: Fundamental Fetcher
  const runFundamentalFetcher = async (tickers) => {
    updateAgentStatus('fundamental', 'running');
    try {
      const tickerList = tickers.validated.filter(t => t.valid).map(t => t.ticker);
      
      const prompt = `You are a Fundamental Analyst. Generate realistic fundamental data for these Korean stocks: ${tickerList.join(', ')}

For each stock provide:
- Market Cap (in billion KRW)
- P/E Ratio
- P/B Ratio
- ROE (%)
- Revenue Growth (%)
- Debt/Equity Ratio

Use realistic values for major Korean companies. Samsung should have very high market cap, etc.

Respond ONLY with valid JSON:
{
  "fundamentals": [
    {
      "ticker": "005930.KS",
      "marketCap": 400000,
      "pe": 15.2,
      "pb": 1.3,
      "roe": 12.5,
      "revenueGrowth": 8.3,
      "debtToEquity": 0.45
    }
  ]
}`;

      const response = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: "claude-sonnet-4-20250514",
          max_tokens: 3000,
          messages: [{ role: "user", content: prompt }]
        })
      });

      const data = await response.json();
      let result = data.content[0].text.replace(/```json\n?/g, "").replace(/```\n?/g, "").trim();
      const parsed = JSON.parse(result);
      
      updateAgentStatus('fundamental', 'complete', parsed);
      return parsed;
    } catch (err) {
      updateAgentStatus('fundamental', 'error');
      throw new Error(`Fundamental Fetcher failed: ${err.message}`);
    }
  };

  // Agent 4: Valuation Analyst
  const runValuationAnalyst = async (fundamentals) => {
    updateAgentStatus('valuation', 'running');
    try {
      const prompt = `You are a Valuation Analyst using multi-factor scoring. Analyze this fundamental data:

${JSON.stringify(fundamentals, null, 2)}

Score each stock 0-100 based on:
- Value factors (30%): Low P/E, Low P/B
- Quality factors (30%): High ROE, Low Debt
- Growth factors (40%): Revenue growth

Calculate composite score and rank stocks.

Respond ONLY with valid JSON:
{
  "valuations": [
    {
      "ticker": "005930.KS",
      "valueScore": 75,
      "qualityScore": 85,
      "growthScore": 70,
      "compositeScore": 76,
      "rank": 1,
      "rating": "Strong Buy"
    }
  ]
}`;

      const response = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: "claude-sonnet-4-20250514",
          max_tokens: 3000,
          messages: [{ role: "user", content: prompt }]
        })
      });

      const data = await response.json();
      let result = data.content[0].text.replace(/```json\n?/g, "").replace(/```\n?/g, "").trim();
      const parsed = JSON.parse(result);
      
      updateAgentStatus('valuation', 'complete', parsed);
      return parsed;
    } catch (err) {
      updateAgentStatus('valuation', 'error');
      throw new Error(`Valuation Analyst failed: ${err.message}`);
    }
  };

  // Agent 5: Insider Ownership Analyst
  const runInsiderAnalyst = async (tickers) => {
    updateAgentStatus('insider', 'running');
    try {
      const tickerList = tickers.validated.filter(t => t.valid).map(t => t.ticker);
      
      const prompt = `You are an Insider Ownership Analyst. Analyze institutional ownership for: ${tickerList.join(', ')}

For each stock provide:
- Institutional ownership %
- Recent change (+ or -)
- Major holders
- Sentiment (accumulating/neutral/distributing)

Respond ONLY with valid JSON:
{
  "ownership": [
    {
      "ticker": "005930.KS",
      "institutionalOwnership": 52.3,
      "recentChange": 2.1,
      "trend": "accumulating",
      "majorHolders": ["National Pension Service", "BlackRock"],
      "sentiment": "bullish"
    }
  ]
}`;

      const response = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: "claude-sonnet-4-20250514",
          max_tokens: 2500,
          messages: [{ role: "user", content: prompt }]
        })
      });

      const data = await response.json();
      let result = data.content[0].text.replace(/```json\n?/g, "").replace(/```\n?/g, "").trim();
      const parsed = JSON.parse(result);
      
      updateAgentStatus('insider', 'complete', parsed);
      return parsed;
    } catch (err) {
      updateAgentStatus('insider', 'error');
      throw new Error(`Insider Analyst failed: ${err.message}`);
    }
  };

  // Agent 6: Risk Analyst
  const runRiskAnalyst = async (tickers) => {
    updateAgentStatus('risk', 'running');
    try {
      const tickerList = tickers.validated.filter(t => t.valid).map(t => t.ticker);
      
      const prompt = `You are a Risk Analyst. Calculate risk metrics for: ${tickerList.join(', ')}

For each stock provide:
- Volatility (annualized %)
- Beta (vs KOSPI)
- Max Drawdown (%)
- Correlation with market

Then provide portfolio-level metrics.

Respond ONLY with valid JSON:
{
  "risks": [
    {
      "ticker": "005930.KS",
      "volatility": 25.3,
      "beta": 1.05,
      "maxDrawdown": -18.5,
      "correlation": 0.72
    }
  ],
  "portfolioRisk": {
    "expectedVolatility": 18.5,
    "diversificationBenefit": 15.2,
    "concentrationRisk": "moderate"
  }
}`;

      const response = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: "claude-sonnet-4-20250514",
          max_tokens: 2500,
          messages: [{ role: "user", content: prompt }]
        })
      });

      const data = await response.json();
      let result = data.content[0].text.replace(/```json\n?/g, "").replace(/```\n?/g, "").trim();
      const parsed = JSON.parse(result);
      
      updateAgentStatus('risk', 'complete', parsed);
      return parsed;
    } catch (err) {
      updateAgentStatus('risk', 'error');
      throw new Error(`Risk Analyst failed: ${err.message}`);
    }
  };

  // Agent 7: Allocator (Kelly Criterion)
  const runAllocator = async (valuations, risks) => {
    updateAgentStatus('allocator', 'running');
    try {
      const prompt = `You are an Allocator using Kelly Criterion. Given:

Valuations: ${JSON.stringify(valuations)}
Risks: ${JSON.stringify(risks)}

Apply Kelly Criterion for position sizing:
- f* = (bp - q) / b
- Use fractional Kelly (0.25x) for safety
- Max position size: 15%
- Min position size: 3%
- Reserve 10% cash

Select top 8-10 stocks and allocate capital.

Respond ONLY with valid JSON:
{
  "allocations": [
    {
      "ticker": "005930.KS",
      "allocationPercent": 12.5,
      "kellyFraction": 0.25,
      "expectedReturn": 15.2,
      "rationale": "High quality, moderate risk"
    }
  ],
  "cashReserve": 10.0,
  "totalAllocated": 90.0
}`;

      const response = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: "claude-sonnet-4-20250514",
          max_tokens: 3000,
          messages: [{ role: "user", content: prompt }]
        })
      });

      const data = await response.json();
      let result = data.content[0].text.replace(/```json\n?/g, "").replace(/```\n?/g, "").trim();
      const parsed = JSON.parse(result);
      
      updateAgentStatus('allocator', 'complete', parsed);
      return parsed;
    } catch (err) {
      updateAgentStatus('allocator', 'error');
      throw new Error(`Allocator failed: ${err.message}`);
    }
  };

  // Agent 8: Trade Planner
  const runTradePlanner = async (allocations, tickers) => {
    updateAgentStatus('trade', 'running');
    try {
      const prompt = `You are a Trade Planner. Create executable orders for:

Allocations: ${JSON.stringify(allocations)}
Portfolio Value: 100,000,000 KRW (100M KRW)

For each position:
- Calculate exact shares to buy
- Estimate current price (realistic for Korean stocks)
- Set limit price with 1% slippage tolerance
- Calculate total cost including 0.3% fees

Respond ONLY with valid JSON:
{
  "orders": [
    {
      "ticker": "005930.KS",
      "action": "BUY",
      "shares": 150,
      "estimatedPrice": 72000,
      "limitPrice": 72720,
      "orderValue": 10908000,
      "fees": 32724,
      "totalCost": 10940724,
      "priority": 1
    }
  ],
  "totalInvestment": 90000000,
  "estimatedFees": 270000
}`;

      const response = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: "claude-sonnet-4-20250514",
          max_tokens: 3000,
          messages: [{ role: "user", content: prompt }]
        })
      });

      const data = await response.json();
      let result = data.content[0].text.replace(/```json\n?/g, "").replace(/```\n?/g, "").trim();
      const parsed = JSON.parse(result);
      
      updateAgentStatus('trade', 'complete', parsed);
      return parsed;
    } catch (err) {
      updateAgentStatus('trade', 'error');
      throw new Error(`Trade Planner failed: ${err.message}`);
    }
  };

  // Agent 9: Rebalancing Agent
  const runRebalancingAgent = async (allocations, valuations) => {
    updateAgentStatus('rebalance', 'running');
    try {
      const prompt = `You are a Rebalancing Agent. This is a NEW portfolio (no existing holdings).

Recommended allocations: ${JSON.stringify(allocations)}

Provide:
1. Initial buy recommendations
2. When to rebalance (quarterly, semi-annual, etc.)
3. Rebalancing thresholds
4. What conditions would trigger selling

Respond ONLY with valid JSON:
{
  "initialRecommendation": "Buy all allocated positions",
  "rebalanceFrequency": "Quarterly",
  "rebalanceThreshold": 5,
  "sellTriggers": [
    "Allocation drift > 5%",
    "Fundamental deterioration",
    "Valuation score drops below 60"
  ],
  "nextReviewDate": "2025-01-15",
  "monitoring": [
    {
      "ticker": "005930.KS",
      "action": "BUY",
      "currentAllocation": 0,
      "targetAllocation": 12.5,
      "reason": "Initial purchase per allocation strategy"
    }
  ]
}`;

      const response = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          model: "claude-sonnet-4-20250514",
          max_tokens: 2500,
          messages: [{ role: "user", content: prompt }]
        })
      });

      const data = await response.json();
      let result = data.content[0].text.replace(/```json\n?/g, "").replace(/```\n?/g, "").trim();
      const parsed = JSON.parse(result);
      
      updateAgentStatus('rebalance', 'complete', parsed);
      return parsed;
    } catch (err) {
      updateAgentStatus('rebalance', 'error');
      throw new Error(`Rebalancing Agent failed: ${err.message}`);
    }
  };

  const runAllAgents = async () => {
    setRunning(true);
    setError(null);
    setResults(null);

    try {
      // Run all agents in parallel where possible
      const sectorData = await runSectorResearcher();
      
      // These can run in parallel after sector research
      const [tickerData, insiderData] = await Promise.all([
        runTickerScreener(sectorData),
        runInsiderAnalyst(sectorData)
      ]);

      // These depend on ticker validation
      const [fundamentalData, riskData] = await Promise.all([
        runFundamentalFetcher(tickerData),
        runRiskAnalyst(tickerData)
      ]);

      // Valuation depends on fundamentals
      const valuationData = await runValuationAnalyst(fundamentalData);

      // Allocation depends on valuation and risk
      const allocationData = await runAllocator(valuationData, riskData);

      // These can run in parallel
      const [tradeData, rebalanceData] = await Promise.all([
        runTradePlanner(allocationData, tickerData),
        runRebalancingAgent(allocationData, valuationData)
      ]);

      // Compile final results
      const finalResults = {
        sectors: sectorData,
        tickers: tickerData,
        fundamentals: fundamentalData,
        valuations: valuationData,
        ownership: insiderData,
        risks: riskData,
        allocations: allocationData,
        trades: tradeData,
        rebalancing: rebalanceData,
        timestamp: new Date().toISOString()
      };

      setResults(finalResults);
    } catch (err) {
      setError(err.message);
    } finally {
      setRunning(false);
    }
  };

  const getStatusIcon = (status) => {
    if (status === 'complete') return '✓';
    if (status === 'running') return '⟳';
    if (status === 'error') return '✗';
    return '○';
  };

  const getStatusColor = (status) => {
    if (status === 'complete') return 'text-green-600';
    if (status === 'running') return 'text-blue-600';
    if (status === 'error') return 'text-red-600';
    return 'text-gray-400';
  };

  const agents = [
    { id: 'sector', name: 'Sector Researcher', icon: TrendingUp },
    { id: 'ticker', name: 'Ticker Screener', icon: BarChart3 },
    { id: 'fundamental', name: 'Fundamental Fetcher', icon: DollarSign },
    { id: 'valuation', name: 'Valuation Analyst', icon: Target },
    { id: 'insider', name: 'Insider Ownership', icon: Users },
    { id: 'risk', name: 'Risk Analyst', icon: Shield },
    { id: 'allocator', name: 'Allocator (Kelly)', icon: TrendingUp },
    { id: 'trade', name: 'Trade Planner', icon: Calendar },
    { id: 'rebalance', name: 'Rebalancing Agent', icon: RefreshCw }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-8 mb-6 border border-white/20">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-4xl font-bold text-white mb-2">AI Investor System</h1>
              <p className="text-blue-200">9-Agent Parallel Portfolio Builder for KRX</p>
            </div>
            <button
              onClick={runAllAgents}
              disabled={running}
              className="flex items-center gap-2 bg-gradient-to-r from-blue-500 to-purple-600 text-white px-8 py-4 rounded-xl font-semibold hover:from-blue-600 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg hover:shadow-xl"
            >
              <PlayCircle size={24} />
              {running ? 'Running...' : 'Generate Portfolio'}
            </button>
          </div>
        </div>

        {/* Agent Status Grid */}
        <div className="grid grid-cols-3 gap-4 mb-6">
          {agents.map((agent) => {
            const Icon = agent.icon;
            const status = agentStatus[agent.id]?.status || 'pending';
            return (
              <div
                key={agent.id}
                className="bg-white/10 backdrop-blur-lg rounded-xl p-4 border border-white/20"
              >
                <div className="flex items-center gap-3">
                  <div className={`${getStatusColor(status)} text-2xl font-bold`}>
                    {getStatusIcon(status)}
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center gap-2 text-white font-semibold">
                      <Icon size={18} />
                      <span className="text-sm">{agent.name}</span>
                    </div>
                    <div className="text-xs text-blue-200 mt-1">
                      {status === 'complete' && 'Complete'}
                      {status === 'running' && 'Processing...'}
                      {status === 'error' && 'Error'}
                      {status === 'pending' && 'Waiting...'}
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Error Display */}
        {error && (
          <div className="bg-red-500/20 backdrop-blur-lg rounded-xl p-6 mb-6 border border-red-500/50">
            <h3 className="text-red-200 font-semibold mb-2">Error Occurred</h3>
            <p className="text-red-100 text-sm">{error}</p>
          </div>
        )}

        {/* Results Display */}
        {results && (
          <div className="space-y-6">
            {/* Portfolio Summary */}
            <div className="bg-gradient-to-br from-green-500/20 to-blue-500/20 backdrop-blur-lg rounded-2xl p-8 border border-white/30">
              <h2 className="text-3xl font-bold text-white mb-6">📊 Recommended Portfolio</h2>
              
              <div className="grid grid-cols-2 gap-6 mb-6">
                <div className="bg-white/10 rounded-xl p-4">
                  <div className="text-blue-200 text-sm mb-1">Total Positions</div>
                  <div className="text-3xl font-bold text-white">
                    {results.allocations.allocations.length}
                  </div>
                </div>
                <div className="bg-white/10 rounded-xl p-4">
                  <div className="text-blue-200 text-sm mb-1">Cash Reserve</div>
                  <div className="text-3xl font-bold text-white">
                    {results.allocations.cashReserve}%
                  </div>
                </div>
              </div>

              {/* Individual Positions */}
              <div className="space-y-3">
                {results.trades.orders.map((order, idx) => {
                  const allocation = results.allocations.allocations.find(a => a.ticker === order.ticker);
                  const valuation = results.valuations.valuations.find(v => v.ticker === order.ticker);
                  
                  return (
                    <div key={idx} className="bg-white/10 backdrop-blur rounded-xl p-4">
                      <div className="flex items-center justify-between mb-2">
                        <div className="flex items-center gap-3">
                          <div className="text-2xl font-bold text-white">#{idx + 1}</div>
                          <div>
                            <div className="text-white font-bold">{order.ticker}</div>
                            <div className="text-blue-200 text-sm">
                              {valuation?.rating || 'Strong Buy'}
                            </div>
                          </div>
                        </div>
                        <div className="text-right">
                          <div className="text-2xl font-bold text-green-400">
                            {allocation?.allocationPercent}%
                          </div>
                          <div className="text-blue-200 text-sm">
                            Score: {valuation?.compositeScore || 'N/A'}
                          </div>
                        </div>
                      </div>
                      
                      <div className="grid grid-cols-3 gap-4 text-sm mt-3 pt-3 border-t border-white/20">
                        <div>
                          <div className="text-blue-300">Shares</div>
                          <div className="text-white font-semibold">{order.shares}</div>
                        </div>
                        <div>
                          <div className="text-blue-300">Price</div>
                          <div className="text-white font-semibold">
                            ₩{order.estimatedPrice.toLocaleString()}
                          </div>
                        </div>
                        <div>
                          <div className="text-blue-300">Total Cost</div>
                          <div className="text-white font-semibold">
                            ₩{order.totalCost.toLocaleString()}
                          </div>
                        </div>
                      </div>
                      
                      <div className="mt-3 text-sm text-blue-100 bg-blue-500/20 rounded p-2">
                        {allocation?.rationale}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Risk Metrics */}
            <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 border border-white/20">
              <h3 className="text-xl font-bold text-white mb-4">🛡️ Portfolio Risk Metrics</h3>
              <div className="grid grid-cols-3 gap-4">
                <div className="bg-white/5 rounded-lg p-4">
                  <div className="text-blue-200 text-sm mb-1">Expected Volatility</div>
                  <div className="text-2xl font-bold text-white">
                    {results.risks.portfolioRisk.expectedVolatility}%
                  </div>
                </div>
                <div className="bg-white/5 rounded-lg p-4">
                  <div className="text-blue-200 text-sm mb-1">Diversification Benefit</div>
                  <div className="text-2xl font-bold text-green-400">
                    {results.risks.portfolioRisk.diversificationBenefit}%
                  </div>
                </div>
                <div className="bg-white/5 rounded-lg p-4">
                  <div className="text-blue-200 text-sm mb-1">Concentration Risk</div>
                  <div className="text-2xl font-bold text-yellow-400">
                    {results.risks.portfolioRisk.concentrationRisk}
                  </div>
                </div>
              </div>
            </div>

            {/* Rebalancing Strategy */}
            <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6 border border-white/20">
              <h3 className="text-xl font-bold text-white mb-4">🔄 Rebalancing Strategy</h3>
              <div className="space-y-3">
                <div className="flex items-center gap-3 text-white">
                  <div className="w-32 text-blue-200">Frequency:</div>
                  <div className="font-semibold">{results.rebalancing.rebalanceFrequency}</div>
                </div>
                <div className="flex items-center gap-3 text-white">
                  <div className="w-32 text-blue-200">Threshold:</div>
                  <div className="font-semibold">{results.rebalancing.rebalanceThreshold}% drift</div>
                </div>
                <div className="flex items-center gap-3 text-white">
                  <div className="w-32 text-blue-200">Next Review:</div>
                  <div className="font-semibold">{results.rebalancing.nextReviewDate}</div>
                </div>
                <div className="mt-4">
                  <div className="text-blue-200 mb-2">Sell Triggers:</div>
                  <div className="space-y-1">
                    {results.rebalancing.sellTriggers.map((trigger, idx) => (
                      <div key={idx} className="text-white text-sm bg-white/5 rounded px-3 py-2">
                        • {trigger}
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            {/* Disclaimer */}
            <div className="bg-yellow-500/20 backdrop-blur-lg rounded-xl p-4 border border-yellow-500/50">
              <p className="text-yellow-100 text-sm">
                ⚠️ <strong>Disclaimer:</strong> This is an AI-generated portfolio for educational purposes only. 
                Not financial advice. Consult with licensed financial advisors before making investment decisions. 
                Past performance does not guarantee future results.
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default AIInvestorSystem;