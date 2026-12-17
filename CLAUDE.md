# คำสั่งสำหรับ agent ที่พัฒนา repo นี้
- ตอบเป็นภาษาไทย ตรงประเด็น เห็นต่างได้พร้อมเหตุผล
- demo เท่านั้น ห้ามเอาตัวตรวจบัญชี demo ออกโดยเจ้าของไม่ได้สั่ง
- ชื่อไฟล์ต้องมีเวอร์ชันตรงกับ `#property version`; ก่อน commit รัน `python3 tools/check/check_mq5.py` และ `cd bridge && python3 test_bridge.py`
- sandbox compile MQL5 ไม่ได้: ห้ามบอกว่า compile หรือ backtest ผ่านถ้าเจ้าของไม่ได้ยืนยัน
- กฎความเสี่ยงอยู่ใน EA เท่านั้น โมเดลแก้หรือข้ามไม่ได้ (SL ฝั่งเซิร์ฟเวอร์, BE+, เพดานขาดทุน)
- มาตรฐานอ้างอิง: `docs/ea-risk-baseline.md`
- repo นี้แยกจากโปรเจกต์เดิม ห้ามแก้ repo เดิมจากงานนี้ แต่คัดลอกโค้ด/เอกสารเดิมมาใช้ได้
- ระหว่างเก็บผล demo ห้ามแก้ prompt หรือค่า input ใต้เวอร์ชันเดิม
- เก็บไฟล์ที่ Google Drive ด้วย: https://drive.google.com/drive/folders/1dbnUO-Y87S-eFzcCWy0jhL9h3x_rXyOe (โฟลเดอร์ย่อย `HaikuTrader/`)
