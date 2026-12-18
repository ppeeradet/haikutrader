# 08 · ระบบ EA อื่นของ Tum (จาก 4 project เพิ่มเติม) และความขัดแย้งข้ามระบบ

เพิ่ม 2026-12-18 · ทุกระบบในไฟล์นี้ **ไม่ได้ใช้ใน HaikuTrader** เก็บไว้เป็นบทเรียนและตัวเทียบ
แหล่ง: S7 Scalper EA · S8 SMC EA · S9 MTF SwingHL + SMC · S10 TDI Trade System (ฉบับเต็มใน `sources/`)
⚠️ ทั้ง 4 project **ไม่มีไฟล์ .mq5 / .set / ผล backtest ดิบแนบมา** (S7 §หัว, S9, S10 บอกเอง) → ตัวเลขทุกตัวในไฟล์นี้คือ "ตามบันทึก" ถ้าขัดกับไฟล์จริง ให้ยึดไฟล์จริง

---

## 1. GoldTrendRider v1.3 (project Scalper EA, S7)
| เรื่อง | ค่า | ป้าย |
|---|---|---|
| สัญญาณ | ปิดทะลุ Donchian 40 แท่ง M15 + เทรนด์ H1 EMA21 vs EMA50 ห่าง ≥ 10 USD | ข้อเท็จจริง (ตามแชท) |
| SL / exit | SL 2.5×ATR14 · trailing 3.5×ATR · **ไม่มี TP** · BE ที่ 1.0×ATR · ปิดหลัง 200 แท่ง · ไม่เข้าถ้า ATR < 4 USD | ข้อเท็จจริง |
| lot / guard | fixed 0.10 · MaxRisk 2.5 USD · daily loss 4 / target 6 · 4 ไม้/วัน · แพ้ 3 ไม้หยุด · spread ≤ 0.80 USD · **ไม่กรองเวลาดีกว่า** | ข้อเท็จจริง |
| ผล MT5 tick (ม.ค.–~2 มิ.ย. 2026, BE 1.0) | +51.24 USD (+51%) บนทุน 100 · PF 2.70 · DD 6.49% · 58 ไม้ · WR 60% · 25 ไม้จบที่ BE (43%) | ข้อเท็จจริง · **in-sample ทั้งหมด** |
| ผล MT5 BE 3.0 | +16 USD → ยกเลิก (ผลไวต่อพารามิเตอร์ตัวเดียว 3 เท่า) | ข้อเท็จจริง |
| walk-forward 4 fold | บวก 2/4 · true OOS PF 2.56 → **0.57** · กำไรมาจาก fold 1 (ขาขึ้น ม.ค.–ก.พ.) | ข้อเท็จจริง |
| คุณภาพสัญญาณ | MFE/MAE รวม 1.47 (213 สัญญาณ) · short 1.71 > long 1.32 · regime filter (ADX/EMA-sep) ไม่ยกคุณภาพ แค่ลดจำนวน | ข้อเท็จจริง |
| fast scalper (EMA3/7 + RSI2) | ขาดทุนทุก config บนทองเพราะ spread | ข้อเท็จจริง |
| ข้อมูลทดสอบ | GOLDmicro 2026-01-02 → 06-12 เท่านั้น (~5.5 เดือน) | ข้อเท็จจริง |
| ค้าง | รัน v1.3 ถึง 12 มิ.ย. · BE เป็นช่วง 0.75–1.5 · partial TP · retest + signal bar (Volman) · news filter · forward ≥ 1 เดือน | ข้อเท็จจริง |

**วิธีที่ HaikuTrader ยืมได้ [อนุมาน]:** ใช้ **MFE/MAE แยกคุณภาพ "การเข้า" ออกจาก "การออก"** — HaikuTrader บันทึก `mfe_r`/`mae_r` ใน `trades_v2.csv` อยู่แล้ว จึงวัดได้ว่า Haiku เลือกจังหวะเข้าดีกว่าสุ่มไหม โดยไม่ต้องรอให้กติกา BE/TP นิ่ง

