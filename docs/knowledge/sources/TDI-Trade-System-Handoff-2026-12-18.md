<!-- สำเนาจากข้อความของ Tum ใน project Ai Trader (2026-12-18 12:09 ไทย) · ต้นทาง: project "TDI Trade System" ซึ่งไม่มีไฟล์แนบ (0 docs) ข้อมูลมาจากบันทึกสรุปของ project นั้น ไม่มีซอร์ส .mq5 / Python / .set / CSV -->

# TDI Trade System: ข้อมูลสำหรับส่งต่อ

## 1. เป้าหมายและบริบท
- ระบบเทรด XAUUSD บน MT5 ใช้ TDI เป็นแกนหลัก
- บัญชี GOLDmicro: contract size = 1, 1 lot = 1 oz, ราคาขยับ $1 = $1 ต่อ lot
- ทุนประมาณ $100
- ลำดับความสำคัญ: อยู่รอด → ยั่งยืน → ทำกำไร
- พารามิเตอร์ TDI อ้างอิง Dean Malone: RSI(13) · Volatility Band SMA(34) · Price Line SMA(2) · Signal Line SMA(7) · StdDev multiplier 1.6185

## 2. สเปกระบบ (ผู้ใช้กำหนดไว้ ห้ามเปลี่ยน)
- **สถาปัตยกรรม MTF:** H1 เป็น bias โดยดู EMA200 ร่วมกับทิศทางเส้นเหลืองของ TDI · M15 เป็น trigger โดยดูเส้นเขียวตัดเส้นแดง · Mode 3 แบบ: SCALP / ACTIVE / MODERATE
- **SL:** k × ATR(M15) และคำนวณ lot แบบ dynamic จาก % risk (default 1%)
- **Pyramiding เท่านั้น:** เพิ่มไม้เฉพาะไม้ที่กำไร · ต้องเลื่อน SL ไป BE ก่อนเพิ่ม · จำกัดด้วย MaxAdds · ห้ามถัวขาดทุน
- **Exit 3 แบบ:** TDI-cross / ATR-trail / R-multiple
- **Non-repaint:** ประเมินสัญญาณจากแท่งที่ปิดแล้วเท่านั้น (index < rates_total−2)

## 3. ไฟล์และเวอร์ชันปัจจุบัน
| ไฟล์ | เวอร์ชัน | หน้าที่ |
|---|---|---|
| `TDI_Gold.mq5` | v1.9 final (stable) | Indicator ใน subwindow |
| `TDI_BiasEMA_H1.mq5` | v1.3 final (stable) | Overlay เส้น EMA200(H1) แบบขั้นบันได |
| `TDI_Gold_EA.mq5` | v1.2 | EA |
| `TDI_Gold_EA_ROBUST.set` | – | ชุดพารามิเตอร์ของ EA |

`TDI_Gold.mq5` มี: TDI เต็มชุด · ADX gate · ลูกศรสัญญาณ non-repaint · Alert (popup, sound, push, email) · เส้น SL/TP · Summary panel ลากได้ (GlobalVariable ตาม symbol) · MTF guard
`TDI_BiasEMA_H1.mq5` มี MTF status panel

## 4. พารามิเตอร์ default ของ EA v1.2
- Mode = MODERATE · ExitMode = RMULTIPLE, R_multiple = 3.0 · k_SL = 2.2, ATR_Period = 14
- UseADXFilter = true, ADX_Period = 14, ADX_Min = 16.0 · MaxAdds = 0 (ปิด pyramiding ไว้ก่อน)
- RiskPercent = 1.0, MaxRiskUSD = 2.5 · MoveToBE_at_1R = true · MagicNumber = 250608

## 5. ข้อจำกัดสำคัญ: lot floor
- GOLDmicro ขั้นต่ำ 0.1 lot ทำให้คุมความเสี่ยงเป็น % ไม่ได้เมื่อ SL กว้าง
- วิธีแก้ปัจจุบันคือ RiskCap $2.50 ต่อไม้ ถ้า 0.1 lot × ระยะ SL เกิน cap จะข้ามเทรด
- ผล: drawdown จาก real-tick backtest ลดจากประมาณ −24.5% เหลือประมาณ −9.5%

