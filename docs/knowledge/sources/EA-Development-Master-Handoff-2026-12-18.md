# EA / Indicator Master Handoff — project "EA - indicator Forex"
รวบรวมเมื่อ 2026-12-18 จากเอกสารใน project (อ่านเนื้อหาจริงของเอกสารหลักด้าน EA/indicator ครบ; เอกสารด้าน dashboard/ops บางส่วนยังไม่ได้อ่าน ดูภาคผนวก B)
ใช้เป็นข้อมูลตั้งต้นสำหรับ project พัฒนา EA อื่น ทุกตัวเลขอ้างอิงเอกสารต้นทางที่ระบุในวงเล็บ

> **กฎอ่านตัวเลข:** ผลเกือบทั้งหมดมาจาก Python simulation = **สมมติฐาน** ผลตัดสินคือ MT5 Strategy Tester แบบ real-tick และ forward test บน demo ณ วันนี้ **ยังไม่มี EA ตัวใดที่ผ่าน MT5 real-tick ระยะยาว** (CDC_AZ_EA v1_01 ผ่านเฉพาะ Tester ปี 2026 และเทียบจุดเข้ากับ sim ตรงกัน)

---

## 1. สภาพแวดล้อมและข้อเท็จจริงที่ต้องรู้ก่อนเขียน EA

### 1.1 บัญชี / symbol (XM MT5, GOLDmicro)
- contract 1 oz ต่อ 1.0 lot · **min lot 0.1**, step 0.01 · tick value 0.01 ต่อ tick 0.01 → lot 0.10 ราคาขยับ $1 = $0.10 · stops level 0 · filling IOC · เวลาซื้อขาย 01:02–23:58 (ศุกร์ M1 สุดท้าย 23:57)
- swap (Specification ธ.ค.): long −69.5 / short +15.07 points ต่อคืน, พุธ ×3. (config dashboard 1 ต.ค.: −87.87 / +21.97 — ค่าเปลี่ยนตามเวลา; ผล sim ส่วนใหญ่ใช้ −87.87/+21.97 ย้อนไปทุกปี ซึ่งทำให้ต้นทุน D1/H4 ช่วงปีเก่าสูงเกินจริง)
- ทุนที่ใช้พิจารณา **$100, lot เริ่มต้น 0.10** (micro) ⇒ **โหมด Risk % ใช้ไม่ได้จริง** (lot ที่คำนวณได้ราว 0.01–0.05 < min lot → EA ข้ามทุกไม้) ต้องใช้ Fixed 0.10 ซึ่งเท่ากับเสี่ยง ~1–4.5% ต่อไม้ (SL 2 ATR(H1) ≈ $44/oz ปลาย พ.ย. 2026 = $4.40/ไม้)
- ทุนที่ทำให้ lot 0.10 เสี่ยง 1% บน H1 ≈ $355–440; เสี่ยง 2% ≈ $178; DD ในอดีต $58 ที่ 20% ของทุนต้องมี ≈ $290
- บัญชี hedging หรือ netting ยังไม่ยืนยัน (ถ้า netting ระบบแยก magic ไม่ทำงาน)

### 1.2 เวลาเซิร์ฟเวอร์ XM / DST (xm-dst-and-freeze)
- XM เปลี่ยน DST ตามวัน **EU** (อาทิตย์สุดท้ายของ มี.ค./ต.ค.) ไม่ใช่ US: GMT+3 ฤดูร้อน / GMT+2 ฤดูหนาว (เปลี่ยน 2026-10-25)
- รอยต่อวันของ 17:00 New York = broker 00:00 ปกติ แต่ **23:00 ในสัปดาห์ที่ US/EU เปลี่ยนไม่พร้อมกัน (2–3 สัปดาห์/ปี)** กฎ "XM = UTC+3 ตอน US DST" ผิด 1 ชม. ในช่วงนั้น → ใช้ Europe/Athens หรือ offset ที่วัดจริง
- วันหยุดปิดเร็ว (เช่น 19:54, 21:24) และศุกร์ 23:57: อย่าสมมติว่าตลาดเปิดถึง 23:58 (บั๊ก "Friday VOID" ใน simulator)

### 1.3 ข้อมูลราคา (ไฟล์ใน project)
- GOLDmicro CSV ถึง 2026-08-14: D1/H4/H1 จาก 2013-01, M30 2018-02, M15 2022-05, M5 2025-03, M1 2026-05-06; ต่อด้วย Drive archive ถึง 2026-10-15 (**ไม่มี H1 ต่อเนื่อง 16 ต.ค.–20 พ.ย. 13:00**)
- **H1/H4 ช่วง 2013-01..05 มีแท่งรายวันปนอยู่ → ตัดทิ้ง ใช้ตั้งแต่ 2013-05-09**
- spread ใน CSV = 0 ก่อน ~2016-10 (D1/H1 ถึง 2015 = 0, 2016 = 82%) → impute 30 points (หรือ min $0.30)
- มีข้อมูล EURUSDmicro / GBPUSDmicro (D1/H4/H1 จาก 2010, M30 2018-11, M15 2022-11, M5 2025-07)
- ATR: MT5 `iATR` = SMA ของ TR; CDC EA ใช้ Wilder → ค่า "ATR" สองกลุ่มไม่เท่ากัน; EMA/DEMA ใน Python seed ต่างจาก MT5 เล็กน้อยช่วงต้นข้อมูล

---

## 2. วิธีวิจัย / หลักการที่ใช้ซ้ำได้
1. วัดผลเป็น **R** (กำไร ÷ ความเสี่ยงตอนเข้า = k×ATR) เพราะทองจาก ~$1,200 → ~$4,000 และ ATR(H1) ~$2.3 (2018) → ~$24.6 (2026): ผลหน่วย $ ที่ 1 oz ถูกครอบงำโดย 2024–26 (ไม้ใหญ่ขึ้น 5–10 เท่า) ซึ่งหลอกตา
2. ต้นทุน: spread จริงจากแท่ง (ขั้นต่ำ ~$0.30), slippage $0.05–0.20/รอบ, swap; ลำดับในแท่ง SL ก่อนเสมอ; แท่งสัญญาณปิดแล้วเท่านั้น เข้า open แท่งถัดไป
3. **ตัวกรองทดสอบ 3 ชั้น:** (ก) train/test แยกช่วง (เลือกค่าจากที่ราบของ train ไม่ใช่ยอดแหลม) (ข) shift-null / random-entry (เลื่อนสัญญาณทั้งก้อน 150–500 รอบ) (ค) spread ×2 และ + slippage $0.20
4. ดู "กำไรเมื่อตัด 3 ไม้ดีสุด" เสมอ (กำไรกระจุกตัวมากทุกกลยุทธ์ trend-following)
5. multiple comparison: ทดสอบรวมหลายพันแบบ ไม่มีคู่ใดผ่าน Bonferroni; z/p ที่ดีที่สุดจึงสูงเกินจริง
6. Python port ต้องมี regression: GoldMA baseline = 1476 ไม้ / 115.7R / DD 67.2R; TDI v1 = 976 ไม้ / 41.71R; CDC README = 554 ไม้ / +178.7R / PF 1.80 / DD 19.4R
7. null ที่ถูกต้องต้อง **คุมทิศที่ราคาเข้าหาระดับ** (volume profile) และใช้ระยะ/ความสูงเท่ากัน (supply-demand)

---

## 3. มาตรฐานความเสี่ยงของ EA ทุกตัว (ea-risk-baseline v0.2 — ร่าง ข้อ A/A2 เจ้าของยืนยันแล้ว)
**A (เจ้าของกำหนด):** SL fixed อิง ATR ตั้งแต่เปิดไม้ · เมื่อมีกำไรเลื่อน SL กันทุนแบบ **BE+** · เน้นรักษาทุน
**A2:** k ของ SL แยกตามกลยุทธ์ · การหยุดเมื่อขาดทุนยังไม่ตายตัว (ขึ้นกับกลยุทธ์) · พอร์ต micro $100, lot 0.10 · โหมด lot 2 แบบ (Risk % / **Fixed 0.10 ค่าเริ่มต้น**) · โหมด TF Single/MTF เลือกได้

| ข้อ | กติกา |
|---|---|
| B1 | SL อยู่ใน request เดียวกับเปิดไม้; หลัง fill ตรวจว่ามี SL ไม่มีให้ตั้ง ตั้งไม่ได้ให้ปิด |
| B2 | SL = k × ATR(14) ของ TF สัญญาณ จากแท่งปิด **ล็อก ATR_entry** ไม่คำนวณใหม่ |
| B3 | k > 0 ห้ามปิด SL ห้ามขยับออก |
| B4 | Risk %: คิด lot จาก % equity/ระยะ SL ปัดลง ต่ำกว่า min = ข้ามไม้ ห้ามปัดขึ้น |
| B5 | Fixed lot: แสดงความเสี่ยงจริง ($/%), เพดานต่อไม้ (ค่าเริ่มต้นปิด) |
| B6 | BE+: กำไร ≥ m×ATR_entry → SL = entry ± (spread + buffer 10 pts); ทางเดียว; ตรวจ retcode ลองซ้ำ |
| B7 | พิจารณาชดเชย swap ใน BE+ (ยังไม่ทดสอบ; long ข้ามคืน ≈ $0.07–0.08/คืน ที่ 0.10 lot) |
| C1/C2 | หยุดเมื่อขาดทุนรายวัน (เสนอ 2%) / DD จาก peak (เสนอ 15%) — input ค่าเริ่มต้น **ปิด** นับเฉพาะ magic+symbol รอดหลัง restart |
| C3 | spread filter เปิดเป็นค่าเริ่มต้น |
| C4 | ตรวจ free margin (≤ 90%) |
| C5 | 1 ไม้ต่อ magic ห้าม martingale/grid/ถัวขาดทุน |
| D1–D5 | สัญญาณจากแท่งปิด; ticket+magic+symbol; หลัง restart เทียบสถานะสัญญาณปัจจุบัน; ปิดไม้ลองซ้ำจนยืนยัน; filling mode/retcode/stops level; regression ปิด guard ใหม่แล้วรายการเทรดต้องตรง |

