# HaikuTrader — เอกสารส่งต่องาน (อัปเดต 2026-12-18 11:50 เวลาไทย)

อ่านไฟล์นี้ก่อนเริ่มงานใน project ใหม่ ทุกอย่างที่ตกลงกันไว้อยู่ที่นี่

## 1. โจทย์และการตัดสินใจของ Tum
- **เป้าหมาย:** fully automated AI trade บนพอร์ตที่กำหนด · รักษาทุนเป็นอันดับแรก · เร่งการเติบโตแบบทบต้น · Tum อยากได้ "เฉลี่ยวันละ 1%"
- **Claude ไม่เห็นด้วยกับเป้า 1%/วัน** และไม่เพิ่มความเสี่ยงเพื่อไล่เป้านี้: ต้องได้ +1R ทุกวันที่เสี่ยง 1%/ไม้ ขณะที่ระบบดีที่สุดที่โปรเจกต์เคยเจอ (ORB+Tech Gate) ได้ +0.24R/ไม้ ~1 ไม้/สัปดาห์ · Tum ยอมรับให้วัดผลรายสัปดาห์/รายเดือน
  - หมายเหตุจากแชตเก่า (มิ.ย. 2026): Tum เคยอธิบายว่า "1% ต่อวัน" หมายถึง **หยุดเปิดไม้ใหม่เมื่อกำไรวันนั้นถึง +1%** (daily profit lock) — ยังไม่ได้ถามยืนยันในงานนี้ ควรถามก่อนเพิ่มกฎนี้
- Tum ให้สิทธิ์ Claude ตัดสินใจเต็มที่ (fully AI trade) และให้สืบค้น/เสนอได้อิสระ
- ให้ Haiku เป็นผู้ตัดสินเข้า/ออก · ใช้โควตา Claude Pro ผ่าน `claude -p` ก่อน (พร้อมจ่าย API/อัปเกรดภายหลัง)
- อยู่บน Haiku ต่อจนครบ ≥ 100 ไม้ แล้วค่อยพิจารณาโมเดลอื่น · Sonnet ทำงานแบบ shadow (บันทึกอย่างเดียว)
- **แยกจากงานเดิมทั้งหมด** (repo `mt5-ea-collection` ฯลฯ) แต่คัดลอกโค้ด/เอกสารเดิมมาใช้ได้
- ไฟล์ปัจจุบันอยู่ที่เดียวกัน รุ่นเก่าแยกโฟลเดอร์
- merge/deploy ได้เลยไม่ต้องถาม · push GitHub ทุกครั้ง · ชื่อไฟล์มีเวอร์ชัน

## 2. สถาปัตยกรรม
```
MT5 demo (EA) --ทุกแท่ง M15 ปิด--> <symbol>_state.json --> bridge (Python) --claude -p--> Haiku 5.5
                                                                  |--(ถ้า Haiku เปิดไม้)--> Sonnet 5.5 shadow -> sonnet_shadow.csv
EA <-- <symbol>_decision.txt <-- bridge
```
- **Haiku:** ไม่มีไม้ → BUY/SELL/HOLD · มีไม้ → HOLD/CLOSE · ให้ sl_atr, tp_atr, reason · เห็นคำตอบ 5 ครั้งล่าสุดของตัวเอง · ไม่มีข่าว
- **EA เป็นเจ้าของกฎความเสี่ยงทั้งหมด** โมเดลข้ามไม่ได้ · demo เท่านั้น (EA ปฏิเสธบัญชีจริง)
- ถ้าไม่มีไม้และเปิดไม่ได้ (ข่าว/ชนเพดาน) EA ไม่ถาม Haiku เพื่อประหยัดโควตา

## 3. เวอร์ชันที่รันอยู่ (2026-12-18 11:45)
| ส่วน | เวอร์ชัน | สถานะ |
|---|---|---|
| EA | `HaikuTrader_EA_v0_16.mq5` | compile แล้ว (.ex5 มี) · ติดกราฟ GOLD# · Algo Trading เปิด |
| bridge | `haiku_bridge_v0_16.py` ผ่าน `2_start_bridge.bat` (v0.15 อยู่ใน `bridge/old/`) | v0.16 เพิ่ม log เท่านั้น · กันเปิดซ้อน (127.0.0.1:47615) |
| autostart | `HaikuTrader_autostart.bat` ใน `shell:startup` | ต้องเป็นรุ่นที่เรียก bridge v0_16 — **ยืนยันว่า Tum คัดลอกรุ่นล่าสุดแล้ว** |
| ทดสอบ `--test` | ผ่านทั้ง Haiku (4.2 วิ) และ Sonnet (4.6 วิ) บน Pro | |

