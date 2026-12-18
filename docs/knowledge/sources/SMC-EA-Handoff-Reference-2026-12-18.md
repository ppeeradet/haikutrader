# SMC EA — เอกสารอ้างอิงส่งต่อสำหรับพัฒนา Expert Advisor (MT5 / MQL5)

> สรุปจากทุกไฟล์ใน Project "SMC EA" (3 docs + 16 files) และ memory ของโปรเจกต์ (index / overview / learnings)
> วันที่รวบรวม: 18 ธ.ค. 2026 | ภาษา: ไทย + ศัพท์ SMC ภาษาอังกฤษ
> เป้าหมาย: ให้ project อื่นใช้เป็น spec ในการเขียน EA ตามหลัก Smart Money Concepts

---

## 0. วิธีใช้เอกสาร + ข้อจำกัดของข้อมูล (อ่านก่อน)

**โครงสร้าง**
- ส่วน A: สถานะ EA เดิม (Smart SMC v1.0) + บทเรียนที่ได้จากการ calibrate
- ส่วน B: นิยามแนวคิด SMC แบบ "แปลงเป็น rule ที่โค้ดได้" (ความรู้จากหนังสือ)
- ส่วน C: กฎ entry / SL / TP / risk / filter
- ส่วน D: Workflow หลาย timeframe
- ส่วน E: Spec ข้อเสนอสำหรับ EA (state machine, parameters)
- ส่วน F: วิจารณ์เชิงวิพากษ์ (ข้อสงสัย, จุดที่ควรไม่เชื่อ, trade-off)
- ส่วน G: ดัชนีแหล่งที่มารายไฟล์

**ข้อจำกัดที่ต้องรู้**
1. หนังสือทั้งหมดเป็นสื่อการสอนแบบ discretionary — **ไม่มี backtest ที่ตรวจสอบได้เลย** ตัวเลขใน EA ต้องมาจากการ backtest/optimize ของเราเอง ไม่ใช่จากหนังสือ
2. รูปภาพ/แผนภาพในหนังสือ **ไม่ได้ถูกถอดความ** (อ่านได้เฉพาะข้อความ) หลาย rule อธิบายด้วยรูป จึงอาจขาดรายละเอียด
3. Advanced SMC part 1–3 (WinWorld) เป็นไฟล์สแกน — ผมใช้ OCR (tesseract) ข้อความอ่านได้ดีแต่แผนภาพ ASCII เสีย
4. ไฟล์ "Comprehensive 49", "Ultimate SMC Guide 53", "Volume Analysis 53", "Volume Profile 62", "Supply and Demand 52" **อ่านผ่านการค้นหาเฉพาะหัวข้อ ไม่ได้อ่านครบทุกหน้า** — ส่วนที่เหลือส่วนใหญ่เป็นเนื้อหาทั่วไป (คำจำกัดความ Forex, lot size, psychology) แต่ไม่รับประกันว่าไม่มีรายละเอียดซ่อนอยู่
5. หนังสือหลายเล่มขัดแย้งกันเองเรื่องนิยาม (เช่น OB, ความหมายของ BOS/CHoCH, หน่วยของ "swing") — ส่วน B ระบุจุดขัดแย้งไว้

---

## ส่วน A — สถานะ EA เดิม: Smart SMC v1.0 (`Smart_SMC_v1.0.mq5`)

### A.1 สถาปัตยกรรม
| ชั้น | Timeframe | หน้าที่ |
|---|---|---|
| Bias | H4 | ทิศทางหลัก |
| Structure | H1 | BOS/CHoCH, swing |
| Entry | M15 | Order Block / FVG / liquidity sweep |

องค์ประกอบ: BOS/CHoCH, Order Block, FVG, Liquidity sweep, Session filter (London/NY)

### A.2 Risk & Money management ที่ implement แล้ว
- Lot: fixed 0.10 (default) หรือ `RiskPercent` (ตั้ง 0 = ปิด)
- **Daily max loss เป็น USD** — baseline ใช้ `ACCOUNT_BALANCE` (ไม่ใช้ EQUITY)
- Trailing daily profit stop
- Break-even, Partial close
- Spread filter default 60 pips
- Martingale (ติดตามผ่าน `OnTradeTransaction`) — ⚠️ ดู F.5 เรื่องความเสี่ยง

### A.3 Filter เพิ่มเติม
- Dual MA filter รองรับ SMA / EMA / SMMA / **KAMA** (KAMA เขียนเองด้วย Efficiency Ratio เพราะ MT5 ไม่มี built-in)

