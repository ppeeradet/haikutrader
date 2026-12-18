# 09 · ดัชนีโฟลเดอร์ Drive ข้อมูลของ Tum (อ่านอย่างเดียว)

สำรวจ 2026-12-18 จากลิงก์ที่ Tum ให้ · โฟลเดอร์ราก id `14LwzzNHT5GLcBSauVJIlP7gt0NhF6QU6`
[ข้อเท็จจริง] connector ของ Claude แก้/ย้าย/ลบไฟล์ในโฟลเดอร์นี้ไม่ได้ (canEdit=false) และงานนี้ตั้งใจอ่านอย่างเดียว — ห้ามย้ายหรือแก้ไฟล์ในนี้จากงาน HaikuTrader
แหล่ง: S11 = รายชื่อไฟล์/โฟลเดอร์จาก Google Drive (ชื่อ, id, เวลาแก้ล่าสุด) · ยังไม่ได้เปิดอ่านเนื้อหาไฟล์ส่วนใหญ่ [ช่องว่าง]

ลิงก์: `https://drive.google.com/drive/folders/<id>` (โฟลเดอร์) · `https://drive.google.com/file/d/<id>/view` (ไฟล์)

## ระดับบนสุด
| ชื่อ | id | คืออะไร |
|---|---|---|
| EA Indicator via Ai/ | `1dbnUO-Y87S-eFzcCWy0jhL9h3x_rXyOe` | [ข้อเท็จจริง S11] โฟลเดอร์แม่ของ `HaikuTrader/` (ที่ CLAUDE.md สั่งให้เก็บไฟล์) |
| Timestamp/ | `1mD2l_QFvWVwXQ5nrFf_FaXpWALvTq_U_` | [ข้อเท็จจริง S4+S11] id ตรงกับที่ S4 เรียก `GOLD/` (ชื่อบน Drive ตอนนี้คือ Timestamp) — ข้อมูลทองสด + เอกสารระบบ Gold |
| Gold Decision Dashboard/ | `1-9HvcivU-KpgcUQAvFqm_n1P96zZyUs0` | [ข้อเท็จจริง S11] ระบบ dashboard ที่ยังทำงาน (ไฟล์อัปเดต 2026-12-18) |
| History Data/ | `16jwEqfbcqi69ibq3vrBuRoDUy81L8_Rh` | ข้อมูลย้อนหลังหลายสินทรัพย์ (ดูด้านล่าง) |
| set/ | `1bwB-cxbCUJsyGgzaOXV1_jKb5ubacrBY` | ชุดตั้งค่า MT: `MQL4/`, `profiles/`, `templates/` |
| template/ | `1LsLkANz_gxbqJFdjXXL2LP3mDO6QAWco` | template กราฟ [ช่องว่าง: ยังไม่เปิดดู] |
| research_ea_integration_report.docx / .pdf | `1lVcExNugVxJepTr5ROBSi8dLKglZtS10` / `1nMb6DvFPfLsNvsR2vrFj_AKLjA3EIUfj` | รายงานวิจัยการผสาน AI กับ EA [ช่องว่าง: ยังไม่อ่าน — น่าอ่านก่อนตัดสินใจเรื่อง Haiku] |
| Paper+22 Human-in-the-Loop AI in Financial.pdf | `1GyngkU9Owep2nADrzfQkgzGjhybrXOZr` | งานวิจัย HITL AI ในการเงิน |
| Enhancing_Smart_Money_Concept_Win-Rates_using_a_Naive_Bayes_Volume_Filter.pdf | `1hA-tGrHmOCyBypidT-1gxtkxP6i0ES17` | งานวิจัย SMC + volume filter (เกี่ยวกับ 08: Smart SMC / MTF-SMC) |
| The-Complete-Guide-to-Building-Skill-for-Claude.pdf | `1YOJswiSuc346d9OaapxjX9Khy3WjF6HX` | คู่มือทำ skill ของ Claude |
| xm.com5setup.exe | `1v4xIBXo4GP-UzSnOMqvDeD0qe5oA7lvU` | ตัวติดตั้ง MT5 ของ XM |