## 4. บัญชีและการตั้งค่า
- XM MT5 demo **337473607** (ultra low, ทุน 1,000 USD) · สัญลักษณ์ **GOLD#** (contract น่าจะ 100 oz → lot ขั้นต่ำ 0.01 = ทอง 1 oz)
- **ห้ามแตะ** MT5 บัญชี 420269336 และ 323968231 (เป็นของระบบอื่น/GoldConnector)
- input v0.16 (ค่าเริ่มต้นทั้งหมด): Lot mode = LOT_RISK · Risk 1%/ไม้ · Max risk 1.5% · Max risk USD 0 (ปิด) · หยุดวัน 3% / สัปดาห์ 7% ของยอดต้นงวด · หยุดถาวร DD 25% จาก equity สูงสุด · SL 0.5–2.0 ATR14 (ส่งช่วงที่งบเสี่ยงรับได้จริงให้ AI) · BE+ ที่ 1R · TP ขั้นต่ำ 1.5R · spread ≤ 20% ของระยะ SL · ข่าวแรง ±30/15 นาที · ไม่เปิด 23:00–01:30 ปิดไม้ 23:40 (server) · ศุกร์ ไม่เปิดหลัง 20:00 ปิด 22:00 · วันปิดก่อนเวลา 24/12 และ 31/12 ปิด 20:00 server (ไม่เปิด 90 นาที ก่อน, ปิดไม้ 20 นาทีก่อน) · ตอบช้า > 180 วิ = ไม่เปิด · 1 ไม้ต่อครั้ง
- ⚠️ ยังไม่ได้ยืนยันว่าประกาศ XM "20:00" เป็นเวลาเซิร์ฟเวอร์หรือเวลาไทย (ถ้าไทย ต้องตั้ง `Early-close time` = 900)

## 5. ไฟล์และที่อยู่
- **Dell (desktop-isslv5b):** `C:\Users\Dell\repos\HaikuTrader\` (ชุดใช้งาน + `old\`) · EA อยู่ที่ `C:\Users\Dell\AppData\Roaming\MetaQuotes\Terminal\938D8C6070B6D2EC7117125D62A0711F\MQL5\Experts\`
- **Log:** `C:\Users\Dell\AppData\Roaming\MetaQuotes\Terminal\Common\Files\HaikuTrader\`
  - `GOLD#_decisions_v2.csv` ทุกคำตัดสิน + spread + ATR (ก่อน v0.16 อยู่ใน `GOLD#_decisions.csv`)
  - `GOLD#_trades_v2.csv` ไม้ที่ปิด: R, เหตุปิด, ATR/spread ตอนเข้า-ออก, MFE/MAE (R), BE แล้วหรือยัง
  - `GOLD#_states.jsonl` ทุกอย่างที่โมเดลเห็น (ใช้ replay โมเดล/prompt ใหม่ย้อนหลังได้)
  - `sonnet_shadow.csv` Sonnet เห็นด้วย/คัดค้านไม้ของ Haiku
  - `bridge_usage.csv` token ต่อครั้ง → `token_report.bat` สรุปรายวัน + ราคาเทียบ API
  - `bridge_calls_v2.csv` (bridge v0.16) ทุกการเรียกโมเดล join กับ decisions ด้วย call_id: prompt_version, model_id จริง, latency, parse_ok
  - วิเคราะห์: `python tools/analyze_trades_v1.py` → `results/report_YYYYMMDD.md`
- **GitHub:** ppeeradet/haikutrader (`ea/`, `bridge/`, `startup/`, `tools/`, `docs/`, `results/`)
- **Drive:** HaikuTrader https://drive.google.com/drive/folders/1SbynOvFjrlUE5jbNj1lh5UnJNfA-XbSs (ไฟล์ปัจจุบันชั้นบน · `00_Archive` รุ่นเก่า · `04_Demo-Logs` ผลเทรด) อยู่ใต้โฟลเดอร์ EA ของ Tum 1dbnUO-Y87S-eFzcCWy0jhL9h3x_rXyOe
- แผนเริ่มต้น (Claude Doc): https://claude.ai/artifact/JMu2qunRWrkttTS3XszC67

## 6. สิ่งที่ Claude ทำได้/ไม่ได้บน Dell
- ได้: อ่าน/เขียนไฟล์ในโฟลเดอร์ที่ขอสิทธิ์ (repos, MetaQuotes Terminal, Common Files) · ดูหน้าจอ · ใช้ MetaEditor (compile ได้ถ้าหน้าต่างขึ้นมา)
- ไม่ได้: คลิก/พิมพ์ใน MT5 (ล็อกเป็นดูอย่างเดียว) · พิมพ์ใน Terminal/Explorer · ลบหรือย้ายไฟล์ · เขียนในโฟลเดอร์ Startup → งานเหล่านี้ Tum ต้องทำเอง
- ต้องเปิดแชตจากแอป Claude desktop **บน Dell** ถึงจะเชื่อมเครื่องได้ (อีกเครื่องชื่อ tum-peeradet คือคนละเครื่อง)