### A.4 ผลวิเคราะห์ที่เคยทำ
- ข้อมูล XAUUSDmicro ม.ค.–เม.ย. 2026
- ได้ 3 ชุด config: Defensive / Conservative / Aggressive (ทุนตัวอย่าง $100, lot 0.10)
- **Conservative ดีที่สุด**
- มี 8 ข้อปรับปรุงที่จัดลำดับความสำคัญไว้แล้ว
- แผน deploy: backtest → demo → live

### A.5 บทเรียนสำคัญ (learnings.md)
1. **`MinBOSPoints = 50` เล็กเกินไปมากสำหรับ XAUUSD** — H4 bar เฉลี่ย ≈ 6,152 points ต้อง calibrate รายสินทรัพย์ (หรือใช้ ATR-based แทนค่าคงที่)
2. **OB SL buffer 10 points อันตราย** — wick ทองใหญ่กว่านั้นมาก ควรใช้ buffer แบบ ATR/สัดส่วนของ zone
3. (เครื่องมือรายงาน) helper สร้าง spacer ใน DOCX ต้องคืน paragraph เดียว ไม่ใช่ array ไม่งั้น XML เสีย — ไม่เกี่ยวกับ EA โดยตรง

> ข้อสังเกตเชิงวิพากษ์: ผลที่ได้มาจากข้อมูล 4 เดือนเดียว (ม.ค.–เม.ย. 2026) บนบัญชี micro — **sample เล็กและเสี่ยง overfit** ควรตรวจซ้ำแบบ walk-forward ข้ามหลาย regime

---

## ส่วน B — นิยามแนวคิด SMC แบบ "แปลงเป็นโค้ด"

### B.1 Market Structure

**ลำดับจุด:** HH, HL, LH, LL, EH (equal high), EL (equal low)
- Bullish = HH+HL ต่อเนื่อง | Bearish = LH+LL ต่อเนื่อง | Sideways = EH/EL

**BOS (Break of Structure)** = ราคาทำ HH ใหม่ในขาขึ้น / LL ใหม่ในขาลง → trend **ต่อเนื่อง**
**CHoCH (Change of Character)** = ราคาหลุด HL ล่าสุดในขาขึ้น / ทะลุ LH ล่าสุดในขาลง → trend **อาจกลับ**

**กฎการยืนยัน (ตรงกันเกือบทุกเล่ม — นำไปใช้เป็น rule ได้)**
- นับว่าเบรคจริง **เมื่อ body ปิดเลยระดับ** — wick อย่างเดียว = liquidity grab ไม่ใช่ BOS/CHoCH (บางเล่มยกเว้นให้ wick ใช้ได้ใน 1M)
- Advanced SMC (WinWorld): ถ้า wick ทะลุแต่ปิดกลับ = **"Sweeped BOS" / "Sweeped CHoCH"** → โครงสร้างยังไม่ยืนยัน; ถ้าแท่งถัดไปปิดพ้นปลาย wick นั้น จึงถือว่ายืนยัน และ HH/LL ถูกเลื่อนไปที่ปลาย wick
- เครื่องมือ structure ต้องอ้างอิงจุดทาง "ซ้าย" ของราคาเสมอ (ห้ามมองหา CHoCH ที่ยังไม่เกิด)

**การระบุ swing point** (หนังสือต่างกัน เลือกอย่างใดอย่างหนึ่งและ parameterize):
- วิธี pivot 3 แท่ง หรือ 5 แท่ง (fractal) — `SwingLookback` = 2 หรือ 3 แท่งแต่ละข้าง
- "valid leg" ต้อง retrace ≥ 50% ของ swing ก่อนหน้า (บางเล่ม)
- Trend ยืนยันเมื่อมี 2 highs/2 lows; "expectation order flow"; ต้องปิดพ้น swing 2 ครั้ง (บางเล่ม)
- **Swing structure vs Internal/Minor structure** — Sonarlab ใช้ทั้ง swing OB และ internal OB; EA ควรแยกสองชั้นพร้อม parameter ความยาวต่างกัน

**Strong/Weak High-Low:** ขาลงที่ทำ LL แล้ว high ที่ทำ LL คือ "strong high" (เป้าลง); low ที่ไม่ทำ BOS = weak (จะถูกกวาด) — ใช้กำหนด TP

