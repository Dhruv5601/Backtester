import pandas as pd
from datetime import date, timedelta

from src import strategy, backtester, performance, visualization, data


def run_backtest(
    period="10y",
    initial_capital=100000,
    start_date=None,
    end_date=None,
    ticker="SPY"
):
    ticker = ticker.strip().upper() if isinstance(ticker, str) else ""

    if not ticker:
        raise ValueError("Please enter a valid stock ticker.")

    years = {"1y": 1, "3y": 3, "5y": 5, "10y": 10}
    window_start = None
    window_end = None

    if period == "custom":
        if not start_date or not end_date:
            raise ValueError(
                "Start date and end date are required for a custom backtest."
            )

        window_start = date.fromisoformat(start_date)
        window_end = date.fromisoformat(end_date)

        if window_start >= window_end:
            raise ValueError("End date must be after the start date.")

        if window_end > date.today():
            raise ValueError("End date cannot be in the future.")
    elif period in years:
        window_end = date.today()
        window_start = (
            pd.Timestamp(window_end) - pd.DateOffset(years=years[period])
        ).date()
    elif period != "max":
        raise ValueError("Please select a valid backtest period.")

    if period == "max":
        df = data.download_data(period="max", ticker=ticker)
    else:
        # Load an extra year so the 50-day average is ready on day one.
        df = data.download_data(
            start=(window_start - timedelta(days=365)).isoformat(),
            end=window_end.isoformat(),
            ticker=ticker
        )

    data.validate_data(df, ticker=ticker)

    # Calculate indicators and signals using warm-up data.
    strategy.calculate_moving_averages(df)
    strategy.generate_signals(df)

    # Score only days where the 50-day average exists, so the strategy
    # and the benchmark start on the same footing.
    df = df.loc[df["MA_50"].notna()]

    if period != "max":
        df = df.loc[
            (df.index >= pd.Timestamp(window_start)) &
            (df.index <= pd.Timestamp(window_end))
        ]

    df = df.copy()

    if len(df) < 2:
        raise ValueError(
            "Not enough market data for this date range. "
            "Select a wider range."
        )

    # Start position tracking from the beginning of the
    # actual backtest period, not the warm-up period.
    strategy.generate_positions(df)

    df, trades_df = backtester.run_backtest(
        df,
        initial_capital=initial_capital
    )

    performance_report = performance.calculate_performance(
        df,
        initial_capital=initial_capital
    )

    dict2, trade_performance = performance.calculate_trade_statistics(
        trades_df
    )

    performance_report = pd.DataFrame(performance_report)
    performance_report.set_index("Performance", inplace=True)

    trade_stats_df = pd.DataFrame(dict2)
    trade_stats_df.set_index("Benchmark", inplace=True)

    return (
        df,
        trades_df,
        performance_report,
        trade_stats_df,
        trade_performance
    )


if __name__ == "__main__":
    from src.pdf_report import generate_pdf_report

    results = run_backtest(
        period="10y",
        initial_capital=100000,
        ticker="AAPL"
    )

    (
        df,
        trades_df,
        performance_report,
        trade_stats_df,
        trade_performance
    ) = results

    generate_pdf_report(
        "backtest_report.pdf",
        "AAPL",
        df.index.min().date(),
        df.index.max().date(),
        100000,
        performance_report,
        trade_stats_df,
        trades_df,
        df
    )