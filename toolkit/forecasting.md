# Forecasting and regression (`lake/forecast.py`)

Pure Python, deterministic. Pull data with the terminal (`--json`), then:

```python
from lake.forecast import forecast, regress
forecast([(tick, value), ...], horizon_ticks=160)   # picks naive/mean/drift/linear/holt/ar by backtest
regress(columns, rows, target="price")              # linear, scored on the most recent 25% held out
```
Every forecast reports `skill_vs_baseline` and a `verdict`. "no trend signal" means no better than assuming no change
or a return to average: do not act on a direction. Aggregate in SQL first (e.g. median price per tick across hubs).
Keep experiments small and say what the data cannot show.