## Timestamp/ (= GOLD/ ใน S4)
| ชื่อ | id | หมายเหตุ |
|---|---|---|
| Current Data/ | `1sZ0p7RlB4A9UDx9IyfIu4xlJZTWbj68Z` | [ข้อเท็จจริง S11] `GOLDmicro_{M1,M5,M15,M30,H1,H4,H4_OFFSET1,D1,W1,MN1}.csv` + `live.json`, `status.json`, `manifest.json` อัปเดตทุกไม่กี่นาที (ล่าสุด 2026-12-18 05:13Z) ไฟล์เล็ก 1–36 KB |
| AI Features/ | `1O1SzCqyAbo2DRjT68ZXJRAEHpzmZc2wh` | `cockpit.json`, `decision_snapshot.json`, `feature_status.json`, `feature_manifest.json`, `signal_watch.json` (สด), `feature_spec.json`, `hourly_completion_research.json`, `README_AI_FEATURES.txt`, `Audit/` |
| 00_ACTIVE_GOLD_TRADING_DOCUMENTATION/ | `1bhkfM0dFFrTbj3e53J5B_KaqCqjrvJ7J` | `00_START_HERE_CURRENT`, `01_CURRENT_GOLD_MASTER_CORE`, `02_CURRENT_GOLD_OPERATING_MANUAL` (.docx+.pdf, 2026-09-22) + `99_RELEASES_ARCHIVE/` |
| News Data/ | `1PUWj8Y8-ThgSB9paYyMzni9bQXA4z_dB` | ข่าว [ช่องว่าง: ยังไม่เปิด] |
| Research Data/ | `1KUZX9HSXiLXPNpajWKoRhX3YyfbNsmGS` | [ช่องว่าง] |
| Archive/ | `128QVqU4f6ofRoH_0mtEeTG5RqcBMjVwr` | [ข้อเท็จจริง S4] ข้อมูลสำหรับ backtest เท่านั้น |

[อนุมาน] ไฟล์ CSV ใน Current Data เล็กมาก → น่าจะเป็นหน้าต่างล่าสุด (rolling) ไม่ใช่ประวัติยาว ใช้ทำ backtest ไม่ได้ (ของ backtest อยู่ Archive/)
[ข้อเท็จจริง S4 §5.2] แท่ง D1/H1/H4 ล่าสุดใน CSV ติด `IS_COMPLETE=0` แม้จบแล้ว และ D1 วันนี้มี H/L ค้าง — ระวัง look-ahead ถ้าเอามาใช้
[อนุมาน] เป็น **GOLDmicro** ไม่ใช่ **GOLD#** ที่ HaikuTrader เทรด — ราคาน่าจะใกล้กันแต่ spread/สัญญาต่างกัน (ดู 02 และ C10 ใน 08)
⚠️ H4_OFFSET1 บอกว่ามีการเลื่อนขอบแท่ง H4 — เกี่ยวกับเรื่อง DST/ขอบวันใน 03 [ช่องว่าง: ยังไม่รู้ว่าเลื่อนเพราะอะไร]

## History Data/MultiAsset_Data/ (`1LJWBu81oOADVFjaj8X2YB2QNoTx1VG5C`)
- [ข้อเท็จจริง S11] มี `MOVED_TO_LOCAL.txt` (2026-10-20) → ข้อมูลหลักย้ายไปเก็บที่เครื่อง local แล้ว [อนุมาน: เครื่อง Dell ตาม 07]
- โฟลเดอร์ย่อย: `Metals/`, `Forex/`, `Indices/`, `config/`, `source/`, `state/`, `manifest/`, `logs/` (logs ยังอัปเดต 2026-12-18), `backups/`
- เอกสาร: `README.md`, `QA_REPORT_V2.md`, `ALL_TF_AUDIT_20260929.md`, `DXY_ROLLOVER_POLICY.md`

## Gold Decision Dashboard/ (`1-9HvcivU-KpgcUQAvFqm_n1P96zZyUs0`)
- [ข้อเท็จจริง S11] JSON สถานะ: `latest_decision.json` (`19r5gqvCOFqtodq-uynDMKhCLHHTTyA91`), heartbeat, service_heartbeat, archive_state, news/zone/health_event_state, schema, ui_preferences
- log: `market_source_events.jsonl`, `m5_snapshots.csv`, `m5_snapshots_v2.csv`
- โฟลเดอร์: decision_snapshots, zone_events, news_events, health_events, source_snapshots, outcomes, bars, monitor, service_errors, ui_perf, Kindle, `paper_trading/` และ `paper_trading_v1_1` … `v1_21` (v1_21 = `1xf0OOHh25PPhxr9fpYK1ivlBrslJuFTs` ใช้งานอยู่)
- ⚠️ [ข้อเท็จจริง S4] paper trading / holdout ปิดตาถึง **2027-05-10** — ห้ามเอามาปรับจูน HaikuTrader หรือระบบใด

## ใช้กับ HaikuTrader อย่างไร
- [อนุมาน] ข้อมูลที่ใช้ได้ทันที: เอกสาร 00/01/02 ของ Gold และรายงาน research_ea_integration — อ่านเพื่อความรู้ ไม่แก้ prompt ระหว่างเก็บผล demo (CLAUDE.md)
- [อนุมาน] อย่าป้อน `latest_decision.json` / `signal_watch.json` ให้ Haiku ระหว่างเก็บผลเวอร์ชันนี้ เพราะเท่ากับเปลี่ยน input · ถ้าจะทดลอง ให้ทำเป็นเวอร์ชันใหม่และ shadow ก่อน
- [ช่องว่าง] ไม่มีข้อมูล tick ยาวของ GOLD# ในโฟลเดอร์นี้ — ประวัติยาวอยู่ที่ local (MOVED_TO_LOCAL)
