# Scalper EA Project — Handoff สำหรับพัฒนา EA ใน Project ใหม่

> สร้างเมื่อ 2026-12-18 จาก (1) memory ของ project, (2) แชทเก่าใน project นี้ 4 แชท, (3) เอกสารอ้างอิงใน project
> **ข้อจำกัดที่ต้องรู้ก่อนใช้:** ไฟล์ `.mq5` / `.set` / `.md` ที่เคยสร้างไม่ได้อยู่ในไฟล์ของ project (มีแต่ PDF หนังสือ 31 เล่ม) ตัวเลข parameter ด้านล่างดึงจากข้อความในแชทเก่า ถ้าตัวเลขไม่ตรงกับไฟล์จริง ให้ยึดไฟล์ `.mq5` เป็นหลัก
> หนังสือ 31 เล่มผมค้นด้วย search ดึงประเด็นที่เกี่ยวกับ EA เท่านั้น ไม่ได้อ่านครบทุกหน้า

---

## 1. เป้าหมายและบริบท

- **เจ้าของ:** Tum เทรดทอง (XAUUSD) เป็นงานประจำ บน MetaTrader 5 คิดเป็น USD เสมอ
- **เป้าหมาย project:** สร้าง Expert Advisor สำหรับ MT5 ด้วยหลัก scalper + ปัจจัยประกอบการตัดสินใจเข้าออเดอร์
- **เป้าหมายเชิงปฏิบัติที่ระบุไว้ในแชท:** พอร์ต **$100** เทรด **0.10 lot** บน **XM GOLDmicro** ให้ "อยู่รอดและมีกำไร"
- **สไตล์ที่ Tum ต้องการ:** ความเห็นตรงไปตรงมา เห็นด้วย/ไม่เห็นด้วยพร้อมหลักฐาน ไม่เออออ (กัน bias) และเชื่อผล MT5 จริงมากกว่าการจำลอง

### ข้อมูล broker / instrument (ยืนยันจากรายงาน MT5 จริง)
| รายการ | ค่า |
|---|---|
| Broker / symbol | XM / GOLDmicro |
| Contract size | **1 oz ต่อ 1 lot** |
| มูลค่า | ราคาทองขยับ $1 = **$0.10** ต่อ 0.10 lot |
| Min lot | ⚠️ ขัดแย้งกัน: simulator ใช้ min_lot = **0.10** และ memory จดว่า GOLDmicro min lot = 0.10 (นี่คือเหตุผลที่ compounding ไม่ได้ผลบน $100) แต่ input ในโค้ด EA ตั้ง `Min_Lot=0.01` → เช็คจาก symbol spec จริงของ XM |
| Spread ในข้อมูลทดสอบ | ใช้คอลัมน์ spread จริงต่อแท่ง (point × 0.01 = USD) |
| ถ้า contract เป็น 10 oz / 100 oz | 0.10 lot บน $100 **ล้างพอร์ต** (sim: 100oz −$855 ในไม้เดียว, 10oz แพ้แย่สุด −$85) → ต้องเช็ค HUD `$/move/lot` ทุกครั้งที่เปลี่ยน broker |

### ข้อมูลราคาที่ใช้ทดสอบ
- GOLDmicro OHLCV + spread, M5 / M15 / H1, **2026.01.02 – 2026.06.12** (ชุดแรกที่ใช้ตัด 2026.06.02)
- ภาพตลาดช่วงนั้น: ขึ้นแรง ม.ค.–ก.พ. (+11.6%, +9.9%) → ลง มี.ค. (−11.9%) → ออกข้าง เม.ย.–พ.ค. → ลง มิ.ย. (−7.3%) = ตลาดสองทาง, เทรนด์ชัด ~53% ของเวลา, chop ~27%, ADX เฉลี่ย 28
- ATR M15: median ~$11, p90 ~$23 / ATR H1: median ~$22 (ชุดเก่าถึง เม.ย.: ATR M15 เฉลี่ย $14.83)

---

## 2. ข้อสรุปหลักที่ผ่านการทดสอบ (อ่านส่วนนี้ก่อนออกแบบ EA)