### B.2 Inducement (IDM) — จาก Advanced SMC part 1 (WinWorld)
- IDM = **pullback ที่ถูกต้องอันสุดท้าย** ก่อนราคา BOS; เป็น liquidity trap
- **จุดโครงสร้างจะ "เกิด" ก็ต่อเมื่อ IDM ถูกกวาดก่อน:** HH (bull) ยืนยันเมื่อราคาลงปิดต่ำกว่า IDM; LL (bear) ยืนยันเมื่อราคาขึ้นปิดสูงกว่า IDM; HL ยืนยันเมื่อราคาขึ้นปิดเหนือ BOS; LH ยืนยันเมื่อราคาลงปิดต่ำกว่า BOS
- โครงสร้างที่ไม่มี IDM = ไม่ valid; ถ้า IDM ตรงกับ CHoCH ให้ถือเป็น IDM
- **Valid pullback:** แท่ง correction ต้อง "กวาด liquidity" ของแท่ง impulse ก่อนหน้า (ทะลุ high/low แท่งก่อน) สีแท่งไม่สำคัญ
- Impulse = แท่งต่อเนื่องทิศเดียวโดยไม่มีการเอา liquidity ออก

→ **นัยต่อ EA:** ถ้าอยากให้โครงสร้างสอดคล้องกับ indicator สาย WinWorld ต้อง implement IDM-aware structure (ซับซ้อนกว่า swing pivot ธรรมดามาก) ไม่ใช่ "เบรค pivot = BOS" อย่างง่าย

### B.3 Premium / Discount
- Dealing range = leg ล่าสุด (swing low → swing high); Equilibrium = 50%
- > 50% = Premium (หา sell) | < 50% = Discount (หา buy)
- อ้างอิงทางเลือก: Daily open / Midnight NY open
- Fibonacci ที่ใช้: 0.382 / 0.5 / 0.618 ("golden zone" 0.5–0.618) / 0.786; extension −0.272; target 100% projection

### B.4 Liquidity
**ประเภท:** BSL (buy-side, เหนือ high) / SSL (sell-side, ใต้ low)
**ระดับอ้างอิง:** PDH/PDL, PWH/PWL, PMH/PML, PYH/PYL; EQH/EQL (equal highs/lows); trendline liquidity; Session high/low (Asia/London/NY); HOD/LOD
**ลำดับความสำคัญ (David Woods):** major / medium / minor — HTF มีน้ำหนักมากกว่า
**Liquidity grab / Stop hunt (SH):** wick ทะลุระดับแล้วปิดกลับด้านใน → สัญญาณ reversal
**IFC candle** (Institutional Funding Candle / SCOB / pin bar): แท่งที่กวาด liquidity ของโซนสำคัญแล้ว **ปิดกลับ** — ถือเป็น single-candle order block ได้เลย (ไม่ต้องรอ imbalance); ถ้าไม่มี imbalance ใช้ "หาง" ของแท่งเป็นโซน POI
**Extreme liquidity:** liquidity ภายในที่อยู่ติด CHoCH — ราคามักเด้งหลังกวาด
**Liquidity Trap (LT):** OB ที่อยู่ระหว่าง "OB หลัง IDM" กับ "OB extreme" = ตัวล่อ **ห้ามเข้าเทรดแบบเด้ง** (เข้าได้เฉพาะเมื่อเห็น IFC)
**SMT (ในบริบท WinWorld):** OB ปลอมที่เกิดจากการย่อเล็ก ๆ — ห้ามเข้า ต้องรอกวาด liquidity ก่อน

### B.5 Order Block (OB) — มีหลายนิยาม ต้องเลือก 1
| แหล่ง | นิยาม |
|---|---|
| ทั่วไป (Comprehensive, Big Bank, Market Structure) | แท่งตรงข้ามสุดท้ายก่อน impulse ที่ทำ BOS |
| WinWorld (Advanced SMC) | แท่งที่ **กวาด liquidity ของแท่งก่อนหน้า** + **มี imbalance (FVG)** ตามมา; ถ้าไม่มี imbalance ให้เลื่อนไปแท่งถัดไปจนเจอ; อาจอยู่กลางการเคลื่อนไหวก็ได้ |
| Sonarlab | Swing OB / Internal OB; ใช้ parameter ปรับ; ไม่ใช่ทุกโซนที่เข้าได้ |

**กฎร่วม**
- ต้องมี BOS ตามมา (valid เฉพาะเมื่อ impulse ทำลายโครงสร้าง)
- Refine บน LTF เพื่อ SL แคบ
- Entry: ขอบบน/ต้นโซน (buy) ; SL: เลยขอบไกล + buffer (spread + 1–2 pip ตามหนังสือ — **ใช้กับทองไม่ได้ ดู A.5**)
- Mitigated เมื่อราคากลับมาเติม ≈ 50% ขึ้นไป
- Hidden OB จาก wick; Breaker block (OB ที่ถูกทะลุแล้วกลับด้าน); Rejection block
- เลือก OB ที่ **engulf** แท่งก่อนหน้า (preferred)
- ใช้ OB ตาม HTF trend (trend ลง → หา bearish OB)
- **ใน trend มี OB ที่เข้าเทรดแบบเด้งได้จริงเพียง 2 จุด:** OB แรกหลัง IDM และ OB หลัง extreme liquidity (ที่เหลือเป็น LT)