## 2. Smart SMC v1.0 (project SMC EA, S8)
| เรื่อง | ค่า | ป้าย |
|---|---|---|
| โครง | H4 bias · H1 structure (BOS/CHoCH) · M15 entry (OB/FVG/liquidity sweep) · session London/NY | ข้อเท็จจริง |
| risk | fixed 0.10 หรือ RiskPercent · daily max loss เป็น USD จาก BALANCE · trailing daily profit stop · BE · partial · spread 60 · **martingale** | ข้อเท็จจริง |
| ผล | XAUUSDmicro ม.ค.–เม.ย. 2026 · 3 config (Conservative ดีสุด) ทุน 100 lot 0.10 | ข้อเท็จจริง · sample 4 เดือน |
| บทเรียน | `MinBOSPoints = 50` เล็กเกินไปมาก (H4 bar ทองเฉลี่ย ≈ 6,152 points) · OB SL buffer 10 points อันตราย → ใช้ ATR แทนค่าคงที่ | ข้อเท็จจริง |
| ความรู้จากหนังสือ SMC 17 เล่ม | ไม่มี backtest ที่ตรวจได้ · นิยาม OB/BOS/swing ขัดกันเอง · "ทุกอย่างคือ liquidity" พิสูจน์เท็จไม่ได้ · RR 1:5–1:10 น่าสงสัย | ข้อเท็จจริง (S8 §0, §F) |

## 3. MTF-SMC-Claude v4.3.1 + SMC_Visualizer v3.40 (project MTF SwingHL + SMC, S9)
| เรื่อง | ค่า | ป้าย |
|---|---|---|
| สัญญาณ | SMC **XOR**: ตัดกรณี BOS+FVG เกิดพร้อมกัน · M15 + H1 · net −78 → +79 USD เทียบ OR (validate 2 ช่วง) | ข้อเท็จจริง (ตามบันทึก) |
| exit | TP 4.0×ATR · ATR trailing หลัง BE "ที่ 0.8×ATR" · BE 1.0R · ถอด fixed-dollar trailing | ข้อเท็จจริง · นิยาม 0.8 กำกวม [ช่องว่าง] |
| อื่น | S2E = 22 (เดิม 19) · TDPS buffer 0.2 · MinATR 16.0 · ศุกร์ไม่เข้าหลัง 20:00 ปิด 23:30 · news filter MT5 calendar | ข้อเท็จจริง |
| gap จันทร์ | median 17.7 USD, max 85.3 USD เทียบ SL ปกติ 8–14 USD | ข้อเท็จจริง (ช่วงข้อมูลไม่ระบุ) |
| look-ahead | อ่าน shift=0 ครั้งเดียว → กำไรลวง +1,338 USD เทียบจริง −68 USD | ข้อเท็จจริง |
| บทเรียน | BE 0.5R ลด net 46% ลด DD แค่ 4.7 USD · HTF gate: 84% ของกำไรจาก 5 ไม้, median ไม้ติดลบ · WR 20–25% ปกติของ OB · ข้อมูล Q1/2026 = เทรนด์สุดโต่ง | ข้อเท็จจริง |
| ค้าง | UseOBEntry backtest ไม่เคยรันจบ · forward test Visualizer | ข้อเท็จจริง |

## 4. TDI_Gold_EA v1.2 (project TDI Trade System, S10)
| เรื่อง | ค่า | ป้าย |
|---|---|---|
| สเปก | H1 bias EMA200 + เส้นเหลือง TDI · M15 trigger เขียวตัดแดง · SCALP/ACTIVE/MODERATE · pyramiding เฉพาะไม้กำไรหลัง BE (MaxAdds = 0 ปิดอยู่) | ข้อเท็จจริง |
| default | MODERATE · R-multiple 3.0 · k_SL 2.2 · ADX ≥ 16 · Risk 1% · MaxRiskUSD 2.5 · BE ที่ 1R · magic 250608 | ข้อเท็จจริง |
| lot floor | min lot 0.1 → ใช้ RiskCap 2.50 USD ข้ามไม้ที่เกิน → DD real-tick −24.5% → −9.5% (ตัวเลขยังไม่ยืนยันกับ report) | ข้อเท็จจริง/ช่องว่าง |
| ข้อค้นพบ | TDI ทั้ง 5 เส้นมาจาก RSI เดียว → filter ที่ orthogonal (ADX) ช่วยกว่า · MT5 ไม่มี `iMAOnArray` · **EOD close ทำผลแย่ลง** สำหรับ exit แบบ trend | ข้อเท็จจริง |
| ผล | ข้อมูล ม.ค. 2024 – มิ.ย. 2026 · ปีเทรนด์ ~+40–50%, ปีนิ่ง ~เสมอ · ยังไม่เคยเจอขาลงยาว | ข้อเท็จจริง (ตามบันทึก) |

---