| # | ข้อค้นพบ | หลักฐาน |
|---|---|---|
| 1 | **Scalper แบบเร็ว (EMA3/7 + RSI2, TP สั้น/SL กว้าง) ขาดทุนทุก config บนทอง** เพราะ spread กิน | Python sim ทั้งปี + walk-forward |
| 2 | **Edge ที่พิสูจน์ได้คือ Donchian breakout (lookback 40) + ตัวกรองเทรนด์ H1 EMA21/50** | MFE/MAE รวม ≈ **1.47** |
| 3 | **Short เข้าดีกว่า Long** (MFE/MAE 1.71 vs 1.32) และระบบพลิกทิศถูกตามตลาด | แยกรายเดือน (ตารางข้างล่าง) |
| 4 | **ตัวกรอง regime (ADX / EMA-separation) ไม่ยกคุณภาพสัญญาณ** แค่ตัดจำนวนเทรด | MFE/MAE นิ่ง ~1.40–1.51 ทุก threshold |
| 5 | **Python bar-level sim จำลอง exit (BE/trailing) ผิดเพี้ยนจาก MT5 tick** → ผล MT5 tick ชนะเสมอ | sim แนะ BE 3.0 → MT5 จริงตกจาก +$51 เหลือ +$16 |
| 6 | **Compounding แบบ risk-based ไม่คุ้มบน $100** เพราะ lot ขั้นต่ำของ broker | sim; คง fixed 0.10 จนพอร์ตเกิน ~$300 |
| 7 | **Edge เปราะ:** walk-forward บวกแค่ 2/4 fold, OOS PF ตกจาก 2.56 → 0.57 | ดู §4 |

### MFE/MAE รายเดือน (สัญญาณ Donchian40 + H1 trend)
| เดือน | สัญญาณ (Long/Short) | MFE/MAE | ความหมาย |
|---|---|---|---|
| ม.ค. | 51 (47/4) | 2.56 | ขาขึ้น จับ long ถูก |
| ก.พ. | 34 (29/5) | 1.02 | ยอดเริ่มแกว่ง |
| มี.ค. | 42 (13/29) | 1.63 | พลิก short ถูก |
| เม.ย. | 31 (12/19) | 0.91 | chop — แย่ |
| พ.ค. | 34 (16/18) | 1.15 | chop |
| มิ.ย. | 21 (0/21) | 1.95 | ขาลง short ล้วน |
รวม 213 สัญญาณ, MFE/MAE 1.47

### ตัวกรอง regime ที่ทดสอบแล้วไม่ช่วย
| ตัวกรอง | จำนวนสัญญาณ | MFE/MAE |
|---|---|---|
| EMA sep ≥ 10 (ค่าปัจจุบัน) | 213 | 1.47 |
| sep ≥ 20 | 143 | 1.40 |
| sep ≥ 30 | 93 | 1.40 |
| sep ≥ 10 + ADX ≥ 25 | 138 | 1.43 |

---

## 3. ระบบที่ validate แล้ว: GoldTrendRider (EA) — logic และ parameter

### Logic
- **Engine A (Breakout):** เข้าเมื่อราคาปิดทะลุ Donchian 40 แท่ง (บน M15) และเทรนด์ H1 สอดคล้อง (EMA21 vs EMA50, ต้องห่างกัน ≥ $10 ตาม `HTF_MinSep`)
- **SL:** 2.5 × ATR(14) / **Trailing:** 3.5 × ATR / **TP คงที่:** ไม่ใช้ (ปล่อยวิ่งตาม trail)
- **Break-even:** ดัน SL ไปจุดเสมอเมื่อกำไร ≥ ATR × `BE_ATR_Mult`
- **ปิดบังคับ:** หลัง 200 แท่ง, ไม่เข้าถ้า ATR < $4
- **Guards:** spread guard, daily loss/target, max trades/day, แพ้ติด N ไม้หยุด, cooldown
- โครงสร้างแบบ modular ที่วางไว้: Regime detector → Engine A (trend/breakout) / Engine B (range BB bounce) / Engine C (price-action overlay) → Shared core (HTF filter, ATR SL/trail/partial TP, risk module, guards)

