import csv
import json
from pathlib import Path
import streamlit as st


st.set_page_config(
    page_title="PaperTradingBot — Мониторинг",
    layout="wide",
)

ROOT_DIR = Path(__file__).resolve().parent
HISTORY_DIR = ROOT_DIR / "TradingHistory"
CONFIG_PATH = ROOT_DIR / "config.json"


def load_bot_config() -> dict:
    """Безопасное чтение публичных параметров из config.json."""
    if not CONFIG_PATH.exists():
        return {}
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)
            return {
                "bot_id": data.get("bot_id", "Нет данных"),
                "initial_cash": data.get("initial_cash", "Нет данных"),
                "commission": data.get("commission", "Нет данных"),
            }
    except Exception:
        return {}


def get_registered_bots() -> list[str]:
    """Поиск директорий роботов в TradingHistory."""
    if not HISTORY_DIR.exists():
        return []
    return sorted([d.name for d in HISTORY_DIR.iterdir() if d.is_dir()])


def read_csv_records(file_path: Path) -> list[dict]:
    """Чтение записей из CSV-файла без блокировки записи."""
    if not file_path.exists() or file_path.stat().st_size == 0:
        return []
    with open(file_path, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def main() -> None:
    st.title("Панель мониторинга PaperTradingBot")
    st.caption("Независимый модуль наблюдения за состоянием торговых роботов")

    bots = get_registered_bots()
    config = load_bot_config()

    if not bots and config.get("bot_id") != "Нет данных":
        bots = [config["bot_id"]]

    if not bots:
        st.warning("Роботы не найдены. Запустите торгового робота",
                   "для формирования директории TradingHistory.")
        return

    selected_bot = st.sidebar.selectbox("Выберите робота", bots)
    st.sidebar.markdown("---")
    if st.sidebar.button("Обновить данные"):
        st.rerun()

    bot_dir = HISTORY_DIR / selected_bot
    trades = read_csv_records(bot_dir / "trades.csv")
    equity_records = read_csv_records(bot_dir / "equity.csv")

    last_equity = equity_records[-1] if equity_records else {}
    last_activity = (
        last_equity.get("timestamp")
        or (trades[-1].get("timestamp") if trades else None)
        or "Нет данных"
    )

    st.subheader(f"Состояние робота: {selected_bot}")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Количество сделок", len(trades) if trades else "Нет данных")
    col2.metric("Стоимость портфеля", last_equity.get("equity", "Нет данных"))
    col3.metric("Доступные средства", last_equity.get("cash", "Нет данных"))
    col4.metric("Текущий PnL", last_equity.get("pnl", "Нет данных"))

    st.markdown(f"**Последняя зафиксированная активность:** `{last_activity}`")
    st.markdown("---")

    tab_trades, tab_equity = st.tabs(["История сделок", "Динамика портфеля"])

    with tab_trades:
        if trades:
            st.dataframe(trades, width="stretch")
        else:
            st.info("Нет данных по совершённым сделкам.")

    with tab_equity:
        if equity_records:
            st.dataframe(equity_records, width="stretch")
        else:
            st.info("Нет данных по оценке портфеля.")


if __name__ == "__main__":
    main()
