```
smc_system/
├── data/
│   ├── mt5_client.py                  MT5 connection and candle retrieval
│   ├── MANIFEST.md                    one row per raw data file
│   ├── raw/
│   │   ├── mt5/                       XAUUSD M15, H4 and symbol info
│   │   ├── yahoo/                     cross-market data (DXY, SPX, TNX)
│   │   ├── scripts/
│   │   │   ├── pull_raw_data.py       pull the gold and cross-market data
│   │   │   ├── pull_second_source.py  pull the FRED series for V9b
│   │   │   └── pull_second_broker.py  pull the FXTM gold candles for V9b
│   │   ├── verification_validation/
│   │   │   ├── common.py              shared pieces for the checks
│   │   │   ├── run_all.py             run every check and write the report
│   │   │   ├── calendars/             official calendars and notice reviews
│   │   │   ├── second_source/         FRED and FXTM files, SOURCES.md
│   │   │   └── scripts/
│   │   │       ├── v0_clock.py
│   │   │       ├── v1_integrity.py
│   │   │       ├── v2_candle_validity.py
│   │   │       ├── v3_coverage.py
│   │   │       ├── v4_missing_candles.py
│   │   │       ├── v4b_calendars.py
│   │   │       ├── v5_m15_h4_agree.py
│   │   │       ├── v6_broker_clock.py
│   │   │       ├── v7_untrusted_columns.py
│   │   │       ├── v8_dates_line_up.py
│   │   │       ├── v9_values_make_sense.py
│   │   │       ├── v9b_second_source.py
│   │   │       └── v10_spikes_jumps.py
│   │   ├── raw_data_verification_steps.md
│   │   ├── raw_verification_findings.md
│   │   └── raw_verification_report.md
│   └── interim/
│       ├── interim_plan.md
│       ├── interim_report.md
│       ├── data_interim/              cleaned gold and cross-market data
│       └── scripts/
│           ├── common.py              shared pieces for the processes
│           ├── run_all.py             run every process and write the report
│           ├── i1_one_clock.py
│           ├── i2_trim_window.py
│           ├── i3_clean_m15.py
│           ├── i4_rebuild_h4.py
│           ├── i5_clean_cross_market.py
│           ├── i6_join_cross_market.py
│           ├── i7_check_output.py
│           └── i8_write_report.py
├── layer1/
│   ├── layer1_plan.md
│   ├── layer1_calibration_plan.md
│   ├── layer1_ruletest_plan.md
│   ├── scripts/
│   │   ├── main.py                    run Algorithms 3.1 to 3.5
│   │   ├── params.py                  Table 3.1, every tunable value
│   │   ├── algo3_1_atr_swings.py      Algorithm 3.1, ATR and swing levels
│   │   ├── algo3_2_structure.py       Algorithm 3.2, BOS and CHoCH
│   │   ├── algo3_3_order_blocks.py    Algorithm 3.3, M15 order blocks
│   │   ├── algo3_4_h4_bias.py         Algorithm 3.4, H4 bias and alignment
│   │   └── algo3_5_orders.py          Algorithm 3.5, build and manage orders
│   ├── output/
│   │   ├── breaks_h4.csv
│   │   ├── breaks_m15.csv
│   │   ├── zones.csv
│   │   └── orders.csv
│   ├── manual/
│   │   ├── mark_tool.html             mark breaks and order blocks by eye
│   │   ├── mark_tool_guide.md
│   │   ├── first_manual_M15_calibration.csv
│   │   ├── first_manual_M15_calibration_marks.csv
│   │   ├── first_manual_M15_calibration_marks_breaksonly.csv
│   │   ├── second_manual_M15_validation.csv
│   │   ├── second_manual_M15_validation_first_marks.csv
│   │   ├── second_manual_M15_validation_second_marks.csv
│   │   └── second_manual_M15_validation_marks_breaksonly.csv
│   ├── calibration/
│   │   ├── calibrate.py               calibrate c and g against the hand marks
│   │   ├── calibration_report.md
│   │   ├── ob_selection_report.py     explain the order block choice
│   │   ├── ob_selection_report.md
│   │   ├── validate.py                score the second window at the locked values
│   │   ├── validation_first_report.md
│   │   ├── validation_first_ob_selection_report.md
│   │   ├── validation_second_report.md
│   │   ├── validation_second_ob_selection_report.md
│   │   ├── validation_iteration_difference.py    compare the two iterations of marks
│   │   ├── validation_iteration_difference_report.md
│   │   ├── directional_consistency.py check every order against the H4 bias
│   │   ├── directional_consistency_report.md
│   │   ├── code_breaks_c0.2_marks.csv
│   │   ├── code_c0.2_g0.4_marks.csv
│   │   └── code_validation_marks.csv
│   └── ruletest/
│       ├── run_ruletests.py           run every rule test and write the report
│       ├── build.py                   build the candle sequences for the tests
│       ├── rt_structure.py            rule tests for Algorithms 3.1 and 3.2
│       ├── rt_order_blocks.py         rule tests for Algorithm 3.3
│       ├── rt_orders.py               rule tests for Algorithms 3.3 to 3.5
│       └── ruletest_report.md
├── layer2/
│   ├── baseline_b/
│   │   ├── features.py                X1 (market structure) and X2 (volume movement) of one order
│   │   ├── naive_bayes.py             categorical Naive Bayes by hand, exact fractions, and the measures
│   │   ├── run_baseline_b.py          features, fit on train, frozen model, validation scores
│   │   ├── baseline_b_tests.py        tests for the features, the model and the measures
│   │   ├── features.csv               train and validation rows only
│   │   ├── baseline_b_model.json      the frozen model and its 8-row decision table
│   │   ├── baseline_b_report.md
│   │   └── baseline_b_test_report.md
│   ├── bilstm/
│   │   ├── data.py                    the 20 x 3 sequence and 4 statics from bilstm_features.csv
│   │   ├── model.py                   Algorithm 3.7, the Bi-LSTM filter
│   │   ├── train.py                   seeded deterministic training with early stopping
│   │   ├── filter.py                  5-seed average P(win) and ACCEPT / REJECT
│   │   ├── run_bilstm.py              train the 5 seeds (run 2), freeze, score validation
│   │   ├── bilstm_tests.py            tests for the reshape, model, training, filter and run 2 bias
│   │   ├── bilstm_test_report.md
│   │   ├── run1/                      run 1, kept unchanged (accepted every validation order)
│   │   └── run2/                      run 2, final: dense bias starts at ln(train wins / losses)
│   │       ├── bilstm_seed_1.pt ... _5.pt   the frozen weights, one per seed
│   │       ├── config.json                  every setting
│   │       ├── epoch_log_seed_1.csv ... _5.csv   from epoch 0, with mean P(win)
│   │       ├── loss_curves.png
│   │       ├── validation_predictions.csv
│   │       └── bilstm_report.md
│   ├── bilstm_features/
│   │   ├── sequence.py                the 20 x 3 cross-market sequence of one order
│   │   ├── static.py                  direction, origin, X2 flags and zone size in ATR (Layer 1 ATR code)
│   │   ├── normalise.py               z-scores fitted on the train split only
│   │   ├── run_bilstm_features.py     build every train and validation row, fit and write
│   │   ├── bilstm_features_tests.py   tests for the sequence, static features and normalisation
│   │   ├── bilstm_features.csv        train and validation rows only, raw and normalised
│   │   ├── normalisation.json         the frozen normalisation parameters
│   │   ├── bilstm_features_report.md
│   │   └── bilstm_features_test_report.md
│   └── labelling/
│       ├── algo3_6_triple_barrier.py  Algorithm 3.6, triple-barrier label of one order
│       ├── label_orders.py            label every filled order, write labels.csv and the report
│       ├── label_tests.py             label tests for Algorithm 3.6
│       ├── labels.csv
│       ├── labelling_report.md
│       └── label_test_report.md
├── backtest/                          Chapter 5, run once on the test split
│   ├── test_features.py               X1, X2 and the Bi-LSTM inputs of the test orders (frozen code)
│   ├── decisions.py                   A, B and C accept or reject each test order
│   ├── simulate.py                    trades and equity curve per configuration and spread
│   ├── metrics.py                     Table 1 measures
│   ├── significance.py                Table 2: z-test and paired bootstrap
│   ├── charts.py                      the four charts
│   ├── backtest_tests.py              hand-worked tests, run before the real run
│   ├── run_backtest.py                runs everything once, in order
│   ├── test_features.csv
│   ├── decisions.csv
│   ├── config_a/, config_b/, config_c/   trades_<spread>.csv, equity_<spread>.csv
│   ├── charts/                        equity_curves, drawdown, order_strip, spread_check (.png)
│   ├── reports/                       backtest_test_report.md, check_report.md
│   └── main_report.md                 Table 1, Table 2 and the decision check
├── live_demo/                         Chapter 6, the live demo on the Tickmill MT5 demo account
│   ├── main.py                        warm-up, M15 loop, decisions, real orders, restart take-over
│   ├── live_params.py                 live-only settings (MODE, MAGIC, risk, retries); strategy values from params.py
│   ├── mt5_gateway.py                 the only file that talks to MT5: clock, candles, orders, positions, deals
│   ├── features.py                    Yahoo cross-market data and the features of one live order
│   ├── filter.py                      A, B and C decisions of one order with the frozen models
│   ├── run_live.bat                   started by Task Scheduler at logon; restarts after a crash
│   ├── VM_SETUP.md                    step-by-step Google Cloud Windows VM setup
│   ├── logs/                          events.jsonl and live.log (git-ignored)
│   ├── checks/
│   │   ├── live_tests.py              unit tests: clock, M15 close, catch-up, drop rule
│   │   ├── live_check.py              read-only MT5 connection and candle check
│   │   ├── data_check.py              MT5 candles against the stored interim candles
│   │   ├── prefix_test.py             Layer 1 re-run on a growing history gives the same orders
│   │   ├── replay_test.py             the live code on stored data against the back-test
│   │   ├── loop_sim.py                the loop, and real orders against a fake MT5 broker (9 scenarios)
│   │   └── order_test.py              one pending order and one market position on the real demo server
│   └── reports/                       one report per check
└── requirements.txt
```