## 5. ⚠️ ความขัดแย้งข้ามแหล่ง (ต่อจาก `06-open-questions.md` C1–C7)
| # | เรื่อง | ฝั่ง A | ฝั่ง B | ข้อสรุปชั่วคราว [อนุมาน] |
|---|---|---|---|---|
| C8 | **MTF-SMC v4.3x มี edge หรือไม่** | S9: v4.3.1 "stable", XOR = edge หลัก validate 2 ช่วง (Q1/2026) | S3 §4.5: MTF-SMC **v4.31 เข้ากรุ** PF 1.00 บน 693 ไม้ 2022-07..2026-10, SL 0.8 ATR(M15) แคบเกิน, XOR มาจากข้อมูล 6 เดือน, ไม่มีชุดใดผ่าน train/test/p/spread×2 → แช่แข็ง ไม่ทำ v5 | เชื่อ S3 มากกว่า: ช่วงทดสอบยาว ~4 ปีเทียบ ~3 เดือน และ S9 เองบอกว่า XOR +79 USD แยกจาก noise ยาก · ตัวเลข "0.8×ATR" ปรากฏทั้งสองฝั่ง (S3 = SL, S9 = trailing) → ต้องเปิดโค้ดดูว่าคืออะไร |
| C9 | **TDI EA มีสองสาย?** | S10: `TDI_Gold_EA.mq5` v1.2, magic 250608, R-multiple 3.0, ข้อมูล 2024–2026 ไม่พูดถึง holdout | S3 §4.3: TDI Gold EA v1.00/v1.01/v1.10 (magic 26120110) **เข้ากรุ** — holdout 2018-04..2022-06 PF 0.84/0.91 · ในการศึกษา TP 4R > 3R > 2R | น่าจะเป็นคนละโค้ดเบส [อนุมาน จาก magic/เวอร์ชันต่างกัน] · หลักฐาน holdout ของ S3 บอกว่า TDI + bias ไม่รอดนอกช่วงทองขาขึ้น → ใช้กับ S10 ได้ด้วยจนกว่าจะพิสูจน์ต่าง |
| C10 | **min lot GOLDmicro** | S3, S9, S10, S7 (memory/simulator): **0.10** | S7: โค้ด GoldTrendRider ตั้ง `Min_Lot = 0.01` | 0.10 สำหรับ GOLDmicro (4 แหล่ง + S3 บอก step 0.01) · ค่าในโค้ดน่าจะเป็นแค่ input [อนุมาน] · **GOLD# ของ HaikuTrader = 0.01** คนละสัญลักษณ์ ไม่ขัดกัน |
| C11 | **"XM server GMT+3"** | S9: server GMT+3 (ค่าคงที่) | S3/S4: GMT+2 ฤดูหนาว / GMT+3 ฤดูร้อน (ตอนนี้ +2) | S9 ผิดหรือเขียนย่อ — ข้อมูลของ S9 เองคือ Q1/2026 ซึ่งเป็นช่วง **GMT+2** ถ้าโค้ด/simulator ของ S9 สมมติ +3 ตายตัว เวลา session (S2E=22, ศุกร์ 20:00/23:30) จะเลื่อน 1 ชม. ในครึ่งปี · ดู 03 |
| C12 | **TP คงที่** | S3 (CDC/GoldMA): TP คงที่ทุกแบบแย่กว่าไม่มี TP · S4: ห้ามใช้ TP · S7: ไม่มี TP ดีกว่า | S9: TP 4.0×ATR (หลัง sweep exit 4 มิติ) · S3 TDI: TP 4R ดีสุด · S10: R-multiple 3.0 · HaikuTrader: TP ขั้นต่ำ 1.5R | **ไม่มีคำตอบเดียว:** ระบบ trend ที่ถือยาว (CDC/GoldMA/Donchian) → ไม่มี TP ดีกว่า · ระบบที่ TP ไกล (≥ 3–4R) พอใช้ได้ · TP ใกล้ (1–2R) แย่ทุกที่ที่ทดสอบ → TP 1.5R ของ HaikuTrader อยู่ในโซนที่หลักฐานแย่ที่สุด ต้องวัดด้วย MFE |
| C13 | **trailing** | S3: trailing 2–3 ATR แย่ (CDC), Chandelier 3 ATR ฆ่า MA Ribbon | S7: trailing 3.5 ATR ให้ +51 USD บน MT5 · S9: ATR trailing หลัง BE อยู่ใน default | ระยะ trail กว้าง (≥ 3.5 ATR) บน M15 กับ trail 2–3 ATR บน H1 ไม่ใช่สิ่งเดียวกัน และ S7 เป็น in-sample 5 เดือน → ยังสรุปไม่ได้ |
| C14 | **BE** | S7: BE 1.0 ATR ชนะ 3.0 บน MT5 · S9: BE 0.5R แย่ (−46% net) · S3: ขึ้นกับระยะถือ | — | สอดคล้องกัน: BE ประมาณ 1R ใช้ได้, 0.5R แย่ · HaikuTrader ใช้ 1R ตรงกับหลักฐาน |
| C15 | **ปิดไม้ท้ายวัน (EOD)** | S10: EOD close ทำผลแย่ลง · S4: ปิดสิ้นวันแย่กว่าถือ 24 แท่ง (UNVERIFIED) | HaikuTrader: ปิดทุกวัน 23:40 server | HaikuTrader ตัดสินบน M15 ถือสั้น ไม่ใช่ trend ล้วน แต่ถ้า MFE แสดงว่าไม้ที่โดนปิด 23:40 ยังวิ่งต่อบ่อย ให้ทบทวน (ต้องเป็นเวอร์ชันใหม่) |
| C16 | **ตัวกรองเวลา** | S7: ไม่กรองเวลาดีกว่า · S4: ตัวกรองชั่วโมงพัง walk-forward | S9: S2E 19 → 22 เพิ่มกำไร (in-sample) | หลักฐานส่วนใหญ่บอกว่าตัวกรองเวลาที่จูนมา overfit · HaikuTrader ไม่มีตัวกรองชั่วโมง (นอกจากช่วงพักรายวัน/ศุกร์) ✅ |
| C17 | **martingale** | S8: Smart SMC v1.0 มี martingale | มาตรฐาน C5 (S3) + S8 §F.5 เอง: ห้าม | ห้าม · HaikuTrader ไม่มี ✅ |
| C18 | **ความเสี่ยงต่อไม้ในตัวเลขเดียวกัน** | S10: Risk 1% แต่ MaxRiskUSD 2.5 = 2.5% ของ 100 · S7: MaxRisk 2.5 USD | หลักของ Tum "รักษาทุน" | ทุน 100 + min lot 0.10 ทำให้ความเสี่ยงจริง 1–4.5%/ไม้ (S3) — ปัญหาเดียวกันทุก project; HaikuTrader เลี่ยงด้วยทุน 1,000 + GOLD# lot 0.01 |