- BE แคบลง **ไม่ใช่** เครื่องมือลด DD ที่คุ้มสุด: CDC BE 1.0 แทน 1.5 → DD −28%, กำไร −36% (ลด risk% 28% เสียกำไรน้อยกว่า) แต่ใช้ได้เมื่อ lot ยังลดได้
- SL ไม่กัน gap: 2026-04-13 weekend gap fill ขาดทุน ~2 เท่าของแผน
- แผน: เขียน `RiskCore.mqh` กลาง (B, C, D3, D4) → ใช้กับ CDC v1_03 เป็นอ้างอิง → regression D5 → ค่อยใช้กับ GoldMA/ORB Gate

---

## 4. สถานะ EA ทั้งหมด

| EA | สถานะ (ณ 2026-12-02) | Repo / Drive |
|---|---|---|
| **GoldMA v2.01** | ตัวเลือกหลัก compile ผ่าน ยังไม่ผ่าน Tester | repo `eas/gold-ma/` · Drive `GoldMA EA/` |
| **CDC_AZ_EA v1_02** | ตัวเลือกหลักอีกตัว (logic = v1_01) | `eas/cdc-action-zone/` · Drive `06_CDC-ActionZone/` |
| ORB Gate EA (แบบ 1/2) | **ยังไม่เขียนโค้ด** (มีสเปก+ผล sim) | – |
| TDI v1.01/v1.10 | เข้ากรุ (holdout 2018–22 PF 0.86) | `archive/eas/tdi` |
| GoldORB v1.00 | เข้ากรุ (พัก P0) | `archive/eas/gold-orb` |
| MTF-SMC v4.31 | เข้ากรุ (PF 1.00, SL 0.8 ATR แคบ) | `archive/eas/mtf-smc` |
| Nison v4.12 | เข้ากรุ (2015–2026 PF 0.92 ขาดทุนทุกปี 2015–2024) | `archive/eas/nison-candle` |
| gold-trend, ichimoku | ยังไม่เคยตรวจ | `eas/` |
| HaikuTrader v0.10 | ร่าง รอ compile/ทดลอง (PR #1 ยังไม่ merge) | `eas/haiku-trader/` |

Repo: `ppeeradet/mt5-ea-collection` main = `3bc4b5d`; `ppeeradet/mt5-indicator-collection`; simulator `tools/sim/goldma_sim.py`, studies `tools/sim/{goldma,tdi,smc,nison}_study/`, `tools/sim/compare/`; Drive `02_Indicators-MT5` id `1n8YxW2BfmlU_5H3rUtX7T5Njb4I1C4Om`; Drive 5 EA เดิม folder `1bwY5732y6PFlxUHpm1OpgMyVr-TJuruH`.

### 4.1 CDC_AZ_EA (CDC Action Zone) — ตัวที่หลักฐานเข้าข้างที่สุด แต่ in-sample ทั้งหมด

**สเปก v1_01/v1_02 (ค่าเริ่มต้นที่แนะนำ)**
- สัญญาณ CDC V3 บน **H1**, ตัวกรอง **H4 zone** (BUY ต้อง filter-TF เป็น Green, SELL ต้อง Red); โหมด filter ZONE | STATE | OFF; EA ไม่ขึ้นกับ TF กราฟ; CDC: close, EMA 12/26, smoothing 1, lookback 600 แท่งปิด
- ตัวกรอง over-extension (ค่าเริ่มต้นเปิด): ข้ามถ้า close(H1) เกิน EMA12(H1) > **1.4 ATR(H1)** ตามทิศ และ close(H4) เกิน EMA12(H4) > **0.55 ATR(H4)**
- SL = 2.0 × ATR14(Wilder) ของ entry TF ที่แท่งสัญญาณ (ใส่ใน order; เก็บ `A=<ATR>` ใน comment, tag `CDCAZ101`)
- BE+: เมื่อ high/low ของแท่งปิดนับจากแท่งเข้า ≥ 1.5×ATR_entry → SL = entry ± (spread + 10 pts), ครั้งเดียว ไม่ถอย (`InpBE_Check` = BAR_CLOSE (ตรง sim) | TICK)
- ออก: สัญญาณตรงข้ามของ entry TF (ไม่ผ่านตัวกรองก็ปิด) · **ไม่มี TP · ไม่มี trailing · 1 ไม้ต่อ symbol+magic · ไม่ pyramid · ไม่ hedge** · magic 2611261
- Lot: FIXED | RISK_PERCENT | RISK_MONEY, InpMaxLot; ค่าแนะนำเดิม Risk 0.5% ใช้กับ $100 ไม่ได้ → **ตั้ง Fixed 0.10**
- Optional: InpDirection, InpMaxSpreadPts, InpSkipATRmult (ข้ามถ้า ATR > 2× median 500 แท่ง), InpShowColourCode, panel แสดงชื่อสีโซน

**CDC V3 logic ที่แท้จริง (Pine v5 "CDC ActionZone V3 2020" โดย piriya33; แนวคิดจากลุงโฉลก)**
- xPrice = EMA(src, smooth=1) = close; Fast=EMA12, Slow=EMA26; Bull = Fast>Slow
- Green = Bull & price>Fast (BUY zone) · Yellow = Bull & Slow<price<Fast · Orange = Bull & price<Slow · Red = Bear & price<Fast (SELL zone) · Aqua = Bear & Fast<price<Slow · Blue = Bear & price>Slow
- buycond = Green และ Green[1]==0; sellcond = Red และ Red[1]==0; bullish = barssince(buycond)<barssince(sellcond)
- **BUY = bearish[1] AND buycond; SELL = bullish[1] AND sellcond** (สลับกันเสมอ → "มี position อยู่แล้ว" ไม่เคยบล็อกไม้ใน 13 ปี ตัวบล็อกคือตัวกรอง)
- ≠ AFL Basic (ซื้อที่จุดตัด EMA เอง เร็วกว่า)
- Port ของเพื่อน (CDC_ActionZone.mq5 v3.00): สัญญาณเหมือนกัน 0 ต่าง (H4 684, H1 2,640, M15 3,454 สัญญาณ) → EMA seed ไม่สำคัญบน history ยาว; ของเราเด่นกว่าเรื่อง input สี/ confirmed-only (ของเพื่อนวาด BUY/SELL บนแท่งที่กำลังก่อตัว = repaint ในแท่งสด); ของเพื่อนมี alert trend/zone change ที่ควรยืม
- Indicator v1.01: สีทั้งหมดเป็น input, Fast=Magenta/Slow=Silver (ไม่ชนสีโซน), colour-code panel, `InpConfirmedOnly`; buffer map ไม่เปลี่ยน; **EA คำนวณโซนเอง ไม่อ่าน buffer indicator**

**ผล Python (H4→H1, L+S, 2013-07..2026-08, ต้นทุน+swap, หน่วย R)**
| เงื่อนไข | n | avgR | sumR | PF | DD R | หมายเหตุ |
|---|---|---|---|---|---|---|
| ไม่มีตัวกรอง/ ext, SL2 | 796 | +0.19 | – | 1.31 | 45.6 | 12/14 ปีบวก; pre-2024 +0.170, 2024+ +0.268 |
| + BE 1.5 | 796 | +0.200 | +158.8 | 1.47 | 28.7 | |
| + ext 1.4/0.55 (**config แนะนำ**) | 554 | **+0.323** | **+178.7** | **1.80** | **19.4** | 11/14 ปีบวก; halves +0.247/+0.371 |
| L only | – | +0.364 | +105 | – | 18.4 | S only +0.275, +73R, DD 9.2 |
- ปีขาดทุน: 2018 (−31.5R รุ่นไม่มี ext), 2021 (−19.5R); port ภายหลังได้ 557 ไม้ / +208R / PF 1.95 / DD 16.5R (มองดีกว่าเดิม ~15%)
- ตรวจ ext filter: percentile เทียบสุ่ม 93.5–99 (ต่ำ-กลาง evidence; ~14 variants); เกณฑ์ 1.4 ≈ percentile 80 ของ 2013–2018 (ไม่ได้จูนจากข้อมูลหลัง)
- **กำไรกระจุก:** top 5 ไม้ = 25% ของ gross profit, top 20 = 54%, top 50 = 83%; ตัด 10 ไม้ใหญ่สุด sumR 178.7 → 32.0; 59 ไม้จบ ≥2R ถือ 237R เหนือเส้น 2R; ไม้ที่ถึง 2R แล้วกลับมา ≤0 มีแค่ 9%
- ช่วงที่ไม่มี edge: 2021-01..2022-06 CDC PF 0.83 (−5.0R); ก่อน 2024 ในรุ่น USD-based ใกล้ศูนย์

**MT5 Tester จริง (Tum, 2026.01.01–11.25, 79% real ticks, $100, fixed 0.1)**
| run | ไม้ | net | PF | equity DD | top-3 | net ไม่นับ top-3 |
|---|---|---|---|---|---|---|
| H4 zone→H1 | 36 | +33.48 | 1.49 | 37% ($65) | +87.18 | −53.70 |
| H1 zone→M15 | 154 | +72.25 | 1.56 | 28% ($51) | +84.18 | −11.93 |
- parity กับ sim: H4→H1 tester 26 ไม้ vs sim 28, **จุดเข้า+ทิศตรงทั้ง 26**, ATR ตรง 0.00%, ออกแท่งเดียวกัน 25/26; sim-only 2 ไม้ (2026-04-27 03:00, 2026-07-01 01:00) เกิดช่วงเปิดตลาด 01:00–03:00 → น่าเป็นต่างข้อมูล/tick แรก (ยังไม่ได้ตรวจ Journal)
- Optimizer TF 89 passes: median PF 0.91, ไม่มีบริเวณเรียบ (peak แยก) → **อย่าเลือกคู่ TF จาก optimizer 11 เดือน**; PF>1 แค่ 40% ของคู่; M5..M15 ทั้งหมดแพ้ cost
- ความเสี่ยงที่ lot 0.10 บน $100: median 3.5% (H1) / 1.7% (M15), max 10.9% / 6.0%

**คู่ TF ทดสอบ (R, เกณฑ์ไม่จูนต่อ TF)**
| HTF→LTF | base avgR/PF | both ext filters avgR/PF/DD | หมายเหตุ |
|---|---|---|---|
| H4→H1 (2013–26) | +0.200/1.47 | +0.322/1.80/19.4 | **เดียวที่บวกทั้งสองครึ่ง** |
| H4→M15 (2022–26) | +0.035/1.08 | +0.211/1.49/27.6 | 4 ปี 375 ไม้ ตัวเลือกสอง |
| H4→M30 | +0.004/1.01 | +0.106/1.25 | |
| H1→M15 | −0.019/0.96 | +0.048/1.11/46.7 | |
| D1→H4 | −0.045/0.90 | +0.041/1.10 | ใน USD เคยดูดี = price-level bias |
| M30→M5 (2025–26) | −0.021/0.95 | −0.045/0.90 | ตัวกรองไม่ช่วย |
- ผล USD เดิม: D1→H4 PF 1.28–1.33; H1→M15 PF 1.30 (2022+) — ในหน่วย R หายไป

**ข้ามสินทรัพย์:** สเปกที่จูนกับทอง **ไม่ generalize** — EURUSD H4→H1 แพ้ 12/14 ปี (PF_R 0.73), GBPUSD ≈ เสมอตัว (1.03), D1→H4 บวกทุก symbol แต่เฉพาะก่อน 2024; M15/M5 บน FX แพ้ cost (cost/R: H1 0.086, M15 0.181, M5 0.360) ⇒ ใช้เฉพาะทอง

**ข้อสรุปจากการทดสอบ "แนวคิดเพิ่ม" (ทั้งหมดไม่ผ่านเข้าค่าเริ่มต้น)**
| แนวคิด | ผล | ตัดสิน |
|---|---|---|
| TP คงที่ 1–6R | ทุกแบบแย่กว่า no-TP (no TP avgR +0.323; TP 6R +0.210; TP 1R −0.020) | ไม่ใช้ |
| ปิดบางส่วน 50%@1R/3R, 33%@2R | +0.173..+0.249 < +0.323 | ไม่ใช้ |
| trailing 2/3 ATR หลัง BE | +0.074 / +0.126 | ไม่ใช้ |
| BB(20,2/2.5/3) partial 50% (ไอเดียเพื่อน) | −30–45% sumR | ไม่ใช้ |
| BE 1.0 ATR | DD −28%, กำไร −36%; ret/DD 9.2→8.2 | ตัวเลือก smooth curve |
| Long-only | L +105R vs S +73R; ก่อน 2023 สองฝั่งเท่ากัน (+0.215/+0.206) | ตัวเลือก ไม่ใช่ default |
| Pyramiding (add เมื่อทุก leg ถึง BE + ก้าว 1.5 ATR, max 2) | sumR +293.7 vs +158.8, PF 1.60, DD 32.5 (+13%) | **Tum ตัดสินใจไม่ทำ (single position)** — ผล sim บวกแต่ขยายความเสี่ยง regime ของทอง; TP บน add ทำให้แย่ลง |
| Hedge/ไม่ปิดสวน | PF 0.28–0.41 | ห้าม |
| ข้าม ext filter ตอน flip | n 869, PF 1.44, DD 29.7 | ห้าม |
| Volatility-regime filter | กลับทิศตามยุค | ห้าม; ใช้ skip ATR>2×median เป็น guard เท่านั้น |
| StochRSI "more" arrows (เพื่อน) | = pyramiding | ไม่ทำ |
| SqueezeMomentum (LB) เป็นตัวกรอง | mom sign ซ้ำกับ CDC (79–81%); squeeze state กลับทิศระหว่าง TF | ไม่ใส่ EA |
| AMA (Kaufman) แทน/เสริม | ดู §6.3 | ไม่ใช้ |
| เลือก SL | SL 2–3 ATR ราบ; ≤1.5 แย่; SL จาก H4 ATR ไม่ดีกว่า | 2.0 |

**ข้อบกพร่องของ v1_02 เทียบมาตรฐานความเสี่ยง (อ่านโค้ด)**
1. ปิดตามสัญญาณสวนลองซ้ำได้แค่ในแท่งเดียว (`gDoClose` ถูกล้างเมื่อขึ้นแท่งใหม่, ~บรรทัด 544)
2. D2: ประเมินเฉพาะแท่งปิดล่าสุด; ตอน attach ไม่ประเมินแท่งที่ผ่านไป → ปิดเครื่อง/หลุดช่วงสัญญาณสวน ไม้ค้างจนชน SL/BE/สัญญาณถัดไป
3. `InpSL_ATR=0` ได้; fixed lot ไม่มีเพดานเสี่ยง; Risk % รับได้ถึง 10%
4. ไม่มี C1/C2; spread filter ปิดเป็น default
5. ไม่ตรวจ SL ซ้ำหลัง fill; ระยะ SL คิดจากราคาก่อน slippage
6. ATR_entry อยู่ใน comment ถ้าถูกแก้ ใช้ ATR ล่าสุด
7. **ต่างจาก sim (บันทึกไว้ ไม่แก้):** sim ปิดที่ open ถ้าแท่งถัดไปเปิดเลยระดับ BE; EA ตั้ง SL ฝั่งผิดไม่ได้ (stops level) จึงรอจนราคากลับ — เกิด ~4% ของการ arm BE (11/284, ~1/ปี) ผลไม่แน่ (+4.4R จาก 1 ไม้ +6.8R); แก้ในอนาคต = ปิด market เมื่อราคาเลยระดับ BE (v1_03 ต้องเทียบ Tester)
8. บัญชี netting จะรวมไม้; Risk % ใช้ equity ทั้งบัญชี; margin ใช้ free margin ทั้งบัญชี; ห้ามสอง chart magic เดียวกัน
- งานค้าง: Tester long run 2013–2026 (Risk 0.5% → ~42 ไม้/ปี คาด PF_R ~1.8, 11/14 ปีบวก); เทียบ v1_02 vs v1_01; ตรวจ Journal 4 สัญญาณ sim-only

### 4.2 GoldMA EA v2.01 (MA 2 เส้นตัด + กรอง TF ใหญ่)
- สัญญาณ: เส้นเร็วตัดเส้นช้าที่แท่งปิด (shift1 vs shift2) บน InpEntryTF (M1–MN) ชนิด MA: SMA/EMA/SMMA/LWMA/DEMA/TEMA/HMA; **ค่าเริ่มต้น EMA 8/15 H1**; ตัวกรอง MTF: H4 close vs EMA20 (หรือ MA เร็ว vs ช้าของ TF กรอง); Single = ไม่กรอง (ไม่แนะนำ); TF กรองต้องใหญ่กว่า TF เข้า 4–6 เท่า
- SL 2 ATR (ไม่มี fixed $) · **BE+ ที่ 0.75 ATR (ทุก tick)**; ถือสูงสุด 120 ชม. (ปฏิทินรวมวันหยุด — G1); ออกเมื่อเส้นตัดกลับ (ตรวจจาก "สถานะเส้น" จึงจับสัญญาณที่พลาดตอน EA ปิดได้ — แก้ G5); ไม่มี TP ไม่มี trailing
- Entry window 15 นาทีหลังซื้อขายแรกของแท่ง (กันเข้าช้า), เข้าได้ 5 ครั้ง/ช่วง; spread ≤ 60 pts (รอ ไม่ยกเลิก); margin ≤ 90%; daily loss (ปิด); ชั่วโมงเทรด; ทิศ; magic 26120200
- แต่ละแท่งสัญญาณใช้ครั้งเดียว (Global Variable `GMA2_<symbol>_<magic>_sig`, `..._atr_<ticket>`) — อย่าลบขณะมีไม้
- Panel 5 หมวด + เส้น MA + เครื่องหมายเข้า/ออก (ไม่ต้องใช้ indicator แยก)
- Preset: 1 short H1+H4 EMA8/15 (default) · 2 medium H1+H4 LWMA10/30 BE+1.5 · 3 swing H4+D DEMA8/20 BE+1.5 · 4 compat v1.20 (regression) · 5 Risk 1%

| Preset | train PF/DD R | test PF/win/DD R | $ (2022-07+) กำไร/DD | ไม้/เดือน | ถือ median |
|---|---|---|---|---|---|
| 1 short (default) | 1.61/13 | 1.41/57%/18 | 140/60 | 10 | 4 ชม. |
| 2 medium | 1.13/45 | 1.33/45%/20 | 150/59 | 10 | 10.5 ชม. |
| 3 swing | 1.41/9 | 1.30/40%/13 | 120/60 | 4.6 | 29 ชม. (เสี่ยง/ไม้ ×2) |
| 4 compat v1.20 | 1.27/36 | 1.10/26%/67 | 109/58 | 10.5 | 10.5 ชม. |
- ชุด 1 ไวต่อ spread: spread ×2 → test PF 1.12, DD 18R→46R; ×2 + slip $0.20 → train ขาดทุน (ในการเทียบ 3 ตัวได้ PF 1.22 / 1.17 ในช่วงร่วม)
- **ผลการศึกษา (≈4,300 แบบ; train 2015–2020 / test 2021–2026-10-15)**
  - ชนิด MA: DEMA/HMA/LWMA (หน่วงน้อย) ดีกว่า SMMA/SMA/EMA ยาว; DEMA สม่ำเสมอสุดข้าม train/test; ชนิด MA สำคัญน้อยกว่าตัวกรอง TF ใหญ่
  - เส้น: 1 เส้น (ราคาตัด MA) แย่กว่า 2 เส้น; 3 เส้นไม่ดีขึ้น → คง 2 เส้น
  - Single TF ติดลบใน train ทุกชุด (H1 single median −42/−9 ×1000 R/ไม้); H1+H4 > H1+D1 ใน test; H2+H4 ดีสุดใน test แต่ EA ไม่มี H2
  - ค่า MA ที่ราบ: EMA H1+H4 fast 5–10/slow 15–20; DEMA H2+H4 fast 8–10/slow 15–25; หลีกเลี่ยง slow ≥100, fast 1–3
  - SL: ATR 2.0 กลาง; 1.0 แคบเกิน (DD สูง); fixed $ ไม่ดีกว่าและความหมายเปลี่ยนตามราคา
  - BE: ไม่มีค่ากลางที่ดีทุกกลยุทธ์ — ถือสั้น (EMA 8/15) ได้ประโยชน์จาก BE 0.5–0.75; ถือยาว (DEMA/LWMA) ใช้ 1.5+ หรือปิด (BE 0.5–1.0 ทำแย่ลง); BE ทำ win rate สูงขึ้นเสมอแต่ไม่ใช่ตัววัดที่ถูก (ชุด 1: 29% → 57%)
  - ออก: **TP คงที่ทำลายผล** (H1+D1: TP 2 ATR −53.5R); ถือสูงสุด 48 ชม. แย่ (54.7R vs 115.7R); trailing 3 ATR แย่; long-only 150.9R/DD 20.8 พึ่งขาขึ้นทอง (ไม่แนะนำเป็น default)
  - ตัวกรอง H4 ดีกว่า D1 (common: PF 1.48 vs 1.22; DD R 14 vs 37.5)
- **ความน่าเชื่อถือ:** random-entry shift p (H1+D1 0.006; H1+H4 0.004; H2+H4 ma 0.002); แต่ใน common period ตัวกรอง D1 ไม่ดีกว่าสุ่มตัดสัญญาณ (p 0.39); **ไม่มีคู่ใดผ่าน Bonferroni (0.05/70)**; walk-forward rank corr train→test 0.07/0.05/0.00/0.24 → อันดับในอดีตแทบทำนายไม่ได้ (แต่ 5 อันดับต้นของ train บวกใน test ทุกรอบ); EA ค่าเดิม (preset 4) ใน test แยกจากสุ่มไม่ได้ (p 0.22)
- รายปี (H1+D1, R): 2018 −15.6, 2019 −8.7, 2021 −7.8, 2022 −13.0, 2023 −6.1, 2024 −12.8, 2025 +45.7, 2026 +25.5 ⇒ กำไรกระจุก 2025–26; ช่วง 2021-01..2022-06 GMA PF 0.94
- **DD ในเงินคงที่ราว $58–60 ทุกชุด (≈58–60% ของ $100)** ไม่ใช่ "รักษาทุน" — เปลี่ยน MA/SL/BE แก้ไม่ได้ ต้องเพิ่มทุนหรือ lot เล็กกว่า (ต้องยืนยัน min lot)
- ข้อบกพร่อง v1.20 ที่แก้ใน v2: M1 (`PositionSelect(_Symbol)` บน hedging), G4 (restart เข้าสัญญาณกลางแท่ง), G5, G6 (ไม่ retry), G7 (ATR_entry หลัง restart); ยังคงอยู่: G1 นับ 120 ชม. รวมวันหยุด
- indicator `GoldMA_Signal_v1_00` ยังเป็นตรรกะเดิม LWMA+D1 ไม่ตรง v2 และไม่มีเครื่องหมายออก (ในชุด long EA ออกเพราะตัดกลับ 564 ครั้ง ซึ่ง 563 ครั้งไม่มีลูกศร)
- ข้อจำกัด v2.01: ไม่มี H2 ในรายการ TF; ไม่มี news filter/ปิดก่อนสุดสัปดาห์/C2; BE+ ไม่ชดเชย swap
- ขั้นทดสอบ MT5: compile → regression preset 4 vs v1.20 → preset 1 real-tick 2025+ ($100) → spread ×2 → preset 2/3 → demo restart tests → **เพิ่ม: preset 1 ช่วง 2021-01..2024-12**

### 4.3 TDI Gold EA v1.00 / v1.01 / v1.10 — **เข้ากรุ**
- TDI (Dean Malone): RSI13 → เขียว SMA2, แดง SMA7, เหลือง SMA34; trigger เขียวตัดแดง (MODERATE = + เขียว>เหลือง + เขียว>50); bias H1 close vs EMA200 (ตัวเลือกเส้นเหลือง); SL 2.2 ATR, TP 4R, BE+ 1R ทุก tick; v1.10 magic 26120110; GV `TDI110_<symbol>_<magic>_sig/_r_<ticket>`; panel 28 แถว
- v1.00 ปัญหา: เพดาน $2.5 คงที่ทำให้เป็นตัวกรอง ATR (ที่ lot 0.10 = ATR(M15) ≤ ~11.4) (T1); BE ตรวจเฉพาะตอนเปิดแท่ง และไป ราคาเข้าพอดี (31% ของไม้ปิดที่ BE เสีย −0.03R) (T2); restart `gLastBar=0` (L3); ไม่มี spread filter/daily guard; ถือข้ามสุดสัปดาห์ (78 ไม้)
- การศึกษา: **M30 ดีกว่า M15**, ต้องมี bias (single ไม่มี edge); MODERATE ดีสุด; ADX ไม่ช่วยบน M15/M30; ค่า TDI 13/2/7/34 อยู่ใน plateau; SL 2.2–3.0; **TP 4R > 3R > 2R**; ออกเมื่อ TDI ตัดกลับแย่; BE 0.75–1.0R; BE+ = BE ใน PF แต่ไม่เสีย spread
- ผลชุดดีสุด S_M30H1: train PF 1.39/test 1.31, $153 กำไร / equity DD $102, shift-null p 0.075 (**ไม่ผ่าน 5%**), long PF 1.53/short 1.07, spread ×2 test PF 1.28
- **Holdout 2018-04..2022-06 (ไม่เคยจูน): PF 0.84 / −52.1R (2018–2020) และ PF 0.91 / −15.5R (2021–22-06)** ⇒ ผลดี 2022–26 มาจากทองขาขึ้น → เข้ากรุ รอ MT5 real-tick 2019-01..2021-12 ยืนยันว่าขาดทุน

### 4.4 ORB + Tech Gate EA (แบบที่ 1 / แบบที่ 2) — มีสเปก ยังไม่มีโค้ด
**แบบที่ 1 (Tum บันทึก 2026-11-27):** H1 ORB กรอบ 00:00–06:00 server, เข้าที่ close แรกนอกกรอบหลัง 06:00 ก่อน 20:00 (วันละครั้ง) · Tech Gate: LWMA10>30 (H1) และ +DI>−DI (D1 ปิดแล้ว) ย้อนกลับสำหรับ sell · **ADX D1 ปิดแล้ว ≥ 25** · SL 1.5×ATR14(H1) = 1R · BE (+cost) ที่ +1R MFE · trail High−3×ATR หลัง +1.5R · ไม่มี TP · time stop 24 ชม. · 1 ไม้ · risk 2% + DD brake (ครึ่งเมื่อ DD>10%, หนึ่งในสี่ >20%)
- ผล (DEV 2013–19 / TEST 2020–26): 681 ไม้ (~51/ปี), avgR +0.24 (+0.24/+0.24), PF 1.48, DD 22R, win 37%, worst −1.7R, 10/14 ปีบวก; random-direction control +0.06R
**แบบที่ 2 = แบบ 1 + add ครั้งเดียว** (stop order ที่ entry ± 1.5R, lot เท่าเดิม, ใช้ SL ร่วมซึ่ง ณ ตอนนั้น = BE ⇒ add เสี่ยง ~1.5R, ปิดทั้งคู่พร้อมกันรวม time stop): avgR +0.45 (DEV +0.52/TEST +0.40), PF 1.66, sumR +308 vs +166, DD 33R, win 28%, median ไม้ −1.0R, worst −2.1R, loss streak 18 vs 15, เดือนบวก 44% vs 51%, ดีกว่า 11/14 ปี (แย่กว่า 2019, 2021, 2024); add เกิด 36% ของไม้ และ add เองแพ้ 56% แต่ +0.58R ต่อ add; stress: spread×2 → M1 +0.09 vs M2 +0.31; slip +$0.30 → +0.16 vs +0.33; BE ที่ 1.2R ดีขึ้นทั้งสอง (post-hoc อยู่ที่ 1.0 ก่อน MT5)
- MC 3 ปี + DD brake: M1@2% CAGR 14–15% P(DD>25%) 7–9%; **M2@1%/order CAGR 17–20% P(DD>25%) <1%**; M2@1.5% 21–24% ~10% → แนะนำแบบ 2 ที่ 1% ต่อ order **ต้องทุน ~$300+ (min lot 0.10)**; +2 adds ปฏิเสธ (P(DD>25%) 33–36%)
- ทดสอบอื่น: Tech Gate ยกทุกสัญญาณ dashboard ทั้งสองช่วง; conv ≥0.60 ไม่เพิ่ม; H1 ดีสุด; BE +0.5R / partial 50%@1R / TP 2R ทำลาย edge; MTF filter (H4/D1/W) เปลี่ยน avgR ±0.03 และลดไม้ (D1 close>EMA20 ลดปีแย่สุด); re-entry ทุก break ปฏิเสธ; limit retest ≤3 ชม. avgR 0.26 พลาด 28%
- **ข้อควรระวังของผม:** ผลนี้ยังเป็น Python bar-level, DEV/TEST เป็น split ที่ผมไม่ได้ตรวจซ้ำ และแบบ 2 ต้องใช้ทุนเกินกว่า $100; ต้อง MT5 real-tick 2018–2026 fixed 0.10 ก่อน
- ถัดไป: `ORB_Gate_EA_v1_00.mq5` พร้อม exits A–K, add on/off, add level, BE trigger เป็น input

### 4.5 EA ที่เข้ากรุ — สาเหตุ (ใช้ป้องกันการทำซ้ำ)
- **MTF-SMC v4.31:** PF 1.00 (693 ไม้ 2022-07..2026-10), SL **0.8 ATR(M15) แคบเกิน** (ทุกฐาน wider ดีกว่า), MinATR $10 คงที่ตัดตลาดส่วนใหญ่ (ผ่าน 9.5% แท่งปี 2025; สัญญาณ 2024=7, 2025=379, 2026=1,435), swing condition ไม่คัดกรอง (swing อยู่ในหน้าต่าง ~70% ของแท่ง), XOR(BOS,FVG) มาจากข้อมูล 6 เดือน, partial ทำไม่ได้ (min lot 0.1 = LotSize), บั๊ก OB (ปิด trend filter แล้วไม่เข้า), state ใน RAM; ไม่มีชุดใดผ่านพร้อมกัน train>1.1, test>1.1, p<0.05, ทน spread×2 → **แช่แข็ง ไม่ทำ v5**
- **Nison v4.12:** PF(R) 0.92 บน 6,056 ไม้ 2015–2026 **ขาดทุนทุกปี 2015–2024**; port ทำซ้ำหัวไฟล์ได้ (237 ดีล PF 1.53 vs เขียน 236/1.51) แต่เป็น 6 เดือนดีสุด; แพทเทิร์นไม่ดีกว่า "เข้าทุกแท่งในโซน" (0.88 vs 0.89); Abandoned Baby ไม่เคยเกิดใน 11 ปี H1; การออกแก้ไม่ได้ (0/500 ชุดกำไรใน train); TP 3 ATR < SL 5 ATR (R:R ผิดรูป); ที่ $100 daily guard 4% ($4) ตัดก่อน SL (5 ATR >$4 ใน 69%/100% ของแท่ง); ถือ buy+sell พร้อมกัน; magic = 1; martingale/grid legacy ในโค้ด. ชุด H4 Three-Outside+D1 (test PF 1.79) เป็น best-of-126 ไม้ 2.7/เดือน ไม่น่าเชื่อ
- **GoldORB v1.00:** daily profit lock/loss stop ไม่มีผลกับการเทรดเอง (pending วางครั้งเดียว/วัน); ไม่มี BE; สถานะหายเมื่อ restart; loss limit คิดจาก balance ทั้งบัญชี; กรอง 2.5×ATR อยู่ใกล้ median (2.42) ไวมาก; ปิดสิ้นวันต้องมี tick หลัง 22:00; ORB เป็น edge เดียวที่เคย validate → นำแนวคิดไปทำ **ORB Gate**
- **MA Ribbon (ส.ค. 2026, ศึกษาด้วยนิยาม EMA 10–80 เพราะ .ex5 อ่านไม่ได้):** 88% ของกำไรมาจาก 20 เดือนท้าย; แพ้ buy&hold (+1,977 vs +2,701 USD/oz); short ขาดทุนทุก TF (H1 −531, PF 0.91); t=1.70; พารามิเตอร์เป็นที่ราบ (141 ชุด PF>1 ทั้งหมด median 1.27) แต่ walk-forward: optimize แย่ลง (+1,402 vs default +2,031); ตัวกรองที่ช่วย (2013–2024, H1): width>1 ATR + D1 EMA200 regime + session 08–17 → PF 1.20, long-only 1.26; **trailing ฆ่าระบบ (Chandelier 3 ATR PF 0.65, H4)**; สเปก "Ribbon-Pro": H1, EMA 10..80, width>1×ATR14, D1 close vs EMA200, 08–17 server, SL 4–5 ATR ไม่ trailing/TP, risk 0.5–1% — ผลคาด ~67 ไม้/ปี, win 32–35%; ยังค้าง: ขอ .mq5 ต้นฉบับ, ทดสอบ FX, ข้อมูล M15/M30 ก่อน 2020

### 4.6 EA เพื่อน EMA_CDC_Cross_V3 (v3.00) — บทเรียน
- ตั้งค่าที่เพื่อนแนะนำ: 2 chart XAUUSD.v (cent) M15 (HTF H4 zone) + M30 (HTF D1 trend), Preset A (ออกที่สัญญาณตรงข้าม **ไม่มี SL**), long-only, 0.01 lot ต่อ ~2,800 USC; ผลเพื่อน Aug 2023–Nov 2026 +63.7%, DD −8.5%
- ทดสอบนอกช่วง: **ทั้งสองแบบขาดทุนก่อน 2023-08** (M15+H4 Long PF 0.79 / −110; M30+D1 Long PF 0.92 / −191) หลัง 2023-08 PF 1.70/1.51; buy&hold 1 oz จาก 2023-08 +2,410 > ทุกระบบ ⇒ +63.7% = ทองขาขึ้น 2024–26 + long-only bias
- ไม่มี SL = ความเสี่ยง gap/ข่าวไม่จำกัด (manual ยอมรับ); partial ที่ BB ใช้กับ 0.01 lot ไม่ได้ (แค่ log); โค้ดมีบั๊ก g_lastBar ก่อน order / ไม่ตรวจ retcode ปิด → เปิดสวนทาง (แก้ใน v1_01 ของเรา)
- ที่ควรยืม: long-only switch, เตือน magic เมื่อรันหลาย chart, manual สั้น/preset input, alert zone/trend change

### 4.7 AI EA / HaikuTrader (2026-12-17)
- โจทย์ Tum: AI ตัดสินเข้าออก, เน้นรักษาเงินต้น, **เป้า ≥1%/วันทบต้น**, micro $100 lot 0.10, ไม่จำกัดสินทรัพย์
- ข้อเสนอ Claude (ยังไม่อนุมัติ ร่างรอ Tum): **ไม่เห็นด้วยกับเป้าบังคับ 1%/วัน** (≈ ทบ 37× ต่อปี; ควรวัดที่ expectancy หลังต้นทุน + drawdown); AI เป็น "ตัวกรองที่ปฏิเสธไม้ได้อย่างเดียว" (ML/ONNX ก่อน, LLM แบบ shadow), RiskGuard ใน MQL5 มีสิทธิ์สุดท้าย; ต่อจากระบบ forex analysis เดิม (GoldConnector, feature engine, SPEC-002..004) ไม่สร้างชั้นข้อมูลใหม่; ห้ามใช้ผล paper trading holdout ของ dashboard ก่อนวันเปิดผล
- Tum ตัดสินใจ: ทดลอง demo บน Dell ด้วย **Haiku** เป็นผู้ตัดสินเข้าออก วัดผลรายสัปดาห์/เดือน ใช้ลิมิต Pro (`claude -p`) ก่อน ซื้อ API ภายหลัง → สร้าง `eas/haiku-trader/` (HaikuTrader EA v0.10 + bridge) · PR #1 รอ compile ยังไม่ merge · ยังไม่เคยลองกับ MT5/CLI จริง
- SPEC-002 ใน Drive พบถึง RC1 (ยังไม่เติมช่องล็อก §12); ไม่พบผลทดสอบ SPEC-002 ใน Drive/repo (ยังไม่ยืนยันกับ Tum)
- ชุด validator ใน project (`ea-adaptive-v2-validator/claude_stats.py, claude_cost_screen.py, claude_signals.py, claude_tester_parser.py` + tests) — ยังไม่ได้อ่านโค้ด

---

## 5. เทียบข้าม EA (Python, lot 0.10, ช่วงร่วม 2022-07..2026-10, M15 path) — goldma-tdi-cdc-comparison
| | GoldMA ชุด1 | TDI ชุด1 | CDC (config แนะนำ) |
|---|---|---|---|
| ไม้ (ต่อเดือน) | 512 (10.0) | 804 (15.6) | 185 (3.6) |
| ชนะ | 58.8% | 42.7% | 47.0% |
| PF / net R | 1.48 / 64.6 | 1.35 / 134.7 | **2.42 / 100.7** |
| DD R | 18.4 | 25.8 | **7.8** |
| กำไร $ / ไม่นับ 3 ไม้ดีสุด | 140 / **89** | 153 / 87 | 124 / **33** |
| equity DD $ | **60** | 102 | 65 |
| long PF / short PF | 1.72 / 1.23 | 1.53 / 1.07 | 2.75 / **1.99** |
| spread×2 PF | 1.22 | 1.24 | **1.89** |
| ถือ median | 4 ชม. | 9 ชม. | 11 ชม. |
- ระยะยาว 2015–2026 (H1 path): GMA 1393 ไม้ PF 1.51 net 192.6R DD 18.1R (ไม่มีปีขาดทุน แต่ train 2015–2020); CDC 505 ไม้ PF 1.93 net 183.1R DD 16.5R (ขาดทุน 2018 −11.7, 2021 −7.5; in-sample ทั้งหมด)
- **ช่วงที่ไม่มีตัวใดจูน (2021-01..2022-06) ทั้งสามไม่ทำกำไร:** GMA 0.94, CDC 0.83, TDI 0.91
- correlation รายเดือน 0.64–0.69, ถือทิศเดียวกันเกือบ 100% ⇒ **รันคู่เพิ่ม DD ไม่กระจายความเสี่ยง** (GMA+CDC กำไร $265 DD ปิดแล้ว $50; ทั้งสามกำไร $417 DD $71) ⇒ ทุน $100 รันตัวเดียว
- CDC: PF สูงสุดและขา short ทำงาน แต่ไม้น้อย (หลายเดือนว่าง) กำไรกระจุก และ port ให้ผลดีกว่าการจำลองของ CDC เอง ~15%; GoldMA: ไม้สม่ำเสมอกว่า แต่ไวต่อ spread
- ข้อเสนอเดิม: รัน MT5 real-tick 2021-01..2024-12 ทั้ง GoldMA ชุด 1 และ CDC (Fixed 0.10) → ตัวที่ DD ต่ำกว่าและไม่ขาดทุนในช่วงนี้ชนะ; ผลใกล้กัน → เอนไป CDC; จากนั้น forward demo ≥ 8 สัปดาห์ แยกบัญชี $100 ต่อ EA วัด parity (จุดเข้า ≥ 90%, ราคาเข้า ≤ ~$0.30, SL ทุกไม้, BE+ ไม่ช้าเกิน 1 แท่ง, restart test)

---

## 6. ผลวิจัย indicator / กลยุทธ์ย่อย (ใช้ตัดสินใจก่อนสร้างของใหม่)

### 6.1 EMA stack + ADX (2026-11-24, H1/M15)
- H1 EMA 20/50/200 stack ล้วน PF 1.13 (n 984); +ADX22 ลดเหลือ 1.08 → **ADX ไม่เพิ่ม edge บน H1** (ที่ราบ PF 1.06–1.11); long PF 1.38 / short 0.90; แพ้ buy&hold
- M15 trigger (EMA 8/21/55) + **H1 regime (stack + ADX22)**: PF 1.30 (n 684, t 2.14 — ไม่ปรับ multiple comparison); long-only n 389 PF 1.69; ก่อน/หลัง: 22–24 PF 1.17, 25–26 PF 1.37; รายปี 2022 0.74, 2023 1.32, 2024 1.52, 2025 1.81, 2026 2.29; short ≈ 0.9–1.0

### 6.2 CDC + SqueezeMomentum (11-26)
mom sign ซ้ำกับ CDC 79–81%, corr 0.76–0.83; BB length = KC length ⇒ sqzOn/Off คู่ตรงข้าม (สถานะ "no squeeze" 0 แท่ง); squeeze state กลับทิศระหว่าง TF (D1/H4 ชอบ OFF, H1/M15 ชอบ ON); H4_OFFSET1 ผลอ่อนลง → ไวต่อจุดตัดแท่ง; ไม่ใส่ EA ถาวร — ใน dashboard เป็นแท็บ context อย่างเดียว (ห้ามเพิ่ม logger ก่อน 2027-04-04)

### 6.3 AMA (Kaufman, MT5 iAMA) vs CDC (11-30)
- Single TF: **0/240 config กำไรก่อน 2024** (median PF H4 0.96/0.99/0.83, H1 0.86/0.93/0.97); กำไรมาจาก 2024+; ราคา vs AMA ≡ slope AMA (เท่ากันทุกประการ)
- MTF: AMA เป็นตัวกรองแทน CDC zone ไม่ดีกว่า (PF 1.08–1.22 vs 1.21–1.33); AMA-X cross (H1) + D1 zone ได้ median PF 1.30 (20/20 บวก, n 341) เทียบ CDC 1.21 (n 803); ซ้อนหลาย TF (H1 + H4+D1): AMA-X 1.37 = CDC 1.37 แต่ pre-2024 CDC ดีกว่า (1.13 vs 1.00); multiple-comparison ไม่ได้แก้ (1,453 variants) ⇒ ไม่ชนะ CDC

### 6.4 Supply & Demand Pro (indicator, v1.02 รอ compile)
- สเปก v0.2: โซนจากขาออก 1–3 แท่ง ≥1.5 ATR + FVG ≥0.30 ATR + ฐาน (body ≤50% หรือ OB fallback), ขอบ OTA (proximal=body, distal=ไส้), วงจรชีวิต FRESH/TESTED/BROKEN/FLIP/EXHAUSTED/EXPIRED; คะแนน 0–100 (ข้อมูลเท่านั้น); ลูกศรทดลอง: แตะขอบใกล้แล้วปิดกลับ → เข้า open ถัดไป SL ขอบไกล∓0.1 ATR, TP 1.5R, เฉพาะแตะครั้งที่ 1–2; โหมด SINGLE/MTF; ค่าเริ่มต้น MTF **H4 zone → H1 signal**; 13 buffers; FLIP เปิด (เส้นประ)
- ผลวิจัย (เทียบโซนสุ่ม 10 โซน/โซน, DEV <2022-05 / HOLD): **ไม่พบ edge ที่ยืนยันได้** — 1,120 แบบ มีแบบเดียวที่ DEV z>2 และติดลบ HOLD; H4→H1 เป็นชุดเดียวบวกทั้งสองช่วง (DEV +0.030R z 0.84, HOLD +0.110R z 1.54; ~85 ลูกศร/ปี) แต่ z<2; FVG บังคับหรือไม่ไม่ต่าง (เลือก 0.30 เพื่อกราฟสะอาด); FLIP ไม่ดีกว่า; คะแนนไม่ทำนาย (tercile สูงสุด DEV +0.111R / HOLD −0.109R) ⇒ ใช้เป็นตัวช่วยดูจุด ไม่ใช่สัญญาณอัตโนมัติ; ต้อง paper test ≥100 ไม้ (~14 เดือน) ก่อนเป็น EA
- ไม่มี swap/commission ในการจำลองนี้ (swap long ทองติดลบ)

### 6.5 Volume Profile (POC/VAH/VAL)
VAH/VAL/developing: ไม่มี edge; Magnet POC: ไม่มี; POC: reaction บวกอ่อน (+3–6% เหนือ null, bounce ~47–53% ที่ 1:1 ≈ ไม่พอจ่าย cost); PDH/PDL: ทะลุต่อสั้นๆ ที่ R=0.1 แล้วหายที่ 0.2; **null ต้องคุมทิศที่ราคาเข้าหา** (null bounce จากบน 34% vs ล่าง 42%) → ใช้เป็น context/visual เท่านั้น

### 6.6 GoldZoneTable / FVG zones / GoldCockpit
- กฎ FVG: BULL low[i]>high[i-2] โซน [high[i-2], low[i]]; BEAR สลับ; กว้าง ≥0.30×ATR14(SMA) ณ แท่ง i; ตาย: BULL close<lo หรือ low<lo−0.5×ATR[j]; fired: BULL low≤hi && close>hi; แท่งปิดเท่านั้น (สอดคล้อง `ScanFVG()` ใน GoldCockpit)
- โซนเปิดต่อ TF เฉลี่ย ~3 (M15 3.3, H1 3.0, H4 3.2); <3 โซน ~41–49% ของเวลา; Python port ตรง MT5 H1 100/100, M15 149/150
- ZONES_TRIGGER_H1 ~1.6/วันเทรด (~342/ปี); COCKPIT_FVG_GATED_H1 ~60/ปี (replay 13 ปี)
- **Replay 13 ปี (Δ เทียบ matched baseline @1.5R): ZONES +0.025R (CI95 −0.011…+0.060), COCKPIT +0.040R (−0.046…+0.130) ไม่ significant; expectancy สุทธิหลัง swap ติดลบทั้งคู่ (−0.028R / −0.017R)**; TIMEOUT ~45% ของไม้; regime ที่ดูดี (COCKPIT ATR ต่ำ p=0.01, ZONES วันอังคาร p=0.007) = noise (66 regime → 3 ที่ p<0.05 เท่าที่คาดจากความบังเอิญ; Holm min p=0.46)
- Cockpit v2.10 + CDC gate (26 พ.ย.): gate ทิศ = LWMA H1 + DMI D1 + conv ≥0.60 + CDC (BUY ต้อง H1 EMA12>EMA26); CDC ตัดแค่ 13 จาก 273 (4.8%); ≈ 6 ไม้/เดือน → HOLDOUT 5 เดือน ~30 ไม้ < 100 ⇒ INSUFFICIENT_SAMPLE แน่นอน
- GoldZoneTable v1.12 compile ยังไม่ยืนยันบน MT5; v1.13–1.15 ยังไม่ compile; SMC_Visualizer.mq5 บั๊ก OB mitigation (loop เริ่ม found-1 รวมแท่ง displacement)

### 6.7 Core-5 (M5, 2025-03..2026-08)
Stoch(10,3,3) assumed; state: E[R] +0.002 (n 545, t 0.04); cross +0.065 (t 1.42) — ไวต่อพารามิเตอร์ Stoch, H2 partial bucket (+0.065→+0.042), time-exit (37% ของไม้ปิดด้วย time exit ที่ไม่รู้กฎเดิม); break-even slippage ≈ $0.22/ข้าง; state ติดลบตั้งแต่ $0.05; power: ต้อง 1,537–7,214 ไม้ (5.6–26 ปี ที่ 23 ไม้/เดือน); always-long ไม่กำไรใน horizon 1 ชม. ⇒ ไม่มีหลักฐาน edge

### 6.8 Signal watcher / exit variants (2026-10-22)
กฎปัจจุบัน 24 แท่ง: DEV −0.013R, HOLD +0.140R; ถือ 48 แท่ง ไม่ผ่าน DEV; **BE ที่ +0.5R แย่ลงทั้งสองช่วง** (62% ของไม้เคยถึง MFE ≥0.5R แต่ล็อกทุนลดผล); ตัด WEAK ไม่ช่วย; conv≥0.60 DEV ดีกว่า HOLD แย่กว่า → ไม่เสถียร; จังหวะเข้าของ trigger ดีกว่าเข้าช้า 1–24 แท่งราว +0.07R; กำไร HOLD ครึ่งหนึ่งมาจากเทรนด์ทอง

---

## 7. รายการสิ่งที่ "ปฏิเสธแล้ว" (อย่าทำซ้ำ) — สรุปข้ามเอกสาร
1. TP คงที่ (ทุก EA trend-following ที่ทดสอบ: CDC, GoldMA, TDI ยกเว้น TDI ที่ TP 4R ดีสุดเทียบ TP อื่นแต่ยังไม่ผ่าน holdout)
2. trailing stop แคบ (2–3 ATR); Chandelier บน MA Ribbon ฆ่า edge
3. partial close / BB partial (กำไรกระจุกอยู่ที่ไม้วิ่งยาวส่วนน้อย)
4. BE เร็วเกินไป (0.5R) ในกลยุทธ์ถือยาว
5. SL ≤ 1.5 ATR; SL fixed $
6. hedge / ไม่ปิดสวน / grid / martingale
7. single TF ไม่มีตัวกรอง TF ใหญ่ (GoldMA, TDI, CDC ทั้งหมดไม่มี edge)
8. TF ต่ำกว่า H1 สำหรับ CDC/GoldMA/Ribbon (cost กิน); M5/M1 ไม่ได้ผล
9. ADX เป็นตัวกรองบน H1 เดี่ยว; SQZ; AMA แทน CDC; volatility-regime filter
10. เลือกคู่ TF/พารามิเตอร์จาก optimizer ช่วงสั้น (best-of-78)
11. ใช้ CDC สเปกทองกับ EURUSD/GBPUSD
12. รัน EA หลายตัวทิศเดียวกันบนทุน $100
13. Pattern recognition แบบ Nison; swing/BOS/FVG XOR ของ SMC
14. หลักฐานจากช่วง 2025–26 อย่างเดียว

---

## 8. ข้อผิดพลาด/บั๊กที่พบซ้ำ (checklist ตอนเขียน EA ใหม่)
1. ใช้ `PositionSelect(_Symbol)` บนบัญชี hedging → ต้องวนไม้กรอง magic+symbol ด้วย ticket
2. ตั้ง `gLastBar` ก่อน order สำเร็จ → สัญญาณหายถาวรเมื่อ order fail; ต้องตั้งหลังสำเร็จและ retry ในช่วงเวลาเข้าไม้
3. ปิดไม้ไม่ตรวจ retcode แล้วเปิดไม้ใหม่ → hedge โดยไม่ตั้งใจ
4. สถานะใน RAM (ATR_entry, ตัวนับแพ้, daily P/L) → ใช้ GlobalVariable / อ่านจากประวัติ
5. restart `lastBar=0` ประเมินสัญญาณแท่งก่อนกลางแท่ง → ต้องมี entry window
6. สัญญาณออกที่พลาดตอน EA ปิด → ตรวจ "สถานะ" ไม่ใช่ "จุดตัด"
7. ATR ปัจจุบันในการคำนวณ BE → ต้องล็อก ATR_entry
8. เพดาน $ คงที่แปลงเป็นตัวกรอง ATR โดยไม่ตั้งใจ; guard % ของทุน $100 ชนกับ SL
9. ปัดขึ้นเป็น min lot ในโหมด Risk % (ต้องข้ามไม้)
10. SL แคบกว่า spread/stops level; BE+ ฝั่งผิดของราคา (stops level)
11. สมมติตลาดเปิด 23:58 วันศุกร์/วันหยุดปิดเร็ว; สมมติ DST แบบ US
12. spread filter อยู่หลังตั้ง lastBar → เสียสัญญาณทั้งแท่ง
13. ผลทดสอบใน Tester ที่ฟีเจอร์ (news filter) ไม่ทำงาน ≠ live
14. ผลบนทุน $1,000 ใช้อ้างกับ $100 ไม่ได้ (lot step, guard)
15. EMA seed / ATR(SMA vs Wilder) / iADX สูตรเฉพาะ — ต้อง parity กับ MT5 ก่อนเชื่อ

---

## 9. ความเห็นของผม (เห็นด้วย / ไม่เห็นด้วย)
- **เห็นด้วยอย่างยิ่ง:** แยก "แก้บั๊ก" ออกจาก "เปลี่ยนกลยุทธ์"; ใช้หน่วย R; ตัดสินด้วย MT5 real-tick; ไม่รัน EA หลายตัวทิศเดียวกันบน $100; เก็บ EA ที่ตก holdout เข้ากรุ
- **ไม่เห็นด้วย / เตือน:**
  1. ทุกตัวที่ยังเหลือ (CDC, GoldMA, ORB Gate) เป็น trend-following ที่กำไรกระจุกใน 2025–26; ช่วง 2021–22 ที่ไม่เคยจูน ทั้งสามขาดทุน → ความคาดหวังในตลาดไม่มีเทรนด์คือ "เสมอตัวถึงขาดทุน" และ DD ของทุน $100 ที่ lot 0.10 ≈ 58–65% **ไม่ใช่การรักษาทุน** แก้ด้วย parameter ไม่ได้ ต้องเพิ่มทุนหรือยืนยัน lot ที่เล็กกว่า 0.10
  2. CDC ดูดีที่สุดแต่ **in-sample ทั้งหมด** ไม่มี holdout; ext filter, SL, BE เลือกหลังเห็นข้อมูลทั้งชุด (~60 variants); Tester ปี 2026 ตัด 3 ไม้ใหญ่แล้วขาดทุน (−53.70) — ยังไม่ควรใช้เงินจริง
  3. ผลหลายตัวผ่านการทดสอบนับพันแบบ แต่ไม่มีตัวใดผ่าน Bonferroni — อย่ามองตารางอันดับเป็นหลักฐานของค่าเดียว
  4. เป้า 1%/วันทบต้นของ AI EA ไม่สอดคล้องกับ "รักษาเงินต้น"; ใน dashboard เอง แม้สัญญาณหลักก็ยังไม่ได้ edge เกิน noise (Δ +0.025R / +0.040R)
  5. ORB Gate แบบ 2 ดูดีใน sim แต่ต้องทุน ~$300+ และผลอ่อนตัวใน 2019/2021/2024; อย่าสร้างก่อนตัดสินว่าจะเพิ่มทุน
- **ทางเลือกต่อไป (เรียงตามความคุ้ม):** (1) MT5 real-tick 2021-01..2024-12 สำหรับ CDC v1_02 (Fixed 0.10) และ GoldMA preset 1 (2) forward demo แยกบัญชี (3) เขียน RiskCore.mqh + CDC v1_03 (4) จึงค่อย ORB Gate

---

## 10. งานค้าง / ขั้นต่อไป (รวม)
1. MT5 Tester real-tick 2021-01..2024-12: GoldMA ชุด 1 และ CDC (fixed 0.10); long run 2013–2026 CDC (Risk 0.5% เพื่อเทียบ sim)
2. Forward demo ≥ 8 สัปดาห์ แยกบัญชี $100 ต่อ EA + สคริปต์เทียบ history vs Tester (.set + script ยังไม่ได้ทำ)
3. GoldMA: compat set เทียบ v1.20, spread×2, demo restart; อัปเดต GoldMA_Signal ให้ตรง v2 + เครื่องหมายออก
4. CDC: Tester v1_02 vs v1_01; ตรวจ Journal 4 สัญญาณ sim-only; v1_03 + RiskCore
5. ยืนยันจาก MT5: `SYMBOL_VOLUME_MIN/STEP`, contract, tick value, stops level, filling, hedging/netting, swap จริง, spread จริงช่วงข่าว/rollover
6. TDI: MT5 real-tick 2019-01..2021-12 แล้วนำเข้ากรุ
7. ORB Gate EA v1_00 (หลังตัดสินเรื่องทุน)
8. SupplyDemandPro v1.02: compile + parity (`InpDebug` vs `tools/sd/sd_arrows.py`); forward ≥100 ไม้
9. HaikuTrader: compile, merge PR #1, ลองกับ MT5 + `claude -p`
10. ส่งออก H1 ต่อเนื่อง 1 ต.ค.–ปัจจุบัน เพื่อปิดช่องว่างข้อมูล; calibrate slippage/commission/swap จากประวัติดีลจริง
11. จัดระเบียบ Drive/GitHub (แผน 2026-11-25: Drive ย้าย/ลบผ่าน connector ได้เพียง 41 จาก 577 ไฟล์; โครงเสนอ 01_EA/02_Indicators-MT5/03_Research/90_Archive)

---

## 11. Gold Decision Dashboard — สิ่งที่เกี่ยวกับการพัฒนา EA
- Repo `ppeeradet/gold-decision-dashboard` (Python/Streamlit, Dell, เข้าผ่าน Tailscale) — อ่านอย่างเดียว ไม่ส่ง order; ทุกผล `CANDIDATE_NOT_PRODUCTION`; paper trading simulator + research logger + preregistration; ChatGPT/Codex เขียน Claude ตรวจ
- Candidate หลัก 2 ตัว (preregistered): `COCKPIT_FVG_GATED_H1`, `ZONES_TRIGGER_H1`; target 1.5R; SL 1.5×ATR14 H4_OFFSET1, TP 1/1.5/2R, horizon 1,440 แท่ง M1, SL ก่อนเสมอ
- Timeline: Cockpit v2.10 + CDC gate + holdout ใหม่ (26 พ.ย.; deploy main 97ef7d1, candidate-005 `cockpit-v210-cdc`); freeze target **2026-12-05**, HOLDOUT **2026-12-07 → 2027-05-07**, เปิดผล **2027-05-10** (ฉบับเดิม HOLDOUT 2026-11-01..2027-03-31 ถูกแทนที่); logger ห้ามเพิ่ม SQZ/CDC context ก่อน 2027-04-04 (บันทึกเดิม)
- **อย่าใช้ผล holdout/paper ของ dashboard ในการจูน EA ก่อนวันเปิดผล** (blinded)
- Simulator review 27 พ.ย.: deploy main 016f8e0 (PR #44–#47): SL/TP fill ที่ราคาเปิด M1 ถ้าแท่งเปิดทะลุระดับ (exit_fill = LEVEL|BAR_OPEN_GAP); logger incremental; ยังเปิด: SHORT ใช้ spread แท่ง M1 ประมาณ ask, ชั้นสร้างสัญญาณ (_indicator_candidates, gates, data health) ยังไม่ได้ตรวจ — **สำคัญก่อนย้ายสัญญาณเป็น EA**
- ปัญหาที่แก้แล้ว: Friday VOID (ปิดใน `1aa5dd0`: VOID 0/618), DST EU (feature-engine #35–#37, dashboard #19–#22; frozen 2026-10-27 commit 92158f4 ในรอบนั้น) ฯลฯ
- Ops: Task Scheduler (`GoldDashboard-Logger/-Dashboard/-News/-Watchdog`), Python 3.14 ของเครื่อง, ห้ามรัน start_*.ps1 จากหน้าต่าง Codex; repo บน Dell `C:\Users\Dell\.codex\.chatgpt-projects\...`; log mirror `G:\My Drive\forex\Gold Decision Dashboard`
- ชั้นเครื่องมือ: GoldZoneTable.mq5, GoldCockpit_v1_1.mq5 (มี 9 บั๊กยังไม่ออก v1.2), VolumeProfilePro.mq5, TechnicalsPanel_v2, JapaneseCandlestickMTF, TDI_Gold.mq5, SMC_Visualizer.mq5

---

## ภาคผนวก A — ไฟล์โค้ดใน project (ไม่ได้อ่านเนื้อหาในรอบนี้)
`CDC_AZ_EA_v1_00.mq5`, `CDC_AZ_EA_v1_01.mq5`, `CDC_ActionZone_V3.mq5`, `GoldZoneTable.mq5`, `replay_harness/{replay_common,fast_scan,replay_signals,settle,parity_update_simulation,analysis,run_analysis,run_regimes,run_fast}.py`, `ea-adaptive-v2-validator/{claude_stats,claude_cost_screen,claude_signals,claude_tester_parser}.py` (+tests), CSV GOLDmicro 7 TF

## ภาคผนวก B — ดัชนีเอกสาร 93 ฉบับ และสถานะการอ่าน
**อ่านเนื้อหาละเอียดแล้ว (ใช้ในเอกสารนี้):** ai-ea-plan · session-handoff · ea-risk-baseline-v0_2 · five-ea-review · five-ea-logic-review · goldma-deep-review · goldma-parameter-study · goldma-vs-tdi · goldma-tdi-cdc-comparison · MANUAL_GoldMA_v2_01 · MANUAL_TDI_v1_10 · tdi-parameter-study · smc-parameter-study · nison-parameter-study · orb-gate-ea-study · cdc-action-zone-v3-findings · cdc-az-ea-v1_00-review-sim · cdc-az-lock-profit-sim · cdc-mtf-filter-sim · cdc-mtf-sl-design · cdc-mtf-atr-study · cdc-mtf-fx-oos · cdc-az-ea-v1_01-spec · cdc-az-ea-v1_01-tester-parity · cdc-az-ea-v1_01-tf-optimizer · cdc-entry-quality · cdc-entry-quality-tf-pairs · cdc-gold-pyramiding-sim · cdc-gold-pyramiding-leg-stats · cdc-tp-study · cdc-position-check-study · cdc-friend-ideas-test · cdc-friend-ema-cdc-cross-v3-review · cdc-friend-indicator-v3-review · cdc-colour-code-update · cdc-az-ea-v1_02-sl-be-review · cdc-sqzmom-combo · ama-vs-cdc-test · ama-cross-multi-tf-zone · sd-zone-study · supplydemandpro-spec · ema-adx-test · ma-ribbon-findings · core5-baseline-backtest · volume-profile-findings · goldzonetable-handoff · replay-harness-findings · signal-watcher-exit-variants · cockpit-v210-cdc-gate-new-holdout · simulator-logic-review · xm-dst-and-freeze · ea-indicator-reorg-plan · gold-decision-dashboard-overview · gold-decision-dashboard-research-handoff

**ยังไม่ได้อ่านเนื้อหา (ส่วนใหญ่ dashboard/ops/สำรอง):** dashboard-default-tfs · dashboard-lazy-tabs · dashboard-stacked-tabs-3tf · h4-2100-bar · technicals-redundancy · dashboard-load-slowness · dashboard-tab-audit · dashboard-ram-analysis · dashboard-calc-review · gold-dashboard-ui-memory · gold-dashboard-prefreeze · gold-market-source-switch · gold-data-freshness-w47-incident · gold-data-freshness-w43-incident · gold-stack-dr-plan · connector-holiday-closure · webull-open-work · ea-risk-baseline-v0_1 (ถูกแทนที่ด้วย v0.2) · MANUAL_GoldMA_EA_v2_00 (ถูกแทนที่ด้วย v2.01) · และไฟล์โค้ดตามภาคผนวก A