### B.6 Fair Value Gap / Imbalance
- 3 แท่ง: bullish = high ของแท่ง 1 < low ของแท่ง 3 (ช่องระหว่างกัน); bearish กลับกัน
- เริ่มหาจาก **แท่งที่อยู่ปลาย peak/valley** ไม่ใช่แท่งข้างใน
- ถูกเติมอย่างน้อย ~50% ก็มักพอ; HTF ≥ H1 มีน้ำหนักกว่า
- ใช้เป็น (1) ส่วนยืนยัน OB, (2) โซนเข้า, (3) เป้า

### B.7 Supply & Demand (ตำรา S/D 52, Ultimate 53, All-in-1, INDEPTH)
**รูปแบบ:** RBR, DBD (ต่อเนื่อง) / RBD, DBR (กลับตัว) / **Flip zone** (โซนที่ถูกทะลุแล้วเปลี่ยนบทบาท)
**วาดโซน:** หา base (sideways) ที่ price ระเบิดออก; ขอบด้านใกล้ราคา = จุดที่ราคาเริ่มพุ่งออก, ขอบอีกด้าน = wick สูง/ต่ำสุดของ base
**คะแนนความแข็งแรง:**
1. ความแรงที่ออกจากโซน (ยิ่งแรงยิ่งไม่สมดุล)
2. เวลาที่อยู่ในโซน (ยิ่งน้อยยิ่งดี)
3. ระยะที่ราคาวิ่งออกไปก่อนกลับมา (ยิ่งไกล RR ยิ่งดี)
4. **Freshness** — กลับมาแตะครั้งแรกแข็งแรงสุด
5. มี IFC/inefficiency + BOS/CHoCH + liquidity อยู่ก่อนโซน
**โซนเสีย (invalid):** ถ้า body **หรือ wick** ทะลุโซนแล้วออกไป = โซนใช้ไม่ได้ (ตามเอกสาร "Invalid zones")
**Low volume test** ยืนยันโซน; ราคาเกาะโซนนานโดยไม่ไปไหน → มีโอกาสทะลุสูง
**TP:** วางหน้าโซนฝั่งตรงข้ามเล็กน้อย (ไม่ให้คืนกำไร) | **SL:** นอกโซน

### B.8 Entry types (Forex Market 115 / Big Bank 64 / Sonarlab / WinWorld)
1. **Risk entry (limit):** วาง limit ที่ขอบโซนทันที — RR สูง ความแม่นต่ำ
2. **Confirmation entry:** รอ LTF ทำ CHoCH/BOS ในโซน แล้วเข้า — แม่นขึ้น RR ลดลง
3. **Double BOS / S-D flip / CHoCH / Continuation entry**
4. **Equilibrium 50% entry:** เมื่อ wick > 50% ของโซน หรือเพื่อจำกัด SL

**WinWorld Entry Schemes (M15 หา POI, เข้าที่ M1)**
- เมื่อแท่ง HTF **ปิดในโซน POI** → ลง M1
- Scheme 1: รอ CHoCH(LTF) → รอ pullback ทำ IDM → ราคากวาด IDM → เข้าจาก **OB แรกหลัง IDM / OB สุดท้าย**
- Scheme 2: ราคาไม่แตะ OB แต่กวาด IDM ด้วย IFC → ถือ IFC เป็น block เข้าตอนเทสต์
- Scheme 3: เข้าตามน้ำกลางทาง — รอ BOS บน LTF แล้วกวาด IDM แรก
- Scheme 4: ราคาเข้าโซนแล้วทำ high/low ใหม่ + IFC → เข้าได้ทันที ไม่ต้องรอ IDM
- Scheme 5–8: จัดการ SMT block (ห้ามเข้า / เข้าเมื่อกวาดด้วย IFC / กลายเป็น valid เมื่อมี liquidity จากการกวาดในโซน)
- สรุป: **มีแค่ 2 ประเภท = IDM-based และ IFC-based**

