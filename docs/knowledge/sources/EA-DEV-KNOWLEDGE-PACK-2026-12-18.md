# EA DEV KNOWLEDGE PACK — รวมข้อมูลทั้งหมดจาก Project "Forex Asist"
เขียน: 18 ธ.ค. 2026 · เพื่อส่งต่อให้ project/แชทพัฒนา EA · ภาษาไทย (ศัพท์เทคนิคอังกฤษคงเดิม)

> **วิธีใช้:** วางไฟล์นี้เป็น knowledge ของ project พัฒนา EA แล้วอ่านก่อนเขียนโค้ดทุกครั้ง
> แท็กความเชื่อถือ: **[เอกสาร]** = ยกจากไฟล์ใน project · **[โค้ด]** = อ่านจากซอร์สที่อยู่ใน project · **[ผม]** = ข้อสังเกต/ความเห็นของผม (ไม่ใช่ข้อเท็จจริงที่ยืนยัน) · **[ไม่ยืนยัน]** = ไม่พบหลักฐานใน project

---

## 0. ขอบเขตการอ่าน (สิ่งที่ผมอ่านจริง / ไม่ได้อ่าน)

**อ่านครบ:** Project instruction (v5.9 + R19) · Project description (v5.6 — ฉบับเก่า) · memory ทั้ง 6 ไฟล์ · `GOLD-ANALYST-MASTER-INSTRUCTION-v5_7.md` · amendment v5.9 / v5.9.1 / v5.9.2 · `GOLD-STATE-LOG-2026-09-28` · `EA-DEV-HANDOFF-2026-10-21` (ฉบับ 3) · `SIGNAL_WATCHER.md` · `WATCHER-FIX-BRIEF-2026-11-11` · `XM-LEVERAGE-NOTICE` · ผลวิจัย (MULTI-ASSET RESULTS / RERUN-v2 / DATA-AUDIT / PLAN / ADDENDUM / LOOKAHEAD / DXY-GOLD / REPLICATION) · FORWARD-LOG ทุกสัปดาห์ 19 ต.ค.→14 ธ.ค. · WEEK-HANDOFF 30 พ.ย., 7 ธ.ค., 14 ธ.ค. · ซอร์ส `GoldSignalExecutor.mq5` `GoldSignalEngine.mq5` `signal_watcher.py` `signal_parity.py` `ma-bt-2026-09-28.py` `GoldCockpit_v1_1.mq5`

**ไม่ได้เปิด:** WEEK-HANDOFF 19 ต.ค.–23 พ.ย. (6 ไฟล์ — เป็นฉบับเก่าที่ถูกแทนด้วยฉบับหลัง) · `MULTI-ASSET-DATA-QA` · สคริปต์วิจัย (`ma-an` `ma-qa` `ma-audit` `dxy-gold` `bt-lookahead*` `bt-conv-replication`) · PDF 3 เล่มใน project (Supply & Demand 60 / Smart Money Volume Price Analysis 65 / Smart Money Concept Volume Analysis 53 — ตำรา SMC ไม่เกี่ยวกับสเปกปัจจุบัน) · FORWARD-LOG 12 ต.ค. (ถูกอ้างถึงแต่ไม่อยู่ในรายการ project)