### Parameter ที่ยืนยันจากโค้ด/ไฟล์ .set ในแชท
| กลุ่ม | Parameter | ค่า |
|---|---|---|
| Engine | `Engine` | ENG_BREAKOUT |
| Breakout | `BO_Lookback` / `BO_BufferATR` | 40 / 0.0 |
| Trend | `HTF_Enabled` / `HTF_TF` / `HTF_EMA_Fast` / `HTF_EMA_Slow` / `HTF_MinSep` | true / H1 / 21 / 50 / 10.0 |
| SL/Exit | `ATR_Period` / `SL_ATR_Mult` / `Trail_ATR_Mult` / `TP_ATR_Mult` | 14 / 2.5 / 3.5 / 0.0 |
| | `BE_ATR_Mult` | **1.0** (ค่าที่ยืนยันบน MT5; อย่าใช้ 3.0) |
| | `Max_Hold_Bars` / `ATR_Floor_USD` | 200 / 4.0 |
| Filter | `Spread_Guard` / `Max_Spread_USD` | true / 0.80 |
| | `Time_Enabled` / `Sess_Start` / `Sess_End` / `No_Friday` | false / 14 / 24 / false (ทดสอบแล้ว "ไม่กรองเวลาดีกว่า") |
| Lot (v1.2+) | `Lot_Mode` / `Fixed_Lot` / `Max_Lot` | FIXED / 0.10 / 0.10 |
| | `MaxRisk_USD` | 2.5 (เผื่อ slippage; ไม้แพ้แย่สุดจริง −$3.17) |
| Guards (v1.2) | `Max_Daily_Loss` / `Daily_Target` / `Max_Trades_Day` | 4.0 / 6.0 / 4 |
| | `Max_ConsecLoss` / `Cooldown_Min` / `Cooldown_Bars` | 3 / 30 / 4 |
| Risk-based mode | `Risk_USD` / `Risk_Pct` | 1.0 / 1.0 |
| Module B (ไม่ใช้ใน breakout) | `EMA_Fast` / `EMA_Slow` / `EMA_PB_Ref` / `EMA_Gap` / `RSI_Period` | 3 / 7 / 20 / 0.5 / 2 |
| อื่นๆ | `InpMagic` / `InpComment` / `InpSlippage` | 20260602 / "GTR" / 5 |

**ประวัติเวอร์ชัน:** v1.0 → v1.1 (ค่าเริ่มต้นเดิม risk-based 0.01 lot) → v1.2 (default ตรงกับ set v2 รวม 45 พารามิเตอร์; ตอนนั้นตั้ง BE 3.0) → **v1.3 (revert BE กลับ 1.0)** ← เวอร์ชันล่าสุดที่ยืนยัน

### ผลลัพธ์ที่ใช้อ้างอิง
| การทดสอบ | ผล |
|---|---|
| MT5 tick backtest จริง (BE 1.0, ข้อมูลถึง ~2 มิ.ย.) | **+$51.24 (+51%)**, maxDD $9.95 (6.49%), **PF 2.70**, WR 60%, 58 เทรด, 25 ไม้จบที่ BE (43%), ไม้ชนะเฉลี่ย +$4.55 / ไม้แพ้เฉลี่ย −$1.99, แพ้ติดสูงสุด 4 ไม้ = −$1.18, เม.ย. −$4.7 |
| MT5 tick backtest (BE 3.0) | **+$16** PF แย่ลง → ยกเลิก |
| Python sim (Donchian40/SL2.5/trail3.5) | PF 1.43, WR ~34% (in-sample) — ตัวเลขไม่ตรง MT5 เพราะการนับไม้ BE ต่างกัน |

---

## 4. จุดอ่อนที่ต้องแก้ / ระวัง (ซื่อสัตย์ตามหลักฐาน)

