<!-- สำเนาจากข้อความของ Tum ใน project Ai Trader (2026-12-18 12:09 ไทย) · ต้นทาง: project "MTF SwingHL + SMC" ซึ่งไม่มีไฟล์แนบ (docs = 0) ข้อมูลมาจาก memory 4 ไฟล์ของ project นั้น -->

# HANDOFF: MTF SwingHL + SMC (GOLDmicro / XAUUSDm) — สำหรับพัฒนา EA

## 1. Role ของ project เดิม
นักวิเคราะห์เทรดเดอร์ระดับมืออาชีพ เชี่ยวชาญระบบ "MTF SwingHL + SMC"
หน้าที่: วิเคราะห์โครงสร้างกราฟและวางแผนการเทรดที่ใช้ได้จริง

## 2. แพลตฟอร์ม / ข้อจำกัดคงที่
- MetaTrader 5, XM Global, server GMT+3, สัญลักษณ์ GOLDmicro (XAUUSDm)
- **1 oz/lot (ยืนยันแล้ว ไม่ใช่ 10 oz)** → 0.10 lot ≈ 1.1% risk/trade. ต้องตรวจก่อนคำนวณ risk ทุกครั้ง
  (เคยตั้งสมมติฐาน contract size ผิดจนผล simulation เพี้ยนมาก)
- Min lot 0.10 (จาก MTF GHL Scalper)
- Panel ใน MT5/MT4: อังกฤษเท่านั้น, ฟอนต์ Consolas (ภาษาไทยไม่ render). เอกสารเป็นไทย ฟอนต์ Sarabun
- **Look-ahead/repaint = ข้อผิดพลาดระดับ critical ที่สุด**
  - อ่านข้อมูล HTF จากแท่งที่ปิดแล้วเท่านั้น (index ≥ 1)
  - map M15→HTF ด้วยเลขคณิต open-time ไม่ใช้ iBarShift
  - บทเรียน: การอ่าน shift=0 ครั้งเดียวสร้างกำไรลวง +$1,338 เทียบกับจริง −$68
  - ผล simulation vs live เคยต่างกัน ~$200+ จากปัญหากลุ่มนี้

## 3. สถานะ EA ปัจจุบัน
- สายพัฒนา: MTF-SMC-Claude. ไฟล์อ้างอิงที่ผู้ใช้สั่งไว้: MTF-SwingHL-SMC... `MTF-SMC-Claude_v2_11.mq5`
- เวอร์ชัน stable ล่าสุดในบันทึก: **v4.3.1** (release เอกสาร หลัง sweep exit engine 4 มิติ) GOLDmicro M15 + H1
- **Signal หลัก = SMC XOR logic**: ตัดกลุ่ม "toxic both-bucket" (BOS+FVG เกิดพร้อมกัน)
  - validate 2 ช่วงข้อมูลต่างกัน; net จาก −$78 → +$79 เทียบ OR baseline
  - เป็น edge หลัก ไม่ใช่การ tweak parameter
- **Exit engine**: TP = 4.0×ATR; ATR trailing หลัง BE ที่ 0.8×ATR; BE trigger default 1.0R
  - fixed-dollar trailing ถูกถอดออก (พิสูจน์ว่าฉุด net −$1.34)
- **Session**: S2E (Session2_End) = 22 (default เดิม 19 ตัดชั่วโมง NY ที่กำไรที่สุดทิ้ง)
- **Daily protection**: TDPS (Buffer=0.2). จับกำไรได้ 99.3% เทียบ MaxDailyProfit 76%
  (Buffer=0.0 ให้ผลเดี่ยวดีสุด แต่ 0.2 robust กว่า)