**WinWorld Trend trades (7 แบบ):** IFC-IDM / OB-IDM / IFC-OB-IDM / IFC-Liquidity / IFC-Extreme-Liquidity / OB-Extreme / IFC-CHoCH
**WinWorld Counter-trend:** Sweeped BOS (IFC), IDM counter-trend, Inside-structure — ลดความเสี่ยง ออกที่ liquidity grab แรก หรือเก็บกำไรส่วนใหญ่

### B.9 Setup ตามหนังสืออื่น
- **SH + BOS + RTO** (stop hunt → BOS → return to origin) และรูป **SHS + BOS + RTO** (Market Structure 55 / All-in-1)
- **Wyckoff accumulation/distribution + VSA** (ดู B.11)
- **Inducement ในโซน** (Comprehensive 49): liquidity ใกล้ POI เป็นกับดักรายย่อย
- **10-day backward S/D บน H1** (INDEPTH): วิเคราะห์ย้อนหลัง 10 วัน หาโซนที่ยัง unmitigated; วิเคราะห์ตอน Friday close
- **Index confluence** (INDEPTH): ใช้ DXY, BXY, SXY, JXY, AXY, ZXY เทียบ correlation ยืนยัน
- **SMC Scalping 63:** โซน key level จาก H1 (S/D + S/R) → เข้าที่ M5 ด้วย BOS/CHoCH/FVG + candlestick (pin/engulf/inside bar); ทำเฉพาะ London/NY; ถือสูงสุด ~30 นาที (scalp); RR 1:1 → BE → trail

### B.10 Cycle / เวลา (David Woods Advanced ICT, WinWorld, Market Structure 55)
- **AMD** (Accumulation–Manipulation–Distribution) ราย วัน/สัปดาห์; Asia range → London sweep → NY
- Weekly: จันทร์/ศุกร์ range-bound, อังคาร–พฤหัส trend (ตามหนังสือ ไม่ใช่กฎตายตัว)
- Monday manipulation, NY open trap, วงจร 90 นาที
- ช่วง London: volatility สูง 2–3 ชม.แรก แล้วซา ~11:00–12:00 (เวลาท้องถิ่น); NY ช่วง 7:00–11:00 ET volatility สูง; US stocks เปิด 9:30 ET
- Session liquidity: high/low ของแต่ละ session มี liquidity pool
- ICT Algo: algo candle, vector candle, HVI, FMS (fake momentum shift), failure swing; magnitude/velocity ของ cycle

### B.11 Volume (Volume Analysis 53, Volume Profile 62, All-in-1)
- **Law of Effort vs Result:** volume (effort) ต้องสอดคล้องกับ price move (result); ไม่สอดคล้อง = divergence → อาจกลับ
- **VSA rules:** ความอ่อนแอโผล่ในแท่งขึ้น (supply บนแท่งเขียว), ความแข็งแรงโผล่ในแท่งลง (demand บนแท่งแดง)
- **Selling climax:** volume ระเบิด + spread กว้าง + ปิดกลาง/สูง → จบขาลง; **ต้องมีการทดสอบก่อนเข้า**: low-volume test ที่ low ของ climax + แท่งกลับตัว (engulf/pin/outside) → ซื้อเหนือแท่งนั้น SL ใต้ low
- **Stopping volume:** volume สูงหลังลงยาว แท่ง body แคบ lower shadow ยาว
- Wyckoff 4 phase (A: หยุดเทรนด์, B: สร้างเหตุ, C: test supply/spring, D: ออกจาก range)
- **Volume Profile:** POC (ราคา volume สูงสุด), VAH/VAL (value area 70%), HVN, profile high/low — ใช้เป็น S/R + confluence กับ OB/Fib 0.5–0.618; รูปแบบ P-shape / b-shape / D-shape บอก trapped longs/shorts
- CMF (Chaikin Money Flow, 21 period default) ใช้ยืนยัน
- ⚠️ **ในตลาด Forex spot ใช้ได้เป็น tick volume เท่านั้น (ไม่ใช่ volume จริง)** — หนังสือ Forex Trading Guide 34 ก็เตือนว่า order flow/footprint (P & b profile) ใช้ไม่ได้กับข้อมูล forex ปกติ ผู้เขียน 115 เองยังบอกว่า volume ทั่วไป "not really reliable in forex"

### B.12 Confluence / Pattern เสริม
VSR (V-shaped recovery), RSI divergence, Gartley/chart patterns, pin bar / inside bar / engulfing, trendline liquidity, hidden base, Fib confluence

---

## ส่วน C — กฎ Entry / SL / TP / Risk / Filter