### Walk-forward (4 fold, พารามิเตอร์คงที่)
| Fold | ช่วง | ผล sim (หน่วย price-move ไม่ใช่กำไรบัญชี) |
|---|---|---|
| 1 | ม.ค.–ก.พ. | +932 ✅ |
| 2 | ก.พ.–มี.ค. | −130 ❌ |
| 3 | มี.ค.–เม.ย. | +182 ✅ |
| 4 | เม.ย.–มิ.ย. | −236 ❌ |
- ตัวเลข +751 รวมมาจาก Fold 1 เกือบทั้งหมด
- **True OOS** (จูน 60% แรก → ใช้ 40% หลัง): PF 2.56 → **0.57**
- ทุก config ที่ลอง (รวม regime filter) **บวกแค่ 2/4 fold** — Fold 2 (กลับตัว) แพ้เสมอ
- ประเมิน: ระบบเป็นรูปแบบ trend-follower (แพ้เล็ก ชนะใหญ่) **พึ่งพาตลาดที่มีเทรนด์** ไม่ใช่ edge ที่รับประกันได้
- PF 2.70 / Sharpe ~13 ของ MT5 backtest เป็น **in-sample** ทั้งหมด คาดการณ์จริงอยู่ที่ราว 1.2–1.5 ถ้า edge ยังอยู่ → **ต้อง forward test demo ≥ 1 เดือน** ก่อนเงินจริง

### ประเด็นปรับปรุงที่เสนอไว้แต่ยังไม่ได้พิสูจน์บน MT5
1. **ไม้ BE เสมอ 43%** — ทดสอบ BE 3.0 แล้วแย่กว่า (บน MT5) ทางเลือกที่ยังไม่ได้ทำ: **partial TP** (ปิดครึ่งที่ ~1.5R แล้วเลื่อน BE ส่วนที่เหลือ) = แผน v1.4
2. **Long เข้าช้า/ไล่ราคา** (buy 40 ไม้ได้ +$32, sell 18 ไม้ได้ +$20) → ฟิลเตอร์ "ห้ามเข้า long ถ้าราคาห่าง HTF EMA เกิน X×ATR" หรือ RSI overbought (ยังไม่ทดสอบ)
3. **ช่วง chop (เม.ย.–พ.ค.)** คือจุดอ่อนหลัก — regime filter แบบ ADX/EMA-sep ไม่แก้ ต้องหากลไกอื่น เช่น **breakout + retest + signal bar** (Volman), buildup/body ใหญ่เทียบ ATR
4. **ขั้นตอนค้างอยู่:** รัน v1.3 บน MT5 ช่วง 2026.01.01–06.12 (มีขาลง มี.ค./มิ.ย.) เพื่อดูว่า short ทำเงินจริงไหม — **ยังไม่มีผลในหลักฐานที่ผมเห็น**

### ข้อผิดพลาดเชิงวิธีที่เกิดแล้ว (อย่าทำซ้ำ)
- เชื่อ Python sim เรื่อง exit mechanics → MT5 จริงตกจาก +$51 เหลือ +$16
- สรุปว่า "regime filter เป็นกระสุนเงิน" ตั้งแต่แผน Phase 2 → ข้อมูลทั้งปีปัดตก
- Bar-level sim ไม่รู้ลำดับ tick ภายในแท่ง จึงตัดสิน BE/trailing ไม่ได้

---

## 5. กระบวนการ validate ที่ใช้และควรคงไว้
1. Python bar-by-bar backtest (ใช้ spread จริงต่อแท่ง)
2. Walk-forward 4 fold ด้วยพารามิเตอร์คงที่ + OOS 60/40
3. MFE/MAE วัดคุณภาพ **สัญญาณเข้า** (ไม่ขึ้นกับกลไก exit)
4. **ยืนยัน exit logic ด้วย MT5 Strategy Tester แบบ tick จริงเท่านั้น**
5. Forward test demo ≥ 1 เดือน
6. ทำ simulator ให้ reproduce ผล MT5 จริง (+$51 / 58 เทรด / 25 BE) ก่อนจะเชื่อผลการปรับค่า

---

## 6. งานเก่าที่เกี่ยวข้อง (ที่มาของไอเดีย)