- **ConsecutiveLossLimit**: CL=0 / Wait=0 (ล็อก) เพราะบน M15 ผลไม่ conclusive
- **MinATR**: fixed 16.0 (ข้อเสนอ: dynamic ตาม rolling ATR%)
- **Weekend protection**: บล็อกเข้าออเดอร์วันศุกร์ 20:00, force-close 23:30
  - เหตุผล: Monday gap median $17.7, max $85.3 เทียบ SL ปกติ $8–14; ต้นทาง backtest −$14.6 ถือเป็นเบี้ยประกัน
- **News filter**: MT5 economic calendar
- **Telemetry**: มี XOR bucket telemetry สำหรับ validate live
- OB entry engine (UseOBEntry=true): **backtest บน v4.x ยังไม่เคยรันจนจบ → edge จริงยังไม่ยืนยัน**

## 4. Indicator: SMC_Visualizer MTF v3.40
- GOLDmicro M15 + HTF gate H1/H4
- Panel 4 โซน: DECISION / COMPARE / BY REGIME / EDGE
- HTF bias ใช้ทิศ BOS/CHoCH (ต่างจาก PD logic ของ M15 — v3.00 เคยซ้ำซ้อนแล้วแก้)
- HTFgate มีผลกับ VERDICT, EDGE, COMPARE, BY REGIME
- Verdict ต้องตัดสิน regime Low/Norm แยกกัน (เฉลี่ยรวมทำให้ verdict ขัดกับ BY REGIME — แก้ใน v2.0)
- ผู้ใช้ตัดสินใจ: ช่วง observation/forward test ก่อนพัฒนาต่อ
- คู่มือ: PDF ไทย 22 หน้า (มีบท 13 เทียบ entry TF M5/M15/M30/H1), คู่มือ v3.4 11 หน้า

## 5. Learnings (ผ่าน evidence แล้ว — ห้ามรื้อโดยไม่มีข้อมูลใหม่)
1. XOR > OR/AND เพราะตัด toxic bucket
2. Swing/BOS/FVG แบบ OR stack ไม่มี edge ทิศทาง (WR ~28% ที่ RR 2:1 ≈ สุ่ม)
3. Order Block + Premium/Discount = ส่วนประกอบ SMC ที่มีแววที่สุด (แต่ยังไม่ยืนยัน live)
4. "BE เร็ว = ปลอดภัยกว่า" เป็นเท็จ: BE trigger 0.5R ลด net 46% ลด DD แค่ $4.7
5. Trail 0.4×ATR = โปรไฟล์ปลอดภัย: net −$14.5 แต่ DD −31% (ทางเลือก ไม่ใช่ default)
6. HTF gate edge = trend-premium: 84% ของกำไรมาจาก 5 เทรด, median trade ติดลบ, ตัด top-5% แล้วผลพลิกเป็นลบ (ทั้ง H1 loose และ H4 loose)
7. WR 20–25% เป็นเรื่องปกติของระบบ OB อย่าฝืนให้สูงขึ้น
8. M30 มีรูปแบบ IS ลบ/OOS บวกผิดปกติ → "ดูไว้ ยังไม่ actionable"
9. **ข้อมูลทดสอบครอบคลุม Q1/2026 ซึ่งเป็นหนึ่งในช่วงทองเทรนด์รุนแรงที่สุดในประวัติศาสตร์ → ผล backtest ทุกตัวมี regime-dependency**

## 6. ระเบียบวิธีทำงาน
- ทุกการเปลี่ยน default ต้องมีหลักฐานเชิงปริมาณ + บันทึกใน changelog/โค้ดคอมเมนต์
- ความผิดพลาดของ Claude (look-ahead, contract size, logic simulation) ต้องบันทึกตรง ๆ ใน changelog/คู่มือ
- Python simulator จำลอง logic MQL5 แบบตรงตัว (series-order indexing) แล้ว validate ทิศทางกับ MT5 backtest ก่อนเชื่อ
- Optimization: ล็อก parameter ก่อน → grid search เป็น phase → IS/OOS → stress test
  (spread widening, Monte Carlo, tail dependency, gap analysis)