### C.1 Stop Loss
| วิธี | รายละเอียด |
|---|---|
| ตามโซน | S/D, OB: นอกขอบโซนไกล + buffer (ตำรากำหนด 1–2 pip → ใช้ไม่ได้กับทอง) |
| Refinement | ใช้ LTF refine โซน HTF (เช่น weekly supply → daily → H1) เพื่อให้ SL แคบ |
| ตามโครงสร้าง | เลย swing/IFC wick |
| **ข้อเสนอ EA** | `SL = zone_far_edge ± max(ATR(14,H1)*k, spread*m)` ไม่ใช้ค่า pip คงที่ |

### C.2 Take Profit
- เป้าที่ 1: liquidity ใกล้สุด (IDM ใกล้ / PDH/PDL / session H/L)
- เป้าที่ 2: unmitigated opposing zone / weak high-low / external BOS
- WinWorld: ตั้ง RR 1:5–1:10 (M15 POI + M1 entry) หรือถือจน external liquidity ถูก refresh
- Scalp (SMC Scalping 63): 1:1 → BE → trail
- Pro/counter-trend (Forex 115): partial 50–80% ที่ 10R บางกรณี
- TP วางหน้าโซนเป้าเล็กน้อย

### C.3 Risk
- 1–1.5% ต่อเทรด (หนังสือ)
- ย้าย SL → BE เมื่อโครงสร้างเบรค หรือเมื่อถึง 1:1
- RR สูตร: long = (Entry−SL)/(TP−Entry) [ตามที่หนังสือเขียน — เป็น risk:reward ratio ต้องกลับด้านถ้าต้องการ reward/risk]
- ไม่เทรดถ้า RR < 1:5 บน internal structure (WinWorld)
- Day trader: อย่าเทรดตาม trend อย่างเดียว 50/50 — ต้องเตรียม counter-trend

### C.4 Filters
Session (London/NY), Spread, ข่าวแรง (ไม่มีในหนังสือ — **ควรเพิ่มเอง**), Premium/Discount alignment, HTF bias alignment, ห้ามเทรดจากโซนที่ invalid/mitigated, ห้ามเข้า LT/SMT, MA filter (ของ EA เดิม), daily max loss

---

## ส่วน D — Workflow หลาย Timeframe

| สไตล์ | HTF bias | POI | Entry |
|---|---|---|---|
| Intraday (WinWorld) | D1 (structure หรือ candlestick: กวาด PDH/PDL?) | M15 | M1 |
| Forex Market 115 | Daily/H4 | M15 | M5/M1 |
| Scalping 63 | H1 key levels | H1 โซน | M5 |
| Ultimate 53 | Monthly/Weekly/Daily order flow | ตามสัดส่วน | LTF **อัตราส่วน 1:4 หรือ 1:6** (H1→10-15m, D1→H4) |
| EA เดิม | H4 | H1 | M15 |

กฎ: HTF bias ต้องตรงกับ LTF bias; โครงสร้าง LTF พลิกไม่ได้ทำให้ HTF พลิก (แต่ช่วยทำนายการเปลี่ยนรายวัน)
ถ้าแท่ง HTF **ปิดในโซน POI** ถึงลง LTF; บน LTF "pullback ที่ใกล้ที่สุดคือ CHoCH ไม่ใช่ IDM"

---

## ส่วน E — ข้อเสนอ Spec สำหรับ EA (ส่วนนี้คือ "ข้อเสนอของผม" ไม่ใช่เนื้อหาจากหนังสือ)

### E.1 State machine แนะนำ
```
1. HTF_BIAS        : คำนวณ trend (structure) + premium/discount
2. POI_DETECT      : OB / FVG / S-D / liquidity levels (เก็บใน array พร้อม state: fresh/mitigated/invalid)
3. WAIT_IN_ZONE    : รอแท่ง HTF ปิดในโซน POI (หรือราคาแตะ)
4. LIQUIDITY_EVENT : ตรวจ sweep (IFC) หรือ IDM sweep
5. LTF_CONFIRM     : CHoCH/BOS บน LTF (body close)
6. ENTRY           : market / limit ที่ OB/FVG ของ LTF
7. MANAGE          : BE, partial, trail, time-stop
```

### E.2 Parameters ที่ควร expose (ทั้งหมดต้อง calibrate ต่อสินทรัพย์)
- `SwingLookback`, `UseIDMStructure` (bool), `RequireBodyClose` (bool)
- `MinBOS_ATR_mult` (แทน MinBOSPoints คงที่), `OB_Definition` (enum: classic / liquidity+FVG), `OB_Mitigation_pct`
- `FVG_MinSize_ATR`, `FVG_FillPct`
- `SL_ATR_mult`, `SL_Buffer_Spread_mult`
- `TP_Mode` (RR / next liquidity / opposing zone), `RR_Min`
- `Partial1_R`, `Partial1_pct`, `BE_at_R`
- `Session_Start/End` (เก็บเป็น server time + DST ระวัง broker)
- `MaxSpread`, `MaxDailyLossUSD`, `RiskPercent`, `Max_Trades_Per_Day`
- `ZoneMaxAge_bars`, `OnlyFreshZones` (bool)
- ปิด martingale โดย default