### GoldScalper Ultimate MT5 v3 (รวมจาก TrueScalper MQ4 6 เวอร์ชัน + USDJPY Range Scalper 4 เวอร์ชัน)
- 21 โมดูลเปิด/ปิดอิสระ (A–T): EMA3/7 + RSI2, BB bounce, BBW filter, ATR filter, swing confluence, NRTR, session filter, trailing, BE, daily loss/profit limit
- ค่าที่ calibrate จากข้อมูลทอง: BB(20, 2.0), BBW 0.6–2.2%, ATR multiplier 0.5–1.7×, session 00–04 และ 15–19 (server), RSI range 35/65, Range TP=$6 / SL=$8 (WR ~68% ในตลาดช่วงนั้น)
- **สรุปภายหลัง:** โหมด Range แพ้ในตลาดเทรนด์ → ถ้าจะใช้ ต้องเปิดเฉพาะเมื่อ regime = RANGE ซึ่งตรวจจับยากตามข้อ 4
- บทเรียนเทคนิค MQL5: ไม่มี `goto`; ใช้ `ACCOUNT_MARGIN_FREE` แทน `ACCOUNT_FREEMARGIN`; `POSITION_COMMISSION` เลิกใช้ → ดึงจาก `HistorySelectByPosition` รวม `DEAL_COMMISSION`; แยก realized P&L (DEAL_ENTRY_OUT/INOUT) ออกจาก unrealized; ติดป้ายหน่วย (USD/%/lots/bars) และ "0=disable" ทุก input

### การวิเคราะห์ Goldscalper v3 (ทุน $1,000, 0.10 lot ฐาน)
- M15 entry + H1 trend (MTF) โหมด TREND-only ให้ผลสม่ำเสมอที่สุดในช่วง ม.ค.–เม.ย. 2026 ซึ่งเป็นเทรนด์แรง (Range ต่ำกว่า)
- ออก 3 โปรไฟล์ความเสี่ยง: Defensive / Conservative / Aggressive

### GoldScalper_Signal.mq5 (indicator — ผลงานล่าสุดของ project)
- Donchian 40 (ปิดแท่งทะลุ) + ลูกศร buy/sell, ตัวกรองเทรนด์ H1 EMA21/50 (เปิด/ปิดได้), โซน SL/TP จาก ATR เฉพาะสัญญาณล่าสุด, เส้น round number อัตโนมัติ ($10 minor / $50 major, range ±$150), info panel (H1 bias, ATR, ระยะถึง round number, ADX), alert เมื่อปิดแท่ง (anti-repaint), 4 buffer สำหรับเรียกจาก EA ผ่าน `iCustom`
- Input ที่เห็นในโค้ด: `InpDonchian=40, InpUseTrendFilter=true, InpEmaFast=21, InpEmaSlow=50, InpAtrPeriod=14, InpAtrSL=2.5, InpAtrTP=5.0, InpRoundStep=10, InpRoundMajor=50, InpRoundRange=150`
- ⚠️ **ไม่ตรงกันระหว่างแหล่งข้อมูล:** memory จดว่า TP = 3.0×ATR แต่โค้ดในแชทเป็น **5.0×ATR** → เช็คไฟล์จริง
- ADX เป็น display-only โดยตั้งใจ
- **ขั้นถัดไปที่เสนอ:** เพิ่มเงื่อนไข retest + signal bar (Volman) กรอง false breakout

### MTF GHL Scalper (ออกแบบเก่า)
- GHL + EMA 3/5/15/45 บน 15m/5m, ATR entry zones, 3 confirmation gates, ADX toggle, money management สำหรับ GOLDmicro (contract 1, min lot 0.10 ตามที่จดไว้)
- Phase 1 fixed 0.10 lot ทดสอบ edge → Phase 2 dynamic 1%

---

