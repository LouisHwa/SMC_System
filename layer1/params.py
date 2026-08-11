"""All tunable parameters for Layer 1. Table 3.1 in the proposal."""

POINT = 0.01          # XAUUSD on Tickmill: digits=2, so 1 point = 0.01 USD

PARAMS = dict(
    # --- Algorithm 3.1, swing detection
    swing_n=2,                    # confirmation candles each side

    # --- Algorithm 3.2, structure breaks
    min_bos_displacement=500,     # cushion past the swing wick, points

    # --- Algorithm 3.4, order block qualification
    ob_search=3,                  # candles searched from the swing for the
                                  # last opposing candle
    displacement_window=3,        # lookahead for the move away
    min_displacement_ratio=3.0,   # move must be k x origin candle height
    min_displacement_points=500,  # absolute floor on the move, points

    # --- Algorithm 3.5, order construction
    sl_buffer=250,                # points beyond the box
    rr_ratio=2.0,

    # --- Algorithm 3.6, labelling
    max_hold=32,                  # M15 bars, 8 hours

    # --- execution costs
    spread_points=8,              # median historical spread on this symbol
)