### E.3 ข้อควรระวังเชิงเทคนิค MQL5
- ใช้ `iHigh/iLow/CopyRates` บนแท่งที่ปิดแล้วเท่านั้น (ป้องกัน repaint) — เช็ค new bar ด้วย `iTime` เทียบเวลาเก่า
- โครงสร้างแบบ pivot ต้อง "ยืนยันช้า" `SwingLookback` แท่ง — อย่าใช้ pivot ที่ยังไม่ confirm
- Strategy Tester: ใช้ "Every tick based on real ticks" สำหรับทอง/scalp; ตรวจ spread แปรผัน
- สัญลักษณ์ทอง: ระวัง `_Point` / `SYMBOL_TRADE_TICK_VALUE` ต่างกันตามโบรกเกอร์ (XAUUSD vs XAUUSDmicro); คำนวณ lot จาก tick value เสมอ
- ใช้ `OnTradeTransaction` สำหรับติดตามผลดีลที่ปิด (ใช้อยู่แล้ว)
- เก็บ daily-loss baseline จาก BALANCE ตอนเริ่มวัน (เช่นเดิม) และ reset ตามเวลา server

---

## ส่วน F — วิจารณ์เชิงวิพากษ์ (เห็นด้วย / ไม่เห็นด้วย / ข้อเสนอ)

**F.1 ฐานความรู้อ่อนแอเชิงหลักฐาน**
สื่อทั้งหมดเป็นหนังสือขายคอร์ส/อินดิเคเตอร์ (WinWorld ขาย "World Class SMC", Sonarlab ขาย indicator, Tradewithworldbank ขาย mentorship) ไม่มี backtest ที่ตรวจสอบได้ — **ผมไม่เห็นด้วยที่จะเชื่อ rule ตรง ๆ** ต้องทดสอบทีละ rule เป็น hypothesis (ablation test)
หนังสือ Forex Trading Guide 34 เองยังวิจารณ์ว่า SMC เป็น price action ที่ตั้งชื่อใหม่ และทฤษฎี "manipulation" พิสูจน์ไม่ได้

**F.2 นิยามไม่นิ่ง = ผลต่างกันมาก**
OB มี 3+ นิยาม; swing มี 3/5 แท่ง; IDM-structure ให้ผลต่างจาก classic structure; การเลือกอย่างหนึ่งเปลี่ยนจำนวนสัญญาณอย่างมาก → ต้อง freeze นิยามตั้งแต่ต้น แล้วเปรียบเทียบเป็น variant

**F.3 รูปแบบ "ทุกอย่างคือ liquidity" unfalsifiable**
WinWorld บอก OB, FVG, IDM, session, PDH/PDL, POI ทุกอย่างคือ liquidity — ทำให้ไม่ว่าราคาไปทางไหนก็อธิบายได้ ผลเสียต่อ EA: จุดเข้ามากเกินไป → overtrade → ต้องมีตัวกรองเข้ม (เช่น เลือกเฉพาะ OB แรกหลัง IDM + OB extreme) ผมเห็นด้วยกับกฎ "แค่ 2 OB ที่เทรดได้" เพราะลดความเป็นไปได้ที่จะ curve-fit

**F.4 RR 1:5–1:10 ที่หนังสืออ้าง — น่าสงสัย**
โดยธรรมชาติ win rate จะต่ำ (อาจ 15–30%) และ SL ที่แคบมากบน M1 ไวต่อ spread/slippage ของทองมาก; backtest ที่ไม่ใช้ real ticks จะประเมินผลสูงเกินจริง ผมแนะนำเริ่มที่ M5 ยืนยัน/M15 POI (ตามที่ EA เดิมทำ H1/M15) ก่อนไป M1

**F.5 Martingale ใน EA เดิม — ไม่เห็นด้วย**
SMC ไม่ได้ให้ edge ที่ทำให้ martingale ปลอดภัย; กับทอง drawdown จากสไปก์ข่าวสามารถล้างพอร์ตได้ แนะนำ **ปิดเป็น default** และถ้าจะคงไว้ต้องมี hard cap จำนวนขั้นและ daily loss