## 7. แผนพัฒนา EA 6 เฟส (EA_Development_Plan_v1) + สถานะตามหลักฐาน
| เฟส | เนื้อหา | สถานะ / ข้อสังเกต |
|---|---|---|
| 0 | Verify & baseline (contract size, spread, reproduce baseline) | ✅ ทำแล้ว (contract = 1 oz) |
| 1 | Breakout + retest + signal bar, round-number filter, buildup/body > ATR | ❌ ยังไม่ทำ — ค้างเป็นขั้นถัดไปของ indicator |
| 2 | Regime filter (ADX/BBW/ATR%/MA-channel) | ⚠️ ทดสอบ ADX + EMA-sep แล้ว **ไม่ช่วย**; BBW/ATR% ceiling ยังไม่ได้ทดสอบกับ MFE/MAE |
| 3 | Range engine (BB bounce) เปิดเฉพาะ RANGE | ❌ ยังไม่ทำ (ติดปัญหาตรวจ regime) |
| 4 | Exit optimization: partial TP 1:1.5 แล้ว BE, structural trailing | ⚠️ BE 3.0 ล้มเหลว; partial TP ยังไม่ทดสอบบน MT5 |
| 5–6 | (รายละเอียดเฟสท้ายไม่ปรากฏในข้อความที่ดึงได้) | — |

---

## 8. สาระจากหนังสือใน project ที่ใช้ได้กับ EA

**เอกสารหลัก (3):** Bob Volman *Forex Price Action Scalping*, *The Master Swing Trader*, Falcon trendline trading guidance
**ไฟล์อื่น (28):** Scalping is Fun Part 1/2/4, Yakuza M15 BankScalp, Forex Scalping Strategy, Scalping Trading Top 5 Strategies (2 ไฟล์), High Win Rate Scalping Strategies, High Win Rate Day Trading Setups, High Win Rate Mean Reversion Scalping Strategies, The Indicator Scalping Playbook, Scalping Strategies Revealed (2 ไฟล์), Scalping Strategies 101 Proven Profitable, 20 Forex Scalping Trading Strategies (Thomas Carter), 50 Pips a Day, The Five-minute Momo Trade (Lode Loyens), 6 Simple Strategies, High Probability Scalping Strategy, Forex Set and Forget System, All You Need to Start Scalping, FalconFX Handbook, Forex Secret Trading Model, ShortTermTradingSecrets, Forex Trading Strategies Forex Buffalo Forum, Scalping Technique on Your Mobile (ไทย) ฯลฯ

### ประเด็นที่ดึงได้และเกี่ยวกับ EA
| แหล่ง | ประเด็น | นำไปใช้ใน EA ได้อย่างไร |
|---|---|---|
| Volman | **Round number zone** (xx00 / xx50) ถูกป้องกัน/โจมตีแรง; ราคาถูกดูดเข้าหา ("vacuum effect"); ในเทรนด์ชัดทะลุได้ง่าย | ไม่เข้าตามทิศที่ชนระดับกลมทันที; ใช้เป็นเป้า TP บางส่วน; ระดับทอง $10/$50 |
| Volman | **Buildup ก่อน breakout**: กล่อง/กลุ่มแท่งสะสม (block break), signal line จากแท่งที่ high เท่ากัน; ไม่มี buildup = โอกาส scratch | เงื่อนไข "แท่งก่อนหน้า N แท่งแคบ/สะสม" ก่อนเข้า breakout |
| Volman | **Signal bar + retest**: ถ้าพลาด break ให้รอ pullback ทดสอบระดับที่ทะลุ แล้วเข้าเมื่อ signal bar ถูกทะลุตามทิศเดิม | เงื่อนไข retest + signal bar (เฟส 1) |
| Volman | Cluster ของแท่งเหนือ/ใต้จุดเข้า = แนวต้าน/รับ อาจไม่ควรเข้า | ตรวจ swing/cluster ใกล้จุดเข้า |
| Master Swing Trader | เลขกลมเป็นแนวต้าน/รับ; ราคามักไปถึงกึ่งกลางระหว่างเลขกลม (เช่น 5 ของ 10); ทวีคูณ 50/100 เป็นกำแพงหลัก; reversal ใหญ่มักเกิดใกล้เลขกลม | โซน round number แบบ 3 ระดับ ($5 / $10 / $50) |
| 50 Pips a Day | เสี่ยง **2–3% ต่อไม้** (ตัวอย่าง $1,000 เสี่ยง 2% = $20); **R:R ≥ 1:2**; ตัดสินเทรนด์ 4H ด้วย price action, EMA200 แม่นบน daily; ห้ามตัดกำไรสั้น/ปล่อยขาดทุนยาว | risk module; ตัวกรอง HTF |
| 6 Simple Strategies | เลื่อน trailing หลังกำไรถึง **2R** แล้ว trail ด้วย SMA5 (ขยับ SL เมื่อปิดใต้/เหนือ SMA 2 แท่งติด); ชนะ <50% ก็กำไรได้ถ้า R:R ดี | partial/trail แบบ structural (ยังไม่ทดสอบ) |
| Scalping Strategies Revealed | ไม่ใช้ TP คงที่ แต่ปิดเมื่อกำไรเกินเกณฑ์ (ตัวอย่าง ≥ 8 pips) และปล่อยกำไรวิ่ง; trailing ฝั่ง broker มัก **ไม่เหมาะกับ scalping** เพราะต้องยอมเสียกำไรบางส่วน; ไม้ชนะใหญ่สุด >20× ไม้แพ้ใหญ่สุด | สอดคล้องกับ trail ATR ของ GoldTrendRider |
| Scalping 101 / scalping PDFs | กฎ 2%; stop loss เป็นแค่คำสั่งแนะนำ (gap ข้ามได้); "51% rule" — edge เล็กๆ ที่ 1:1 ก็มี expectancy บวก; SL วางเลย swing high/low | SL structural เป็นตัวเลือกเสริม |
| Mean Reversion / Indicator Playbook | BB + RSI + ADX < 25 สำหรับ reversion; SL วางเลย swing; trail ด้วย Parabolic SAR | ใช้เฉพาะ Range engine ซึ่งยังไม่พิสูจน์ |
| Falcon | วิเคราะห์ top-down (Monthly→1H) และ bottom-up; **Risk Entry** (เข้าก่อน pattern ยืนยัน, size เล็ก) vs **Reduced Risk Entry** (เข้าหลัง break ยืนยัน, SL กว้างกว่า, strike rate สูงกว่า); มีวิธี B/E และ scaling in | แนวคิดแยกโหมด entry (aggressive vs confirmed) |