## 6. Workflow การพัฒนาที่ใช้
1. ออกแบบและจำลอง indicator ใน Python แล้ว backtest ทีละแท่ง 2. Validate 3. Port ไป MQL5 4. Backtest จริงใน MT5 แบบ 99% real ticks 5. parse Excel report เทียบโมเดล Python 6. ปรับปรุงแล้ววนซ้ำ
- Optimization grid: mode, exit type, SL multiplier, ADX threshold, ชุด timeframe
- ข้อมูล: OHLCV CSV M5/M15/M30/H1/H4/D1 ม.ค. 2024 – มิ.ย. 2026
- Python backtester: RSI/ADX/ATR แบบ Wilder · H1 bias ไม่ look-ahead ด้วย `merge_asof` บนเวลาปิดแท่ง · trade simulator มี BE
- Thai manual ทำด้วย WeasyPrint + ฟอนต์ Loma ทดสอบด้วย role-play ผู้ใช้ครั้งแรก

## 7. ข้อค้นพบทางเทคนิค
- **จุดอ่อนเชิงโครงสร้างของ TDI:** ทั้ง 5 เส้นมาจาก RSI ตัวเดียว สัญญาณยืนยันกันจึงไม่อิสระต่อกัน การเพิ่ม filter ที่ orthogonal เช่น ADX ให้ edge จริงกว่าการเพิ่ม trend indicator ซ้อน
- **MT5 ไม่มี `iMAOnArray`:** ต้องเขียน SMA บน RSI เอง
- **MTF bias:** ต้อง map แบบไม่ look-ahead ทั้งใน Python และ MQL5
- **การถือข้ามคืน:** กฎปิดสถานะท้ายวัน (EOD close) ทำผลแย่ลงในข้อมูล backtest จึงไม่เหมาะกับ trend-following exit logic นี้

## 8. ผล backtest (เฉพาะช่วงเวลา ต้อง validate ก่อนใช้)
- **ADX:** ม.ค.–มิ.ย. 2026 ADX(25) ดีกว่า ADX(16) และ filter เส้น 50 ช่วยชัดเจน แต่ช่วงนั้นเป็น regime สุดขั้ว (ทองทำ ATH แล้วร่วง 29%) จึงมีแนวโน้ม overfit
- **Short bias:** ช่วงเดียวกัน short expectancy บวก long ติดลบ — ผลเฉพาะ regime
- **ผลตอบแทนที่คาดได้:** ปีเทรนด์แรง ~+40–50% ปีนิ่ง/sideway ~เสมอตัว ยังไม่เคยทดสอบกับขาลงยาวของทอง
- **คำถามที่ยังไม่ได้ตัดสิน:** เสนอตัดปี 2024 เพราะ "ผิดปกติ" แต่ข้อโต้แย้งคือ 2025–2026 ต่างหากที่ผิดปกติ และ 2024 ใกล้ baseline มากกว่า

## 9. ข้อสังเกตวิจารณ์ก่อนเริ่มพัฒนาต่อ
1. ตัวเลขความเสี่ยงไม่สอดคล้อง: RiskPercent 1% บน $100 = $1 แต่ MaxRiskUSD $2.5 = 2.5% ต่อไม้
2. ความเสี่ยง overfit: ADX_Min=16 (default) vs ADX 25 (ผล 2026) ขัดกัน ยังไม่มี walk-forward
3. ข้อมูลน้อย: ~2.5 ปี ขาขึ้นของทองเท่านั้น ควรเพิ่ม 2020–2023
4. MaxAdds = 0: pyramiding ที่เป็นสเปกหลักยังปิดอยู่ ไม่มีหลักฐานว่าช่วยหรือทำร้าย
5. ตัวเลข "ร่วง 29%" และ "−24.5% → −9.5%" มาจากบันทึกสรุป ควรยืนยันกับ report ต้นฉบับ

## 10. ระบบอื่นที่เกี่ยวข้อง (คนละตัวกับ TDI)
- **MTF GHL Scalper:** EMA 3/5/15/45 บน 15m/5m, ATR entry zone, 3 confirmation gates, ADX toggle · Phase 1 0.10 lot คงที่ → Phase 2 1% dynamic
- **MTF SwingHL + SMC EA:** มีรายงานวิเคราะห์เชิงปริมาณ และ config 3 ระดับความเสี่ยง

## ขั้นต่อไป (ตามต้นทาง)
handoff ควรไปพร้อมไฟล์ `TDI_Gold_EA.mq5`, `TDI_Gold.mq5`, `.set` และ Python backtester
