"""Synthetic construction procurement analytics: temporal price-exception demo."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent / "outputs"
OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(42)
categories = ["Cement", "Steel", "Timber", "MEP"]
base_price = {"Cement": 120, "Steel": 850, "Timber": 300, "MEP": 500}
months = pd.date_range("2023-01-01", periods=24, freq="MS")
dates = np.repeat(months, 80)
category = np.tile(np.repeat(categories, 20), 24)
n = len(dates)
month_index = np.repeat(np.arange(24), 80)
base = pd.Series(category).map(base_price).to_numpy()
injected = (month_index >= 18) & (rng.random(n) < 0.08)
normal_price = base * (1 + rng.normal(0, 0.05, n))
spike_price = base * (1 + rng.uniform(0.10, 0.30, n))
price = np.where(injected, spike_price, normal_price).round(2)
quantity = rng.integers(5, 101, n)
supplier = rng.choice(["Supplier A", "Supplier B", "Supplier C", "Supplier D"], n)
orders = pd.DataFrame({"order_id": np.arange(1, n + 1), "month": dates, "category": category, "supplier": supplier, "quantity": quantity, "unit_price": price, "injected_spike": injected})
orders["amount"] = (orders["quantity"] * orders["unit_price"]).round(2)
assert orders["order_id"].is_unique and (orders["unit_price"] > 0).all()
orders.to_csv(OUT / "synthetic_orders.csv", index=False)

# Fit only on historical months; hold out the final six months.
train = orders[orders["month"] < months[18]].copy()
test = orders[orders["month"] >= months[18]].copy()
baseline = train.groupby("category")["unit_price"].agg(median="median", mad=lambda s: (s - s.median()).abs().median()).reset_index()
assert len(train) == 1440 and len(test) == 480 and (baseline["mad"] > 0).all()
scored = test.merge(baseline, on="category", validate="many_to_one")
scored["robust_z"] = 0.6745 * (scored["unit_price"] - scored["median"]) / scored["mad"]
scored["review"] = scored["robust_z"] > 3.5
tp = int((scored["review"] & scored["injected_spike"]).sum())
fp = int((scored["review"] & ~scored["injected_spike"]).sum())
fn = int((~scored["review"] & scored["injected_spike"]).sum())
precision = tp / (tp + fp) if tp + fp else 0.0
recall = tp / (tp + fn) if tp + fn else 0.0
assert tp + fp + int((~scored["review"]).sum()) == len(test)
baseline.to_csv(OUT / "baseline.csv", index=False)
scored.to_csv(OUT / "holdout_scored.csv", index=False)
queue = scored.loc[scored["review"], ["order_id", "month", "category", "supplier", "quantity", "unit_price", "median", "robust_z", "amount"]].sort_values("robust_z", ascending=False)
queue.to_csv(OUT / "review_queue.csv", index=False)

monthly = orders.groupby("month")["amount"].sum()
alerts = scored.groupby("category")["review"].sum().reindex(categories)
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
axes[0].plot(monthly.index, monthly.values / 1000, color="#176b87", marker="o", markersize=3)
axes[0].axvline(months[18], color="#b85c38", linestyle="--", label="Holdout begins")
axes[0].set(title="Monthly synthetic spend", ylabel="Amount (thousands, arbitrary units)", xlabel="Month")
axes[0].legend()
axes[1].bar(alerts.index, alerts.values, color="#e09f3e")
axes[1].set(title="Holdout price-review flags", ylabel="Orders flagged", xlabel="Category")
fig.suptitle("Construction procurement | synthetic demonstration")
fig.tight_layout()
fig.savefig(OUT / "overview.png", dpi=160)
plt.close(fig)
summary = f"Synthetic holdout: {len(test)} orders; {tp + fp} flagged. TP={tp}, FP={fp}, FN={fn}. Precision={precision:.1%}; recall={recall:.1%}. Labels represent injected price spikes only, not actual errors or fraud.\\n"
(OUT / "summary.txt").write_text(summary, encoding="utf-8")
print(summary)
