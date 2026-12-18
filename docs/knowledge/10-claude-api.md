# 10 — Claude API: แพ็กเกจ การคิดเงิน ราคา และการย้าย bridge (บันทึกเท่านั้น)

ตรวจจากแหล่งทางการเมื่อ 2026-12-18 · ราคาเป็น USD · **Tum สั่ง "รอก่อน" เรื่องย้ายไปใช้ API จริง: ไฟล์นี้เป็นบันทึกความรู้ ไม่มีการเปลี่ยนโค้ดหรือการตั้งค่า**
ป้ายกำกับเหมือนไฟล์อื่นในโฟลเดอร์นี้: [ข้อเท็จจริง] / [ช่องว่าง] / [อนุมาน]

## แหล่งที่มา (เฉพาะไฟล์นี้)
| รหัส | หน้า |
|---|---|
| A1 | [Pricing – Claude Platform Docs](https://platform.claude.com/docs/en/about-claude/pricing) |
| A2 | [Monthly API credits for Max, Ultra, and Team plans](https://support.claude.com/en/articles/17154008-monthly-api-credits-for-max-ultra-and-team-plans) |
| A3 | [How do I pay for my Claude API usage?](https://support.claude.com/en/articles/8977456-how-do-i-pay-for-my-claude-api-usage) |
| A4 | [Why is Claude API usage billed separately from my paid Claude plan?](https://support.claude.com/en/articles/9876003-i-have-a-paid-claude-subscription-pro-max-team-or-enterprise-plans-why-is-claude-api-usage-billed-separately-from-my-paid-claude-plan) |
| A5 | [Plans & pricing (claude.com/pricing)](https://claude.com/pricing) |
| A6 | [API credits for Max, Ultra, and Team plans – Platform Docs](https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers) (ยังไม่ได้เปิดอ่านละเอียด ใช้ A2 แทน) |
| S1 | `docs/HANDOFF.md` ข้อ 7 (token ~4,200/ครั้ง) · S6 `bridge/haiku_bridge_v0_16.py` |

## 1. แพ็กเกจ Pro กับ API
- [ข้อเท็จจริง] แพ็กเกจแชต (Pro/Max/…) กับ Claude API **คิดเงินแยกกัน** "the Claude API is billed separately" [A4]
- [ข้อเท็จจริง] Pro ไม่มีเครดิต API รายเดือน (ตาราง "Monthly API credits" = No สำหรับ Free และ Pro) [A5][A2]
- [ข้อเท็จจริง] Pro ราคา 20 USD/เดือน (รายเดือน) หรือ 17 USD/เดือนถ้าจ่ายรายปี 200 USD · Max 100 USD/เดือน · Ultra 200 USD/เดือน · Pro/Max/Ultra ใช้ Claude Code ได้ [A5]
- [ข้อเท็จจริง] "Usage credits" ของแพ็กเกจแชต (ใช้งานต่อเมื่อชนลิมิต คิดราคา API) เป็นคนละอย่างกับเครดิต API รายเดือน [A5]
- [ข้อเท็จจริง] bridge ตอนนี้เรียก `claude -p` ด้วยการล็อกอิน Pro และลบ `ANTHROPIC_API_KEY`/`ANTHROPIC_AUTH_TOKEN` ออกจาก env โดยตั้งใจ เพื่อไม่ให้ไปเรียก API ที่เสียเงิน [S6]

## 2. API คิดเงินอย่างไร
- [ข้อเท็จจริง] จ่ายตามการใช้จริงต่อ token จาก **เครดิตเติมล่วงหน้า (prepaid)** ใน Claude Console (platform.claude.com) · เครดิตหมด = API หยุดจนกว่าจะเติม [A3]
- [ข้อเท็จจริง] **ซื้อขั้นต่ำ 5 USD** ("The minimum purchase is $5 USD") · ไม่มี free tier หรือเครดิตฟรีสำหรับบัญชีใหม่ [A1 FAQ] — หน้า support [A3] ไม่ระบุขั้นต่ำ แต่หน้าราคาทางการระบุ จึงถือว่าปิดคำถามนี้แล้ว (ตัวเลข $5/$20/$100 ที่เคยเห็นจากเว็บบุคคลที่สามไม่ต้องใช้อีก)
- [ข้อเท็จจริง] ตั้ง **auto-reload** ได้: กำหนดยอดต่ำสุดที่ให้เติม และยอดเป้าหมายที่เติมถึง [A3]
- [ข้อเท็จจริง] เครดิตที่ซื้อ **หมดอายุ 1 ปีนับจากวันซื้อ** ต่ออายุไม่ได้ · **ไม่คืนเงิน** [A3]
- [ข้อเท็จจริง] คิดเงินเฉพาะ call ที่สำเร็จ · call ที่ timeout/หลุดระหว่างทางแต่กำลังจะสำเร็จยังถูกคิด [A3]
- [ข้อเท็จจริง] จ่ายด้วยบัตรเครดิต เป็น USD · มี "applicable taxes" เพิ่ม [A1][A3]
- [ช่องว่าง] อัตราภาษีที่บวกจริงสำหรับผู้ซื้อในไทย (VAT) — หน้าทางการไม่ระบุตัวเลข ต้องดูตอนชำระเงิน

## 3. เครดิต API รายเดือนที่มากับแพ็กเกจ (Max / Ultra / Team)
- [ข้อเท็จจริง] ได้เฉพาะ **Max 100 USD/เดือน · Ultra 200 USD/เดือน** · Team: Standard 20, Premium 100 ต่อที่นั่ง รวมกันไม่เกิน 500 · **Free, Pro, Enterprise ไม่ได้** [A2] (ตัวเลข Max 100 / Ultra 200 ที่คุยกันก่อนหน้า ตรวจซ้ำแล้วตรง)
- [ข้อเท็จจริง] ต้องอยู่ในแพ็กเกจครบ 7 วัน · กด "Link organization" ที่ claude.ai Settings > Billing > API credits · ผูก Console org ได้ org เดียว เปลี่ยนเองไม่ได้ [A2]
- [ข้อเท็จจริง] **ไม่ทบเดือน** หมดอายุทุกสิ้นรอบบิล · ใช้ก่อนเครดิตที่ซื้อเอง [A2]
- [ข้อเท็จจริง] ใช้ได้กับ: Claude API (Messages, Batches), Console Playground, Managed Agents, Claude Agent SDK [A2]
- [ข้อเท็จจริง] ใช้ไม่ได้กับ: Claude Code แบบโต้ตอบ (terminal/IDE/desktop/web), extra usage ในแอป, Bedrock/Vertex/Foundry, แอปบุคคลที่สาม [A2]
- [ข้อเท็จจริง] เรื่อง `claude -p`: เครดิตครอบคลุม **เฉพาะเมื่อรันด้วย API key ของ Console org ที่ผูกไว้** · ถ้ารันโดยล็อกอินแพ็กเกจ จะใช้ลิมิตแพ็กเกจแทน [A2] (คำถามค้างจากรอบก่อน "ไม่ชัดว่า claude -p ใช้ได้ไหม" ปิดแล้ว)
- [ข้อเท็จจริง] เครดิต API **ไม่รวม/ไม่หัก** กับโควตาแชต: "Usage is never charged to your Claude plan" และไม่เปลี่ยนลิมิตการใช้แชต [A2]
- [อนุมาน] สำหรับ HaikuTrader อย่างเดียว การขึ้น Max เพื่อเอาเครดิต API ไม่คุ้ม: ค่า API ของ bridge ประมาณ 1–3 USD/เดือน (ข้อ 5) ซื้อเครดิต 5 USD ใช้ได้หลายเดือน · Max คุ้มเมื่อต้องการโควตาแชต/Claude Code มากขึ้นเป็นหลัก แล้วได้เครดิต API เป็นของแถม

## 4. ราคาโมเดลที่เกี่ยวข้อง (ต่อ 1 ล้าน token, API ของ Anthropic โดยตรง) [A1]
| โมเดล | Input | Cache write 5 นาที | Cache read | Output | Batch (in/out) |
|---|---|---|---|---|---|
| Haiku 5.5 (prompt ≤ 100K token) | 0.10 | 0.125 | 0.01 | 0.50 | 0.05 / 0.25 |
| Haiku 5.5 (prompt > 100K token) | 0.50 | 0.625 | 0.05 | 2.50 | 0.25 / 1.25 |
| Sonnet 5.5 | 2.00 | 2.50 | 0.10 | 10.00 | 1.00 / 5.00 |
| Opus 5.5 | 4.00 | 5.00 | 0.20 | 20.00 | 2.00 / 10.00 |

- [ข้อเท็จจริง] Haiku 5.5 เป็นโมเดลเดียวที่มีราคาขั้นบันได: request ที่ prompt (รวม cache) เกิน 100,000 token จ่ายราคาสูงทั้ง request [A1]
- [ข้อเท็จจริง] ราคา Haiku 0.10/0.50 ที่ใช้ก่อนหน้า (มาจากเว็บบุคคลที่สาม) **ตรงกับหน้าทางการ** [A1]
- [ข้อเท็จจริง] ถ้าบังคับประมวลผลในสหรัฐ (`inference_geo: "us"`) คูณ 1.1 · ค่าเริ่มต้น global ราคาปกติ [A1]
- [อนุมาน] state ของ HaikuTrader ~4K token ห่างจากเพดาน 100K มาก ไม่ต้องกังวลราคาขั้นสูง · Sonnet แพงกว่า Haiku 20 เท่าทั้ง input และ output

## 5. ประมาณค่า API ของ bridge (คำนวณใหม่ด้วยราคาทางการ)
- [ข้อเท็จจริง] Haiku ใช้ ~4,200 token/ครั้ง · สูงสุด ~96 ครั้ง/วัน (ทุกแท่ง M15) [S1] · แต่ EA ไม่ถามถ้าไม่มีไม้และเปิดไม่ได้ (ข่าว/ชนเพดาน/ช่วงห้ามเปิด) [S1]
- [ช่องว่าง] สัดส่วน input/output จริงต่อ call — ต้องดูจาก `bridge_usage.csv` / `bridge_calls_v2.csv` (มีคอลัมน์ `cost_usd` ที่ CLI รายงาน)
- [อนุมาน] ต้นทุนต่อ call ของ Haiku:
  | สมมติ input / output (token) | USD/ครั้ง | 22 วันเทรด × 96 | 30 วัน × 96 |
  |---|---|---|---|
  | 4,000 / 200 | 0.0005 | 1.06 | 1.44 |
  | 3,500 / 700 | 0.0007 | 1.48 | 2.02 |
  | 3,000 / 1,200 (กรณีคิด/ตอบยาว) | 0.0009 | 1.90 | 2.59 |
  → ราว **1–2.6 USD/เดือน** (ตัวเลขเดิม ~1.6 USD/เดือน อยู่ในช่วงนี้) · ใช้ cache ได้จะถูกลงอีก (cache read 0.01)
- [อนุมาน] Sonnet shadow (เรียกเฉพาะตอน Haiku เปิดไม้) ~4,000 in / 300 out ≈ 0.011 USD/ครั้ง · 1–3 ครั้ง/วันเทรด ≈ 0.25–0.75 USD/เดือน
- [อนุมาน] รวม bridge ทั้งหมดน่าจะ < 4 USD/เดือน → เติมขั้นต่ำ 5 USD อยู่ได้ประมาณ 1.5–4 เดือน (เครดิตหมดอายุ 1 ปี)

## 6. API ใช้ทำอะไรได้บ้าง
ทั่วไป [ข้อเท็จจริง, A1 และเอกสาร Platform]:
- เรียกโมเดลจากโปรแกรมของเราเอง (Messages API) — จัดหมวด/สรุป/ดึงข้อมูล/ตอบเป็น JSON ตาม schema (structured outputs)
- Tool use: ให้โมเดลเรียกฟังก์ชันของเรา · server tools เช่น web search (10 USD/1,000 ครั้ง), web fetch, code execution
- Prompt caching (ประหยัดเมื่อส่งข้อความซ้ำ), Batch API (ลด 50% สำหรับงานไม่เร่ง), Files API, token counting
- Managed Agents (Anthropic รัน agent + sandbox ให้ คิด token + 0.08 USD/ชั่วโมง session)

สำหรับเทรด [อนุมาน]:
- **bridge HaikuTrader**: ทำแบบเดียวกับตอนนี้แต่เรียก API ตรง ไม่ผ่าน CLI → ได้ usage/ราคาแม่นต่อ call, ไม่ชนลิมิตโควตา Pro, ไม่พึ่งการล็อกอินบนเครื่อง Dell, ใช้ structured outputs + prompt caching ได้เต็มที่
- **replay/backtest prompt**: ส่ง `GOLD#_states.jsonl` ย้อนหลังผ่าน Batch API (ครึ่งราคา) เพื่อเทียบ prompt/โมเดลใหม่โดยไม่แตะ demo ที่กำลังเก็บผล (ต้องรอ ≥ 100 ไม้ตามกติกาเดิมก่อนเปลี่ยนของจริง)
- รายงานสรุปรายสัปดาห์อัตโนมัติจาก log
- ข้อจำกัด: API ไม่ได้ทำให้โมเดล "เทรดเก่งขึ้น" · กฎความเสี่ยงยังต้องอยู่ใน EA เท่านั้น

## 7. ถ้าจะย้าย bridge จาก `claude -p` ไป API (ยังไม่ทำ)
- [ข้อเท็จจริง] Tum: อยู่บน Haiku จนครบ ≥ 100 ไม้ก่อนพิจารณาเปลี่ยน · ระหว่างเก็บผลห้ามเปลี่ยน prompt/input ใต้เวอร์ชันเดิม [S1, CLAUDE.md] · Tum สั่ง "รอก่อน" เรื่องเปลี่ยนเป็น API (2026-12-18)
- [อนุมาน] สิ่งที่ต้องทำเมื่อ Tum สั่ง:
  1. Tum สร้างบัญชี Console, เติมเครดิต (ขั้นต่ำ 5 USD), ตั้ง auto-reload หรือ spend limit · สร้าง API key แล้วเก็บเป็น env var บน Dell (ห้ามใส่ใน repo/Drive)
  2. bridge **เวอร์ชันใหม่** (เช่น v0.17) เพราะ v0.16 ลบ API key ออกโดยตั้งใจ — ทางเลือก: (ก) ใช้ `claude -p` เดิมแต่ปล่อย API key ไว้ (แก้น้อยสุด) หรือ (ข) เรียก Messages API ด้วย Python SDK `anthropic` (ต้องติดตั้งเพิ่ม; ปัจจุบัน bridge ใช้ stdlib อย่างเดียว)
  3. คง prompt, schema, model และ effort เดิมทุกตัว เพื่อให้ผลต่อเนื่อง · log ยังเขียน `bridge_calls_v2.csv` และเพิ่มคอลัมน์ว่าเรียกผ่าน API
  4. ทดสอบ `--test` แล้วรันคู่ขนาน (shadow) ช่วงสั้นก่อนสลับ · ตั้ง fallback ถ้าเครดิตหมด (EA ไม่เปิดไม้เมื่อไม่มีคำตอบ > 180 วิ อยู่แล้ว)
- [อนุมาน] จุดที่ต้องระวัง: (1) `claude -p` ผ่าน CLI อาจใส่ system prompt/overhead ต่างจากเรียก API ตรง → token และพฤติกรรมอาจต่างเล็กน้อย ควรนับเป็น "เวอร์ชันใหม่" ในการวัดผล (2) เครดิตหมด = API หยุด → ต้องมีแจ้งเตือน (3) ถ้าวันหนึ่งขึ้น Max เครดิต 100 USD/เดือนใช้กับ bridge ได้เฉพาะเมื่อใช้ API key ของ org ที่ผูก

## สรุปสั้นตอบคำถาม Tum (18/12)
| คำถาม | คำตอบ |
|---|---|
| Pro ไม่มี API ใช่ไหม | ใช่ ไม่มีเครดิต API ต้องจ่าย API แยก [A2][A4][A5] |
| API คิดเงินอย่างไร | ตามจริงต่อ token จากเครดิตเติมล่วงหน้าใน Console [A3] |
| ขั้นต่ำเท่าไหร่ | ซื้อเครดิตขั้นต่ำ 5 USD (+ภาษี) หมดอายุ 1 ปี ไม่คืนเงิน [A1][A3] |
| เครดิต API รวมกับโควตาแชตไหม | ไม่รวม แยกกันทั้งสองทาง [A2] |
| ขึ้น Max ต้องซื้อ API แยกไหม | ไม่ต้อง Max ได้เครดิต API 100 USD/เดือน (ผูก Console org, ไม่ทบเดือน) แต่ใช้ได้กับ API key เท่านั้น ไม่ใช่ Claude Code แบบโต้ตอบ [A2] |
| API ใช้ทำอะไร | ดูข้อ 6 |
