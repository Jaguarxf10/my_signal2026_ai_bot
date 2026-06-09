import aiohttp
import json
import pandas as pd
import numpy as np
from datetime import datetime
from groq import AsyncGroq

# ──────────────────────────────────────────
#  MARKET DATA: Alpha Vantage dan XAU/USD
# ──────────────────────────────────────────

async def fetch_xauusd_data(api_key: str) -> pd.DataFrame:
    """Alpha Vantage dan 1-soatlik XAU/USD ma'lumotlarini oladi"""
    url = (
        f"https://www.alphavantage.co/query"
        f"?function=FX_INTRADAY&from_symbol=XAU&to_symbol=USD"
        f"&interval=60min&outputsize=compact&apikey={api_key}"
    )
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            data = await resp.json()

    if "Time Series FX (60min)" not in data:
        raise ValueError(f"Alpha Vantage xatolik: {data.get('Note') or data.get('Information') or data}")

    ts = data["Time Series FX (60min)"]
    rows = []
    for time_str, vals in ts.items():
        rows.append({
            "time": time_str,
            "open":  float(vals["1. open"]),
            "high":  float(vals["2. high"]),
            "low":   float(vals["3. low"]),
            "close": float(vals["4. close"]),
        })
    df = pd.DataFrame(rows).sort_values("time").reset_index(drop=True)
    return df

# ──────────────────────────────────────────
#  INDIKATORLAR
# ──────────────────────────────────────────

def calc_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = (-delta.clip(upper=0)).rolling(period).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))

def calc_macd(series: pd.Series):
    ema12 = series.ewm(span=12, adjust=False).mean()
    ema26 = series.ewm(span=26, adjust=False).mean()
    macd  = ema12 - ema26
    signal = macd.ewm(span=9, adjust=False).mean()
    hist   = macd - signal
    return macd, signal, hist

def calc_ma(series: pd.Series, period: int) -> pd.Series:
    return series.rolling(period).mean()

def calc_support_resistance(df: pd.DataFrame, lookback: int = 20):
    recent = df.tail(lookback)
    support    = round(recent["low"].min(), 2)
    resistance = round(recent["high"].max(), 2)
    return support, resistance

def calc_ict_levels(df: pd.DataFrame):
    """
    ICT kontseptsiyalari:
    - Fair Value Gap (FVG)
    - Order Block (OB) — so'nggi kuchli sham
    - Liquidity Sweep
    - Premium / Discount zone
    """
    results = {}

    # --- Fair Value Gap (FVG) ---
    # 3-sham pattern: candle[i-2].high < candle[i].low (Bullish FVG)
    #                  candle[i-2].low > candle[i].high (Bearish FVG)
    fvg_list = []
    for i in range(2, len(df)):
        c0 = df.iloc[i-2]
        c2 = df.iloc[i]
        if c0["high"] < c2["low"]:
            fvg_list.append(("Bullish FVG", round(c0["high"], 2), round(c2["low"], 2)))
        elif c0["low"] > c2["high"]:
            fvg_list.append(("Bearish FVG", round(c2["high"], 2), round(c0["low"], 2)))
    results["fvg"] = fvg_list[-3:] if fvg_list else []

    # --- Order Block (OB) ---
    # Kuchli yo'nalish o'zgarishidan oldingi sham
    closes = df["close"].values
    highs  = df["high"].values
    lows   = df["low"].values
    ob_bull = None
    ob_bear = None
    for i in range(len(df) - 3, max(len(df) - 15, 0), -1):
        # Bullish OB: pasayuvchi sham, keyin kuchli o'sish
        if closes[i] < df["open"].iloc[i] and closes[i+1] > highs[i]:
            ob_bull = (round(lows[i], 2), round(highs[i], 2))
            break
    for i in range(len(df) - 3, max(len(df) - 15, 0), -1):
        # Bearish OB: o'suvchi sham, keyin kuchli tushish
        if closes[i] > df["open"].iloc[i] and closes[i+1] < lows[i]:
            ob_bear = (round(lows[i], 2), round(highs[i], 2))
            break
    results["bullish_ob"] = ob_bull
    results["bearish_ob"] = ob_bear

    # --- Liquidity Sweep ---
    recent_high = round(df["high"].tail(10).max(), 2)
    recent_low  = round(df["low"].tail(10).min(), 2)
    last_close  = df["close"].iloc[-1]
    liq_sweep = None
    if last_close > recent_high * 0.9995:
        liq_sweep = f"🔴 Sell-side liquidity sweep: {recent_high}"
    elif last_close < recent_low * 1.0005:
        liq_sweep = f"🟢 Buy-side liquidity sweep: {recent_low}"
    results["liquidity_sweep"] = liq_sweep

    # --- Premium / Discount Zone ---
    swing_high = round(df["high"].tail(50).max(), 2)
    swing_low  = round(df["low"].tail(50).min(), 2)
    mid        = round((swing_high + swing_low) / 2, 2)
    if last_close > mid:
        zone = f"Premium zone (>{mid}) — Sell imkoniyati"
    else:
        zone = f"Discount zone (<{mid}) — Buy imkoniyati"
    results["zone"] = zone
    results["swing_high"] = swing_high
    results["swing_low"]  = swing_low

    return results

