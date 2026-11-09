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
└── requirements.txt
```
