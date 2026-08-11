smc_system/
├── data/
│   ├── mt5_client.py        connection and fetching
│   └── cache/               saved candles
├── layer1/
│   ├── params.py            all tunable parameters
│   ├── candles.py           shared candle representation
│   ├── swings.py            Algorithm 3.1
│   ├── structure.py         Algorithms 3.2 and 3.3
│   └── zones.py             Algorithms 3.4 and 3.5
├── labeling/
│   └── triple_barrier.py    Algorithm 3.6
├── layer2/                  Algorithm 3.7, currently empty
├── execution/
│   ├── broker.py            Algorithm 3.8, pending orders and management
│   └── audit_log.csv        every action and refusal, appended
├── backtest/
│   └── runner.py
├── viz/
│   └── charts.py
├── scripts/
│   ├── fetch_data.py        pull candles into data/cache
│   ├── run_backtest.py
│   ├── verify_visual.py     writes chart_*.html, --gated for H4 agreement
│   ├── test_order.py        order path proof, --live to send
│   └── run_live.py          live prototype, --live to send, --once for one cycle
└── requirements.txt

Execution is demo only and dry run by default; nothing is sent until --live
is passed.
