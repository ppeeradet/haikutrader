# 07 · แผนที่ข้อมูลของ project / repo / Drive อื่น

ใช้ตอนต้องค้นต่อ · **HaikuTrader อ่าน/คัดลอกได้ แต่ห้ามแก้ต้นทาง** (S1 §1) · ID/ที่อยู่ทั้งหมด [ข้อเท็จจริง] จากแหล่งที่ระบุ ณ วันที่เขียน — อาจย้ายแล้ว ตรวจก่อนใช้

## project ใน claude.ai
| project | เรื่อง | knowledge ที่ส่งมาแล้ว |
|---|---|---|
| **Ai Trader** (project นี้) | HaikuTrader | thread "Haiku Trader" (ประวัติเต็ม), thread นี้ |
| **EA - indicator Forex** | CDC, GoldMA, TDI, ORB Gate, MA Ribbon, indicator ต่างๆ, ~93 เอกสาร | S3 (ฉบับเต็มใน `sources/`) |
| **Forex Asist** | วิเคราะห์ทองรายวัน, signal watcher, GoldSignalExecutor, forward probation | S4 (ฉบับเต็มใน `sources/`) |
| forex analysis | GoldConnector, feature engine, dashboard, SPEC-001–004 | สรุปใน S1 §11, S3 §11 |

วิธีขอข้อมูลเพิ่ม: บอกใน thread "รวบรวมคลังความรู้ของโปรเจกต์" ว่าต้องการเรื่องอะไร · Claude ใน project นี้เปิดแชตของ project อื่นตรงๆ ไม่ได้ → ทางที่ได้ผลคือ Tum ให้ Claude ใน project นั้นสรุปเป็นไฟล์แล้วอัปโหลดมา (แบบ S3/S4) หรือ Claude ค้นจาก GitHub/Drive ตามตารางด้านล่าง

