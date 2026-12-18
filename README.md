# HaikuTrader (EA v0.16 + bridge v0.16, DEMO เท่านั้น)

Claude Haiku ตัดสิน BUY / SELL / HOLD / CLOSE เมื่อปิดแท่ง · EA คุมความเสี่ยงและส่งคำสั่ง · ใช้ลิมิต Pro ผ่าน `claude -p` ไม่เรียก API แบบเสียเงิน

สถานะ: **ยังไม่ได้ compile และยังไม่ได้ลองกับ claude CLI จริง** · backtest ใน Strategy Tester ไม่ได้ (คำตอบมาจากภายนอก) ต้องวัดด้วย forward demo

## ติดตั้งบน Dell
1. **ใช้ MT5 ที่ล็อกอินบัญชี demo** ห้ามสลับบัญชีของ MT5 ตัวที่ GoldConnector อ่านอยู่ (ถ้าไม่มี demo แยก ให้ติดตั้ง MT5 อีกชุด) · ตั้งทุน demo 100 USD แบบ micro
2. วาง `ea/HaikuTrader_EA_v0_16.mq5` ใน `MQL5\Experts\` แล้วกด F7 (ต้อง 0 error)
3. ติดตั้ง Claude Code แบบ native (`claude.exe`) รัน `claude` หนึ่งครั้ง ล็อกอินด้วยบัญชี Pro
4. ต้องมี Python 3.9+ · ไฟล์ตัวกลางอยู่ใน `bridge/`
5. ทดสอบ: `cd bridge` แล้ว `python haiku_bridge_v0_16.py --test` ต้องได้คำตอบ JSON, ตัวเลข token, model_id และ prompt_version
6. เปิด `2_start_bridge.bat` ค้างไว้ → ลาก EA ลงกราฟ GOLDmicro → เปิด Algo Trading

## กฎที่ EA บังคับ (AI แก้ไม่ได้) — ค่าเริ่มต้น v0.13
| กฎ | ค่าเริ่มต้น |
|---|---|
| บัญชี | demo เท่านั้น (ไม่มี input ให้ปิด) |
| Lot | Risk % = 1% ของ equity ต่อไม้ (ทบต้น) · เลือก fixed ได้ |
| SL | ฝั่งเซิร์ฟเวอร์ 0.5–2.0 × ATR14 ล็อกตอนเข้า · BE+ เมื่อกำไรถึงระยะ SL (1R) · TP ต้อง ≥ 1.5 เท่าของ SL (หรือไม่ตั้ง) |
| เสี่ยงต่อไม้ | ≤ 1.5% equity (เพดาน USD เลือกเปิดได้) เกินให้ข้าม ไม่บีบ SL |
| หยุด | วัน −3% · สัปดาห์ −7% ของยอดต้นงวด · drawdown 25% จากจุดสูงสุดของ equity = หยุดถาวร |
| ข่าวแรง | ไม่เปิด และปิดไม้ ตั้งแต่ 30 นาทีก่อน (ไม่เปิดต่อถึง 15 นาทีหลัง) |
| รายวัน | ไม่เปิด 23:00–01:30 · ปิดไม้ 23:40 (เวลาเซิร์ฟเวอร์) |
| วันปิดก่อนเวลา | input `Early-close dates` (ค่าเริ่มต้น 24/12 และ 31/12/2026 ปิด 20:00 เวลาเซิร์ฟเวอร์): ไม่เปิดไม้ 90 นาทีก่อน · ปิดไม้ 20 นาทีก่อน · ต้องอัปเดตวันที่เองตามประกาศ XM |
| ศุกร์ | ไม่เปิดหลัง 20:00 ปิดไม้ 22:00 |
| AI ตอบช้า / error | ไม่เปิดไม้ (เกิน 180 วินาที) |

ตัวเลขเกือบทั้งหมดอิง SPEC-002 · BE+, ช่วง SL, spread 20% และเวลาศุกร์ เป็นค่าเริ่มต้นที่ยังไม่ได้ทดสอบ

## โควตา Pro
M15 ≈ สูงสุด 96 ครั้ง/วัน · bridge จำกัด 100 ครั้ง/วัน (`--daily-cap`) และพัก 30 นาทีเมื่อชนลิมิต · โควตาเป็นก้อนเดียวกับการใช้ Claude ปกติ
ดู token จริงใน `bridge_usage.csv` หลังวันแรก ถ้ากินมากให้เปลี่ยนเป็น M30

## ไฟล์ผลลัพธ์ (`%APPDATA%\MetaQuotes\Terminal\Common\Files\HaikuTrader\`)
- `<symbol>_decisions_v2.csv` ทุกคำตัดสิน + ผลที่ EA ทำ + spread + ATR (v0.16; ไฟล์เดิม `_decisions.csv` = v0.15 ลงไป)
- `<symbol>_trades_v2.csv` ไม้ที่ปิด: เวลา, ราคา, กำไร, R, เหตุที่ปิด, ATR ตอนเข้า, ระยะ SL, spread ตอนเข้า/ออก, MFE/MAE หน่วย R (ไปได้ไกลสุดทางกำไร/ขาดทุน), ย้าย BE แล้วหรือยัง
- `<symbol>_states.jsonl` ข้อมูลทั้งหมดที่โมเดลเห็นทุกครั้ง (ราว 0.4 MB/วัน) ใช้วิเคราะห์และทดสอบโมเดล/prompt อื่นย้อนหลังได้
- `sonnet_shadow.csv`, `bridge_usage.csv` · `bridge_usage.csv` token และเวลาตอบ (รูปแบบเดิม ใช้กับ token_report)
- `bridge_calls_v2.csv` (bridge v0.16) ทุกการเรียกโมเดล: call_id (= id ใน `_decisions_v2.csv`), role decide/shadow, bridge_version, prompt_version (sha1 8 ตัวของ system prompt + schema), model_id ที่ CLI รายงานจริง, เวลา state/ส่ง/ได้คำตอบ, latency, parse_ok + error, retry_count, token

## วิเคราะห์ผล
`python tools/analyze_trades_v1.py` (อ่าน log อย่างเดียว) → `results/report_YYYYMMDD.md` + `results/trades_YYYYMMDD.csv` · R, MFE/MAE, เวลาถือ, latency, Sonnet เห็นด้วยไหม, แยกตาม session/ทิศ/prompt_version · เตือนถ้าไม้ < 30

สำรอง log ขึ้น Drive: เพิ่ม `--backup-dir "<โฟลเดอร์ 04_Demo-Logs ที่ sync ในเครื่อง>"` ต่อท้ายคำสั่งใน `run_bridge.bat`

## Sonnet shadow (bridge v0.14)
ทุกครั้งที่ Haiku เปิดไม้ ตัวกลางถาม Claude Sonnet 5.5 แยกอิสระ (เห็นข้อเสนอของ Haiku) แล้วบันทึกลง `sonnet_shadow.csv` เท่านั้น **ไม่มีผลต่อการเทรด** · ถาม Sonnet หลังเขียนคำตัดสินแล้ว จึงไม่ทำให้เข้าไม้ช้า · Sonnet error/ชนลิมิต ไม่ทำให้ Haiku หยุด
ใช้เทียบผลไม้ที่ Sonnet เห็นด้วย vs คัดค้าน (จับคู่กับ `_trades.csv` ด้วยเวลาเปิดไม้) เมื่อครบ 50–100 ไม้

## เทียบโควตา Pro กับ API
ดับเบิลคลิก `token_report.bat`: สรุป token รายวัน และราคาถ้าใช้ API แบบจ่ายเงิน (Haiku 5.5: input 0.10, cache write 1 ชม. 0.20, cache read 0.01, output 0.50 USD ต่อล้าน token) → `token_report.csv` ข้าง log
ดูคู่กับ claude.ai > Settings > Usage ว่า EA กินโควตา Pro กี่ % ต่อวัน

## เกณฑ์ประเมิน (เสนอ)
จำลองบน M15 ทองจริง (2025–ส.ค. 2026) ด้วยการสุ่มทิศ SL 1 ATR, BE+ ที่ 1 ATR, ถือไม่เกิน 4 ชม.: กำไรเฉลี่ย ≈ 0, SD ≈ 1.2 USD/ไม้
- AI ที่ไม่มีฝีมือ ผลรวม 100 ไม้อยู่ในช่วง −19 ถึง +21 USD (90%) และมีโอกาส 19% ที่จะได้ ≥ +10 USD → กำไรช่วงแรกพิสูจน์ไม่ได้
- โอกาสชน kill switch (75 USD) ภายใน 200 ไม้ ≈ 12% แม้ไม่มีฝีมือ (ยังไม่นับกฎหยุดรายวัน/สัปดาห์)
ดูรายสัปดาห์ ตัดสินเมื่อครบ ≥ 100 ไม้ปิด: expectancy หลังต้นทุน > 0, max drawdown ≤ 25 USD, ดีกว่าการสุ่มทิศที่จังหวะเดียวกัน
ระหว่างเก็บผลห้ามแก้ prompt หรือค่า input ถ้าแก้ให้นับใหม่เป็นเวอร์ชันใหม่

## เปิดเองหลัง Windows เริ่มทำงาน
`startup/HaikuTrader_autostart.bat` วางในโฟลเดอร์ Startup: เปิด MT5 demo แล้วรอ 60 วินาทีจึงเปิด bridge (bridge v0.12 กันการเปิดซ้อน) · MT5 ต้องติ๊ก Save password และปุ่ม Algo Trading ต้องเปิดค้างไว้ก่อนปิดโปรแกรม

## โครงสร้าง
| repo | Google Drive `HaikuTrader/` | เนื้อหา |
|---|---|---|
| `ea/` | `01_EA` | EA |
| `bridge/` | `02_Bridge` | ตัวกลางและไฟล์รัน |
| `docs/` | `03_Docs` | เอกสาร |
| `results/` | `04_Demo-Logs` | log และผล demo รายสัปดาห์ |
