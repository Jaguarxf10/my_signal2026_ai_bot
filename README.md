# 🤖 XAU/USD AI Signal Bot

Telegram kanal uchun avtomatik oltin signal boti.
**RSI + MACD + MA + Support/Resistance + ICT** tahlil + Groq AI yordamida.

---

## 📦 Kerakli narsalar (barchasi BEPUL)

| Xizmat | Narx | Link |
|--------|------|------|
| Telegram Bot Token | Bepul | @BotFather |
| Alpha Vantage API | Bepul | https://alphavantage.co |
| Groq API Key | Bepul | https://console.groq.com |
| Railway hosting | Bepul tier | https://railway.app |

---

## 🚀 O'rnatish qadamlari

### 1. Telegram Bot yaratish
1. Telegramda **@BotFather** ga yozing
2. `/newbot` buyrug'ini yuboring
3. Bot nomini va username ni kiriting
4. **Token** ni saqlang (ko'rinishi: `123456789:ABCdef...`)

### 2. Botni kanalingizga qo'shish
1. Kanalingiz Settings > Administrators ga kiring
2. Botingizni admin qiling
3. **"Post Messages"** huquqini bering

### 3. Alpha Vantage kalit olish
1. https://alphavantage.co ga boring
2. "Get Free API Key" tugmasini bosing
3. Ro'yxatdan o'ting → API kalitni saqlang

### 4. Groq kalit olish
1. https://console.groq.com ga boring
2. Google/GitHub bilan kiring
3. API Keys → "Create API Key"
4. Kalitni saqlang

### 5. Railway ga deploy qilish

#### a) GitHub ga yuklash
```bash
git init
git add .
git commit -m "XAU/USD Signal Bot"
git remote add origin https://github.com/USERNAME/xauusd-bot.git
git push -u origin main
```

#### b) Railway sozlash
1. https://railway.app ga kiring (GitHub bilan)
2. "New Project" → "Deploy from GitHub repo"
3. Repongizni tanlang
4. **Variables** bo'limiga quyidagilarni kiriting:

```
TELEGRAM_BOT_TOKEN   = sizning_bot_tokeningiz
TELEGRAM_CHANNEL_ID  = @sizning_kanalim
ALPHA_VANTAGE_KEY    = sizning_alpha_vantage_kalitingiz
GROQ_API_KEY         = sizning_groq_kalitingiz
SIGNAL_INTERVAL_HOURS = 4
```

5. Deploy bosing ✅

---

## ⚙️ Signal intervali

`SIGNAL_INTERVAL_HOURS` ni o'zgartiring:
- `1` = har soatda
- `4` = har 4 soatda (tavsiya)
- `8` = har 8 soatda
- `24` = kuniga bir marta

---

## 📱 Bot buyruqlari

| Buyruq | Vazifasi |
|--------|----------|
| `/start` | Botni ishga tushirish |
| `/signal` | Hozircha signal olish |
| `/status` | Bot holati |

---

## 📊 Signal ko'rinishi

```
⚡ XAU/USD SIGNAL — 2026-06-09 08:00 UTC
━━━━━━━━━━━━━━━━━━━━
💰 Narx: $2340.50

📊 INDIKATORLAR:
  RSI: 58.3 — 🟢 Neytral
  MACD: 1.234 — 📈 Bullish
  MA20: 2335 | MA50: 2310
  Support: 2315 | Resistance: 2365

🔷 ICT: Discount zone — Buy imkoniyati
  Liquidity: 🟢 Buy-side sweep: 2318

🤖 AI TAHLIL:
[Groq AI ning batafsil tahlili...]
━━━━━━━━━━━━━━━━━━━━
⚠️ Bu moliyaviy maslahat emas.
```

---

## ⚠️ Muhim eslatma

Bu bot **texnik tahlil** asosida signal beradi.
Hech qanday signal 100% aniq emas.
**O'z risk menejmentingizni qo'llang.**
