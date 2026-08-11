"""
Interactive verification charts.

Renders exactly what the Layer 1 code computed: swings from Algorithm 3.1,
breaks from Algorithm 3.2, bias from Algorithm 3.3, zones from Algorithm 3.4
and orders from Algorithm 3.5.
"""
import plotly.graph_objects as go

GREEN, RED, GREY, BLUE, AMBER = "#0F6E56", "#B4341F", "#8A8880", "#1F5FB4", "#B45309"
PURPLE = "#7C3AED"


# def _vertical_lines(times, idxs, ymin, ymax):
#     """One trace holding many vertical segments, far faster than shapes."""
#     xs, ys = [], []
#     for i in idxs:
#         xs += [times[i], times[i], None]
#         ys += [ymin, ymax, None]
#     return xs, ys


def build_chart(candles, times, breaks, swing_highs, swing_lows, zones=(),
                outcomes=None, bias_series=None, title="Layer 1 verification"):
    outcomes = outcomes or {}
    fig = go.Figure()

    ymin = min(c.l for c in candles)
    ymax = max(c.h for c in candles)
    pad = (ymax - ymin) * 0.02
    ymin, ymax = ymin - pad, ymax + pad

    # ---- H4 bias shading, drawn first so it sits behind everything
    if bias_series:
        start, cur = 0, bias_series[0]
        for i in range(1, len(bias_series) + 1):
            if i == len(bias_series) or bias_series[i] != cur:
                if cur in ("BULLISH", "BEARISH"):
                    fig.add_shape(
                        type="rect", x0=times[start], x1=times[i - 1],
                        y0=0, y1=1, yref="paper",
                        fillcolor=GREEN if cur == "BULLISH" else RED,
                        opacity=0.055, line_width=0, layer="below")
                if i < len(bias_series):
                    start, cur = i, bias_series[i]

    fig.add_trace(go.Candlestick(
        x=times,
        open=[c.o for c in candles], high=[c.h for c in candles],
        low=[c.l for c in candles], close=[c.c for c in candles],
        increasing=dict(line=dict(color=GREEN), fillcolor="#CFE9DE"),
        decreasing=dict(line=dict(color="#3A3A38"), fillcolor="#3A3A38"),
        name="price", showlegend=False))

    fig.add_trace(go.Scatter(
        x=[times[i] for i in swing_highs], y=[candles[i].h for i in swing_highs],
        mode="markers", marker=dict(symbol="triangle-down", size=7, color=RED),
        name="swing high",
        hovertext=[f"swing high {candles[i].h:.2f}" for i in swing_highs],
        hoverinfo="text+x"))
    fig.add_trace(go.Scatter(
        x=[times[i] for i in swing_lows], y=[candles[i].l for i in swing_lows],
        mode="markers", marker=dict(symbol="triangle-up", size=7, color=BLUE),
        name="swing low",
        hovertext=[f"swing low {candles[i].l:.2f}" for i in swing_lows],
        hoverinfo="text+x"))

    # # ---- vertical marker on the candle that caused each break
    # bos_idx = [b[0] for b in breaks if b[1] == "BOS"]
    # choch_idx = [b[0] for b in breaks if b[1] == "CHoCH"]
    # if bos_idx:
    #     xs, ys = _vertical_lines(times, bos_idx, ymin, ymax)
    #     fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines",
    #                              line=dict(color=GREY, width=1, dash="dot"),
    #                              name="BOS candle", hoverinfo="skip"))
    # if choch_idx:
    #     xs, ys = _vertical_lines(times, choch_idx, ymin, ymax)
    #     fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines",
    #                              line=dict(color=PURPLE, width=1.4),
    #                              name="CHoCH candle", hoverinfo="skip"))

    for (bi, btype, bias, level, si) in breaks:
        col = GREEN if bias == "BULLISH" else RED
        fig.add_shape(type="line", x0=times[si], x1=times[bi], y0=level, y1=level,
                      line=dict(color=col, width=1, dash="dot"), layer="below")
        fig.add_annotation(x=times[bi], y=level, text=btype, showarrow=False,
                           font=dict(size=9, color=col), xanchor="left",
                           bgcolor="rgba(255,255,255,0.65)")

    for z in zones:
        end = z.ended if z.ended is not None else len(candles) - 1
        if z.status == "MITIGATED":
            won = outcomes.get(z.origin, (None,))[0]
            col, op = (GREEN if won == 1 else RED if won == 0 else AMBER), 0.30
        elif z.status == "EXPIRED":
            col, op = GREY, 0.15
        else:
            col, op = AMBER, 0.22
        fig.add_shape(type="rect", x0=times[z.origin], x1=times[end],
                      y0=z.bottom, y1=z.top, fillcolor=col, opacity=op,
                      line=dict(color=col, width=1), layer="below")

        if z.status == "MITIGATED":
            fig.add_trace(go.Scatter(
                x=[times[z.ended]], y=[z.entry], mode="markers",
                marker=dict(symbol="circle-open", size=11, color=col,
                            line=dict(width=2)),
                showlegend=False,
                hovertext=[f"{z.bias} {z.break_type}<br>entry {z.entry:.2f}"
                           f"<br>SL {z.sl:.2f}<br>TP {z.tp:.2f}"
                           f"<br>box {z.size:.2f} USD"],
                hoverinfo="text+x"))
            exit_bar = outcomes.get(z.origin, (None, None))[1] or end
            for lvl, c2 in ((z.tp, BLUE), (z.sl, RED)):
                fig.add_shape(type="line", x0=times[z.ended],
                              x1=times[min(exit_bar, len(times) - 1)],
                              y0=lvl, y1=lvl,
                              line=dict(color=c2, width=1, dash="dash"),
                              layer="below")

    fig.update_layout(
        title=title, template="plotly_white", height=800,
        xaxis_rangeslider_visible=False, hovermode="x unified",
        legend=dict(orientation="h", y=1.02, x=0),
        margin=dict(l=50, r=30, t=60, b=40))
    fig.update_yaxes(range=[ymin, ymax])
    fig.update_xaxes(rangebreaks=[dict(bounds=["sat", "mon"])])
    return fig