## 7. ผลจนถึงตอนนี้
- ไม้แรก: SELL 0.01 @ 3678.72 (05:00 server, 18/12) SL 3688.14 (เสี่ยง 9.42 USD) TP 3667.42 · ยังเปิดอยู่ ~ +6 USD ตอน 11:45 · เปิดภายใต้ v0.13 (BE ใช้ค่า ATR สำรอง)
- token: Haiku ~4,200 token/ครั้ง · ~0.0008 USD/ครั้งถ้าเป็น API · เต็มวัน ~96 ครั้ง ≈ 1.6 USD/เดือน · Sonnet ราคาต่อ token ~20 เท่า

## 8. วิธีประเมิน (ตกลงแล้ว)
- ดูรายสัปดาห์ ตัดสินเมื่อ ≥ 100 ไม้: expectancy (R) หลังต้นทุน > 0, max DD, เทียบกับการสุ่มทิศที่จังหวะเดียวกัน
- จำลองสุ่มทิศบน GOLDmicro M15 (2025–ส.ค. 2026, SL 1 ATR, BE 1 ATR, ถือ ≤ 4 ชม.): เฉลี่ย ≈ 0, SD ≈ 1.2 USD/ไม้ (ที่ 0.10 lot GOLDmicro) · ไม่มีฝีมือ 100 ไม้ได้ −19 ถึง +21 USD (90%) · โอกาสได้ ≥ +10 USD = 19% → กำไรช่วงแรกพิสูจน์ไม่ได้
- งานวิจัย 2026 (rta-bench-1, arXiv 2611.19530): LLM trading agents ได้ผลตาม exposure ไม่ใช่ฝีมือ และ seed ต่างกันให้ผลต่างกัน ~5 จุด
- ระหว่างเก็บผล ห้ามเปลี่ยน prompt/input ใต้เวอร์ชันเดิม · เปลี่ยนเฉพาะ log ได้โดยนับต่อ

## 9. Backlog (ดู `docs/backlog.md`)
1. เพิ่มไม้ที่สองเมื่อไม้แรกถึง BE แล้ว — Tum สนใจ รอ MFE จาก ≥ 30–50 ไม้
2. Sonnet เป็นตัวกรองจริง — รอเทียบ shadow 50–100 ไม้
3. ปรับ BE/TP ตาม MFE/MAE
4. (ถ้า Tum ยืนยัน) daily profit lock +1%

## 10. งานค้าง/ข้อควรรู้
- Tum ต้องลบไฟล์เก่าในโฟลเดอร์หลักบน Dell เอง (คัดลอกไว้ใน `old\` แล้ว) และ EA เก่าใน Navigator ของ MT5
- ยืนยัน autostart ใน `shell:startup` เป็นรุ่นล่าสุด และทดสอบรีสตาร์ตตอนไม่มีไม้
- ประกาศ XM ปีใหม่: GOLD ปิดก่อนเวลา 24/12 และ 31/12 20:00 · ปิดทั้งวัน 25/12 และ 01/01

## 11. บริบทจากงานอื่นที่เกี่ยวข้อง
- **GOLDmicro:** contract 1 oz · ทองแกว่งมากใน intraday (ER H1 ~0.07) · M15 momentum EA เดิมส่วนใหญ่ล้มเหลว · mean reversion ล้มเหลวทุกแบบ · ORB 00:00–06:00 server เคยดีที่สุด · ผล Python หลอกได้ ผลตัดสินคือ MT5 real-tick
- **งาน forex analysis (repo gold-deterministic-feature-engine / gold-decision-dashboard):** มี GoldConnector + feature engine + decision_snapshot.json และกรอบทดสอบ SPEC-001–004 (pre-registration, holdout, demo 12 สัปดาห์ก่อนเงินจริง) · dashboard เป็น read-only และมี paper-trading holdout ที่ห้ามดูผลก่อนวันเปิด (10 พ.ค. 2027) — HaikuTrader ไม่ได้ใช้ข้อมูลนั้น
- **ORB + Tech Gate study (27 พ.ย.):** แบบที่ 1 avgR +0.24, PF 1.48, DD 22R, win จริง 28% · แบบที่ 2 (+1 ไม้ที่ +1.5R) avgR +0.45, DD 33R
