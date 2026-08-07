-- ForexGPT AI Trading Agent star schema
-- Dialect: PostgreSQL-compatible SQL

CREATE SCHEMA IF NOT EXISTS forexgpt;
SET search_path TO forexgpt;

CREATE TABLE IF NOT EXISTS dim_currency_pair (
    pair_id INTEGER PRIMARY KEY,
    pair_name VARCHAR(16) NOT NULL UNIQUE,
    base_currency CHAR(3) NOT NULL,
    quote_currency CHAR(3) NOT NULL,
    region VARCHAR(32),
    pip_size NUMERIC(12, 8) NOT NULL DEFAULT 0.0001
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_key INTEGER PRIMARY KEY,
    calendar_date DATE NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month INTEGER NOT NULL,
    month_name VARCHAR(12) NOT NULL,
    day_of_month INTEGER NOT NULL,
    day_of_week INTEGER NOT NULL,
    day_name VARCHAR(12) NOT NULL,
    is_month_start BOOLEAN NOT NULL,
    is_month_end BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_time (
    time_key INTEGER PRIMARY KEY,
    hour INTEGER NOT NULL,
    minute INTEGER NOT NULL,
    session VARCHAR(32) NOT NULL,
    is_overlap BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_strategy (
    strategy_id SERIAL PRIMARY KEY,
    strategy_name VARCHAR(64) NOT NULL UNIQUE,
    strategy_type VARCHAR(32) NOT NULL,
    risk_level VARCHAR(16) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_parameter (
    parameter_id SERIAL PRIMARY KEY,
    parameter_name VARCHAR(64) NOT NULL UNIQUE,
    parameter_value NUMERIC(18, 6) NOT NULL,
    unit VARCHAR(32),
    description TEXT
);

CREATE TABLE IF NOT EXISTS fact_market_data (
    market_data_id BIGSERIAL PRIMARY KEY,
    pair_id INTEGER NOT NULL REFERENCES dim_currency_pair(pair_id),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    time_key INTEGER NOT NULL REFERENCES dim_time(time_key),
    datetime_key TIMESTAMP NOT NULL,
    open NUMERIC(18, 8) NOT NULL,
    high NUMERIC(18, 8) NOT NULL,
    low NUMERIC(18, 8) NOT NULL,
    close NUMERIC(18, 8) NOT NULL,
    volume NUMERIC(18, 2) NOT NULL,
    spread NUMERIC(12, 4) NOT NULL,
    return1 NUMERIC(18, 10),
    ema_20 NUMERIC(18, 8),
    rsi_14 NUMERIC(18, 8),
    macd_hist NUMERIC(18, 8),
    atr_14 NUMERIC(18, 8),
    adx_14 NUMERIC(18, 8),
    bb_pctb NUMERIC(18, 8),
    vwap NUMERIC(18, 8),
    UNIQUE(pair_id, datetime_key)
);

CREATE TABLE IF NOT EXISTS fact_signals (
    signal_id BIGSERIAL PRIMARY KEY,
    pair_id INTEGER NOT NULL REFERENCES dim_currency_pair(pair_id),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    time_key INTEGER NOT NULL REFERENCES dim_time(time_key),
    datetime_key TIMESTAMP NOT NULL,
    signal_type VARCHAR(16) NOT NULL,
    direction INTEGER NOT NULL CHECK (direction IN (-1, 0, 1)),
    technical_score NUMERIC(12, 8),
    ml_prob_up NUMERIC(12, 8),
    ml_score NUMERIC(12, 8),
    ensemble_score NUMERIC(12, 8),
    confidence NUMERIC(7, 3),
    stop_loss NUMERIC(18, 8),
    take_profit NUMERIC(18, 8),
    risk_reward NUMERIC(12, 6),
    suggested_units NUMERIC(18, 2),
    future_return NUMERIC(18, 10)
);

CREATE TABLE IF NOT EXISTS fact_trades (
    trade_id BIGINT PRIMARY KEY,
    pair_id INTEGER NOT NULL REFERENCES dim_currency_pair(pair_id),
    strategy_id INTEGER NOT NULL REFERENCES dim_strategy(strategy_id),
    date_key INTEGER NOT NULL REFERENCES dim_date(date_key),
    time_key INTEGER NOT NULL REFERENCES dim_time(time_key),
    signal_type VARCHAR(16) NOT NULL,
    direction VARCHAR(8) NOT NULL CHECK (direction IN ('LONG', 'SHORT')),
    entry_price NUMERIC(18, 8) NOT NULL,
    exit_price NUMERIC(18, 8),
    entry_datetime TIMESTAMP NOT NULL,
    exit_datetime TIMESTAMP,
    position_size NUMERIC(18, 2) NOT NULL,
    pnl NUMERIC(18, 2) NOT NULL,
    pnl_pips NUMERIC(18, 4) NOT NULL,
    holding_days NUMERIC(12, 4),
    commission NUMERIC(18, 2),
    is_open BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS fact_mc_scenarios (
    scenario_id BIGINT PRIMARY KEY,
    parallel_shift NUMERIC(18, 8),
    vol_shock NUMERIC(18, 8),
    corr_shock NUMERIC(18, 8),
    eurusd_pnl NUMERIC(18, 2),
    usdjpy_pnl NUMERIC(18, 2),
    gbpusd_pnl NUMERIC(18, 2),
    portfolio_pnl NUMERIC(18, 2)
);

CREATE TABLE IF NOT EXISTS fact_model_results (
    model_result_id BIGSERIAL PRIMARY KEY,
    model_name VARCHAR(64) NOT NULL,
    train_start TIMESTAMP,
    train_end TIMESTAMP,
    test_start TIMESTAMP,
    test_end TIMESTAMP,
    accuracy NUMERIC(12, 8),
    precision_score NUMERIC(12, 8),
    recall NUMERIC(12, 8),
    f1 NUMERIC(12, 8),
    roc_auc NUMERIC(12, 8),
    feature_count INTEGER,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS fact_rl_episodes (
    episode_id BIGSERIAL PRIMARY KEY,
    agent_name VARCHAR(64) NOT NULL,
    episode_number INTEGER NOT NULL,
    episode_reward NUMERIC(18, 8),
    episode_pnl NUMERIC(18, 2),
    max_drawdown NUMERIC(18, 8),
    win_rate NUMERIC(12, 8),
    sharpe_ratio NUMERIC(12, 8),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_market_pair_time ON fact_market_data(pair_id, datetime_key);
CREATE INDEX IF NOT EXISTS idx_signals_pair_time ON fact_signals(pair_id, datetime_key);
CREATE INDEX IF NOT EXISTS idx_signals_signal_type ON fact_signals(signal_type);
CREATE INDEX IF NOT EXISTS idx_trades_pair_strategy ON fact_trades(pair_id, strategy_id);
CREATE INDEX IF NOT EXISTS idx_trades_entry_datetime ON fact_trades(entry_datetime);
CREATE INDEX IF NOT EXISTS idx_mc_portfolio_pnl ON fact_mc_scenarios(portfolio_pnl);

CREATE OR REPLACE VIEW vw_signal_monitor AS
SELECT
    s.datetime_key,
    p.pair_name,
    s.signal_type,
    s.direction,
    s.confidence,
    s.technical_score,
    s.ml_prob_up,
    s.ensemble_score,
    s.stop_loss,
    s.take_profit,
    s.risk_reward
FROM fact_signals s
JOIN dim_currency_pair p ON p.pair_id = s.pair_id;

CREATE OR REPLACE VIEW vw_strategy_performance AS
SELECT
    cp.pair_name,
    st.strategy_name,
    COUNT(*) AS trades,
    SUM(t.pnl) AS total_pnl,
    AVG(t.pnl) AS average_pnl,
    AVG(CASE WHEN t.pnl > 0 THEN 1.0 ELSE 0.0 END) AS win_rate,
    SUM(CASE WHEN t.pnl > 0 THEN t.pnl ELSE 0 END) AS gross_profit,
    ABS(SUM(CASE WHEN t.pnl < 0 THEN t.pnl ELSE 0 END)) AS gross_loss
FROM fact_trades t
JOIN dim_currency_pair cp ON cp.pair_id = t.pair_id
JOIN dim_strategy st ON st.strategy_id = t.strategy_id
GROUP BY cp.pair_name, st.strategy_name;