**ไม่มีใน project:** ซอร์สล่าสุดของ repo (ไฟล์ใน project = snapshot commit **35a7e6c** 22 ต.ค. — `signal_watcher.py` ในนี้ **เก่ากว่า** PR #42/#43/#48 ที่แก้ ⑨ allowlist / CAP_SKIPPED / `_raw` fields / ปิด A5) → **ต้อง clone repo `ppeeradet/gold-deterministic-feature-engine` เสมอ ห้ามใช้สำเนาใน project เป็นตัวจริง**

---

## 1. สรุปผู้บริหาร + ความเห็นตรง ๆ

**อะไรคือระบบนี้:** ระบบ intraday XAU/USD (GOLDmicro, XM, MT5) แบบ rules-based — ประตู ① LWMA H1 + ② D1 iADX ผ่านทั้งคู่ → รอ H1 FVG ทริกเกอร์ → เข้า 100% ที่ราคาปิดแท่ง → SL 1.5×ATR H4 → trailing หลัง 1R → ออกที่ 24 แท่ง H1 / ข่าว ⑨

**สถานะหลักฐาน (สำคัญที่สุดสำหรับคนเขียน EA):**
1. ตัวเลข edge เดิมทั้งชุด (+0.2358R, t 14.53, บันได conv, กำไร/DD 54.7) **ปนเปื้อน look-ahead** — ทดสอบแล้ว (28 ก.ย.) ว่าเกิดเมื่อ conv/② ใช้ข้อมูล D1 ของวันที่ยังไม่ปิด · สคริปต์เดิมหายไป พิสูจน์ 100% ไม่ได้ แต่เป็นคำอธิบายเดียวที่ทดสอบแล้วทำซ้ำตัวเลขได้ **[เอกสาร]**
2. แบบเทรดได้จริง (shift 1) บน 7 สินทรัพย์ 2014–2026: ⓪①② = **−0.018R/ไม้ (t −1.34, n 5,934)** · บวกเฉพาะทองและเฉพาะฝั่ง BUY (drift ตลาดกระทิง) · เกณฑ์ออก probation (ก)(ข) **ไม่ผ่าน** → สถานะทางการ: **"ไม่มี edge ที่พิสูจน์ได้"** **[เอกสาร]**
3. ผล backtest ข้อสรุปของ Claude เองเมื่อ 28 ก.ย.: **"ยังไม่ควรสร้าง EA จากสเปกนี้"** — Tum ตัดสินใจสร้าง EA อยู่ดี ภายใต้ probation (lot ≤0.01, ห้ามอ้างผลเป็น edge) เพื่อเก็บ forward data **[เอกสาร]**
4. Forward test ถึง 11 ธ.ค. (ผมรวมเอง n=23, ดูหัวข้อ 10): **−0.88R, ค่าเฉลี่ย −0.04R/ไม้, t −0.21** · BUY 8 ไม้ −3.91R (ชนะ 1/8) · SELL 15 ไม้ +3.03R (ชนะ 9/15) → ไม่มีอะไรสรุปได้ **[ผม — คำนวณจาก log, มีข้อจำกัดตามหัวข้อ 10]**

**ความเห็นผม (ไม่เออออ):**
- **เห็นด้วย** กับการสร้าง EA เป็น *forward-test harness* (ทำตามสเปก ล็อก lot 0.01 บันทึกทุกอย่าง) — คุ้มค่ากว่าให้ AI เฝ้าจอ และตัดความผิดพลาดการอ่านเลขด้วยมือ
- **ไม่เห็นด้วย** ถ้าคาดหวังให้ EA นี้ "ทำกำไร" ด้วยสเปกปัจจุบัน — หลักฐานของ project เอง (7 สินทรัพย์ + ตัวควบคุม EURGBP −0.16R t −4) บอกว่าสัญญาณไม่มี edge · กำไรบนทองมาจาก BUY ใน bull market 2014–2026 ซึ่งเป็น in-sample ของสินทรัพย์ที่ใช้ออกแบบระบบ
- **ไม่เห็นด้วย** กับการแก้สเปกกลางทางด้วยความรู้สึกจาก n เล็ก (เช่น "ปิดก่อนสุดสัปดาห์", "บล็อก ② WEAK") — ถ้าแก้ ต้องเขียนสมมติฐานล็อกก่อน แล้วทดสอบบนข้อมูลที่ยังไม่เคยดู (หลักการ v5.9)
- **คำเตือนเชิงวิศวกรรม:** ความเสี่ยงหลักของ EA ตัวนี้ไม่ใช่ตรรกะสัญญาณ แต่คือ (ก) ความไม่ตรงกันของนิยามระหว่าง Python/MQL5/เอกสาร (เกิดมาแล้วหลายรอบ) (ข) เวลา broker/DST (ค) กฎ ⑨ ที่พึ่ง watcher อย่างเดียว (ง) ช่องว่างสเปกที่ยังรอ Tum ตัดสิน (หัวข้อ 12)

---

## 2. สถานะ ณ 18 ธ.ค. 2026

| เรื่อง | สถานะ | ที่มา |
|---|---|---|
| โหมด | **PROBATION** ตั้งแต่ 28 ก.ย. — เดโมหรือ lot 0.01 · ห้ามเพิ่ม lot · ห้ามอ้าง forward เป็น edge · **สเปกนี้ออก probation ไม่ได้** | v5.9 |
| Instruction ที่วางในช่อง Project | **v5.9 + R19 (นิยามทริกเกอร์เก่า)** · v5.9.1 (22 ต.ค.) และ v5.9.2 (2 พ.ย.) เป็นไฟล์ amendment — handoff 12 ธ.ค. ระบุว่า v5.9.2 **ยังไม่วางในช่อง** · Project description ยังเป็น "v5.6" (ล้าสมัย) | instruction + handoff 12-14 |
| Signal watcher | รันบน Dell ตั้งแต่ 20 ต.ค. (Python → Telegram + `signal_watch.json`) · แก้ใหญ่ PR #48 (11 พ.ย.) · watcher_version ล่าสุดที่บันทึก `cf236b3c` — Tum ยังไม่ยืนยันที่มา | log |
| `orders_enabled` (ส่งคำสั่งให้ EA) | **[ไม่ยืนยัน]** ค่าเริ่มต้น false · ไม่มีหลักฐานว่าเปิด | โค้ด/log |
| GoldSignalExecutor (EA ส่งคำสั่งจริง) v1.20 | **[ไม่ยืนยัน]** ไม่มีหลักฐานใน project ว่า compile หรือรันแล้ว · PR #31 ยัง "ไม่ merge" ณ 2 พ.ย. · log 15 ธ.ค. ยังระบุ "ตรวจโค้ด GoldSignalExecutor" เป็นงานค้าง | log |
| GoldSignalEngine (Tester) v1.10 | **[ไม่ยืนยัน]** เช่นเดียวกัน | log |
| Gold Decision Dashboard | มีอยู่ (PR #49 XM-leverage banner merge+deploy 3 ธ.ค. · ยังไม่ยืนยันว่าแบนเนอร์ขึ้นจริงช่วง NFP) | handoff |
| จุดประสงค์ project (Tum 11 พ.ย.) | chat รายวัน + watcher + dashboard **มีไว้เก็บ forward data เพื่อพัฒนา indicator/EA ในอนาคต — ไม่ใช่บันทึกไม้มือของ Tum** (alert "สวน position" เป็นส่วนเพิ่มที่ AI เสนอ ปิดแล้วใน PR #48) | memory |
| สินทรัพย์ | ใช้เทรดจริง/EA = **XAUUSD (GOLDmicro) อย่างเดียว** · GBPUSD ถูกประกาศเป็น "สินทรัพย์หลัก" (29 ก.ย.) แต่ยังไม่มี live pipeline · DXY = บริบทเท่านั้น | addendum |

---

## 3. สเปกกฎเทรดที่ใช้จริง (v5.7 base + v5.9 + v5.9.1 + v5.9.2)

ลำดับความสำคัญเมื่อขัดกัน: **v5.9.2 > v5.9.1 > v5.9 > v5.7**

| ข้อ | กฎ | สถานะ |
|---|---|---|
| ⓪ conv | `|P_D1 − P_W1| / ATR_D1` (shift 1 ทั้งสาม) — **บริบทเท่านั้น** ไม่ปิดวัน ไม่คุมไซซ์ | v5.9 ถอดจากประตู |
| ① | LWMA(10) vs LWMA(30) ของ **close H1** ที่แท่งทริกเกอร์ · อนุญาตเฉพาะทิศที่ตรง | ใช้ |
| ② | D1 DMI (MT5 iADX, EMA α=2/15 ทับ DI ratio รายแท่ง) **shift 1** (D1 ที่ปิดแล้ววันก่อน) · ธง WEAK เมื่อ |+DI−−DI| < 3 (สังเกตการณ์ ไม่บล็อก) | ใช้ (ประตูที่ "ยังไม่พิสูจน์") |
| ①② | AND — ขัดกัน = ไม่เทรดทั้งสองทาง | ใช้ |
| ③ | H1 FVG: BULL `L[i] > H[i−2]` · BEAR `L[i−2] > H[i]` · กว้าง ≥ 0.30×ATR14(H1)[i] (ATR ณ แท่งเกิดโซน) | ใช้ |
| ทริกเกอร์ | **แตะโซนและปิดพ้นขอบไกลในแท่งเดียวกัน** (BEAR: H ≥ lo และ C < lo · BULL: L ≤ hi และ C > hi) · ต้องหลังแท่งเกิดโซน · หนึ่งโซนนับครั้งแรกครั้งเดียว | v5.9.2 (แทนข้อความเก่าใน R19) |
| ④ เข้า | **100% ที่ราคาปิดแท่งทริกเกอร์** (2/3+1/3 ถูกถอนใน v5.9.1) | v5.9.1 |
| ⑤ SL | 1.5 × ATR14 ของ **H4 offset-1** (01/05/09/13/17/21) แท่งล่าสุดที่จบแล้ว ณ เวลาปิดทริกเกอร์ · freeze ตอนเข้า | ใช้ |
| trailing | เริ่มเมื่อกำไรสูงสุด ≥ 1R · ระยะ = 1R (= 1.5×ATR H4 ตอนเข้า) · ไม่ถอยหลัง | ใช้ |
| ⑥ ออก | ถือสูงสุด **24 แท่ง H1** — แท่งทริกเกอร์ = แท่ง 0 · ถือ j+1..j+24 · ออกที่ **close ของ j+24** (Tum อนุมัติ 11 พ.ย.) · **ไม่มี TP** | ใช้ |
| ⑦ ไซซ์ | probation = ไซซ์คงที่ **0.01 lot** (EA บังคับ `InpMaxLots`) · ศุกร์ ≤ 1/3 (ตามกฎเดิม — ที่ 0.01 ลดไม่ได้อีก) | v5.9 / D2 |
| ⑧ โซนตาย | H1 **ปิดพ้นขอบ** หรือไส้ทะลุ > 0.5×ATR(H1 ปัจจุบัน) · อายุ > 500 แท่ง | ใช้ |
| ⑨ ข่าว | ปิดก่อนข่าวแรง ≥ 30 นาที (ปิดที่ close ของแท่ง H1 สุดท้ายที่ปิด ≤ เวลาข่าว − 30 นาที) · exit=news · ห้ามกลับเข้าไม้เดิม · **ไม่มี embargo หลังข่าว** (ทริกเกอร์ที่แท่งปิดหลังข่าวเข้าได้) | ดูหัวข้อ 4.8 |
| R19 | ทริกเกอร์ที่ผ่านประตูในแท่งสุดท้ายก่อนตลาดปิด (แท่ง 23:00 broker หรือแท่งถัดไปห่าง > 3 ชม.) = **ไม่เข้า** · บันทึกเป็นตัวเทียบ "ตลาดปิด" (entry ที่ open แท่งแรกหลังเปิด) | v5.9.2 |
| D3 | EA เปิดพร้อมกันสูงสุด **2 ไม้ต่อทิศ** (นับไม้ที่ยัง *เปิดอยู่* — ไม่ใช่รายสัปดาห์) | v5.9.1 |
| D5 | สองโซนทริกเกอร์แท่งเดียวกันทิศเดียวกัน = **1 สัญญาณ** (โซนแรก) | v5.9.1 |
| R18 | `news_time_check.usable = false` → EA ไม่เปิดไม้ใหม่ | v5.9 + v5.9.1 |
| R16 | DXY = บริบท ไม่ใช่ประตู · ห้ามรอ DXY ยืนยัน | v5.9 |
| R15 | TF roles: W1=P_W1 เท่านั้น · D1=P_D1/ATR_D1/②  · H4_OFFSET1=ATR สำหรับ SL · H1=①/FVG/ทริกเกอร์/นับ 24 แท่ง · M30 และต่ำกว่า = **ไม่มีหน้าที่ตัดสินใจ** | v5.7 |

### 3.1 สิ่งที่ถอนออกแล้ว — ห้ามเอากลับโดยไม่มีหลักฐานใหม่ตามเกณฑ์ที่ล็อกล่วงหน้า
BUY-only · ⓪ conv เป็นประตู (v5.9) · บันได conv / ชั้น |ER| · ย่าน NEUTRAL · ตัวกรองชั่วโมงเทรด (พัง walk-forward) · สูตร DMI แยกสมูท DM/TR (ผิดจาก MT5 10.54% ของวัน) · ④ แบ่ง 2/3+1/3 (probation) · "② ยังมีแนวโน้มช่วย" · "ไม้เข้าช่วงเช้าดีกว่า" · "10/10 ช่องบวก" ข้ามสินทรัพย์ · M15 เป็นแหล่งสัญญาณ (ล้มที่ spread จริง)
**ห้ามใช้ TP · ห้าม ER ตัดสินไซซ์ · ห้ามใช้ DXY เป็นประตู · ห้ามใช้ % ความเห็นของ AI เป็นอินพุตใด ๆ**

---

## 4. นิยามเชิงอัลกอริทึม (พอให้ implement ใหม่ได้โดยไม่ต้องเปิดซอร์ส)

ทุกเวลา = **broker time** · ฟังก์ชันอ้างอิงเดียว = `signal_watcher.evaluate()` (port บรรทัดต่อบรรทัดจาก `trades()` ใน `ma-bt-2026-09-28.py`)

### 4.1 Indicator
- **TR[i]** = max(H−L, |H−C[i−1]|, |L−C[i−1]|) · แถวแรก = NaN (ไม่มี prev close)
- **ATR14 = SMA ของ TR 14 ค่า** (ไม่ใช่ Wilder) · แท่ง i ใช้ TR[i−13..i]
- **LWMA(n)** ของ close H1: น้ำหนักแท่งล่าสุด = n, ถัดไป n−1, … ถึง 1 · ผลรวมน้ำหนัก n(n+1)/2
- **pivot** = (H+L+C)/3 · **conv** = |P_D1 − P_W1| / ATR14_D1 (D1/W1 ที่ปิดแล้ว) — บริบท
- **② DMI (MT5 iADX):** ต่อแท่ง D1: `up=H[i]−H[i−1]`, `dn=L[i−1]−L[i]` · `+DM = up ถ้า up>dn และ up>0 ไม่งั้น 0` · `−DM = dn ถ้า dn>up และ dn>0 ไม่งั้น 0` · `+DI_raw = 100·(+DM)/TR` (TR=0 → 0) · `+DI = EMA(+DI_raw, α=2/15, adjust=False)` เริ่มจาก 0 · ทิศ: +DI > −DI = BUY
  - ตัดแท่ง D1 **วันอาทิตย์** (แท่งตอ DST) ก่อนคำนวณ · ต้อง warm-up ≥ 100 แท่ง (MQL ใช้หน้าต่าง 400)
  - ตรวจมือได้: `DI_ใหม่ = DI_เดิม·13/15 + (2/15)·100·DM/TR` (log 12–14 ธ.ค. ใช้ตรวจตรงคอลัมน์)
  - ② ที่ใช้ตอนทริกเกอร์ = D1 **ที่ปิดแล้วก่อนวันของแท่งทริกเกอร์** (`d1.dt < day.normalize()` → แถวสุดท้าย) = คงที่ทั้งวัน
- **① ณ แท่งทริกเกอร์ j:** `LWMA10[j] > LWMA30[j]` → BUY (ใช้ค่าที่ปิดของแท่ง j) · ห้ามประกาศทิศล่วงหน้าถ้า |gap| < 1×ATR H1 (เป็นกฎการ *รายงาน* ไม่ใช่กฎ EA)

### 4.2 H4 offset-1 (สำหรับ SL)
- สร้างจาก H1: bucket start = วันนั้น + `((h−1)//4·4 + 1)` ชม. · แท่ง h=0 ไปอยู่ bucket 21:00 ของวันก่อน (3 ชม.ค่ะ bucket 21:00 มีแค่ 3 แท่ง — ทดสอบแล้วไม่กระทบผล, อย่าแก้)
- ATR14 = SMA ของ TR(H4) · เลือกแท่งล่าสุดที่ **`start+4h ≤ เวลาปิดทริกเกอร์`** และมี ATR (≥14 แท่ง)
- ❌ ห้ามใช้ `GOLDmicro_H4.csv` (กริด 00/04/08 = NATIVE_MT5_REFERENCE_NOT_STRATEGY_SL)
- ⚠️ ไฟล์ `H4_OFFSET1.csv` เคยติด `IS_COMPLETE=0` ที่แท่ง 21:00 ค้างทั้งวัน → ทำให้ R ต่างกัน (#16: +0.93 vs +0.86) — ถ้า EA/Python อ่านจาก CSV ต้องนิยามว่า "แท่งที่จบเพราะ day-break นับว่าปิดแล้ว" (ยังเปิดเป็นประเด็นค้าง)

### 4.3 โซน FVG (state machine ต่อโซน)
สำหรับแต่ละแท่ง i ที่ปิดแล้ว (เริ่มที่ i=2): **ประมวลโซนเก่าก่อน แล้วค่อยสร้างโซนใหม่**
1. ถ้า `i − born > 500` → ตาย (AGE)
2. `a = ATR[i]` (ถ้า NaN ใช้ atr_born)
3. BULL: ถ้า `C[i] < lo` หรือ `L[i] < lo − 0.5a` → ตาย · ถ้า `L[i] ≤ hi && C[i] > hi && i > born` → **TRIGGER** (โซนใช้แล้ว ไม่เข้ารายการ alive)
4. BEAR: สมมาตร (`C[i] > hi` หรือ `H[i] > hi + 0.5a` → ตาย · `H[i] ≥ lo && C[i] < lo && i > born` → TRIGGER)
5. สร้างโซนใหม่ที่แท่ง i ถ้าผ่านเกณฑ์ความกว้าง (BULL: lo=H[i−2], hi=L[i] · BEAR: lo=H[i], hi=L[i−2])
- ต้องสแกนย้อนหลัง ≥ 500 แท่ง H1 (โซนเปิดอาจเกิดมาแล้วเป็นเดือน) — watcher โหลด 2,000 แท่ง (H1 CSV 150 แท่ง + Archive)
- **D5:** ถ้า (แท่ง j, ทิศ) ซ้ำ → รวมเป็นสัญญาณเดียว (เก็บโซนแรก, นับ `merged_zones`) · id = `S-YYYYMMDDTHHMM-BUY|SELL` (เวลาแท่งทริกเกอร์ broker)

### 4.4 ประเภทสัญญาณ
`kind` = **PASS** (①② ตรงทิศ) · **BLOCKED** (ประตูใดประตูหนึ่งไม่ตรง — ตัวเทียบ) · **MARKET_CLOSED** (ผ่านประตูแต่เป็นแท่งสุดท้ายก่อนปิด — R19) · **CAP_SKIPPED** (PASS ที่เกิน 2 ไม้/ทิศ — ตัวเทียบ, หลัง PR #48) · `_NO_H4` ถ้าไม่มี ATR H4

### 4.5 Entry / SL / trailing / exit (bar-close model — ต้องตรงกันทั้ง Python และ EA)
```
entry = C[j]            (MARKET_CLOSED: entry = O[j+1])
sl_dist = 1.5 × ATR14_H4(ที่เลือกใน 4.2)        # = 1R
stop = entry − dir·sl_dist ; best = entry ; trail = False
for m in j+1 .. j+24:
    ถ้า BUY และ L[m] ≤ stop  → ออกที่ stop  (reason = trail ถ้า trail=True ไม่งั้น sl)
    ถ้า SELL และ H[m] ≥ stop → ออกที่ stop
    best = max(best,H[m]) (BUY) / min(best,L[m]) (SELL)
    ถ้า |best − entry| ≥ sl_dist → trail = True
    ถ้า trail: stop = max(stop, best − sl_dist) (BUY) / min(stop, best + sl_dist) (SELL)
    ถ้า (เวลาปิดแท่ง m) ≤ deadline_news < (เวลาปิดแท่ง m)+1h และ m < j+24 → ออกที่ C[m]  reason=news
ถ้าไม่ออกก่อน → ออกที่ C[j+24] reason=time
R = dir·(exit − entry)/sl_dist
```
หมายเหตุ: SL เช็ค **ก่อน** อัปเดต best/trail ของแท่งเดียวกัน (สต็อปที่เลื่อนจะมีผลตั้งแต่แท่งถัดไป) · แท่งที่ไม่มีเวลาซื้อขาย (ชั่วโมง 00 และเสาร์–อาทิตย์) ไม่นับเป็นแท่ง

### 4.6 การนับ 24 แท่งและเวลาออก
- `bar_after(start, n)` ข้ามชั่วโมง 00:00 และเสาร์–อาทิตย์ · ไม้ที่ถือข้ามสุดสัปดาห์จึงออกวันอังคาร/จันทร์ตามจำนวนแท่ง ไม่ใช่เวลาปฏิทิน
- ⚠️ ฟิลด์ `exit_due` ใน `signal_watch.json` เคยแสดงเป็น **เวลานาฬิกา** ตอนตลาดปิด (บั๊กแสดงผล) — ตัว **EA ไม่อ่าน `exit_due`** [โค้ด: คอลัมน์ orders ไม่มีฟิลด์นี้] แต่ failsafe ของ EA นับแท่งเอง

### 4.7 ต้นทุนที่ใช้ใน backtest
spread รายแท่ง × point (ทอง point 0.01) · spread=0 ก่อน ~2017 = "ไม่ได้บันทึก" → เติมมัธยฐานรายชั่วโมง (ใช้คอลัมน์ `spread_recorded`) · ไม่มี slippage ใน backtest · live: spread ปกติ ~0.5 จุดราคา (53 pt), พุ่ง 150 pt ก่อน FOMC · dashboard cost gate: (spread + slip 0.05)/1R ≤ **0.15R** (label เท่านั้น)

### 4.8 กฎ ⑨ — allowlist (หลัง PR #48 · ห้ามใช้ impact ของปฏิทินตัดสิน)
เป็น ⑨: `^(Core )?CPI` · `^(Core )?PPI` · `^(Core )?PCE` · `Non-Farm Employment Change` (+ `Unemployment Rate` เวลาเดียวกัน) · `ADP Non-Farm Employment Change` (**รายเดือน**) · `JOLTS` · `Challenger` · `Unemployment Claims` **เฉพาะสัปดาห์ที่มี NFP** · `ISM Manufacturing PMI` · `ISM Services PMI` · `^(Core )?Retail Sales` · `FOMC Statement` · `Federal Funds Rate` · `FOMC Press Conference` · `FOMC Meeting Minutes` · ประธานเฟดแถลงตามกำหนด (ชื่อใน config: **Warsh**)
**ไม่ใช่ ⑨:** `FOMC Member * Speaks` ทุกคน · `ADP Weekly` · Bank Holiday · bond auction · Claims นอกสัปดาห์ NFP · UoM (รอตัดสินที่สเปก — บันทึกไว้) · ธนาคารกลางต่างประเทศ
- ข่าว: เฉพาะ USD · deadline = เวลาข่าว − 30 นาที → ปิดที่ close ของแท่ง H1 สุดท้ายที่ปิด ≤ deadline
- `live.json.news_time_check.requires_time_veto` **ห้ามใช้ตัดสิน ⑨** (ติดธง Waller/Bank Holiday/MEDIUM)
- ปฏิทินใน live.json เคยหายประวัติเมื่อขึ้นสัปดาห์ใหม่ → PR #42 เก็บประวัติข่าวดิบ 21 วันแล้วจัดประเภทใหม่ทุกรอบ

---

## 5. สถาปัตยกรรมและท่อข้อมูล

```
MT5 data terminal (login 420269336 — ห้ามติด EA ใด ๆ) ──exporter──► C:\GoldConnector\runtime\Timestamp\Current Data (CSV + live.json + manifest)
        │                                                            └─rclone/Drive API workers (live/core/bulk + watchdog)─► Google Drive
        ▼
signal_watcher.py (Dell · วนทุก 30 วินาที · อ่าน H1/D1/W1/H4_OFFSET1/live.json + Archive)
   ├─ Telegram (Home Portal Alert Gateway · source GoldSignalWatcher)
   ├─ AI Features\signal_watch.json → Drive
   └─ [orders_enabled] Common\Files\gold_signal_orders.csv   (header: "# gold-signal-orders-1;<epoch>;<symbol>;news=OK|FAIL")
                                      │
        GoldSignalExecutor.mq5 (MT5 ตัวที่ 2 · portable · บัญชี HEDGING)  ◄── timer 2 วินาที
                                      │
        Common\Files\gold_signal_fills.csv ──► watcher ──► Telegram + signal_watch.json.executions

แยก: GoldSignalEngine.mq5 = port MQL5 ของ watcher สำหรับ Strategy Tester → gold_bt_trades/h1/d1.csv → tools/signal_parity.py เทียบกับ Python
```

### 5.1 ตำแหน่งและรหัส
- **Repo:** `github.com/ppeeradet/gold-deterministic-feature-engine` (branch main · กฎ `GIT_WORKFLOW.md`: ห้าม commit ลง main, ใช้ branch+PR · `gh pr create` ใช้ไม่ได้ ใช้ `gh api …/pulls` · ระบบไม่ให้ Claude merge — Tum กด · **เช็ก `mergeable_state` ก่อนบอกให้ merge** (บทเรียน F1))
- **PR ที่เกี่ยวข้อง:** #31 (EA Executor/Engine/parity — `claude/signal-executor` @35a7e6c) · #14 (watcher แรก 69f8613) · #17 (GoldOpsRunner เปิด worker ที่ตายเอง) · #42 (news_history_days) · #43 (`day` block ใน signal_watch.json) · **#48** (T1–T5 แก้ watcher 11 พ.ย.) · #49 (dashboard XM leverage banner)
- **Dell:** runtime `C:\GoldConnector` · Python `C:\Users\Dell\AppData\Local\Python\bin\python.exe` · clone `C:\Users\Dell\repos\gold-deterministic-feature-engine` · deploy `tools\deploy_goldconnector.ps1 -Apply` (ไฟล์ใหม่ใน src ต้อง `-AddNew <file>`) หรือ GoldOpsRunner (cooldown 2 นาที) · ติดตั้ง watcher `tools\install_signal_watcher.ps1` · ไม่มี Windows auto-logon (Tum เลือกไม่ตั้ง → service เริ่มหลัง logon)
- **ข้อมูลย้อนหลัง (Dell):** `C:\GoldConnector\runtime\Timestamp\Archive\Full Range\GOLDmicro_H1_2010…2026-09-02.csv` + `Archive\H1\GOLDmicro_H1_2026.csv` (+ D1)
- **MT5 Common Files:** `%APPDATA%\MetaQuotes\Terminal\Common\Files` (ใช้ร่วมทุก terminal)
- **Google Drive:** GOLD/ `1mD2l_QFvWVwXQ5nrFf_FaXpWALvTq_U_` · **Current Data/ `1sZ0p7RlB4A9UDx9IyfIu4xlJZTWbj68Z`** · Archive/ `128QVqU4f6ofRoH_0mtEeTG5RqcBMjVwr` (backtest เท่านั้น) · Research Data/ `1KUZX9HSXiLXPNpajWKoRhX3YyfbNsmGS` · live.json `1tb6cReF3BThC0FffAm2P1mI5iE6d-NSm` (แก้ไอดีผิด 2 พ.ย.; มี live.json อื่นในโฟลเดอร์อื่น — ใช้ตัวนี้) · H1 CSV `1mVNDMuqpIfmy_MRebtfm3gUdbhwF21bq` · D1 CSV `1zbn3sYHwQ5dVKNq-CBueTUa60C-_YzL3` · signal_watch.json `1HuXiLL5LiqJ8iDkNh5dmN-FcPDO0DWa0` · MultiAsset_Data (อยู่ใน `History Data/MultiAsset_Data` — ไอดีไม่ได้บันทึกใน project ให้หาจาก Drive)
- การอ่านจาก Drive: `read_file_content` ใช้ได้กับ CSV · live.json ผ่าน `download_file_content` ได้ base64 → decode ก่อนใช้
- ตั้งแต่ 16 ต.ค. publish ผ่าน Drive API (rclone) แทน DriveFS — file ID ไม่เปลี่ยน

### 5.2 ไฟล์ใน Current Data และ schema
`live.json` (ทุก ~1 นาที) · `manifest.json` · `status.json` · `GOLDmicro_{D1,W1,H1,M30,M15,M5,M1,MN1}.csv` · **`GOLDmicro_H4_OFFSET1.csv` (ใช้) / `GOLDmicro_H4.csv` (ห้ามใช้คิด SL)**
- D1: `DATE,O,H,L,C,TICKVOL,SPREAD,TR,ATR14,ATRPCT,PDI,NDI,ADX,ER20,EMA200,IS_COMPLETE`
- H1: `DATETIME,O,H,L,C,TICKVOL,SPREAD,TR,ATR14,LWMA10,LWMA30,PDI,NDI,ADX,IS_COMPLETE`
- W1: `DATE,O,H,L,C`
- R2.1 (ใช้ได้): DATE/DATETIME O H L C TICKVOL SPREAD TR LWMA10 LWMA30 IS_COMPLETE · ATR14/PDI/NDI/ADX exporter แก้แล้ว 2 ก.ย. (สอบทานตรง 1/3 วันที่ project description บันทึก; ผลครบ 3 วันไม่พบในเอกสารที่อ่าน — **[ไม่ยืนยัน]** ให้คำนวณเองเสมอ ตามกฎ R2.1) · ER20/EMA200 = บริบท
- ปัญหาที่รู้: แท่ง D1/H1/H4 ล่าสุดติด `IS_COMPLETE=0` แม้เวลาจบแล้ว (โดยเฉพาะตอนตลาดปิด/ท้ายสัปดาห์) · แท่ง D1 ที่กำลังวิ่งใน CSV มี H/L ค้าง (ห้ามใช้ H/L ของ D1 วันนี้จาก CSV)
- **live.json ฟิลด์ที่โค้ดใช้:** `server_time` · `export_time_thailand` · `bid` · `ask` · `spread_price` · `market_open` · `broker_utc_offset` · `news_time_check{usable, reason, events[{title, currency, impact, scheduled_at_utc, requires_time_veto}], execution_time_veto}` · health/guards (`source_guard`, `clock_check`, `data_quality`, `overall_system_health`) — **ตลาดปิด/วันหยุด health มักขึ้น FAIL (`P0_TIME_RECONCILIATION_FAIL`, `P0_DATA_INCOMPLETE`) ไม่ใช่ข้อมูลหาย** (ยังไม่มี holiday mode)
- `signal_watch.json`: gate1, gate2, aligned, conv_context, atr_h1, fvg_threshold_now, open_zones (top 10 ใกล้สุด), open_signals, recent_signals (10), recent_events (15), portfolio_status, executions (30 ล่าสุด), news_guard_ok, `day` (R9.1 + ข่าว ⑨ 24 ชม. — PR #43), `watcher_version` (PR #48)

### 5.3 นาฬิกา / DST (จุดเสี่ยงที่ทำให้ EA พังเงียบ)
- XM ตามเวลา NY (DST สหรัฐ) · broker = UTC+3 (ฤดูร้อน) / **UTC+2** (ฤดูหนาว) · ไทย = UTC+7 → **ไทย = broker + 4 ชม. (ร้อน) / + 5 ชม. (หนาว)**
- เปลี่ยนจริง: **26 ต.ค. 2026 broker เป็น UTC+2** (ยุโรปเปลี่ยนก่อน; สหรัฐเปลี่ยน 1 พ.ย.) → 1 สัปดาห์ที่ broker UTC+2 แต่ NY ยัง EDT: **แท่งสุดท้ายก่อนพักรายวัน = 22:00 broker (ไม่มีแท่ง 23:00)** [เอกสาร: log 26 ต.ค.] · ตั้งแต่ 2 พ.ย.: 23 แท่ง/วัน, ไม่มีแท่ง 00:00, แท่งสุดท้าย 23:00 · **การเปลี่ยนครั้งถัดไปคือราว มี.ค. 2027** (log เขียนว่า "กลับมาอีกช่วง มี.ค. 2027")
- watcher อ่าน offset จาก `live.json.broker_utc_offset` ทุกรอบ (ตัวแปร global `BROKER_OFFSET`) · EA ใช้ `TimeGMT()` กับ epoch ใน header ไฟล์คำสั่ง (ไม่พึ่ง offset) · แต่ **GoldSignalEngine และ parity mirror ฮาร์ดโค้ด R19 ที่ `hour == 23`** (ดูข้อ 11.B)
- clock guard เคยขึ้น `OFFSET_UNCONFIRMED_OR_STALE` ตอนตลาดปิด (candidate_offset 3600 vs ใช้ 7200, samples 0) → หายเมื่อเปิดตลาด (15 ธ.ค. PASS samples 97)

---

## 6. โค้ด EA และเครื่องมือ (สรุปพฤติกรรม — ซอร์สอยู่ใน project ที่ `claude/ea-dev/` และ `GoldCockpit_v1_1.mq5`)

### 6.1 `GoldSignalExecutor.mq5` v1.20 (ส่งคำสั่งจริง · **ไม่ตัดสินใจเอง**)
อ่าน `gold_signal_orders.csv` ทุก 2 วินาที (timer) → เปิด/จัดการ/ปิดไม้ตามแถวของ watcher · เขียน `gold_signal_fills.csv` และ `gold_signal_executor_state.csv`
**Inputs:** `InpSymbol`="GOLDmicro" · `InpLots`=0 (บังคับกรอก ไม่งั้นไม่เริ่ม) · `InpMagic`=43021021 · `InpMaxEntryDelaySec`=900 · `InpStaleFileSec`=600 · `InpDeviationPoints`=50 · `InpTimerSec`=2 · `InpMaxLots`=0.01 (เพดาน probation — เกินแล้ว INIT_PARAMETERS_INCORRECT) · `InpMaxOpenPerDir`=2 (0 = ไม่จำกัด) · `InpFailsafeBars`=26 · `InpBlockOnNewsFail`=true
**ไฟล์คำสั่ง:** บรรทัดแรก `# gold-signal-orders-1;<epoch_utc>;<symbol>;news=OK|FAIL` · บรรทัดที่ 2 หัวคอลัมน์ · แถว: `id;dir;state;trigger_close_utc;entry_ref;sl;stop_now;exit_reason;exit_price_ref` · เฉพาะ PASS ที่ทริกเกอร์ **หลังเปิด orders** (`orders_since_bar`) · เก็บ 40 แถวล่าสุด · เขียนใหม่ทุกรอบ (atomic replace) — epoch ใน header = heartbeat
| เหตุการณ์ | EA ทำ | event ใน fills |
|---|---|---|
| OPEN ใหม่ ≤900 วิ หลังปิดทริกเกอร์ · ไฟล์สด ≤600 วิ · news=OK · บัญชี hedging · ยังไม่ครบเพดาน | market order · SL = SL สัญญาณ · TP=0 · comment=id | OPEN (slippage vs entry_ref, spread) |
| OPEN ช้ากว่า 900 วิ | ไม่เข้า | MISSED_LATE |
| ราคาเลย SL (`StopValid` ล้ม) / โบรกปฏิเสธ | ไม่เข้า ไม่ลองซ้ำ | REJECTED / ERROR |
| ครบ `InpMaxOpenPerDir` ทิศเดียวกัน | ไม่เข้า | SKIPPED_CAP |
| header `news=FAIL` | ไม่เปิดไม้ใหม่ (ไม้เดิมจัดการต่อ) | (log WARN) |
| `stop_now` ดีขึ้น | เลื่อน SL ไปข้างหน้าเท่านั้น (ต้องผ่าน stops level) | MODIFY |
| state = CLOSED | `PositionClose` | CLOSE |
| ไม้ค้าง ≥ `InpFailsafeBars` แท่ง H1 (นับด้วย `iBarShift(PERIOD_H1, เวลาเปิด)`) | ปิดเอง ทุก tick ไม่พึ่งไฟล์ | CLOSE `failsafe_<n>_bars` |
| ไม้หายเอง (broker SL / manual) | — | SL_HIT |
สถานะต่อ id: OPENED / MISSED_LATE / REJECTED / DONE (เก็บใน state file → ไม่เปิดซ้ำหลัง restart) · เปิดได้เฉพาะ `ACCOUNT_MARGIN_MODE_RETAIL_HEDGING` (ซ้อนไม้) · ตรวจ lot ตาม min/max/step ของสัญลักษณ์
**ช่องโหว่ที่เอกสารยอมรับ:** exit ข่าว ⑨ มาจาก watcher เท่านั้น — ถ้า watcher ตาย ไม้ถือผ่านข่าวได้ (มีแต่ failsafe 24→26 แท่งกับ SL ของโบรก)

### 6.2 `GoldSignalEngine.mq5` v1.10 (Strategy Tester / parity)
MQL5 port ของ `evaluate()` แบบ self-contained (ไม่ต้องใช้ Python/ไฟล์) · ผลสองชุดต่อสัญญาณ: **ref** (bar-close model ต้องเท่า Python) และ **real** (fill จริงใน Tester: spread, gap, SL บน ask ของ SELL) · ปิด real เมื่อ ref ออก · `InpTradeLive=false` นอก Tester = แค่ log · `InpNewsFile` (Common\Files, broker time `YYYY.MM.DD HH:MI` ต่อบรรทัด) ถ้าว่าง = **ไม่มีกฎ ⑨ ในผล** · `OnTester()` = R จริงเฉลี่ย · dump: `gold_bt_trades.csv` `gold_bt_h1.csv` `gold_bt_d1.csv`
⚠️ **ไม่มีเพดานไม้ซ้อน** (Tester เปิดทุก PASS) → ผล Tester มีไม้มากกว่า Executor ได้ · ⚠️ Gate2 ตัดเฉพาะวันอาทิตย์ (F6: R17 สั่งตัดเสาร์+อาทิตย์)

### 6.3 `signal_watcher.py` (ใน project = v1.0 เก่า — ใช้ repo เป็นหลัก)
alert: 🟢 PASS · ⚪ BLOCKED · 🟠 R19 · 🔔 โซนใหม่ตรงประตู · 🟡 ราคาเข้าโซน (A4 — เคยแจ้งซ้ำ 6 ครั้ง/แท่ง ยังไม่แก้) · 🔁 gate flip · ✅/❌ exit · ⚠️ ข่าว ⑨ ใน 60 นาที · 🚨 ข้อมูล H1 ช้า >90 นาทีตอนตลาดเปิด (R12) · 🚨 news guard FAIL (R18) · 🤖 fills (OPEN/CLOSE/SL_HIT/อื่น ๆ — MODIFY เงียบ)
config หลัก: `interval_seconds` 30 · `h1_bars` 2000 · `archive_years` 2 · `fvg_minimum_atr` 0.30 · `zone_max_age_bars` 500 · `sl_atr_multiple` 1.5 · `hold_bars_after_entry` 24 · `weak_di_gap` 3.0 · `news_close_minutes_before` 30 · `news_warning_minutes` 60 · `orders_enabled` false · `orders_keep` 40 · `orders_symbol` GOLDmicro · `news_rule9_fed_chair_name` (หลัง PR #48) · `dashboard_conv_threshold` 0.60 · `max_cost_r` 0.15
ข้อมูลสถานะ: `runtime\signal_watcher_state.json` · event log `logs\signal_watcher_events.jsonl` · heartbeat `runtime\drive_api_heartbeat_signal.json` (watchdog รีสตาร์ท) · ปิด watcher = ลบ `signal_watcher_config.json` · **ส่ง alert แล้วบันทึก state → alert ซ้ำไม่ได้ (key ซ้ำ) แม้ผลคำนวณเปลี่ยน** (Telegram เก่าที่ผิดไม่ถูกแก้ย้อนหลัง)

### 6.4 `signal_parity.py`
`reference()` (เรียก watcher.evaluate) · `mirror_engine()` (ก๊อป EA ทีละแท่ง พิสูจน์ดีไซน์ — GOLDmicro 2014-01→2026-10-21: 4,762 สัญญาณ ตรงทั้งหมดยกเว้น 2 ไม้ R19 ก่อนตลาดปิดเร็ว) · `compare()` (entry/sl/kind/exit_reason/ref_r diff) · พิมพ์ `D5 same-bar merges` · usage:
`python tools/signal_parity.py --h1 gold_bt_h1.csv --d1 gold_bt_d1.csv --ea-trades gold_bt_trades.csv` · เทสต์ `python -m unittest tests.test_signal_watcher tests.test_signal_parity` (ผลเทสต์ที่บันทึก: 22 ต.ค. 28 OK — ผลหลัง PR #48 ดู `WATCHER-FIX-BRIEF-2026-11-11.md` · ทั้งชุด `discover` มี import error ที่มีอยู่เดิมบน main)

### 6.5 `GoldCockpit_v1_1.mq5` — **ล้าสมัย (31 ส.ค.)**
indicator เก่า: ยังมี conv เป็นประตูแข็ง + บันได 3 ขั้น + ซิซ 2/3+1/3 + ER + `InpThaiOffsetHrs=4` + ใช้ `iADX` shift 0 สำหรับ ② + ใช้ close ของ H4 มาตรฐาน (ไม่ใช่ offset-1) → **ห้ามใช้เป็นแหล่งนิยามสำหรับ EA** · ใช้ได้แค่ไอเดีย UI (panel S/R, กรอบวัน R9.1: ตาราง %completion ตามชั่วโมงไทย, โอกาสถึง 1R ตามชั่วโมงเข้า) [ผม: ต้อง rewrite ให้ตรง v5.9.x ก่อนใช้ verify ภาพ]

---

## 7. ลำดับการตัดสินใจของ Tum (ห้ามเปลี่ยนเอง ถ้าโค้ดขัด → บันทึกเป็นเรื่องรอตัดสิน)

| วันที่ | ตัดสินใจ |
|---|---|
| 28 ก.ย. | v5.8 → v5.9: probation · ถอด ⓪ conv · ไซซ์คงที่ · ตัวเลข look-ahead ห้ามอ้าง · เน้นทองก่อน |
| 5 ต.ค. | R19: ทริกเกอร์แท่งสุดท้ายก่อนตลาดปิด ไม่เข้า (ตัวเทียบ) |
| กลาง ต.ค. | ADP Weekly ไม่ใช่ ⑨ · รอบอัปเดตสั้น 2–3 ชม. (ต่อมา R20 ถูกแทนด้วย watcher) |
| 20 ต.ค. | Jobless Claims นอกสัปดาห์ NFP ไม่ปิดไม้ (⑨ ชนะ news guard) · **นิยามทริกเกอร์ = ตาม ma-bt** · R20: ใช้ Python watcher + Telegram แทนรอบ AI · Claude push branch ได้, Tum กด merge |
| 21 ต.ค. | probation บันทึกตามสัญญาณ watcher ไม่ว่า Tum เข้าจริงหรือไม่ · EA เปิดทุกสัญญาณ เข้าเต็ม ใช้บัญชีจริงได้ lot กรอกเอง (ถูกแทนด้วย D1–D5) |
| **22 ต.ค.** | **D1** ④ probation = 100% ที่ราคาปิด (ถอน 2/3+1/3) · **D2** lot ≤0.01 · **D3** EA ≤2 ไม้/ทิศ · **D4** เดโม ≥5 วันทำการ และ ≥3 PASS ครบวงจร ก่อนบัญชีจริง 0.01 · **D5** ทริกเกอร์ซ้ำแท่งเดียวกัน = 1 สัญญาณ |
| 11 พ.ย. | วัตถุประสงค์ = เก็บ forward data พัฒนา indicator/EA (ไม่ใช่บันทึกไม้มือ) · นับ 24 แท่ง: แท่งทริกเกอร์ = แท่ง 0 · ทริกเกอร์หลังข่าว ⑨ เข้าได้ · อนุมัติ PR #48 |
| 3–4 ธ.ค. | XM leverage notice → dashboard banner (ไม่แตะ logic) · **EA "stack ได้ไม่จำกัด" ถูกแทนที่ด้วยเพดาน 2/ทิศ** |

---

## 8. หลักฐานเชิงวิจัย (ตัวเลขที่ "ใช้ได้" vs "ห้ามอ้าง")

### 8.1 ห้ามอ้าง (ปนเปื้อน look-ahead)
+0.2358R / 5,263 leg / t 14.53 / ชนะ 57.3% / maxDD −13.9R · ทอง +0.3808R t 7.45 · บันได conv (−0.076→+0.948) · กำไร/DD 46.70/54.7 · "FVG+ตัวกรอง = edge แต่ FVG เปล่า = 0" (ครึ่งหลังยังจริง: FVG เปล่าไม่มี edge) · ตารางเปรียบเทียบใน ④/⑥ (UNVERIFIED)
**กลไก (LOOKAHEAD-TEST 28 ก.ย.):** อ่าน conv/② จาก D1 ของวันนั้นเอง → บันไดชัด t 4–7 ชนะ 53–56% · อ่านแบบ shift 1 → ไม่มีบันได t ≈ 1.5 · ประโยชน์จาก look-ahead ลดตามสัดส่วนวันที่ผ่านไป (เช้า +0.31R → 00–04 น. −0.02R) = ตรงกลไก "รู้ D1 ของวัน"
**กฎที่เกิดจากเหตุนี้:** ไม่มีสคริปต์ = ใช้ไม่ได้ · ทุก backtest ต้องรันคู่ look-ahead (shift 0) และรายงานต้นทุน ×1 ×2 · "ตัวเลขที่ดีเกินจริงต้องถูกสงสัยก่อนล็อก" · "ผลบนสินทรัพย์ที่ใช้ออกแบบ ไม่ใช่หลักฐาน"

### 8.2 ใช้ได้ (shift 1, หัก spread จริง, เข้า 100%, ไม่มีกฎ ⑨/slippage) — รีรัน 28 ก.ย. `spread_recorded`
ตัวเลขที่ยืนยันกับเอกสาร: **7 สินทรัพย์ ⓪①② = −0.018R/ไม้ (t −1.34, n 5,934)** · ทอง ①② = **+0.083R (t 3.14)** แยก BUY **+0.116** / SELL **+0.031** (SELL ≈ 0 = drift) · ตัวควบคุม EURGBP ⓪①② ติดลบชัด (ตามคาด) · รอบเช้า v5.9: FVG เปล่า 7 ตัว −0.019R (t −3.47) · ①② 7 ตัว −0.028R (t −3.03) · ⓪①② 7 ตัว −0.021R (t −1.55) · ทอง ①② +0.077 (t 2.88)
(ตัวเลขสองรอบต่างกันเพราะรอบเย็นแก้ spread ที่ไม่ได้บันทึก — **ใช้ตัวเลขรอบเย็น (RERUN-v2) เป็นหลัก** และเปิดไฟล์ `MULTI-ASSET-RERUN-2026-09-28-v2.md` เพื่อดูตารางเต็ม ต้นทุน ×0/×1/×2 และ walk-forward ก่อนอ้างตัวเลขอื่นใด)
**เกณฑ์ที่ตั้งล่วงหน้า:** รวม 7 ตัว t ≥3 · บวก ≥4/6 ตัว (ไม่นับทอง) · walk-forward ≥4/5 ช่วง · ⓪ ส่วนต่าง t ≥2 และทิศเดียวกัน ≥3/4 → **ไม่ผ่าน** (ตัวเลขผ่าน/ไม่ผ่านรายข้ออยู่ใน v5.9 amendment: ⓪ ส่วนต่าง t +0.71 · ทิศเดียวกัน 4/7 · บวก 0/6 ไม่นับทอง · walk-forward 1/5 ในรอบเช้า)
⚠️ walk-forward รอบเย็นต่างจากรอบเช้า (ขอบเขตช่วงถูกแบ่งใหม่) — ห้ามเทียบตรง

### 8.3 DXY (R16)
corr รายวันกับทอง −0.43 (ติดลบทุกปี) · rolling 60 วันติดลบ 97% ของเวลา · beta 250 วัน −2.39 · **lead corr ≈ 0 ทุกกรอบ** (D1/H1/4H — ตัวเลขละเอียดดู `DXY-GOLD-RELATION-2026-09-28.md`) · ใช้เป็นตัวกรองไม่ช่วย (ส่วนที่บวกมาจาก BUY drift) · ใช้ได้: แยกแรงขับ, ประเมินข่าว (DXY 0.5% ≈ ทอง ~50 จุด) · ❌ ห้ามรอ DXY ยืนยัน · `USDX-DEC26` เป็นสัญญาเดียวที่ XM มี (ประวัติก่อนสัญญา = backfill) · tick_volume/spread = 0 เกือบทั้งหมด · **หมดอายุ ธ.ค. 2026 ต้อง roll ก่อนกลาง ธ.ค. — เอกสารล่าสุด (15 ธ.ค.) ยังเขียนว่าค้าง, ไม่มีหลักฐานว่าทำแล้ว [ไม่ยืนยัน]** · หัวข้อวิจัย "DXY divergence/reversal" ยังไม่ pre-register

### 8.4 ข้อมูล backtest (MultiAsset_Data schema 2.0.0)
ใช้ได้: ทอง/FX 2013-09 · XAGUSD 2016-10 · US100 2016-06 (ก่อนนั้น H1 เป็นแท่งรายวันปลอม) · DXY H1 2017-01 · spread=0 ก่อน ~2017 = ไม่ได้บันทึก → เติมมัธยฐานรายชั่วโมงเฉพาะแถว `spread_recorded==0` · ตัดแท่ง D1 เสาร์/อาทิตย์ · manifest PASS/coverage_complete **เชื่อไม่ได้** (ไม่ดูความหนาแน่น → ตรวจ ≥18 แท่ง/วันเอง) · `is_stub` ของ W1 มีนิยามคนละแบบกับ H1/D1 (อย่ากรองด้วย flag เดียวกันทุก TF — เคยทำให้ W1 ว่าง) · M1–M30 ได้แค่ ~100k แท่ง · ข้อมูลทอง/FX มีถึง 2010 แต่ pipeline ตั้ง rolling 13 ปี (P3)
Pipeline bugs ที่พบ (P1–P9): ส่ง UTC เข้า `copy_rates_range` (แท่งท้าย ~3 ชม.หาย) · coverage ไม่ดูความหนาแน่น · start rolling · spread ศูนย์ · M-TF สั้น · stub bars · H4 grid ผิด · float noise · รันไม่พร้อมกัน — Tum รีบิลด์เสร็จ 28 ก.ย. ~11:30

### 8.5 หลักฐานอื่นที่ยังใช้ได้ (แต่ตรวจซ้ำเมื่อต้องพึ่ง)
- สัญญาณเข้า FVG ไม่มี edge ในตัวเอง · M15 ล้มที่ spread จริง · H1 SL ให้ maxDD ไม่ยอมรับ → SL ใช้ H4 · ปิดสิ้นวันแย่กว่า 24 แท่ง (**UNVERIFIED** — เทียบบนชุดปนเปื้อน) · ตัวกรองชั่วโมงพัง walk-forward
- R9.1 %completion ตามเวลาไทย (n=3,349): 06:00=18.4% · 08:00=33.0% · 10:00=38.2% · 12:00=44.1% · 14:00=54.3% · 16:00=61.2% · กรอบวัน÷ATR14: p25 0.70× · p50 0.91× · p75 1.22× · p90 1.60× (ATR = ค่ากลาง ไม่ใช่เพดาน) · โอกาสถึง 1R ตามเวลาเข้า (ไทย): 05:00 41.0% · 09:00 38.1% · 13:00 36.1% · 17:00 31.3% · 19:00 23.5% · 21:00 10.1% — **n เก่าและไม่ผ่านการตรวจ look-ahead ใหม่ [ผม: ถือเป็นบริบท]**
- gap เปิดจันทร์: ตัวเลข 23.0/18.6/43% ใน v5.7/R11 ถูกระบุ **UNVERIFIED** ใน state log — ห้ามใช้เป็นพารามิเตอร์

---

## 9. Forward test (probation) — ผลบันทึก

แหล่ง: FORWARD-LOG รายสัปดาห์ 19 ต.ค.→11 ธ.ค. · R = "ผลตามสเปก" (หลังแก้บั๊ก T1) · **ผมรวมเอง ไม่ใช่ตัวเลขทางการ**

| id (ย่อ) | ทิศ | R | exit | หมายเหตุ |
|---|---|---|---|---|
| #6 20/10 | SELL | +0.14 | time | |
| #7 20/10 | SELL | −0.27 | time | SL ห่าง #6 <1 จุด (ความเสี่ยงซ้อน 2R) |
| #8 22/10 | SELL | +1.55 | trail | ไม้เดียวที่ trailing ทำงานช่วงแรก |
| #9 23/10 | SELL | −0.42 | time | ข้ามสุดสัปดาห์ |
| #10 28/10 | SELL | +0.07 | news (FOMC) | ราคาพุ่งใกล้ SL หลังข่าว |
| #11 30/10 | SELL | −1.00 | sl (สเปก) | watcher เก่า +0.04 (ปิดเพราะ FOMC Member Speaks — บั๊ก) |
| #12 30/10 | SELL | −1.00 | sl | |
| #13 9/11 | BUY | −0.01 | time | watcher เก่า −0.03 news (บั๊ก) |
| #14 9/11 | BUY | −0.51 | time | watcher เก่า +0.23 news (บั๊ก) |
| #16 12/11 | SELL | +0.93 | trail | ถ้านับ H4 21:00 ที่ IS=0 → +0.86 |
| #17 13/11 | SELL | +0.31 | news (PPI) | |
| #18 19/11 | SELL | +0.22 | trail | |
| #19 19/11 | SELL | +2.08 | trail | ไม้ใหญ่สุด (สัปดาห์ราคาตก −8.5%) |
| #20 20/11 | SELL | −1.00 | sl | |
| #21 24/11 | SELL | +1.65 | news (PCE) | |
| #22 25/11 | SELL | +0.44 | news (PCE) | |
| S-1201 | SELL | −0.67 | news (ADP) | raw −1.00 |
| S-1204T0400 | BUY | −1.00 | sl | ② gap ≈ 0 (WEAK) |
| S-1204T2000 | BUY | +0.02 | time | ข้ามสุดสัปดาห์ |
| S-1208 | BUY | −0.22 | time | ① gap 0.01×ATR |
| S-1210 | BUY | −1.00 | sl | SL แท่งถัดไป · ① gap 0.76×ATR |
| S-1211T1500 | BUY | −0.47 | time | ข้ามสุดสัปดาห์ (ปิด จ. 22:00 ไทย) |
| S-1211T1800 | BUY | −0.72 | time | ข้ามสุดสัปดาห์ (ปิด อ. 01:00 ไทย) |

**รวม n=23: −0.88R · เฉลี่ย −0.038R · SD 0.889 · t −0.21 · ชนะ 10/23** · **BUY n=8: −3.91R (ชนะ 1/8) · SELL n=15: +3.03R (ชนะ 9/15)**
ข้อจำกัด: (1) ไม่รวม `S-20261113T0300-SELL` (+0.69 อยู่ใน watcher แต่ไม่อยู่ใน SCORECARD 9–13 พ.ย. — ค้างกระทบยอด) และ `#15` (CAP_SKIPPED) (2) รวมค่า "ตามสเปก" ที่ replay แล้วกับค่าที่ watcher ออกจริงปนกัน (3) ไม่รวม slippage/ค่าจริงของ EA (ยังไม่มีไม้ EA) (4) ช่วงเวลาครอบคลุมตลาดตกแรง (ต.ค.–พ.ย.) แล้วเด้ง ธ.ค. — SELL ดีเพราะ drift ขาลง, BUY พ่ายในเด้ง/ไซด์เวย์ (ความเห็นผม ไม่ใช่ข้อสรุป)
**ตัวเทียบ (BLOCKED/CAP) — ผสม ไม่สรุป:** 2–6 พ.ย. ≈+2.2R (n=7, BUY ② บล็อก +2.38 n=5) · 9–13 พ.ย. B29–B32+C15 = +2.79R (n=5) vs probation +0.72R (n=4) · 23–27 พ.ย. ② บล็อก BUY −2.46 (n=3) · 30 พ.ย.–4 ธ.ค. BUY บล็อก −1.15 (n=4), SELL บล็อก +0.54 (n=3) · 7–11 ธ.ค. SELL บล็อก −0.12, +0.03 (raw +2.00 ถ้าไม่ปิดข่าว) → คิววิจัย #12 (ผลของ ①②-AND) **เก็บต่อ ห้ามสรุป**
**ต้นทุนกฎข่าว (คิว #9):** สะสมทางการ −1.816R บน n=5 (เก่า) · ประเมินหยาบด้วยมือ −1.06R ในสัปดาห์ PCE (23–27 พ.ย.) · สัปดาห์ 30 พ.ย. และ 7 ธ.ค. ⑨ ช่วย/ไม่มีต้นทุน · ตัวเทียบ 10 ธ.ค. ต้นทุน 1.97R (CPI, ไม่ใช่ probation) · ต้องคำนวณด้วยสคริปต์ (ใช้ฟิลด์ `_raw` จาก PR #48) และแยก "รายการเดิม" กับ "ADP/JOLTS/Challenger ที่เพิ่มใหม่"
**Opinion log (ความเห็น AI ทิศ D1):** สะสม 4 Hit / 10 Miss (ถึง 11 ธ.ค.) → **ห้ามใช้ % ความเห็นกำหนดทิศ/ไซซ์/EA เด็ดขาด**

---

## 10. บั๊ก / ช่องโหว่ / ความเสี่ยงที่ "บันทึกไว้แล้ว" (จาก log)

**แก้แล้ว:** ⑨ จัดประเภทข่าวผิด (FOMC Member Speaks · NFP ไม่ปิด · alert ผิด) PR #42/#48 · ข้อความ Telegram "2/3+1/3" → 100% · เพดาน 2/ทิศนับตามไม้ที่เปิดตามสเปก (CAP_SKIPPED) · เก็บผล raw (ไม่มีกฎข่าว) ทุกไม้ (`_raw`) · ปิด A5 "สวน position" · ประวัติข่าวหาย → เก็บ 21 วัน · Telegram flood 19–20 ต.ค. (Codex แก้) · PR #31 conflict กับ main (F1 — แก้โดย merge main เข้า branch แล้ว ต้องเช็ก `mergeable_state` ล่าสุด) · Executor v1.20: failsafe/lot ceiling/cap/news-FAIL guard

**ยังค้าง (ณ 15 ธ.ค.):**
1. **ทริกเกอร์ ณ เส้นตาย ⑨ พอดี ยังถูกเข้า** — `S-20261204T1400-SELL` เข้าที่ close แท่งที่เส้นตาย NFP แล้วถือผ่านข่าวโดน SL −1.00R (ตัวเทียบ) · ถ้า EA ใช้ตรรกะเดียวกัน = ไม้ PASS จริงจะเปิดทันทีก่อนข่าว → ต้องการการตัดสินที่สเปก ("ขอบเขตหน้าต่าง ⑨ — บาร์ที่ปิดตรงเส้นตาย") ยังไม่ล็อก
2. **ไม่มีกฎปิด probation ก่อนสุดสัปดาห์** — ไม้ข้ามสุดสัปดาห์ 4 ธ.ค. (+0.02) และ 11 ธ.ค. (−1.19R จาก 2 ไม้สัมพันธ์กัน) · ผู้เขียน log แนะนำ **อย่าเปลี่ยนกฎกลางการทดสอบ** · รอ Tum
3. **watcher ไม่ประมวลแท่ง H1 สุดท้ายก่อนปิดสัปดาห์ (23:00 broker)** 2–3 สัปดาห์ติด → R19 ยืนยันไม่ได้จาก watcher ต้องตรวจมือ
4. `exit_due` แสดงเวลานาฬิกาเมื่อตลาดปิด (การแสดงผล · EA ไม่ได้ใช้ฟิลด์นี้)
5. `open_zones` ใน signal_watch.json หาย BEAR 4018.46–4031.90 / 4088.39–4112.06 (สาเหตุไม่ทราบ — อาจเป็นตัวกรองระยะ/top-10; ต้องตรวจโค้ดล่าสุด)
6. `H4_OFFSET1.csv` แท่ง 21:00 ติด `IS_COMPLETE=0` ทุกคืน · D1 CSV แถวล่าสุด IS=0 เมื่อวันจบแล้ว · H1 CSV ล้าหลัง tick ได้ (เคย 92 นาทีขณะ heartbeat PASS)
7. `watcher_version` เปลี่ยนหลายครั้งโดยไม่ยืนยันที่มา (f3040542 → 79efbfa1 → 4cdb8cfc → cf236b3c)
8. `live.json`: `requires_time_veto=true` กว้างเกิน (MEDIUM/Claims/GDP/Bank Holiday) · ADP รายเดือนถูกจัดเป็น LOW (ขัดสเปก — กระทบ EA ถ้าอิงปฏิทิน) · health FAIL ช่วงวันหยุด (ไม่มี holiday mode) · ATR H1 ต่ำผิดปกติช่วงวันหยุด (11–15) → เกณฑ์ FVG ต่ำ → FVG เกิดง่าย (ตามสเปก ไม่แก้หน้างาน)
9. นิยาม "แตะ" ไม่มีเกณฑ์ขั้นต่ำ (#22 แตะ 0.06 จุดก็นับ) · CAP_SKIPPED นับเข้า scorecard หรือไม่
10. S-20261113T0300-SELL ไม่ตรง SCORECARD 9–13 พ.ย.
11. แจ้งเตือน "ราคาเข้าโซน" ซ้ำ (6 ครั้ง/แท่ง) — รอดูความถี่ก่อนแก้ (เกณฑ์ทบทวน: ≥5 ครั้ง/แท่ง อีก ≥2 วัน)
12. สัญญา USDX-DEC26 roll (หัวข้อ 8.3) · ไม่มี USDX ใน live.json = แยกแรงขับไม่ได้ (R16)
13. spread พุ่งช่วงข่าว (150 pt ก่อน FOMC 28 ต.ค.) — EA ไม่มี spread guard
14. XM leverage cap 200:1 ช่วง T−5..T+5 นาทีรอบข่าวใหญ่ (**กระทบเฉพาะ position ใหม่**; XM ไม่ระบุว่าข่าวไหน — dashboard สมมติ = HIGH US) — ที่ lot 0.01 + ⑨ ปิดก่อน ≥30 นาที ผลจริงน้อย แต่ EA ที่เข้าไม้ในหน้าต่างนี้ใช้ margin มากกว่าปกติ · ยังไม่ทำ Telegram alert ผ่าน watcher
15. ความเสี่ยงซ้อน 2 ไม้ทิศเดียวกัน SL ห่างกัน <1 จุด = 2R บนการเคลื่อนไหวเดียว (D3 บรรเทา แต่ไม่ขจัด) · A5 (เดิม) ไม่เห็นไม้ EA บน terminal ที่ 2 (ปิดไปแล้ว)
16. ไฟดับ 20 ต.ค. 11:34–13:54 → watcher/live/features หยุด (ข้อมูลย้อนหลังครบหลังกลับมา) · PR #17 ให้ GoldOpsRunner เปิด worker ที่ตายเองหลัง logon · ไม่มี auto-logon

### 10.B ข้อสังเกตของผมจากการอ่านซอร์ส (ยังไม่ได้ compile/รัน — **[ผม]**)
- **R19 ฮาร์ดโค้ด `hour == 23`** ใน `GoldSignalEngine` (OnTrigger) และ `signal_parity.mirror_engine` — ขณะที่ watcher ใช้ "hour==23 หรือแท่งถัดไปห่าง >3 ชม." → ในสัปดาห์ DST ที่แท่งสุดท้ายเป็น 22:00 (26 ต.ค. 2026 และสัปดาห์เปลี่ยนทุกครั้ง) Engine จะไม่จับ R19 → parity ไม่ตรง และ Engine ใน Tester จะเข้าไม้ที่ควรเป็นตัวเทียบ ควรใช้การตรวจช่องว่างเวลา (`T[i+1]−T[i] > 3h`) เหมือน Python
- **Engine Gate2** ตัดเฉพาะวันอาทิตย์ (F6) — ถ้าข้อมูลโบรกมีแท่งเสาร์ ผล ② จะต่างจาก R17 (ยังไม่ได้ตรวจ Archive)
- **Executor `LogFill`** บันทึก `volume = InpLots` ไม่ใช่ปริมาณจริงของดีล (ไม่กระทบ lot 0.01 แต่ผิดหลักข้อมูล) · `CountOpen` นับด้วย magic+symbol (ถูกต้อง) · `SKIPPED_CAP` ตั้งสถานะ REJECTED → ไม้นั้นจะไม่ถูกเปิดภายหลังแม้เพดานว่าง (ตรงเจตนา "เข้าที่ปิดแท่งเท่านั้น")
- **Executor entry:** เข้าที่ราคาตลาดหลังปิดแท่ง (≤900 วิ) — slippage ไม่ถูกจำลองใน ref model; คาดว่า real−ref ≈ spread+slip ≈ 0.01–0.02R ต่อไม้ที่ 1R ≈ 55–80 จุด แต่ spike ช่วงข่าว/เปิดตลาดอาจกว้างกว่ามาก (เกณฑ์เฟส 2: real−ref > 0.08R → ผลหลังต้นทุนจริง ≈ 0)
- **Failsafe 26 แท่ง** นับจาก `iBarShift(H1, เวลาเปิดไม้)` บนกราฟของ terminal ตัวที่ 2 — พึ่งประวัติ H1 ของ terminal นั้นไม่มีช่องว่าง · ไม้ที่ watcher ปิดตามกฎ 24 แท่งอยู่ก่อนแล้ว (failsafe เป็นตาข่ายสุดท้ายเท่านั้น)
- **ช่องทางความขัดแย้งสองระบบ:** EA ทำตามไฟล์คำสั่ง (watcher) แต่ถ้าผล watcher *เปลี่ยนย้อนหลัง* (เคยเกิด: ประวัติข่าวหาย → #11 ย้อนกลับเป็น OPEN) EA ที่ปิดไปแล้ว (สถานะ DONE) จะไม่เปิดใหม่ — ดี — แต่ทางกลับกัน ถ้า watcher "เปลี่ยนใจ" ปิดไม้ที่ค้างด้วยเหตุผลใหม่ EA จะปิดตาม โดยไม่มีการยืนยัน ตรวจ `exit_reason` ทุกครั้งใน forward log
- **ไม่มี spread/cost guard ใน EA** (cost_r เป็นแค่ label ใน Telegram) · ไม่มี time-of-day filter (ถูกต้องตามสเปก — ตัวกรองชั่วโมงถูกถอน)
- **WEAK ไม่บล็อก:** 4 จาก 8 ไม้ BUY ที่แพ้/ผ่านประตูมี ① gap < 1×ATR หรือ ② WEAK/เสมอ — ตามสเปก (WEAK = สังเกตการณ์) แต่ forward n=8 ชี้ว่าควรทดสอบ "ไม้ที่ผ่านประตูแบบอ่อนมาก" เป็นสมมติฐานใหม่ที่ล็อกล่วงหน้า (ห้ามเพิ่มเป็นกฎจาก n นี้)

---

## 11. ช่องว่างสเปกที่ **รอ Tum ตัดสิน** (EA ต้องไม่ตัดสินเอง)

| # | เรื่อง | ทางเลือก (เสนอ) | ผมเสนอ |
|---|---|---|---|
| 1 | ถือข้ามสุดสัปดาห์ | (ก) ปล่อยตามสเปก (ข) ปิดก่อนตลาดปิดศุกร์ | (ก) ถ้าต้องการข้อมูลสะอาด — แต่บันทึกแท็ก "ข้ามสุดสัปดาห์" ทุกไม้เพื่อแยกวิเคราะห์ภายหลัง; ถ้าจะเปลี่ยน ต้องเป็นสมมติฐานล็อกใหม่ |
| 2 | ทริกเกอร์ที่ปิดตรงเส้นตาย ⑨ | (ก) เข้าได้ (ข) ห้ามเข้าเมื่อ close ≤ deadline+ε | (ข) — ถือผ่านข่าวทันทีหลังเข้าขัดเจตนา ⑨; แต่ต้องทดสอบผลต่อ n |
| 3 | เพดาน 2/ทิศ ของ EA vs การนับสัญญาณ | นับ "พร้อมกัน" (ปัจจุบัน) vs รายวัน/สัปดาห์ | คงของปัจจุบัน (D3 นับพร้อมกัน) แต่บันทึก CAP_SKIPPED เป็นตัวเทียบเสมอ |
| 4 | นิยาม "แตะ" ขั้นต่ำ | ปัจจุบัน = แตะกี่จุดก็นับ | ล็อกสเปกตามเดิมระหว่าง probation; เก็บ penetration depth เป็นฟิลด์เพื่อวิเคราะห์ |
| 5 | UoM / ข่าวนอกรายการ | เข้าเกณฑ์ (ก)+(ข) หรือไม่ | บันทึกต่อ ห้ามตัดสินหน้างาน |
| 6 | WEAK ② (gap<3) / ① gap<1×ATR | บล็อก / ลดไซซ์ / ไม่ทำอะไร | ไม่ทำอะไรใน EA — เก็บฟิลด์ให้ครบ (gap_atr, di_gap) แล้วทดสอบนอกตัวอย่าง |
| 7 | วาง v5.9.1/v5.9.2 ในช่อง instruction | — | ต้องทำ (instruction ปัจจุบันยังมีนิยามทริกเกอร์เก่าใน R19 และ ④ 2/3+1/3) |
| 8 | ยืนยัน `watcher_version` ที่มา | — | ต้องทำก่อนเชื่อ forward log |
| 9 | ออกจาก probation | ต้องมีสมมติฐานใหม่ล็อกไว้ก่อน + ผ่าน (ก)(ข) บนข้อมูลที่ไม่เคยใช้ (FX 2010–13 หลังแก้ pipeline หรือ forward) | อย่าใช้ forward n เล็กเป็นเกณฑ์ผ่าน |

---

## 12. ข้อเสนอสำหรับการพัฒนา EA (พร้อมเห็นด้วย/ไม่เห็นด้วย)

### 12.1 เลือกสถาปัตยกรรม
| ทาง | ข้อดี | ข้อเสีย | ความเห็น |
|---|---|---|---|
| **A. Python = สัญญาณ, EA บาง** (ปัจจุบัน) | นิยามเดียว (single source) · log/Telegram/dataset ครบ · แก้ง่ายผ่าน PR | พึ่ง Dell + watcher + ไฟล์ + Drive (ไฟดับ 20 ต.ค., ไม่มี auto-logon) · ⑨ พึ่ง watcher อย่างเดียว · สองเทอร์มินัล | เหมาะกับ **forward harness** — คงไว้ระหว่าง probation |
| **B. MQL5 ล้วน (Engine → live)** | ไม่มีจุดล้มเหลวจากไฟล์/Python · ทดสอบใน Tester ได้ | ต้องดูแลนิยามซ้ำ 2 ที่ (Python + MQL) · ⑨ ต้องมีไฟล์ข่าว/ปฏิทินในตัว · log/alert ต้องเขียนเอง | ใช้ **เฉพาะ Tester/parity** ตอนนี้; ย้ายขึ้นเป็นตัวจริงเมื่อมีสมมติฐานที่ผ่านเกณฑ์เท่านั้น |
| **C. ไฮบริด**: EA คำนวณเองแต่ตรวจผลกับ Python ทุกไม้ | ลด single point of failure | ซับซ้อนสุด | เก็บเป็นเฟสท้ายถ้าผ่าน parity 100% |

### 12.2 แผนเฟส (ยึด EA-DEV-HANDOFF ฉบับ 3 + เกณฑ์ที่ล็อกล่วงหน้า)
0. **เตรียม:** clone repo ล่าสุด (ไม่ใช่สำเนา project) · เช็ก PR #31 สถานะจริง/merge/conflict · ยืนยัน `watcher_version` · วาง v5.9.2 (หัวข้อ 11)
1. **Build:** compile Executor + Engine บน MT5 ตัวที่ 2 (portable, hedging) · ผ่านเมื่อ 0 error (ยังไม่เคย compile — อาจมี warning/พฤติกรรมต่างจากที่คิด)
2. **Strategy Tester** (ความถูกต้อง+ต้นทุน — **ไม่ใช่หา edge**): GOLDmicro H1 · Every tick based on real ticks · hedging · `InpLots` 0.01 · 2023-01-01→ล่าสุด · `InpNewsFile` ว่าง (ผลจึงไม่มี ⑨ — ต้องรายงานแยกจากผลมี ⑨; ไฟล์ข่าวย้อนหลังยังไม่มี — repo ห้ามสร้างย้อนหลัง ต้องหาแหล่งที่มีเวลาจริง เช่น FMP economic calendar แล้วระบุแหล่ง)
   - **เกณฑ์ (ล็อกก่อนรัน):** (ก) parity: `entry_diff = sl_diff = kind_diff = 0` ยกเว้น R19 ที่รู้แล้ว · `exit_reason_diff ≤ 1%` ของไม้ปิด → ไม่ผ่านแก้โค้ด ห้ามไปเฟส 3 (ข) ต้นทุน: รายงาน real−ref เฉลี่ยต่อไม้ (R) · ถ้า > 0.08R → เขียนชัดว่า "ผลหลังต้นทุนจริง ≈ 0" · ผล R เฉลี่ยของ Tester **ไม่ใช่หลักฐาน edge** (2023+ อยู่ใน in-sample)
   - ⚠️ ก่อนรัน: แก้ R19 ใน Engine/mirror ให้ตรวจช่องว่างเวลา (10.B) และจัดการ Saturday D1 (F-d)
3. **เดโม:** deploy watcher (main หลัง merge) · `orders_enabled=true` · Executor บัญชี **เดโม** hedging · `InpLots` 0.01 · ตรวจ log เริ่มต้น `started … max/dir 2 … failsafe 26 bars … records 0` · ทดสอบ failsafe (ตั้ง `InpFailsafeBars=2` บนบัญชีอื่น/magic อื่น ให้เห็น `CLOSE failsafe_2_bars` 1 ครั้ง แล้วคืน 26)
   - **ผ่านเมื่อ:** ≥5 วันทำการ · ≥3 PASS ครบวงจร OPEN→CLOSE · ทุก PASS มี event ใน fills (OPEN/MISSED_LATE/REJECTED/SKIPPED_CAP) · 0 ไม้ไม่มีคำอธิบาย · slippage ถูกบันทึกทุกไม้
4. **บัญชีจริง 0.01** (D4) — ต้องผ่านเฟส 3 · แท็กแหล่งทุกไม้ (EA/มือ) · lot คงที่

### 12.3 ข้อเสนอเพิ่มเติม (ผม)
- **ล็อกเกณฑ์ออกก่อนแตะข้อมูลใหม่** (pre-registration) ตามวินัย v5.9 — โดยเฉพาะข้อ 11 #2, #6 ซึ่งมีโอกาสเสียของการ "แก้หลังเห็นผล" สูง
- **Dataset schema สำหรับพัฒนา indicator/EA ต่อ** (ตามจุดประสงค์ 11 พ.ย.): ต่อไม้ — ทุกฟิลด์ของ watcher + `_raw` ผล (ไม่มีกฎข่าว) + `gap_atr` ①, `di_gap` ②, conv (บริบท), spread/slip จริง, ชั่วโมงเข้า, โซน (ความกว้าง, อายุ, penetration), แท็กข้ามสุดสัปดาห์/ใกล้ข่าว, `merged_zones`, EA fill vs ref · **log ทั้งไม้ที่ไม่เข้า (MISSED_LATE/SKIPPED_CAP/MARKET_CLOSED/BLOCKED)**
- **ทดสอบ look-ahead คู่ทุกครั้ง** (shift 0 เทียบ shift 1) และรายงานต้นทุน ×1 ×2 (R17)
- **ความเสี่ยงพอร์ต:** ถ้าอนาคตเพิ่ม GBPUSD/คู่ USD พร้อมทอง → bet เดียวบน DXY (คิว #4 correlation ยังค้าง · maxDD ที่คำนวณแยกสินทรัพย์อาจต่ำกว่าจริง 3–4 เท่า) — **ห้ามขยายหลายสินทรัพย์/ไซซ์ก่อนปิดคิว #4**
- **พารามิเตอร์ล็อกจากทอง** (0.30 ATR, 1.5 ATR H4, 24 แท่ง) **ไม่ถูก tune สำหรับ GBPUSD** — ถ้าไปต่อ ต้อง re-tune แยกด้วยกฎ "ห้ามจูนรายสินทรัพย์หลังเห็นผล"
- **ทดสอบกับ "hold ข้ามสุดสัปดาห์" แยก** ใน forward dataset เพื่อตอบข้อ 11 #1 ด้วยข้อมูล ไม่ใช่ความรู้สึก
- **อย่ารวมผล EA กับไม้มือ** ถ้าสเปกต่างกัน (ตอนนี้ตรงกันหลัง D1 แต่ยังต้องแท็ก)

---

## 13. วินัยกระบวนการ (บทเรียนที่ทำให้เกิดกฎ — EA dev ต้องยึด)

- **ห้ามทำ PRE-FLIGHT / DATA_AS_OF / แผนเทรดรายวันในแชท EA dev** (กฎ instruction v5.9 ใช้กับการวิเคราะห์ทองเท่านั้น; แชท EA แยกต่างหาก)
- **แชท EA ไม่แก้กฎเทรด** — ถ้าโค้ดขัดกฎ ให้บันทึกเป็นเรื่องรอ Tum
- **ไม่เปลี่ยนกฎในวันที่กฎนั้นกำลังบล็อกไม้อยู่** · **ไม่ตัดสินเรื่องข่าวหน้างาน** (บันทึกไว้แก้ที่สเปก)
- **Python บนข้อมูลดิบ = ตัวตัดสิน** (ไม่ใช่ความมั่นใจของโมเดล) · ตัวเลขทุกตัวที่รายงานเป็นผลระบบต้องมาจากการรันโค้ด · ค่าทุกตัวต้องมีตราแหล่ง `[แท่ง/เวลา]` (R13.1) · ใช้ `export_time_thailand` ไม่ใช่นาฬิกาเครื่อง
- **ข้อมูลขาดหายอันตรายกว่าข้อมูลผิด (R12):** ห้ามเขียน "ไม่มีทริกเกอร์" เมื่อข้อมูลมีช่องว่าง · เขียน "ยืนยันช่วง HH:MM–HH:MM ไม่ได้" · แยก 3 ประเภท: ข้อเท็จจริง / ช่องว่าง / การอนุมาน
- **เอกสารยาว > ~20K ตัวอักษรทำให้พลาดกฎ** → แยกกฎ/สถานะ · "กฎชนิด A" (ต้องทำ ณ จังหวะหนึ่ง) ควรอยู่ในข้อมูล/โค้ด ไม่ใช่ในเอกสาร
- **การใช้ AI สองตัวคู่ขนานเสี่ยง cherry-pick** — ตัวหลักไว้ลงมือ, ตัวที่สองใช้ 2 จุดเท่านั้น (ก่อนล็อกวิจัยเป็นสเปก, ตรวจสมมติฐานสิ้นเดือน)
- **Tum ให้ ChatGPT/Codex ลงโค้ด pipeline** แล้วให้ Claude เขียน brief/ตรวจผล · Claude push branch + เปิด PR ได้ · ตัว merge = Tum · ข้อความ commit/PR ต้องมีบรรทัด attribution ตามที่ repo กำหนด
- **บทเรียนที่เกิดจริง (ห้ามซ้ำ):** ใช้ ATR ของแท่งยังไม่ปิด · นิยามทริกเกอร์ไม่ตรงกันระหว่างเอกสาร/สคริปต์ (31 ต.ค.–2 พ.ย.) · คัดแท่งด้วยมือแทนอ่าน `signal_watch.json` · นาฬิกา container ผิด 1 วัน · conv ใช้ W1 ที่ยังไม่ปิด · ตั้งขอบเขต walk-forward ใหม่แล้วเทียบกับของเก่า · กรอง `is_stub` เหมือนกันทุก TF

---

## 14. ดัชนีไฟล์ใน Project (50 เอกสาร + 3 PDF)

**สเปก/กฎ:** `GOLD-ANALYST-MASTER-INSTRUCTION-v5_7.md` (กฎ) · `claude/GOLD-ANALYST-v5_9-AMENDMENT.md` · `…v5_9_1-AMENDMENT.md` · `…v5_9_2-AMENDMENT.md` · `claude/GOLD-STATE-LOG-2026-09-28.md` (คิววิจัย+ภาคผนวกความผิดพลาด)
**EA/โค้ด:** `claude/EA-DEV-HANDOFF-2026-10-21.md` (ฉบับ 3, 22 ต.ค.) · `claude/ea-dev/{SIGNAL_WATCHER.md, signal_watcher.py, signal_parity.py, GoldSignalExecutor.mq5, GoldSignalEngine.mq5}` · `claude/WATCHER-FIX-BRIEF-2026-11-11.md` · `GoldCockpit_v1_1.mq5` (ล้าสมัย) · `claude/XM-LEVERAGE-NOTICE-2026-12-04.md`
**วิจัย (ก.ย.):** `claude/REPLICATION-conv-gate-2026-09-24.md` · `claude/bt-conv-replication-2026-09-24.py` · `claude/LOOKAHEAD-TEST-2026-09-28.md` + `bt-lookahead-2026-09-28.py` `bt-lookahead-hour-…py` `bt-lookahead-an-…py` · `claude/MULTI-ASSET-PLAN-2026-09-28.md` · `…-ADDENDUM-2026-09-29.md` · `…-DATA-QA-…md` · `…-DATA-AUDIT-…md` · `…-RESULTS-…md` · `…-RERUN-2026-09-28-v2.md` · `claude/ma-bt-2026-09-28.py` (**โมดูลอ้างอิงนิยามสัญญาณ**) `ma-an-…py` `ma-qa-…py` `ma-audit-…py` · `claude/DXY-GOLD-RELATION-2026-09-28.md` + `dxy-gold-…py`
**Forward/handoff รายสัปดาห์:** FORWARD-LOG-PROBATION 2026-10-19, 10-26, 11-02, 11-09, 11-16, 11-23, 11-30, 12-07, **12-14** · WEEK-HANDOFF 2026-10-19, 10-26, 11-02, 11-09, 11-16, 11-23, 11-30, 12-07, **12-14** (project knowledge ใกล้เต็ม — handoff ระบุว่าควรย้ายไฟล์เก่าไป Drive)
**PDF:** The Supply and Demand Strategy To Trader Forex 60 · Smart Money Tracking Using Volume Price Analysis 65 · Smart Money Concept Volume Analysis 53

---

## 15. ภาคผนวก — ค่าอ้างอิงสำหรับตรวจ implementation (เฉพาะที่ยืนยันจากเอกสารที่อ่านจริง)

- D1 2026-09-02 (09:12 ไทย): +DI 13.69 / −DI 34.03 / ADX 37.62 / ATR14 104.56 (ค่าตรวจสูตรของ exporter — project description)
- ไม้ตัวอย่างสำหรับ parity (FORWARD-LOG 7–11 ธ.ค.): `S-20261211T1500-BUY` entry 3719.61 · SL 3641.25 · 1R 78.36 (ATR H4 52.24 [H4 09:00 broker]) · ออก time ครบ 24 แท่ง · R −0.47 (WEEK-HANDOFF 14 ธ.ค./log 15 ธ.ค.) · `S-20261211T1800-BUY` entry 3720.50 · SL 3640.18 · 1R 80.32 (ATR H4 53.55) · R −0.72 · `S-20261210T0200-BUY` entry 3815.65 · SL 3757.62 · 1R 58.03 · sl ที่ 3757.62 = −1.00R · `S-20261204T2000-BUY` entry 3766.92 · SL 3691.64 · 1R 75.28 · ออก time 3768.76 = +0.02R
- ไม้ตัวอย่างข่าว/เพดาน (WATCHER-FIX-BRIEF + log 9–13 พ.ย.): B27 `S-20261106T0700-SELL` entry 4041.61 SL 4104.97 → exit=news **−0.32R** · B28 `S-20261106T1100-SELL` entry 4072.48 → exit=news **+0.16R** · `S-20261109T1800-BUY` = **CAP_SKIPPED** (ตัวเทียบ −0.55R news ก่อน CPI) · B31 `S-20261110T1500-SELL` = time +0.66R (ต้องไม่ออกก่อน Logan) · B32 `S-20261111T0700-SELL` +1.75R (กรณีนิยามทริกเกอร์แท่งเดียว) · PR #48 ต้อง replay ให้ตรงตารางนี้
- ค่าที่ต้องไม่ใช้เป็นข้อมูลทดสอบ: ตัวเลขใน log ที่เป็น "R ตามที่ watcher เก่าออก" (#11 +0.04, #13 −0.03, #14 +0.23) — ผิดเพราะบั๊กข่าว; ใช้ "R สเปก"
- ตัวอย่างข่าวที่เป็น ⑨ ช่วง พ.ย.–ธ.ค. (เวลาไทย): CPI 10 พ.ย. · PPI 13 พ.ย. 20:30 · PCE 24 พ.ย. (ปิด 20:00) · ISM Mfg+JOLTS 1 ธ.ค. 22:00 (ปิดก่อน 21:30) · ADP 2 ธ.ค. 20:15 (ปิดก่อน 19:45) · Challenger 3 ธ.ค. 17:30 · ISM Services 3 ธ.ค. 22:00 · NFP 4 ธ.ค. 20:30 (ปิดก่อน 20:00) · FOMC 10 ธ.ค. 02:00 · CPI 10 ธ.ค. 20:30
- ⚠️ ฉบับนี้ **ไม่มี** ตัวเลขทดสอบ indicator รายแท่งอื่น (ผมเอาออกเพราะยืนยันกับไฟล์ต้นทางไม่ได้) — ให้ใช้ `ma-bt-2026-09-28.py` + CSV เป็นตัวตัดสิน
