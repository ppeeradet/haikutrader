# HaikuTrader v0.10 (DEMO เท่านั้น)

Claude Haiku ตัดสิน BUY / SELL / HOLD / CLOSE เมื่อปิดแท่ง · EA คุมความเสี่ยงและส่งคำสั่ง · ใช้ลิมิต Pro ผ่าน `claude -p` ไม่เรียก API แบบเสียเงิน

สถานะ: **ยังไม่ได้ compile และยังไม่ได้ลองกับ claude CLI จริง** · backtest ใน Strategy Tester ไม่ได้ (คำตอบมาจากภายนอก) ต้องวัดด้วย forward demo

## ติดตั้งบน Dell
1. **ใช้ MT5 ที่ล็อกอินบัญชี demo** ห้ามสลับบัญชีของ MT5 ตัวที่ GoldConnector อ่านอยู่ (ถ้าไม่มี demo แยก ให้ติดตั้ง MT5 อีกชุด) · ตั้งทุน demo 100 USD แบบ micro
2. วาง `ea/HaikuTrader_EA_v0_10.mq5` ใน `MQL5\Experts\` แล้วกด F7 (ต้อง 0 error)
3. ติดตั้ง Claude Code แบบ native (`claude.exe`) รัน `claude` หนึ่งครั้ง ล็อกอินด้วยบัญชี Pro
4. ต้องมี Python 3.9+ · ไฟล์ตัวกลางอยู่ใน `bridge/`
5. ทดสอบ: `cd bridge` แล้ว `python haiku_bridge_v0_10.py --test` ต้องได้คำตอบ JSON และตัวเลข token
6. เปิด `run_bridge.bat` ค้างไว้ → ลาก EA ลงกราฟ GOLDmicro → เปิด Algo Trading

## กฎที่ EA บังคับ (AI แก้ไม่ได้)
| กฎ | ค่าเริ่มต้น |
|---|---|
| บัญชี | demo เท่านั้น (ไม่มี input ให้ปิด) |
| Lot | fixed 0.10 (เลือก Risk % ได้) |
| SL | ฝั่งเซิร์ฟเวอร์ 0.5–2.0 × ATR14 ล็อกตอนเข้า · BE+ เมื่อกำไร 1 ATR |
| เสี่ยงต่อไม้ | ≤ min(1.50 USD, 1.5% equity) เกินให้ข้าม ไม่บีบ SL |
| หยุด | วัน −3 USD · สัปดาห์ −7 USD · equity < 75 USD หยุดถาวร |
| ข่าวแรง | ไม่เปิด และปิดไม้ ตั้งแต่ 30 นาทีก่อน (ไม่เปิดต่อถึง 15 นาทีหลัง) |
| ศุกร์ | ไม่เปิดหลัง 20:00 ปิดไม้ 22:00 (เวลาเซิร์ฟเวอร์) |
| AI ตอบช้า / error | ไม่เปิดไม้ (เกิน 180 วินาที) |

ตัวเลขเกือบทั้งหมดอิง SPEC-002 · BE+, ช่วง SL, spread 20% และเวลาศุกร์ เป็นค่าเริ่มต้นที่ยังไม่ได้ทดสอบ

## โควตา Pro
M15 ≈ สูงสุด 96 ครั้ง/วัน · bridge จำกัด 100 ครั้ง/วัน (`--daily-cap`) และพัก 30 นาทีเมื่อชนลิมิต · โควตาเป็นก้อนเดียวกับการใช้ Claude ปกติ
ดู token จริงใน `bridge_usage.csv` หลังวันแรก ถ้ากินมากให้เปลี่ยนเป็น M30

## ไฟล์ผลลัพธ์ (`%APPDATA%\MetaQuotes\Terminal\Common\Files\HaikuTrader\`)
`<symbol>_decisions.csv` ทุกคำตัดสิน + ผลที่ EA ทำ · `bridge_usage.csv` token และเวลาตอบ

สำรอง log ขึ้น Drive: เพิ่ม `--backup-dir "<โฟลเดอร์ 04_Demo-Logs ที่ sync ในเครื่อง>"` ต่อท้ายคำสั่งใน `run_bridge.bat`

## เกณฑ์ประเมิน (เสนอ)
ดูรายสัปดาห์ ตัดสินเมื่อครบ ≥ 100 ไม้ปิด: expectancy หลังต้นทุน > 0, max drawdown ≤ 25 USD, ดีกว่าการสุ่มทิศที่จังหวะเดียวกัน
ระหว่างเก็บผลห้ามแก้ prompt หรือค่า input ถ้าแก้ให้นับใหม่เป็นเวอร์ชันใหม่

## โครงสร้าง
| repo | Google Drive `HaikuTrader/` | เนื้อหา |
|---|---|---|
| `ea/` | `01_EA` | EA |
| `bridge/` | `02_Bridge` | ตัวกลางและไฟล์รัน |
| `docs/` | `03_Docs` | เอกสาร |
| `results/` | `04_Demo-Logs` | log และผล demo รายสัปดาห์ |
