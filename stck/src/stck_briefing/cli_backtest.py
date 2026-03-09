from __future__ import annotations

from .backtest import build_backtest_report


def main() -> None:
    path = build_backtest_report()
    print(path)