## 6. บทเรียนที่ทุก project ตรงกัน (น้ำหนักหลักฐานสูงขึ้นเพราะมาจากหลายทีม) [ข้อเท็จจริง — สรุปจาก S3/S4/S7–S10]
1. **look-ahead คือความผิดพลาดที่แพงที่สุด** — เกิดซ้ำใน S4 (D1 ยังไม่ปิด), S9 (shift=0: +1,338 ลวง vs −68 จริง), S3 (ATR แท่งยังไม่ปิด) · HaikuTrader ส่งเฉพาะแท่งปิด ✅
2. **Python bar-level จำลอง exit (BE/trailing) ผิด** — S7: sim แนะ BE 3.0 → MT5 จริงตกจาก +51 เหลือ +16 · ใช้ MT5 tick ตัดสิน exit · ใช้ MFE/MAE ตัดสิน entry
3. **ข้อมูลปี 2025–26 / Q1 2026 = ทองเทรนด์สุดโต่ง** — ทุกระบบที่ดูดีในช่วงนี้ (S7, S8, S9, S10, GoldMA, ORB) ต้องมี OOS นอกช่วงนี้ก่อนเชื่อ
4. **กำไรกระจุกในไม่กี่ไม้** — S9: 84% จาก 5 ไม้ · S3 CDC: ตัด 10 ไม้ใหญ่ 178.7R → 32R · ต้องรายงาน "ตัด top-N" เสมอ
5. **ค่าคงที่หน่วย point/USD พังกับทอง** — S8 MinBOSPoints 50, OB buffer 10 pts · S3 เพดาน 2.5 USD กลายเป็นตัวกรอง ATR · HaikuTrader v0.12 เพดาน 1.5 USD ข้ามทุกไม้ (S5) → ใช้ ATR/% เสมอ
6. **contract size ต้องตรวจทุกครั้งที่เปลี่ยนบัญชี** — S7: ถ้า 100 oz lot 0.10 บน 100 USD ล้างพอร์ตในไม้เดียว · S9 เคยสมมติผิด · HaikuTrader เจอ GOLD# (~100 oz) ต่างจาก GOLDmicro (1 oz) จริง
7. **regime / ADX filter ไม่ยกคุณภาพสัญญาณ** — S7 (MFE/MAE นิ่ง), S3 (ADX H1 ไม่ช่วย, vol-regime กลับทิศ) · ข้อยกเว้นที่ยังไม่ยืนยัน: S10 ADX ช่วย TDI เพราะเป็น filter ที่ไม่ซ้ำกับ RSI
8. **ข้อมูลสั้น (3–6 เดือน) + optimizer = overfit** — S7 OOS PF 2.56 → 0.57 · S3 optimizer TF median PF 0.91
