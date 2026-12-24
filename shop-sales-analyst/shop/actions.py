"""Plain-rule advice. No AI: each action is a check on the numbers with a rupee figure attached."""

from dataclasses import dataclass

import pandas as pd

from .money import inr


@dataclass
class Action:
    kind: str      # critical | warning | good
    tag: str
    title: str
    detail: str
    value: str
    value_label: str


def _names(items, limit=3) -> str:
    items = list(items)
    more = len(items) - limit
    return ", ".join(items[:limit]) + (f" and {more} more" if more > 0 else "")


def build(kpis: pd.Series, products: pd.DataFrame, stock: pd.DataFrame, weekdays: pd.DataFrame,
          idle_days: int = 45, period_days: int = 28) -> list[Action]:
    out: list[Action] = []

    losing = products[(products["profit"] < 0) & (products["units"] > 0)].sort_values("profit")
    if len(losing):
        out.append(Action("critical", "Losing money", "Raise the price of items sold below cost",
                          f"{_names(losing['product'])}. Check the cost in your file first.",
                          inr(-losing["profit"].sum()), "lost in this period"))

    low = stock[(stock["stock"].notna()) & (stock["days_left"] <= 7) & (stock["sales_per_day"] > 0)]
    if len(low):
        low = low.sort_values("sales_per_day", ascending=False)
        out.append(Action("warning", "Running out", "Reorder these items this week",
                          f"{_names(low['product'])}. Each has 7 days of stock or less.",
                          inr(low["sales_per_day"].sum() * 7), "sold per week by these items"))

    slow = stock[(stock["days_since_sale"] >= idle_days) & (stock["stock_value"] > 0)]
    if len(slow):
        slow = slow.sort_values("stock_value", ascending=False)
        out.append(Action("warning", "Stuck stock", "Clear items that stopped selling",
                          f"{_names(slow['product'])}. No sale in {idle_days} days: discount, bundle or return them.",
                          inr(slow["stock_value"].sum()), "cash tied up"))

    margin = kpis["margin"]
    if pd.notna(margin) and margin > 0:
        thin = products[(products["sales_rank"] <= 10) & (products["margin"] >= 0)
                        & (products["margin"] < margin / 2)]
        if len(thin):
            out.append(Action("warning", "Thin margin", "Review prices on busy, low-profit items",
                              f"{_names(thin['product'])}. A 3% price rise would add this much if you sell the same quantity.",
                              inr(thin["revenue"].sum() * 0.03), "possible extra profit"))

    # Needs at least four of each weekday to mean anything.
    if period_days >= 28 and len(weekdays) == 7 and weekdays["average_sales"].mean() > 0:
        best = weekdays.loc[weekdays["average_sales"].idxmax()]
        lift = best["average_sales"] / weekdays["average_sales"].mean() - 1
        if lift >= 0.15:
            day = DAYS[int(best["day_number"]) - 1]
            out.append(Action("good", "Best day", f"Be fully stocked and staffed on {day}s",
                              f"{day} sells {lift:.0%} more than your average day.",
                              inr(best["average_sales"]), f"average {day}"))
    return out[:4]


DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