# ──────────────────────────────────────────
#  GROQ AI TAHLIL
# ──────────────────────────────────────────

async def ask_groq(prompt: str, api_key: str) -> str:
    client = AsyncGroq(api_key=api_key)
    response = await client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": (
                    "Siz professional XAU/USD (oltin) treyder va texnik tahlilchisiz. "
                    "ICT metodologiyasi, Smart Money Concepts (SMC), klassik texnik tahlil bo'yicha mutaxasssissiz. "
                    "Har doim aniq Entry, SL, TP bering. Uzbek tilida javob bering."
                )
            },
            {"role": "user", "content": prompt}
        ],
        max_tokens=900,
        temperature=0.3,
    )
    return response.choices[0].message.content

# ──────────────────────────────────────────
#  ASOSIY FUNKSIYA
# ──────────────────────────────────────────

async def get_xauusd_analysis(alpha_key: str, groq_key: str) -> str:
    # 1. Ma'lumot olish
    df = await fetch_xauusd_data(alpha_key)
    close = df["close"]
    current_price = round(close.iloc[-1], 2)
    now = datetime.now().strftime("%Y-%m-%d %H:%M UTC")

    # 2. Indikatorlar
    rsi_series = calc_rsi(close)
    rsi = round(rsi_series.iloc[-1], 2)

    macd_line, signal_line, hist = calc_macd(close)
    macd_val   = round(macd_line.iloc[-1], 4)
    signal_val = round(signal_line.iloc[-1], 4)
    hist_val   = round(hist.iloc[-1], 4)

    ma20  = round(calc_ma(close, 20).iloc[-1], 2)
    ma50  = round(calc_ma(close, 50).iloc[-1], 2)
    ma200 = round(calc_ma(close, 200).iloc[-1], 2) if len(close) >= 200 else None

    support, resistance = calc_support_resistance(df)
    ict = calc_ict_levels(df)

    # 3. Groq uchun prompt
    fvg_text = "\n".join([f"  - {f[0]}: {f[1]}–{f[2]}" for f in ict["fvg"]]) or "  Topilmadi"
    prompt = f"""
XAU/USD hozirgi holat ({now}):

📌 NARX: ${current_price}

📊 INDIKATORLAR:
- RSI(14): {rsi}
- MACD: {macd_val} | Signal: {signal_val} | Histogram: {hist_val}
- MA20: {ma20} | MA50: {ma50}{f' | MA200: {ma200}' if ma200 else ''}
- Support: {support} | Resistance: {resistance}

🔷 ICT TAHLIL:
- Fair Value Gaps (oxirgi 3):
{fvg_text}
- Bullish Order Block: {ict['bullish_ob'] or 'Topilmadi'}
- Bearish Order Block: {ict['bearish_ob'] or 'Topilmadi'}
- Liquidity: {ict['liquidity_sweep'] or 'Yo\'q'}
- Zona: {ict['zone']}
- Swing High: {ict['swing_high']} | Swing Low: {ict['swing_low']}

Iltimos, quyidagilarni bering:
1. Bozor strukturasi (trend, bias)
2. ICT asosidagi asosiy observation
3. Aniq signal: BUY / SELL / WAIT
4. Entry narxi
5. Stop Loss (SL)
6. Take Profit 1 (TP1) va Take Profit 2 (TP2)
7. Risk/Reward nisbati
8. Qisqa xulosa (1-2 gap)
"""

    ai_analysis = await ask_groq(prompt, groq_key)

    # 4. Telegram xabari formatlash
    rsi_emoji = "🔴 Oversold" if rsi < 30 else ("🟡 Overbought" if rsi > 70 else "🟢 Neytral")
    macd_emoji = "📈 Bullish" if hist_val > 0 else "📉 Bearish"
    trend_emoji = "🐂 Bullish" if current_price > ma50 else "🐻 Bearish"

    message = (
        f"<b>⚡ XAU/USD SIGNAL — {now}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"💰 <b>Narx:</b> ${current_price}\n\n"
        f"📊 <b>INDIKATORLAR:</b>\n"
        f"  RSI: <b>{rsi}</b> — {rsi_emoji}\n"
        f"  MACD: <b>{macd_val}</b> — {macd_emoji}\n"
        f"  MA20: {ma20} | MA50: {ma50}\n"
        f"  Support: <b>{support}</b> | Resistance: <b>{resistance}</b>\n\n"
        f"🔷 <b>ICT:</b> {ict['zone']}\n"
        f"  Liquidity: {ict['liquidity_sweep'] or '—'}\n\n"
        f"🤖 <b>AI TAHLIL:</b>\n"
        f"{ai_analysis}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"⚠️ <i>Bu moliyaviy maslahat emas. O'z riskingizni boshqaring.</i>"
    )

    return message
