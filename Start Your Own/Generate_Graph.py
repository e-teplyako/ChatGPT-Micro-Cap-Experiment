"""Plot ChatGPT portfolio performance against the S&P 500.

The script loads logged portfolio equity, fetches S&P 500 data, and
renders a comparison chart. Core behaviour remains unchanged; the code
is simply reorganised and commented for clarity.
"""

import matplotlib.pyplot as plt
import pandas as pd
import moexalgo as moex

DATA_DIR = "Start Your Own"
PORTFOLIO_CSV = f"{DATA_DIR}/chatgpt_portfolio_update.csv"
BASELINE_DATE = pd.Timestamp("2025-06-27")
BASELINE_EQUITY = 30000


def load_portfolio_totals() -> pd.DataFrame:
    """Load portfolio equity history including a baseline row."""
    chatgpt_df = pd.read_csv(PORTFOLIO_CSV)
    chatgpt_totals = chatgpt_df[chatgpt_df["ticker"] == "TOTAL"].copy()
    chatgpt_totals["date"] = pd.to_datetime(chatgpt_totals["date"])

    baseline_row = pd.DataFrame({"date": [BASELINE_DATE], "total_equity": [BASELINE_EQUITY]})
    return pd.concat([baseline_row, chatgpt_totals], ignore_index=True).sort_values("date")


def download_imoex(start_date: pd.Timestamp, end_date: pd.Timestamp) -> pd.DataFrame:
    """Download S&P 500 prices and normalise to a $100 baseline."""
    ticker = moex.Ticker("IMOEX")
    imoex = ticker.candles(start=start_date, end=end_date + pd.Timedelta(days=1), period=24)
    imoex = imoex.reset_index()
    if isinstance(imoex.columns, pd.MultiIndex):
        imoex.columns = imoex.columns.get_level_values(0)
    imoex["normalized"] = imoex["close"] / imoex["close"].iloc[0] * 100
    return imoex

def main() -> None:
    """Generate and display the comparison graph."""
    chatgpt_totals = load_portfolio_totals()
    chatgpt_totals["total_equity"] = pd.to_numeric(chatgpt_totals["total_equity"], errors="coerce")
    chatgpt_totals["normalized"] = chatgpt_totals["total_equity"] / chatgpt_totals["total_equity"].iloc[0] * 100

    end_date = chatgpt_totals["date"].max()
    imoex = download_imoex(BASELINE_DATE, end_date)

    plt.figure(figsize=(12, 6))
    plt.style.use("seaborn-v0_8-whitegrid")
    plt.plot(
        chatgpt_totals["date"],
        chatgpt_totals["normalized"],
        label="ChatGPT",
        marker="o",
        color="blue",
        linewidth=2,
    )
    plt.plot(
        imoex["end"],
        imoex["normalized"],
        label="IMOEX",
        marker="o",
        color="orange",
        linestyle="--",
        linewidth=2,
    )

    final_date = chatgpt_totals["date"].iloc[-1]
    final_chatgpt = float(chatgpt_totals["normalized"].iloc[-1])
    final_spx = imoex["normalized"].iloc[-1]

    plt.text(final_date, final_chatgpt + 0.3, f"{final_chatgpt - 100:.1f}%", color="blue", fontsize=12)
    plt.text(final_date, final_spx + 0.9, f"{final_spx - 100:.1f}%", color="orange", fontsize=12)

    plt.title("Портфель ChatGPT vs. IMOEX")
    plt.xlabel("Дата")
    plt.ylabel("Стоимость инвестиций")
    plt.xticks(rotation=15)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()