## GitHub (owner `ppeeradet`)
| repo | ใช้ทำอะไร | หมายเหตุ | แหล่ง |
|---|---|---|---|
| `haikutrader` | repo นี้ | | S1 |
| `mt5-ea-collection` | EA เดิมทั้งหมด (`eas/`, `archive/eas/`, `tools/sim/`) · main = `3bc4b5d` (ณ S3) | PR #1 (HaikuTrader v0.10) ปิดแล้วไม่ merge | S3 §4, S5 |
| `mt5-indicator-collection` | indicator | | S3 §4 |
| `gold-deterministic-feature-engine` | GoldConnector, feature engine, `signal_watcher.py`, GoldSignalExecutor/Engine (PR #31), `GIT_WORKFLOW.md` (ห้าม commit ลง main) | **ใช้ repo จริงเสมอ** สำเนาใน project Forex Asist เก่า (35a7e6c) | S4 §0, §5.1 |
| `gold-decision-dashboard` | Streamlit dashboard read-only, paper-trading, preregistration · holdout 2026-12-07 → 2027-05-07 เปิดผล **2027-05-10** | **ห้ามใช้ผล holdout ก่อนวันเปิด** | S3 §11 |

## Google Drive
| โฟลเดอร์/ไฟล์ | ID | แหล่ง |
|---|---|---|
| โฟลเดอร์ EA ของ Tum (แม่) | `1dbnUO-Y87S-eFzcCWy0jhL9h3x_rXyOe` | S1 |
| **HaikuTrader** | `1SbynOvFjrlUE5jbNj1lh5UnJNfA-XbSs` (ชั้นบน = ไฟล์ปัจจุบัน · `00_Archive` · `04_Demo-Logs` · `05_Knowledge`) | S1 |
| 02_Indicators-MT5 | `1n8YxW2BfmlU_5H3rUtX7T5Njb4I1C4Om` | S3 §4 |
| 5 EA เดิม | `1bwY5732y6PFlxUHpm1OpgMyVr-TJuruH` | S3 §4 |
| GOLD/ | `1mD2l_QFvWVwXQ5nrFf_FaXpWALvTq_U_` | S4 §5.1 |
| Current Data/ (live.json, CSV ทุก TF) | `1sZ0p7RlB4A9UDx9IyfIu4xlJZTWbj68Z` | S4 §5.1 |
| Archive/ (backtest เท่านั้น) | `128QVqU4f6ofRoH_0mtEeTG5RqcBMjVwr` | S4 §5.1 |
| Research Data/ | `1KUZX9HSXiLXPNpajWKoRhX3YyfbNsmGS` | S4 §5.1 |
| live.json (ตัวที่ถูก) | `1tb6cReF3BThC0FffAm2P1mI5iE6d-NSm` | S4 §5.1 |
| H1 CSV / D1 CSV | `1mVNDMuqpIfmy_MRebtfm3gUdbhwF21bq` / `1zbn3sYHwQ5dVKNq-CBueTUa60C-_YzL3` | S4 §5.1 |
| signal_watch.json | `1HuXiLL5LiqJ8iDkNh5dmN-FcPDO0DWa0` | S4 §5.1 |
| โฟลเดอร์ข้อมูลรวมของ Tum (ราก, อ่านอย่างเดียว) | `14LwzzNHT5GLcBSauVJIlP7gt0NhF6QU6` — ดัชนีเต็มใน [09](09-drive-data-index.md) | S11 |
| Gold Decision Dashboard (Drive) | `1-9HvcivU-KpgcUQAvFqm_n1P96zZyUs0` | S11 |
| Gold Decision Dashboard log mirror | `G:\My Drive\forex\Gold Decision Dashboard` (บน Dell) | S3 §11 |

ข้อควรรู้: live.json ผ่าน `download_file_content` ได้ base64 ต้อง decode · แท่ง D1/H1/H4 ล่าสุดใน CSV ติด `IS_COMPLETE=0` แม้จบแล้ว และ D1 วันนี้มี H/L ค้าง (S4 §5.2)

## Dell (desktop-isslv5b)
| ที่อยู่ | อะไร |
|---|---|
| `C:\Users\Dell\repos\HaikuTrader\` (+ `old\`) | ชุดรัน HaikuTrader |
| `C:\Users\Dell\AppData\Roaming\MetaQuotes\Terminal\938D8C6070B6D2EC7117125D62A0711F\MQL5\Experts\` | EA ของ MT5 demo |
| `C:\Users\Dell\AppData\Roaming\MetaQuotes\Terminal\Common\Files\HaikuTrader\` | log ของ HaikuTrader (decisions_v2, trades_v2, states.jsonl, sonnet_shadow, bridge_usage) |
| `C:\GoldConnector\runtime\Timestamp\Archive\Full Range\GOLDmicro_H1_2010…2026-09-02.csv` | ข้อมูลทองย้อนหลัง H1 (+ D1) |
| `C:\Users\Dell\repos\gold-deterministic-feature-engine` | clone ของ feature engine |
| Python ระบบ `C:\Users\Dell\AppData\Local\Python\bin\python.exe` (3.14) | |
แหล่ง: S1 §5, S4 §5.1, S3 §11

## ข้อมูลราคาที่มีให้ทดสอบ [ข้อเท็จจริง — S3 §1.3, S4 §8.4]
- GOLDmicro CSV ถึง 2026-08-14: D1/H4/H1 จาก 2013-01 (ตัด 2013-01..05 ที่มีแท่งรายวันปน → ใช้จาก 2013-05-09), M30 2018-02, M15 2022-05, M5 2025-03, M1 2026-05-06 · Drive archive ถึง 2026-10-15 · **ไม่มี H1 ต่อเนื่อง 16 ต.ค.–20 พ.ย. 13:00**
- spread = 0 ก่อน ~2016-10 → impute 30 points (min 0.30)
- MultiAsset_Data schema 2.0.0: ทอง/FX 2013-09, XAGUSD 2016-10, US100 2016-06, DXY H1 2017-01 · manifest PASS เชื่อไม่ได้ ตรวจ ≥ 18 แท่ง/วันเอง
- **GOLD# (บัญชี HaikuTrader) ยังไม่มีข้อมูลย้อนหลังใน project** — แหล่งเดียวคือ `states.jsonl` ที่เริ่มเก็บ 18/12