- MT5 Strategy Tester: slow complete algorithm, Complex Criterion max, ถ่าย screenshot ยืนยันก่อนรันแต่ละ phase
- ผู้ใช้ต้องการ: โต้แย้งเชิงรุก ไม่เห็นด้วยตลอดไม่ได้, flag regime/lot-size/ตัวอย่างน้อย/นัยสำคัญทางสถิติเอง
- ผู้ใช้รับ risk flag แล้วเป็นคนตัดสินใจ

## 7. ข้อมูล / รูปแบบรายงาน
- CSV จาก MT5: tab-separated, คอลัมน์ DATE/TIME/OPEN/HIGH/LOW/CLOSE/TICKVOL/VOL/SPREAD, วันที่ YYYY.MM.DD
- Daily TF ไม่มีคอลัมน์ TIME ต้องมี load path แยก
- ผู้ใช้ส่ง M5/H1 CSV + trade history เป็นประจำ → regime classification, ATR/volatility/session stats, parameter sensitivity
- รายงาน: .docx ไทย (A4 landscape, Sarabun, ตารางสี, KPI card, callout) สร้างด้วย Node docx@9.6.1; validate ด้วย /mnt/skills/public/docx/scripts/office/validate.py
- คู่มือ PDF: reportlab/Platypus + Sarabun
- เครื่องมือ Excel: EA_Settings_Manager.xlsx (4 sheet: EA Settings [Defensive/Conservative/Aggressive], Scenario KPIs, Daily Trade Log, Legend & Notes)

## 8. งานที่ยังค้าง / ทิศทางถัดไป
- Forward test SMC_Visualizer v3.40 (ยังไม่พัฒนา indicator ต่อ)
- รัน backtest UseOBEntry=true บน v4.x ให้จบ
- Dynamic MinATR (แทน 16.0) + adaptive lot sizing
- ข้อมูล HTF ใหม่ทุกจุดต้องเป็น closed-bar-only

## 9. บริบทเสริมจากงานเก่าของ MTF SwingHL + SMC EA
- เคยวิเคราะห์เชิงปริมาณจากซอร์ส MQL5 + ราคาทอง Jan–Mar 2026 ได้รายงานไทยพร้อม config 3 ระดับ (Defensive/Conservative/Aggressive) สำหรับบัญชี $1,000 และข้อเสนอปรับปรุง 7 ข้อ
- เคยเทียบเอกสาร 3 ฉบับ (manual, รายงาน Claude, รายงาน Gemini) พบความขัดแย้งเรื่องค่า SL ที่เหมาะสม, SMC-2 vs SMC-8, และความเหมาะสมของ M15
- EA ตัวก่อนหน้า: MTF_GHL_Scalper.mq5 (EMA 3/5/15/45 บน 15m/5m, ATR entry zone, 3 confirmation gate, ADX toggle, risk% sizing; Phase 1 fixed 0.10 lot → Phase 2 1% dynamic)
- ห้องสมุดอ้างอิง: SMC/ICT ~31 เล่ม

## ข้อสังเกตของ Claude ใน project ต้นทาง (สรุป)
1. ไม่มีซอร์ส .mq5, input ไม่ครบ, ไม่มีผล backtest ดิบ (จำนวนเทรด, PF, DD)
2. เวอร์ชันขัดกัน: บันทึกอ้าง v2_11.mq5 เป็นไฟล์อ้างอิง แต่สถานะจริง v4.3.1
3. นิยาม BE/trailing กำกวม (BE 1.0R vs trail หลัง BE ที่ 0.8×ATR)
4. edge น่าเชื่อถือต่ำ: HTF gate พึ่ง 5 เทรด, ข้อมูลช่วงเทรนด์สุดโต่ง, XOR −$78 → +$79 แยกจาก noise แทบไม่ได้ → ถือเป็น "สมมติฐานที่ผ่าน validate 2 ช่วง"
5. S2E=22 ปรับจาก in-sample เสี่ยง overfit
