# คลังความรู้ HaikuTrader (Knowledge Base)

เริ่ม 2026-12-18 · รวมข้อมูลจากงาน HaikuTrader และ project อื่นของ Tum ที่เกี่ยวกับการพัฒนา EA
ใช้คู่กับ `docs/HANDOFF.md` (สถานะระบบปัจจุบัน) — ไฟล์ในโฟลเดอร์นี้คือ "ความรู้ที่สะสม" ไม่ใช่คู่มือติดตั้ง

## ป้ายกำกับความน่าเชื่อถือ (ใช้ทุกไฟล์)
| ป้าย | ความหมาย |
|---|---|
| **[ข้อเท็จจริง]** | ยกจากเอกสาร/โค้ด/log ที่ระบุแหล่ง หรือ Tum พูดเอง |
| **[ช่องว่าง]** | ไม่มีข้อมูล / ยังไม่ยืนยัน — ห้ามเติมเอง |
| **[อนุมาน]** | ความเห็นหรือการคำนวณของ Claude จากข้อเท็จจริง — ตรวจซ้ำก่อนพึ่ง |
| ⚠️ **ขัดแย้ง** | สองแหล่งพูดไม่ตรงกัน — บอกทั้งสองฝั่งและข้อสรุปชั่วคราว |

## แหล่งที่มา (อ้างด้วยรหัสในวงเล็บเหลี่ยม)
| รหัส | เอกสาร | จาก | วันที่ |
|---|---|---|---|
| S1 | `docs/HANDOFF.md` | thread Haiku Trader | 2026-12-18 11:50 (ไทย) |
| S2 | `docs/PROJECT_INSTRUCTIONS.md` | thread Haiku Trader | 2026-12-18 |
| S3 | [`sources/EA-Development-Master-Handoff-2026-12-18.md`](sources/EA-Development-Master-Handoff-2026-12-18.md) | project "EA - indicator Forex" | 2026-12-18 |
| S4 | [`sources/EA-DEV-KNOWLEDGE-PACK-2026-12-18.md`](sources/EA-DEV-KNOWLEDGE-PACK-2026-12-18.md) | project "Forex Asist" | 2026-12-18 |
| S5 | ประวัติแชต thread "Haiku Trader" ใน project Ai Trader | 2026-12-17 → 18 |
| S6 | ไฟล์ใน repo นี้: `ea/HaikuTrader_EA_v0_16.mq5`, `docs/backlog.md`, `docs/decisions.md`, `docs/ea-risk-baseline.md` | 2026-12-18 |
| S7 | [`sources/Scalper-EA-Project-Handoff-2026-12-18.md`](sources/Scalper-EA-Project-Handoff-2026-12-18.md) | project Scalper EA (GoldTrendRider) | 2026-12-18 |
| S8 | [`sources/SMC-EA-Handoff-Reference-2026-12-18.md`](sources/SMC-EA-Handoff-Reference-2026-12-18.md) | project Smart SMC EA | 2026-12-18 |
| S9 | [`sources/MTF-SwingHL-SMC-Handoff-2026-12-18.md`](sources/MTF-SwingHL-SMC-Handoff-2026-12-18.md) | project MTF SwingHL + SMC | 2026-12-18 |
| S10 | [`sources/TDI-Trade-System-Handoff-2026-12-18.md`](sources/TDI-Trade-System-Handoff-2026-12-18.md) | project TDI Trade System | 2026-12-18 |
| S11 | รายชื่อไฟล์ในโฟลเดอร์ Drive ข้อมูลของ Tum (`14LwzzNHT5GLcBSauVJIlP7gt0NhF6QU6`) | Drive (อ่านอย่างเดียว) | 2026-12-18 |

S3/S4/S7–S10 เป็นสำเนาฉบับเต็มที่ Tum อัปโหลด เก็บไว้ใน `sources/` อย่าแก้ — ถ้ามีฉบับใหม่ ให้เพิ่มไฟล์ใหม่พร้อมวันที่

## สารบัญ
1. [01-decisions.md](01-decisions.md) — การตัดสินใจของ Tum (เรียงเวลา) และอันไหนถูกแทนแล้ว
2. [02-account-symbol.md](02-account-symbol.md) — บัญชี, สัญลักษณ์ GOLD# / GOLDmicro, ขนาดสัญญา, lot
3. [03-xm-server-time-dst.md](03-xm-server-time-dst.md) — เวลาเซิร์ฟเวอร์ XM, DST, วันหยุด, ช่วงพักรายวัน
4. [04-risk-standards.md](04-risk-standards.md) — มาตรฐานความเสี่ยง และ HaikuTrader ทำตามข้อไหน
5. [05-research-lessons.md](05-research-lessons.md) — บทเรียนวิจัย, ไอเดียที่ล้มแล้ว (อย่าทำซ้ำ), วิธีประเมินผล
6. [06-open-questions.md](06-open-questions.md) — คำถามค้าง, ช่องว่าง, ความขัดแย้งที่ยังไม่ปิด
7. [07-other-projects-map.md](07-other-projects-map.md) — ข้อมูลของ project/repo/Drive อื่นอยู่ที่ไหน (ใช้ค้นต่อ)
8. [08-other-systems.md](08-other-systems.md) — สรุประบบจาก 4 project (GoldTrendRider, Smart SMC, MTF-SMC, TDI) + ความขัดแย้ง C8–C18
9. [09-drive-data-index.md](09-drive-data-index.md) — ดัชนีโฟลเดอร์ Drive ข้อมูล/เอกสารของ Tum (อ่านอย่างเดียว)
10. [10-claude-api.md](10-claude-api.md) — Claude API: Pro vs API, การคิดเงิน, ขั้นต่ำ, เครดิต Max/Ultra, ราคา Haiku/Sonnet, ค่าใช้จ่าย bridge, ขั้นตอนย้าย (บันทึกเท่านั้น; แหล่ง A1–A6 อยู่ในไฟล์)

## วิธีเพิ่มบันทึก
- ขอผ่าน thread "รวบรวมคลังความรู้ของโปรเจกต์" ใน project Ai Trader (thread นี้เปิดค้างไว้สำหรับงานนี้)
- ทุกบรรทัดต้องมีป้าย + รหัสแหล่ง · ถ้าขัดกับของเดิม อย่าลบของเดิม ให้เพิ่ม ⚠️ และบันทึกใน 06
- เอกสารจาก project อื่น: วางไว้ `sources/` ชื่อไฟล์มีวันที่ แล้วเพิ่มแถวในตารางแหล่งที่มา
- สำเนาเดียวกันอยู่ใน Google Drive: HaikuTrader / `05_Knowledge`