**F.6 Volume/Order flow**
ข้อมูล volume ใน MT5 เป็น tick volume → ฟีเจอร์ VSA/Volume Profile ให้ใช้เป็น *เสริม* (เช่น tick-volume POC ของ session) ไม่ใช่เงื่อนไขหลัก

**F.7 ที่ผมเห็นด้วยกับหนังสือ (มีเหตุผลเชิงโครงสร้าง)**
- ยืนยันด้วย body close (ลด false break มาก)
- Mitigation/Fresh zone — โซนที่ถูกใช้แล้วความน่าจะเป็นลดลงเป็นหลักการที่ testable
- Session filter — volatility ต่างกันจริงตามเวลา
- HTF bias + LTF entry — มี logic ชัด และ implement ง่าย

**F.8 สิ่งที่หนังสือไม่ครอบคลุมแต่ EA ต้องมี**
News filter, rollover/swap, spread spike handling, partial fill / requote, max exposure ข้ามสัญลักษณ์, การจัดการ DST ของ server time, logging สำหรับ post-trade analysis, walk-forward/OOS test

---

## ส่วน G — ดัชนีแหล่งที่มา

**Project docs**
1. *The Advanced ICT INSTITUTIONAL SMC (141)* — David Woods: liquidity 3 ระดับ, cycles, algo market structure, AMD, algo candle, FVG/displacement, breaker/rejection block, ping-pong
2. *Smart Money Concept-Forex Market (115)* — entry types, imbalance, institutional candle, liquidity 2.0, S/D flips, CHoCH, trading plan H4→15m→5m→1m, volume profile, Fibonacci, checklist, risk
3. *Advanced SMC All in 1 (119)* — liquidity/structure types, swing rules, imbalance, Wyckoff/VSA, S/D patterns, OB trading, SH+BOS+RTO, premium/discount

**Project files**
4. *Smart Money Concept Forex Trading Guide 34* — วิจารณ์ SMC, order flow, footprint, CHoCH tips
5. *SMC Ultimate Guide 35* (Bernard Benjamin) — S/D drawing, price action, chart patterns
6. *SMC Forex Trading Secrets 32* — price action, OB, structure, trend
7. *INDEPTH Approach To SMC 38* — S/D, 10-day approach, hidden OB, inducement, index confluence, scalp/day/swing
8. *SMC Scalping 63* — H1 key level + M5 entry, checklist London/NY
9. *SMC The Big Bank 64* — OB/refinement, entry types 1–4, BSL/SSL, S/D rules
10. *SMC The Comprehensive 49* — OB 3-step workflow, inducement ผิดทิศ, character change (อ่านบางส่วน)
11. *The Ultimate SMC Forex Trading Guide 53* — S/D, refinement, multi-TF 1:4–1:6, SL/TP, RR (อ่านบางส่วน)
12. *Advanced SMC part 1 (Theory) / part 2 (Trading by SMC) / part 3 (Entry Points)* — WinWorld, อ่านผ่าน OCR; IDM-based structure, IFC, 7 trend trades, 8 entry schemes
13. *SMC The Market Structure 55* — OB workflow, SH+BOS+RTO, trendline liquidity, cycle rules, 100% projection
14. *SMC Volume Analysis 53* (Edward Drew) — Effort vs Result, VSA, selling climax, CMF (อ่านบางส่วน)
15. *Introduction to SMC 28* (Sonarlab) — swing/internal OB, premium/discount, FVG, risk vs confirmation entry
16. *SMC The Volume Profile 62* — POC/VA/HVN, profile shapes, CMF (อ่านบางส่วน)
17. *Smart Money Trading Supply and Demand 52* — วาดโซน supply/demand, SL/TP (อ่านบางส่วน)

**Project memory:** `index.md`, `overview.md`, `learnings.md`

---

## ส่วน H — ขั้นตอนถัดไปที่แนะนำสำหรับ project พัฒนา EA
1. เลือกนิยามหลัก 1 ชุด (แนะนำ: structure แบบ body-close + swing pivot พารามิเตอร์ได้; OB แบบ "กวาด liquidity + มี FVG" ของ WinWorld เป็น variant ที่สอง)
2. Implement เป็นโมดูลแยก: Structure, Zones, Liquidity, Entry, Risk — เพื่อทำ ablation
3. Calibrate ด้วย ATR แทนค่าคงที่ (แก้ปัญหา 50 points / 10 points)
4. Backtest ด้วย real ticks ≥ 2 ปี หลาย regime + walk-forward; ปิด martingale
5. Demo ≥ 1 เดือน ก่อน live (ตามแผนเดิม)