KEY_ITEMS = [
    ("swing high", "Algorithm 3.1. Candle whose high exceeds the N candles "
                   "either side.", "marker", "#B4341F", "triangle-down"),
    ("swing low", "Algorithm 3.1. Candle whose low is below the N candles "
                  "either side.", "marker", "#1F5FB4", "triangle-up"),
    ("BOS candle", "Algorithm 3.2. Vertical line on the candle that closed "
                   "past the swing and continued the trend.", "vline",
     "#8A8880", "dotted"),
    ("CHoCH candle", "Algorithm 3.2. Vertical line on the candle that closed "
                     "past the swing and reversed the trend.", "vline",
     "#7C3AED", "solid"),
    ("broken level", "The swing price that was broken, drawn from the swing "
                     "to the breaking candle.", "hline", "#0F6E56", "dotted"),
    ("zone, trade won", "Algorithm 3.4. Order block that price returned to. "
                        "Take profit was reached first.", "box", "#0F6E56", ""),
    ("zone, trade lost", "Order block that price returned to. Stop loss was "
                         "reached first.", "box", "#B4341F", ""),
    ("zone, never traded", "Order block that price never returned to. "
                           "Structure flipped against it and it was retired "
                           "unused. No trade was taken.", "box", "#8A8880", ""),
    ("zone, still open", "Order block still waiting at the end of the data. "
                         "Neither filled nor invalidated.", "box", "#B45309", ""),
    ("entry fill", "Algorithm 3.5. The bar where price first touched the box "
                   "and the limit order filled. Coloured by the outcome.",
     "circle", "#0F6E56", ""),
    ("take profit", "Target level, set at the fixed reward to risk ratio.",
     "hline", "#1F5FB4", "dashed"),
    ("stop loss", "Stop level, set beyond the box by the buffer.",
     "hline", "#B4341F", "dashed"),
    ("green background", "Algorithm 3.3. H4 bias is bullish over this period.",
     "tint", "#0F6E56", ""),
    ("red background", "Algorithm 3.3. H4 bias is bearish over this period.",
     "tint", "#B4341F", ""),
]


def _swatch(kind, colour, style):
    if kind == "marker":
        rot = "180deg" if style == "triangle-down" else "0deg"
        return (f'<span style="display:inline-block;width:0;height:0;'
                f'border-left:7px solid transparent;border-right:7px solid '
                f'transparent;border-bottom:12px solid {colour};'
                f'transform:rotate({rot})"></span>')
    if kind == "vline":
        d = "2px" if style == "dotted" else "0"
        return (f'<span style="display:inline-block;width:2px;height:18px;'
                f'background:repeating-linear-gradient(to bottom,{colour} 0 4px,'
                f'transparent 4px {d})" ></span>' if style == "dotted"
                else f'<span style="display:inline-block;width:2px;height:18px;'
                     f'background:{colour}"></span>')
    if kind == "hline":
        return (f'<span style="display:inline-block;width:26px;height:0;'
                f'border-top:2px {style} {colour}"></span>')
    if kind == "box":
        return (f'<span style="display:inline-block;width:26px;height:14px;'
                f'background:{colour};opacity:0.32;border:1px solid {colour}">'
                f'</span>')
    if kind == "circle":
        return (f'<span style="display:inline-block;width:13px;height:13px;'
                f'border:2px solid {colour};border-radius:50%"></span>')
    return (f'<span style="display:inline-block;width:26px;height:14px;'
            f'background:{colour};opacity:0.09"></span>')


def _key_html():
    rows = []
    for name, desc, kind, colour, style in KEY_ITEMS:
        rows.append(
            f'<tr><td style="padding:7px 12px 7px 0;text-align:center;'
            f'vertical-align:middle">{_swatch(kind, colour, style)}</td>'
            f'<td style="padding:7px 14px 7px 0;font-weight:600;'
            f'white-space:nowrap;vertical-align:middle">{name}</td>'
            f'<td style="padding:7px 0;color:#55534E;vertical-align:middle">'
            f'{desc}</td></tr>')
    return f"""
<div style="max-width:1100px;margin:26px auto 60px auto;
            font-family:Arial,Helvetica,sans-serif;font-size:13.5px;
            color:#2C2C2A;line-height:1.5">
  <h3 style="margin:0 0 4px 0;font-size:16px">Chart key</h3>
  <p style="margin:0 0 14px 0;color:#55534E">
    Only green and red boxes represent trades that were actually taken.
    Grey and amber boxes are zones where no order was ever filled.
  </p>
  <table style="border-collapse:collapse;width:100%">{''.join(rows)}</table>
</div>"""


def save(fig, path, include_key=True):
    fig.write_html(path, include_plotlyjs="cdn")
    if include_key:
        with open(path, "a", encoding="utf-8") as f:
            f.write(_key_html())
    print(f"chart written -> {path}")