**หมายเหตุ:** ข้อสรุป "หนังสือบรรจบกับข้อมูล" ในแผนเดิม (ตาราง §0 ของ EA_Development_Plan) ระบุว่า fixed-fractional ที่ 0.10 lot ต่อ $1,000 และ TW Sniper 0.01 lot ต่อ $3,000 สำหรับทอง → 0.10 lot บน $100 ที่ผ่านได้เพราะ contract 1 oz เท่านั้น **เป็นความเสี่ยงสัมพัทธ์สูงกว่าคำแนะนำในหนังสือมาก** (ดูข้อ 9)

---

## 9. ความเห็นของผม (เห็นด้วย / ไม่เห็นด้วย) เพื่อใช้ตัดสินใจใน project ใหม่

**เห็นด้วย**
- ทิ้ง scalp เร็วแล้วหันมา breakout + HTF trend: หลักฐานชัดและสอดคล้องกับหนังสือ (ไม่ตัดกำไรสั้น)
- ใช้ MT5 tick เป็นตัวตัดสิน exit และใช้ MFE/MAE ตัดสิน entry: แยกปัญหา entry กับ exit ได้ถูกต้อง
- ใช้ short ได้เท่า long: ข้อมูลช่วง มี.ค./มิ.ย. สนับสนุน

**ไม่เห็นด้วย / ระวัง**
1. **อย่าอ้าง PF 2.70 เป็นเป้า** — มันคือ in-sample บนช่วงเดียว ที่ OOS PF ตกต่ำกว่า 1 ตัวเลขที่ควรใช้วางแผนคือ ~1.2–1.5 หรือต่ำกว่า
2. **$100 / 0.10 lot = เสี่ยงมาก** แม้ DD backtest จะ 6.5% — 0.10 lot บน $100 เท่ากับเทรด 10× ของคำแนะนำในหนังสือ ($1,000 ต่อ 0.10 lot) ไม้แพ้แย่สุดจริง −$3.17 คือ 3% ของพอร์ต และ SL 2.5×ATR (~$27 บน M15) × 0.10 lot ≈ $2.7 ต่อไม้ — ถ้าเจอ gap/news spike 3–4 ไม้ติดกันที่ spread ขยาย พอร์ตจะเสียหายหนัก
3. **"ทดสอบ BE แล้วมี edge" เป็นการจูนบนข้อมูลเดียว** — ผล +$51 กับ +$16 ต่างกัน 3 เท่าจากพารามิเตอร์ตัวเดียว แปลว่า result ไวต่อพารามิเตอร์ ควรทดสอบ BE 0.75/1.0/1.25/1.5 บน MT5 เป็นช่วง ไม่ใช่จุดเดียว (ตอนนี้ยังไม่มีหลักฐานว่าทำแล้ว)
4. **ข้อมูลแค่ ~5.5 เดือน (ม.ค.–มิ.ย. 2026)** มี regime เดียวที่ซ้ำไม่กี่รอบ → ต้องหาข้อมูลย้อนหลังยาวกว่านี้ (หลายปี) ก่อนสรุปว่า edge จริง
5. **Retest + signal bar อาจไม่ช่วย** ในแบบที่คาด: regime filter ที่ "ดูสมเหตุสมผล" ล้มเหลวมาแล้ว 2 ตัว ให้ถือเป็นสมมติฐานและวัดด้วย MFE/MAE แยก "มี/ไม่มี" ก่อนเขียนลง EA
6. **ผมไม่แนะนำเริ่มจาก Range engine** — หลักฐานทั้งหมดบอกว่าแพ้ในตลาดเทรนด์ และไม่มีตัวตรวจ regime ที่เชื่อถือได้ ถ้าต้องมี ให้ทำเป็น "ไม่เทรดเมื่อ chop" มากกว่า "เทรดสวน chop"

### ข้อเสนอลำดับงาน (ใน project ใหม่)
1. รวบรวมไฟล์จริง: `GoldTrendRider_MT5_v1.mq5` (v1.3), `.set`, manual ไทย, `GoldScalper_Signal.mq5` จากแชทเดิม (อยู่ในแชท "EA Scalper ย้อนหลังและการตั้งค่าพอร์ต micro lot" และ "Scalper indicator สำหรับ MetaTrader 5")
2. รัน v1.3 บน MT5 ช่วง 2026.01.01–06.12 (ค้างอยู่) + ส่ง report มาวิเคราะห์ short/long
3. หาข้อมูลทองระยะยาวกว่า 5.5 เดือน แล้วทำ walk-forward ใหม่ด้วย simulator ที่ calibrate กับ MT5 แล้ว
4. ทดสอบเป็นช่วงของ BE (0.75–1.5) และ partial TP บน MT5
5. ทดสอบ retest + signal bar และ buildup ด้วย MFE/MAE ก่อน แล้วค่อยใส่ EA
6. ใส่ guard ที่ยังขาด: news/economic calendar filter, spread spike guard, สัดส่วน lot ต่อ equity ที่เหมาะสม
7. Forward test demo ≥ 1 เดือนก่อนเงินจริง

---

## 10. ที่มาของข้อมูล (แชทใน project)
- "EA Scalper ย้อนหลังและการตั้งค่าพอร์ต micro lot" — https://claude.ai/chat/725ea700-cff9-41ed-873b-e2408909e243 (หลัก: validation, GoldTrendRider, parameter, ผล MT5)
- "Scalper indicator สำหรับ MetaTrader 5" — https://claude.ai/chat/acf70a03-f34a-489c-a42c-e60465bbe039 (GoldScalper_Signal.mq5)
- "การวิเคราะห์และตั้งค่า Goldscraper EA สำหรับ Gold trading" — https://claude.ai/chat/e1c655a9-d196-476b-bd65-b985bb0d1c37
- "สร้าง Expert Adviser ใหม่สำหรับ MetaTrader5" — https://claude.ai/chat/9d895380-dfbb-4c10-a648-824e45b16013 (GoldScalper Ultimate v3)
- ผมเห็นไฟล์แนบในแชทเหล่านี้ไม่ได้ จึงไม่รู้ว่ามีไฟล์ `.mq5` อะไรแนบอยู่บ้าง นอกจากที่ข้อความในแชทอ้างถึง
