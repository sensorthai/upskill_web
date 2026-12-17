#!/usr/bin/env python3
"""
Up-Skill Asia — Automated 2-Day Article Generator
Generates a new Thai article on Future Skills (AI, IoT, Robotics, Digital Transformation)
every 2 days and updates articles.json for the website.

Usage:
  python generate_article.py          # Generates a new article if >= 2 days since last post (or initializes)
  python generate_article.py --force  # Forces generation of the next article immediately

Optional:
  Set GEMINI_API_KEY in environment to generate fresh AI-written articles via Gemini API;
  otherwise uses the built-in curated Thai Future Skills topic library.
"""

import argparse
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone

BKK_TZ = timezone(timedelta(hours=7))
ARTICLES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "articles.json")

THAI_MONTHS = [
    "", "ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.",
    "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."
]


def format_thai_date(dt: datetime) -> str:
    return f"{dt.day} {THAI_MONTHS[dt.month]} {dt.year}"


CURATED_LIBRARY = [
    {
        "category": "AI Agent",
        "group": "AI Agent / Bot / ASI",
        "icon": "workflow",
        "gradient": "from-navy-950 via-royal-700 to-cyan-500",
        "readTime": "6 นาที",
        "relatedCourseNum": 4,
        "title": "AI Agent Architecture: 4 องค์ประกอบหลักของระบบ Agent ที่คิด วางแผน และลงมือทำได้เอง",
        "summary": "เจาะลึกสถาปัตยกรรมเบื้องหลัง AI Agent ยุคใหม่ ตั้งแต่ Reasoning/Planning, Memory, Tool Use ไปจนถึงการเชื่อมต่อ API องค์กร",
        "content": [
            "สิ่งที่ทำให้ AI Agent แตกต่างจากโมเดลภาษาทั่วไปคือความสามารถในการรับเป้าหมายปลายทาง แตกเป็นขั้นตอนย่อย (Planning) และเลือกใช้เครื่องมือ (Tool Use) เช่น ค้นหาฐานข้อมูล ส่งอีเมล หรืออัปเดตระบบ ERP ได้ด้วยตนเอง",
            "สถาปัตยกรรมของ AI Agent ระดับองค์กรประกอบด้วย 4 เสาหลัก ได้แก่ (1) LLM Core ที่ทำหน้าที่คิดและวางแผน (2) Short-term & Long-term Memory สำหรับจำบริบทงาน (3) Tool & API Connectors สำหรับลงมือทำงานจริง และ (4) Evaluation & Guardrails สำหรับตรวจทานความถูกต้อง",
            "องค์กรที่เข้าใจโครงสร้างทั้ง 4 ส่วนนี้จะสามารถออกแบบ AI Agent ให้ช่วยลดภาระงานเอกสารและงานประสานงานข้ามระบบได้อย่างแม่นยำและตรวจสอบย้อนหลังได้ทุกขั้นตอน"
        ],
        "takeaways": [
            "AI Agent ประกอบด้วย 4 ส่วน: Planning, Memory, Tool Use และ Guardrails",
            "สามารถเชื่อมต่อ API และระบบงานเดิมขององค์กรเพื่อทำงานหลายขั้นตอนอัตโนมัติ",
            "ควรเริ่มออกแบบจากงานที่มีกติกาชัดเจนและวัดผลเวลาที่ประหยัดได้จริง"
        ]
    },
    {
        "category": "AI Agent",
        "group": "AI Agent / Bot / ASI",
        "icon": "network",
        "gradient": "from-indigo-950 via-royal-600 to-sky-500",
        "readTime": "6 นาที",
        "relatedCourseNum": 4,
        "title": "Multi-Agent Orchestration: เมื่อองค์กรมีทีม AI Agent ทำงานร่วมกันข้ามแผนก",
        "summary": "แนวทางการออกแบบระบบ Multi-Agent ที่แบ่งบทบาทชัดเจน เช่น Research Agent, Analyst Agent และ Reviewer Agent ภายใต้การกำกับของมนุษย์",
        "content": [
            "แทนที่จะบังคับให้ AI ตัวเดียวทำงานซับซ้อนทุกอย่าง องค์กรชั้นนำเริ่มใช้แนวคิด Multi-Agent Orchestration โดยแยก AI Agent ออกเป็นผู้เชี่ยวชาญเฉพาะด้านหลายตัวที่สื่อสารและส่งต่องานกันเหมือนทีมงานจริง",
            "ตัวอย่างเช่น ในงานจัดซื้อหรือวิเคราะห์ตลาด ระบบสามารถใช้ Research Agent รวบรวมข้อมูล, Analyst Agent เปรียบเทียบราคาและเงื่อนไข, และ QA Reviewer Agent ตรวจสอบความถูกต้องตามนโยบายบริษัท ก่อนส่งให้ผู้จัดการอนุมัติ (Human-in-the-loop)",
            "รูปแบบนี้ช่วยลดความผิดพลาด (Hallucination) เพิ่มความโปร่งใสในการตรวจสอบ และทำให้แต่ละแผนกสามารถนำ Agent ไปต่อยอดใช้งานร่วมกันได้ง่ายขึ้น"
        ],
        "takeaways": [
            "แยกบทบาท Agent เฉพาะทางช่วยเพิ่มความแม่นยำมากกว่าใช้ Prompt เดียวยาวๆ",
            "มี Reviewer Agent ช่วยตรวจทานความถูกต้องก่อนส่งถึงมือผู้บริหาร",
            "ผสาน Human-in-the-loop ในขั้นตอนอนุมัติเพื่อความปลอดภัยสูงสุด"
        ]
    },
    {
        "category": "AI Bot vs Agent",
        "group": "AI Agent / Bot / ASI",
        "icon": "bot",
        "gradient": "from-slate-900 via-blue-800 to-cyan-600",
        "readTime": "5 นาที",
        "relatedCourseNum": 4,
        "title": "AI Bot vs AI Agent: ต่างกันอย่างไร และองค์กรควรเลือกสร้างแบบไหนก่อน?",
        "summary": "เปรียบเทียบ Rule-based Bot, RAG Chatbot และ Autonomous AI Agent แบบเข้าใจง่าย พร้อมกรอบตัดสินใจเลือกใช้ให้คุ้มงบที่สุด",
        "content": [
            "หลายองค์กรยังสับสนระหว่าง AI Bot (Chatbot) กับ AI Agent จนบางครั้งลงทุนระบบที่ซับซ้อนเกินความจำเป็น หรือเลือกใช้บอทธรรมดากับงานที่ต้องการการตัดสินใจหลายขั้นตอน",
            "AI Bot เหมาะกับงานตอบคำถามที่พบบ่อย ค้นหาข้อมูลจากเอกสารคู่มือ (RAG) และรับข้อมูลลูกค้าเบื้องต้นแบบรวดเร็ว ส่วน AI Agent เหมาะกับงานที่ต้องวางแผน เชื่อมต่อหลายระบบ คำนวณเปรียบเทียบ และลงมือดำเนินการแทนพนักงาน",
            "แนวทางที่คุ้มค่าที่สุดคือเริ่มต้นด้วย AI Bot สำหรับงานบริการข้อมูล (Quick Win) จากนั้นค่อยยกระดับสู่ AI Agent ในกระบวนการที่มีมูลค่าสูงและซ้ำซ้อน"
        ],
        "takeaways": [
            "AI Bot เด่นเรื่องการตอบคำถามและค้นหาความรู้ (FAQ / RAG) ที่รวดเร็ว",
            "AI Agent เด่นเรื่องการวางแผน เรียกใช้ API และทำงานหลายขั้นตอนอัตโนมัติ",
            "เริ่มจาก AI Bot เป็น Quick Win แล้วค่อยขยายสู่ AI Agent ในงานหลัก"
        ]
    },
    {
        "category": "AI Bot",
        "group": "AI Agent / Bot / ASI",
        "icon": "message-square-code",
        "gradient": "from-emerald-900 via-teal-700 to-cyan-600",
        "readTime": "5 นาที",
        "relatedCourseNum": 2,
        "title": "สร้าง AI Bot สำหรับ LINE OA และบริการลูกค้า 24 ชม. ด้วย RAG และฐานข้อมูลบริษัท",
        "summary": "ยกระดับแชตบอทตอบลูกค้าและพนักงานให้ตอบตรงประเด็นจากคู่มือ ราคา และนโยบายจริงขององค์กร พร้อมส่งต่อเจ้าหน้าที่เมื่อจำเป็น",
        "content": [
            "ในตลาดไทยและเอเชีย ลูกค้าองค์กรและผู้บริโภคจำนวนมากติดต่อผ่าน LINE OA และ Facebook Inbox การใช้ AI Bot ที่เชื่อมต่อเทคนิค Retrieval-Augmented Generation (RAG) ช่วยให้บอทตอบคำถามจากเอกสารจริงของบริษัทได้ตลอด 24 ชั่วโมง",
            "ข้อดีของ RAG AI Bot คือสามารถอัปเดตข้อมูลสินค้า โปรโมชัน หรือระเบียบ HR ได้ทันทีโดยไม่ต้องเทรนโมเดลใหม่ และสามารถอ้างอิงแหล่งที่มาของคำตอบเพื่อลดอาการตอบมั่ว",
            "นอกจากนี้ควรออกแบบระบบ Handover ให้บอทส่งต่อเคสซับซ้อนหรือ Lead คุณภาพสูงไปยังทีมขายพร้อมสรุปบทสนทนาให้อัตโนมัติ"
        ],
        "takeaways": [
            "RAG ช่วยให้ AI Bot ตอบจากข้อมูลจริงของบริษัทและอัปเดตได้ตลอดเวลา",
            "รองรับช่องทางยอดนิยมอย่าง LINE OA, เว็บไซต์ และระบบ Helpdesk ภายใน",
            "ออกแบบระบบส่งต่อเจ้าหน้าที่ (Human Handover) พร้อมสรุปแชตอัตโนมัติ"
        ]
    },
    {
        "category": "AI Coding Agent",
        "group": "AI Agent / Bot / ASI",
        "icon": "terminal",
        "gradient": "from-navy-900 via-indigo-800 to-sky-600",
        "readTime": "5 นาที",
        "relatedCourseNum": 4,
        "title": "AI Coding Agent & Autonomous DevOps: ยุคใหม่ที่ทีม IT ทำงานร่วมกับ AI Agent",
        "summary": "เมื่อ AI Agent ช่วยเขียนโค้ด รันเทสต์ ตรวจสอบช่องโหว่ และแก้บั๊กได้เอง บทบาทของนักพัฒนาและวิศวกรซอฟต์แวร์กำลังเปลี่ยนไปอย่างไร",
        "content": [
            "ทีมพัฒนาซอฟต์แวร์และฝ่าย IT กำลังเข้าสู่ยุคที่ AI Coding Agent ไม่ได้เป็นแค่ตัวช่วยเติมโค้ด (Autocomplete) แต่สามารถอ่านโค้ดทั้งโปรเจกต์ วางแผนแก้ไข รัน Unit Test และตรวจสอบความปลอดภัยได้ในเวลาไม่กี่นาที",
            "ทักษะที่สำคัญที่สุดของนักพัฒนาในยุคนี้จึงย้ายจากการจำไวยากรณ์ภาษาโปรแกรม ไปสู่การออกแบบสถาปัตยกรรมระบบ (System Architecture), การเขียนสเปกที่ชัดเจน, การทำ Code Review และการควบคุมคุณภาพความปลอดภัย",
            "องค์กรที่ฝึกทีม IT ให้ทำงานร่วมกับ AI Coding Agent อย่างมีมาตรฐานจะสามารถส่งมอบฟีเจอร์และโปรเจกต์ดิจิทัลได้เร็วขึ้น 2–4 เท่า"
        ],
        "takeaways": [
            "บทบาททีม IT เปลี่ยนจากผู้เขียนโค้ดเองทั้งหมด สู่ผู้กำกับสถาปัตยกรรมและ QA",
            "ต้องวางมาตรฐาน Code Review, Automated Testing และ Security Scan ควบคู่กัน",
            "ช่วยลด Backlog งาน IT และเร่งเวลาออกสู่ตลาด (Time-to-Market) อย่างชัดเจน"
        ]
    },
    {
        "category": "AI Agent Security",
        "group": "AI Agent / Bot / ASI",
        "icon": "shield-alert",
        "gradient": "from-rose-950 via-navy-900 to-indigo-800",
        "readTime": "6 นาที",
        "relatedCourseNum": 14,
        "title": "AI Agent Security & Guardrails: ป้องกัน Prompt Injection และควบคุมสิทธิ์ AI ในองค์กร",
        "summary": "เมื่อ AI Agent มีสิทธิ์เรียกใช้เครื่องมือและฐานข้อมูลจริง องค์กรต้องวางระบบ Security, Least Privilege และ Audit Trail อย่างไรให้ปลอดภัย",
        "content": [
            "ความสามารถในการลงมือทำของ AI Agent มาพร้อมความเสี่ยงรูปแบบใหม่ เช่น Indirect Prompt Injection ที่แฝงคำสั่งอันตรายมาในอีเมลหรือไฟล์เอกสารเพื่อหลอกให้ Agent ส่งข้อมูลลับออกนอกองค์กร",
            "หลักการป้องกันที่จำเป็นสำหรับองค์กร ได้แก่ การให้สิทธิ์เท่าที่จำเป็น (Least Privilege), การแยกสภาพแวดล้อมทดสอบ (Sandboxing), การบังคับยืนยันโดยมนุษย์ก่อนทำรายการสำคัญ และการบันทึก Audit Log ทุกคำสั่งที่ Agent เรียกใช้",
            "การผสานทีม Cybersecurity เข้ากับทีมพัฒนา AI ตั้งแต่ขั้นตอนออกแบบจะช่วยให้องค์กรใช้ AI Agent ได้อย่างมั่นใจและสอดคล้องกับมาตรฐาน ISO 27001 และ PDPA"
        ],
        "takeaways": [
            "เฝ้าระวังภัย Prompt Injection จากเอกสารและข้อมูลภายนอกที่ Agent อ่าน",
            "บังคับใช้หลัก Least Privilege และ Human Approval สำหรับคำสั่งที่มีผลกระทบสูง",
            "เก็บ Audit Trail ทุกการเรียกใช้ Tool/API เพื่อตรวจสอบย้อนหลังได้ 100%"
        ]
    },
    {
        "category": "AI Superintelligence",
        "group": "AI Agent / Bot / ASI",
        "icon": "sparkles",
        "gradient": "from-purple-950 via-indigo-900 to-cyan-600",
        "readTime": "6 นาที",
        "relatedCourseNum": 5,
        "title": "จาก Narrow AI และ AGI สู่ AI Superintelligence (ASI): เส้นทางวิวัฒนาการที่ผู้บริหารต้องเข้าใจ",
        "summary": "ทำความเข้าใจความแตกต่างระหว่าง Narrow AI, AGI และ AI Superintelligence (ASI) พร้อมสัญญาณการเปลี่ยนแปลงที่จะเกิดขึ้นในทศวรรษหน้า",
        "content": [
            "โลกของปัญญาประดิษฐ์มักถูกแบ่งออกเป็น 3 ระดับหลัก ได้แก่ Narrow AI (AI เฉพาะทางที่เก่งเป็นเรื่องๆ), AGI หรือ Artificial General Intelligence (AI ที่คิดวิเคราะห์ได้หลากหลายเทียบเท่ามนุษย์) และ AI Superintelligence หรือ ASI (ปัญญาประดิษฐ์ที่มีศักยภาพเหนือกว่าสติปัญญามนุษย์ในแทบทุกมิติ)",
            "แม้ปัจจุบันเรายังอยู่ในช่วงเปลี่ยนผ่านจาก Narrow AI สู่ระบบ Agentic AI ที่มีความสามารถใกล้เคียงผู้เชี่ยวชาญมากขึ้นเรื่อยๆ แต่ความเร็วของการพัฒนาโมเดลแบบ Reasoning และ Self-Improving ทำให้ผู้บริหารจำเป็นต้องติดตามแนวโน้มนี้อย่างใกล้ชิด",
            "การวางรากฐานข้อมูล (Data Infrastructure), วัฒนธรรมการเรียนรู้ และธรรมาภิบาล AI ตั้งแต่วันนี้ คือการเตรียมองค์กรให้พร้อมรับมือทุกระดับความก้าวหน้าในอนาคต"
        ],
        "takeaways": [
            "เข้าใจ 3 ระดับวิวัฒนาการ: Narrow AI → AGI → AI Superintelligence (ASI)",
            "ระบบ Reasoning & Agentic AI คือสะพานเชื่อมสำคัญในยุคปัจจุบัน",
            "องค์กรต้องเร่งสร้าง Data Readiness และ AI Literacy ตั้งแต่วันนี้"
        ]
    },
    {
        "category": "AI Superintelligence",
        "group": "AI Agent / Bot / ASI",
        "icon": "brain",
        "gradient": "from-navy-950 via-purple-800 to-ambercta-600",
        "readTime": "6 นาที",
        "relatedCourseNum": 5,
        "title": "AI Superintelligence (ASI) กับอนาคตตลาดแรงงาน: 5 ทักษะมนุษย์ที่ AI แทนไม่ได้",
        "summary": "เมื่อ AI ฉลาดขึ้นอย่างก้าวกระโดด บุคลากรและเยาวชนต้องพัฒนาทักษะใดเพื่อให้เป็นผู้กำกับเทคโนโลยี ไม่ใช่ผู้ถูกแทนที่",
        "content": [
            "คำถามที่พบบ่อยที่สุดทั้งจากผู้บริหาร พนักงาน และผู้ปกครองคือ หาก AI พัฒนาไปถึงระดับ Superintelligence งานแบบไหนจะอยู่รอดและทักษะอะไรจะมีค่ามากที่สุด",
            "ทักษะ 5 ด้านที่ยังคงเป็นข้อได้เปรียบของมนุษย์ ได้แก่ (1) การตั้งโจทย์และวิจารณญาณเชิงกลยุทธ์ (2) ความเข้าอกเข้าใจและความไว้วางใจระหว่างมนุษย์ (Empathy & Trust) (3) การตัดสินใจเชิงจริยธรรมและความรับผิดชอบ (4) ความคิดสร้างสรรค์ข้ามศาสตร์ และ (5) การบูรณาการเทคโนโลยีเข้ากับโลกกายภาพ (Robotics & AIoT)",
            "การเรียนรู้ตลอดชีวิต (Lifelong Upskilling) และการฝึกทำงานร่วมกับ AI ในฐานะ 'ผู้กำกับระบบ' จะเป็นทักษะพื้นฐานใหม่ของคนทำงานทุกสายอาชีพ"
        ],
        "takeaways": [
            "งานที่ทำซ้ำตามกติกาจะถูกแทนที่ด้วย AI Agent อย่างรวดเร็ว",
            "ทักษะการตั้งโจทย์, Empathy, จริยธรรม และ Strategic Judgment จะมีค่าสูงขึ้น",
            "ฝึกเป็นผู้กำกับและออกแบบระบบร่วมกับ AI (Human–AI Collaboration)"
        ]
    },
    {
        "category": "ASI Governance",
        "group": "AI Agent / Bot / ASI",
        "icon": "scale",
        "gradient": "from-slate-900 via-indigo-900 to-emerald-700",
        "readTime": "5 นาที",
        "relatedCourseNum": 11,
        "title": "AI Alignment & Governance ในยุค Superintelligence: กรอบกำกับดูแลสำหรับบอร์ดบริหาร",
        "summary": "เจาะลึกแนวคิด AI Safety, Alignment, Transparency และความรับผิดชอบของคณะกรรมการบริษัทเมื่อใช้ AI อัตโนมัติระดับสูง",
        "content": [
            "ยิ่งระบบ AI มีความฉลาดและอำนาจในการตัดสินใจอัตโนมัติมากเท่าไร ประเด็นเรื่อง AI Alignment หรือการทำให้เป้าหมายของ AI สอดคล้องกับค่านิยม จริยธรรม และผลประโยชน์ของมนุษย์ยิ่งทวีความสำคัญมากขึ้นเท่านั้น",
            "ในระดับองค์กร คณะกรรมการและผู้บริหารจำเป็นต้องจัดตั้งคณะทำงาน AI Governance เพื่อกำหนดเกณฑ์ความโปร่งใส (Explainability), การตรวจสอบอคติของโมเดล (Bias Audit), และความรับผิดชอบตามกฎหมาย (Accountability)",
            "การวางกรอบธรรมาภิบาล AI ที่ดีไม่ได้เป็นการชะลอนวัตกรรม แต่คือการสร้างความเชื่อมั่นให้ลูกค้า คู่ค้า และหน่วยงานกำกับดูแลเพื่อเติบโตอย่างยั่งยืน"
        ],
        "takeaways": [
            "AI Alignment คือการกำกับให้ระบบ AI ทำงานสอดคล้องกับเป้าหมายและจริยธรรมองค์กร",
            "บอร์ดบริหารควรมีกรอบ AI Governance, Bias Audit และ Accountability ชัดเจน",
            "ธรรมาภิบาล AI ที่เข้มแข็งคือจุดแข็งในการสร้างความไว้วางใจระยะยาว"
        ]
    },
    {
        "category": "Agentic Enterprise",
        "group": "AI Agent / Bot / ASI",
        "icon": "rocket",
        "gradient": "from-navy-900 via-royal-700 to-ambercta-500",
        "readTime": "6 นาที",
        "relatedCourseNum": 5,
        "title": "Roadmap 3 ระยะ: เปลี่ยนองค์กรไทยสู่ Agentic Enterprise เพื่อรับมือยุค Superintelligence",
        "summary": "แผนปฏิบัติการที่ทำได้จริงตั้งแต่ Phase 1 (AI Productivity) → Phase 2 (Agentic Workflows) → Phase 3 (Human–AI Superteam)",
        "content": [
            "การทรานส์ฟอร์มองค์กรสู่ยุค AI Agent และเตรียมพร้อมรับยุค Superintelligence ไม่สามารถทำได้ในชั่วข้ามคืน แต่ต้องเดินตาม Roadmap 3 ระยะอย่างเป็นระบบ",
            "ระยะที่ 1 (เดือน 1–3): สร้าง AI Literacy และ Generative AI Productivity ให้พนักงานทุกแผนกใช้งานอย่างปลอดภัย | ระยะที่ 2 (เดือน 4–8): พัฒนา AI Bot (RAG) และ AI Agent เชื่อมต่อกระบวนการหลักพร้อมวัด ROI | ระยะที่ 3 (เดือน 9–12+): ยกระดับสู่ Agentic Enterprise ที่มนุษย์และ Multi-Agent ทำงานร่วมกันเป็น Superteam",
            "Up-Skill Academy พร้อมเป็นพันธมิตรเคียงข้างองค์กรตั้งแต่การวาง Roadmap ฝึกอบรม Workshop สร้าง Prototype ไปจนถึงการต่อยอดเป็นระบบใช้งานจริง"
        ],
        "takeaways": [
            "Phase 1: ปูพื้นฐาน AI Literacy & Productivity ให้พนักงานทุกแผนก",
            "Phase 2: สร้าง RAG AI Bot และ AI Agent ในกระบวนการหลักที่วัด ROI ได้",
            "Phase 3: พัฒนาองค์กรสู่ Agentic Enterprise ที่มี Human–AI Superteam"
        ]
    },
    {
        "category": "AI & Automation",
        "group": "AI & Data",
        "icon": "bot",
        "gradient": "from-navy-900 via-royal-700 to-cyan-600",
        "readTime": "5 นาที",
        "relatedCourseNum": 1,
        "title": "5 ทักษะ Generative AI ที่องค์กรในเอเชียต้องการมากที่สุดในปี 2026–2027",
        "summary": "เจาะลึกความเปลี่ยนแปลงของตลาดแรงงาน เมื่อองค์กรต้องการผู้ที่ออกแบบ Workflow ร่วมกับ AI Agent ได้จริง ไม่ใช่แค่แชตถาม-ตอบทั่วไป",
        "content": [
            "ในปี 2026–2027 การใช้ Generative AI ในองค์กรได้ก้าวข้ามขั้นทดลองสู่การบูรณาการเข้ากับกระบวนการทำงานหลัก (Core Business Workflow) องค์กรชั้นนำมองหาบุคลากรที่ออกแบบระบบการทำงานร่วมกับ AI ได้อย่างแม่นยำและปลอดภัย",
            "ทักษะ 5 ด้านที่เป็นที่ต้องการสูงสุด ได้แก่ Structured Prompt Engineering, การเชื่อมต่อข้อมูลองค์กรผ่าน RAG, AI Workflow Automation แบบ No-Code, AI Governance และความสามารถในการวัดผล ROI ของโครงการ AI",
            "วิธีพัฒนาทักษะให้เห็นผลเร็วที่สุดคือการจัด Workshop เชิงปฏิบัติการที่ใช้เอกสารและโจทย์จริงของแต่ละแผนก เพื่อให้พนักงานสร้าง AI Assistant กลับไปลดเวลางานซ้ำซ้อนได้ทันที"
        ],
        "takeaways": [
            "เปลี่ยนจากการใช้ AI ถาม-ตอบ สู่การออกแบบ Workflow Automation",
            "พัฒนา Prompt Engineering ควบคู่กับ AI Governance",
            "เริ่มจากโครงการ Quick Win ที่ลดเวลางานซ้ำได้ 30–50%"
        ]
    },
    {
        "category": "Smart Factory",
        "group": "IoT & Robotics",
        "icon": "factory",
        "gradient": "from-slate-900 via-navy-800 to-emerald-700",
        "readTime": "6 นาที",
        "relatedCourseNum": 7,
        "title": "เริ่มต้น Smart Factory & Predictive Maintenance ด้วย IoT และ AI",
        "summary": "แนวทางการติดเซนเซอร์และสร้างระบบแจ้งเตือนความผิดปกติเครื่องจักรด้วยงบประมาณที่จับต้องได้สำหรับโรงงานยุคใหม่",
        "content": [
            "ปัญหาเครื่องจักรหยุดทำงานกะทันหัน (Unplanned Downtime) คือต้นทุนแฝงมหาศาลของโรงงาน การเปลี่ยนจาก Reactive Maintenance มาสู่ Predictive Maintenance ด้วย IoT และ AI จึงเป็นหัวใจของ Industry 4.0",
            "โรงงานสามารถเริ่มต้นได้จากการติดเซนเซอร์วัดความสั่นสะเทือน อุณหภูมิ และกระแสไฟฟ้า ร่วมกับบอร์ด ESP32 ส่งข้อมูลผ่าน MQTT ขึ้น Dashboard ติดตามแบบเรียลไทม์โดยไม่ต้องเปลี่ยนเครื่องจักรเดิม",
            "เมื่อเก็บข้อมูลต่อเนื่อง ทีมวิศวกรสามารถใช้โมเดล AI Anomaly Detection แจ้งเตือนล่วงหน้าก่อนเครื่องจักรเสียหาย ช่วยวางแผนซ่อมบำรุงและยกระดับค่า OEE ได้อย่างชัดเจน"
        ],
        "takeaways": [
            "อัปเกรดเครื่องจักรเดิมด้วยเซนเซอร์ IoT + MQTT ได้ทันที",
            "ติดตามพลังงานและความสั่นสะเทือนแบบเรียลไทม์",
            "ใช้ AI Anomaly Detection ลด Unplanned Downtime"
        ]
    },
    {
        "category": "HR & L&D Strategy",
        "group": "Business & ESG",
        "icon": "compass",
        "gradient": "from-indigo-950 via-royal-700 to-ambercta-600",
        "readTime": "4 นาที",
        "relatedCourseNum": 5,
        "title": "คู่มือ HR & L&D: วางแผนงบ Upskill AI & Digital ให้คุ้มค่า ROI",
        "summary": "วิธีประเมิน Skill Gap อย่างเป็นระบบ พร้อมกรอบการแบ่งหลักสูตรสำหรับผู้บริหาร พนักงานสำนักงาน และทีมวิศวกร",
        "content": [
            "ความท้าทายสำคัญของฝ่าย HR และ L&D คือการใช้งบประมาณฝึกอบรมให้เกิดการเปลี่ยนแปลงพฤติกรรมการทำงานจริง ไม่ใช่เพียงการเข้าฟังสัมมนาแล้วจบไป",
            "แนวทางที่ได้ผลที่สุดคือการทำ Training Needs Analysis (TNA) ก่อนอบรม แบ่งผู้เรียนตามบทบาท 3 กลุ่ม (ผู้บริหาร, พนักงานสำนักงาน, ทีมเทคนิค) และกำหนดชิ้นงานต้นแบบ (Action Plan / Prototype) เป็นเกณฑ์วัดผล",
            "การติดตามผลหลังอบรม 30–60 วันร่วมกับหัวหน้างานจะช่วยให้องค์กรเห็นผลลัพธ์เชิงธุรกิจและคำนวณความคุ้มค่า (ROI) ได้อย่างเป็นรูปธรรม"
        ],
        "takeaways": [
            "ทำ TNA และ Pre/Post Test เชื่อมโยงกับเป้าหมายธุรกิจ",
            "แบ่งหลักสูตรตามบทบาทจริง 3 ระดับในองค์กร",
            "วัดผลด้วยผลงาน Workshop และ Follow-up 30–60 วัน"
        ]
    },
    {
        "category": "AI Agents",
        "group": "AI & Data",
        "icon": "workflow",
        "gradient": "from-blue-950 via-royal-600 to-sky-500",
        "readTime": "5 นาที",
        "relatedCourseNum": 4,
        "title": "จาก Chatbot สู่ AI Agents: ก้าวต่อไปของระบบอัตโนมัติในองค์กร",
        "summary": "ทำความเข้าใจความแตกต่างระหว่าง Chatbot ทั่วไปกับ Multi-Agent AI ที่วางแผน เรียกใช้ API และทำงานหลายขั้นตอนได้เอง",
        "content": [
            "ยุคของ Chatbot ตอบคำถามกำลังเปลี่ยนผ่านสู่ยุคของ AI Agents ที่สามารถรับเป้าหมาย แตกงานย่อย เชื่อมต่อระบบองค์กรผ่าน API และดำเนินการอัตโนมัติภายใต้การกำกับดูแลของมนุษย์ (Human-in-the-loop)",
            "องค์กรเริ่มนำ AI Agents มาใช้คัดกรองเอกสารจัดซื้อ ตรวจสอบความผิดปกติรายงานการเงิน และประสานงานข้อมูลลูกค้าระหว่าง CRM กับ ERP แบบอัตโนมัติ",
            "หัวใจสำคัญของการนำ AI Agents ไปใช้จริงคือการวาง Guardrails การจำกัดสิทธิ์เข้าถึงข้อมูล และการทดสอบความถูกต้องก่อนเปิดใช้งานเต็มรูปแบบ"
        ],
        "takeaways": [
            "AI Agent วางแผนและเรียกใช้เครื่องมือทำงานหลายขั้นตอนได้",
            "ต้องมี Human-in-the-loop ในจุดตัดสินใจสำคัญ",
            "เริ่มต้นจากกระบวนการเอกสารที่มีขั้นตอนชัดเจน"
        ]
    },
    {
        "category": "AI Computer Vision",
        "group": "IoT & Robotics",
        "icon": "scan-eye",
        "gradient": "from-cyan-900 via-teal-700 to-emerald-500",
        "readTime": "5 นาที",
        "relatedCourseNum": 8,
        "title": "AI Computer Vision & YOLO: ยกระดับการตรวจสอบคุณภาพ (QC) ในโรงงาน",
        "summary": "เรียนรู้กระบวนการสร้างระบบกล้อง AI ตรวจจับตำหนิชิ้นงานและนับจำนวนสินค้าอัตโนมัติบน Edge AI Device",
        "content": [
            "การตรวจสอบคุณภาพสินค้า (QC) ด้วยสายตามนุษย์มักเกิดความล้าเมื่อทำงานต่อเนื่อง เทคโนโลยี AI Computer Vision โดยเฉพาะโมเดล YOLO ช่วยตรวจจับตำหนิ รอยขีดข่วน และชิ้นส่วนไม่ครบได้แบบเรียลไทม์",
            "ปัจจัยความสำเร็จไม่ได้อยู่ที่โค้ดที่ซับซ้อน แต่อยู่ที่การเตรียม Dataset ภาพที่หลากหลาย การจัดแสงกล้องให้คงที่ การทำ Image Annotation และการรันบน Edge AI Camera เพื่อลดความหน่วงและเก็บข้อมูลไว้ในโรงงาน",
            "ทีมวิศวกรสามารถสร้าง AI Vision Prototype ได้ภายในเวิร์กชอป 2 วันเพื่อทดสอบบนสายการผลิตจริงก่อนลงทุนขยายผล"
        ],
        "takeaways": [
            "Dataset และสภาพแสงมีผลต่อความแม่นยำมากที่สุด",
            "รันบน Edge AI เพื่อความเร็วและความปลอดภัยข้อมูล",
            "ประยุกต์ใช้ได้ทั้งงาน QC, นับสินค้า และตรวจความปลอดภัย PPE"
        ]
    },
    {
        "category": "Robotics & AIoT",
        "group": "IoT & Robotics",
        "icon": "cpu",
        "gradient": "from-navy-950 via-indigo-800 to-purple-600",
        "readTime": "6 นาที",
        "relatedCourseNum": 10,
        "title": "บูรณาการ AI + IoT + Robotics (AIoT): สร้างนวัตกรรมองค์กรยุคอัตโนมัติ",
        "summary": "เมื่อเซนเซอร์ IoT ปัญญาประดิษฐ์ และหุ่นยนต์ทำงานร่วมกัน เกิดเป็น Smart Warehouse, Smart Building และระบบอัตโนมัติยุคใหม่",
        "content": [
            "นวัตกรรมแห่งอนาคตเกิดจากการผสาน 3 เทคโนโลยีเข้าด้วยกัน ได้แก่ IoT (ประสาทสัมผัสรับข้อมูล), AI (สมองวิเคราะห์ตัดสินใจ) และ Robotics (กลไกที่ลงมือปฏิบัติจริง)",
            "ภาคอุตสาหกรรมเริ่มนำ AIoT ไปสร้างหุ่นยนต์ขนส่งในคลังสินค้าอัจฉริยะ ระบบจัดการพลังงานอาคารอัตโนมัติ และระบบเฝ้าระวังความปลอดภัยที่แจ้งเตือนผ่าน Cloud ทันที",
            "การให้ทีม R&D และวิศวกรได้ฝึกสร้าง Smart Technology Prototype ครบวงจรจะช่วยย่นระยะเวลาจากไอเดียสู่โครงการใช้งานจริงในองค์กร"
        ],
        "takeaways": [
            "AIoT = IoT (รับรู้) + AI (คิดวิเคราะห์) + Robotics (ลงมือทำ)",
            "เหมาะสำหรับทีม R&D, Innovation และวิศวกรโรงงาน",
            "ต่อยอดจาก Prototype 2 วันสู่ระบบใช้งานจริงได้"
        ]
    },
    {
        "category": "Data & BI",
        "group": "AI & Data",
        "icon": "bar-chart-3",
        "gradient": "from-sky-900 via-royal-700 to-cyan-500",
        "readTime": "5 นาที",
        "relatedCourseNum": 3,
        "title": "AI Data Analytics: เปลี่ยนข้อมูลดิบเป็น Dashboard พยากรณ์ธุรกิจได้ในไม่กี่นาที",
        "summary": "เทคนิคการใช้ AI วิเคราะห์ยอดขาย ตรวจจับความผิดปกติของต้นทุน และออกแบบ Business Intelligence Dashboard เพื่อผู้บริหาร",
        "content": [
            "หลายองค์กรมีข้อมูลมหาศาลในไฟล์ Excel และระบบ ERP แต่ต้องใช้เวลานานในการจัดทำรายงาน ปัจจุบัน AI Data Analytics ช่วยทำความสะอาดข้อมูลและค้นหาอินไซต์ได้เร็วขึ้นหลายเท่า",
            "นอกจากการดูผลย้อนหลังแล้ว AI ยังช่วยพยากรณ์ยอดขาย (Predictive Forecasting) วิเคราะห์กำไรรายสินค้า และแจ้งเตือนความผิดปกติของต้นทุนได้ทันท่วงที",
            "การพัฒนาทักษะ Data Literacy และ Data Storytelling ให้ผู้จัดการทุกแผนกจะช่วยยกระดับความแม่นยำในการตัดสินใจทั้งองค์กร"
        ],
        "takeaways": [
            "ใช้ AI ช่วยเตรียมข้อมูลและหาอินไซต์ได้รวดเร็ว",
            "ออกแบบ Dashboard ที่ผู้บริหารเข้าใจใน 10 วินาที",
            "ต่อยอดสู่ Predictive Forecasting พยากรณ์ยอดขายล่วงหน้า"
        ]
    },
    {
        "category": "PDPA & Governance",
        "group": "Cyber & PDPA",
        "icon": "shield-check",
        "gradient": "from-navy-900 via-blue-800 to-cyan-700",
        "readTime": "5 นาที",
        "relatedCourseNum": 11,
        "title": "PDPA กับการใช้งาน Generative AI ในองค์กร: สิ่งที่ผู้บริหารและ DPO ต้องรู้",
        "summary": "ป้องกันความเสี่ยงข้อมูลลูกค้ารั่วไหลเมื่อพนักงานนำข้อมูลบริษัทไปใส่ในเครื่องมือ AI พร้อมกรอบ PDPA Governance ที่ใช้ได้จริง",
        "content": [
            "เมื่อพนักงานนำเอกสารสัญญา รายชื่อลูกค้า หรือข้อมูล HR ไปป้อนให้เครื่องมือ AI สาธารณะโดยไม่มีนโยบายควบคุม องค์กรอาจเสี่ยงละเมิด พ.ร.บ. คุ้มครองข้อมูลส่วนบุคคล (PDPA) โดยไม่รู้ตัว",
            "ผู้บริหารและ DPO ควรกำหนดนโยบาย Acceptable AI Use Policy แยกประเภทข้อมูลที่ห้ามนำเข้า AI สาธารณะ จัดทำ DPIA สำหรับระบบ AI ใหม่ และเลือกใช้ Enterprise AI ที่ไม่นำข้อมูลไปเทรนต่อ",
            "การสร้างความเข้าใจทั้งระดับผู้บริหารและพนักงานปฏิบัติการคือเกราะป้องกันที่ดีที่สุดในการใช้ AI อย่างปลอดภัยและถูกกฎหมาย"
        ],
        "takeaways": [
            "ห้ามนำข้อมูลส่วนบุคคลหรือข้อมูลอ่อนไหวเข้า AI สาธารณะ",
            "จัดทำนโยบาย AI Governance ควบคู่กับ PDPA Compliance",
            "ซ้อมแผนรับมือเหตุข้อมูลรั่วไหล (Data Breach Response)"
        ]
    },
    {
        "category": "PDPA Practical",
        "group": "Cyber & PDPA",
        "icon": "file-check",
        "gradient": "from-slate-800 via-royal-700 to-sky-600",
        "readTime": "4 นาที",
        "relatedCourseNum": 12,
        "title": "7 ข้อควรระวังด้าน PDPA ในงานประจำวันของฝ่าย HR, ขาย, การตลาด และ Admin",
        "summary": "เช็กลิสต์ภาคปฏิบัติในการเก็บ ใช้ และส่งต่อข้อมูลลูกค้า–พนักงาน ทั้งทางอีเมล แชต LINE และไฟล์ Excel อย่างถูกกฎหมาย",
        "content": [
            "เหตุข้อมูลส่วนบุคคลรั่วไหลส่วนใหญ่มักเกิดจากความเคยชินในงานประจำวัน เช่น การส่งไฟล์รายชื่อลูกค้าผิดกลุ่มแชต การเก็บบัตรประชาชนโดยไม่ขีดฆ่าข้อมูลอ่อนไหว หรือการส่งอีเมลแบบ CC แทน BCC",
            "พนักงานทุกแผนกควรเข้าใจหลักการขอความยินยอม (Consent), ระยะเวลาจัดเก็บข้อมูล (Retention), การจัดการคำร้องขอใช้สิทธิเจ้าของข้อมูล (DSAR) และการปกป้องไฟล์ด้วยรหัสผ่าน",
            "การอบรมด้วยกรณีศึกษาจริงของแต่ละแผนกและจัดทำ PDPA Checklist ประจำโต๊ะทำงานจะช่วยลดความผิดพลาดได้อย่างมีนัยสำคัญ"
        ],
        "takeaways": [
            "ระวังข้อมูลอ่อนไหว (ศาสนา, สุขภาพ, ประวัติอาชญากรรม) เป็นพิเศษ",
            "ใช้ BCC เสมอเมื่อส่งอีเมลถึงบุคคลภายนอกจำนวนมาก",
            "จัดทำ PDPA Checklist เฉพาะสำหรับแต่ละแผนก"
        ]
    },
    {
        "category": "Cybersecurity",
        "group": "Cyber & PDPA",
        "icon": "shield-alert",
        "gradient": "from-rose-950 via-navy-900 to-royal-700",
        "readTime": "5 นาที",
        "relatedCourseNum": 13,
        "title": "รู้เท่าทันภัยไซเบอร์ยุค AI: Phishing, Deepfake และ Ransomware ที่พนักงานต้องระวัง",
        "summary": "มิจฉาชีพใช้ AI สร้างอีเมลปลอมและเสียง/วิดีโอ Deepfake แนบเนียนขึ้น พนักงานทุกคนคือด่านหน้าสำคัญในการปกป้ององค์กร",
        "content": [
            "ภัยคุกคามไซเบอร์ยุคใหม่ถูกยกระดับด้วย AI ทำให้อีเมล Phishing มีภาษาไทยที่เป็นธรรมชาติและเจาะจงตัวบุคคลมากขึ้น รวมถึงการปลอมเสียงหรือวิดีโอผู้บริหาร (Deepfake) เพื่อหลอกให้โอนเงิน",
            "เกราะป้องกันพื้นฐานที่พนักงานทุกคนต้องทำเป็นนิสัยคือ การเปิดใช้งาน MFA ทุกบัญชี ไม่ใช้รหัสผ่านซ้ำ ตรวจสอบผู้ส่งและลิงก์ก่อนคลิก และยืนยันคำสั่งทางการเงินผ่านช่องทางที่สองเสมอ",
            "การฝึกซ้อมจำลองเหตุการณ์ Phishing และกำหนดช่องทางแจ้งเหตุผิดปกติที่รวดเร็วจะช่วยหยุดยั้งความเสียหายก่อนลุกลามทั้งระบบ"
        ],
        "takeaways": [
            "เปิดใช้ MFA และจัดการรหัสผ่านอย่างปลอดภัยทุกบัญชี",
            "ยืนยันคำสั่งโอนเงินหรือส่งข้อมูลลับผ่านช่องทางที่สองเสมอ",
            "สร้างวัฒนธรรมแจ้งเหตุผิดปกติทันทีโดยไม่ลังเล"
        ]
    },
    {
        "category": "Enterprise Security",
        "group": "Cyber & PDPA",
        "icon": "lock",
        "gradient": "from-navy-950 via-slate-800 to-cyan-800",
        "readTime": "6 นาที",
        "relatedCourseNum": 14,
        "title": "Zero Trust & Incident Response: วางระบบรับมือวิกฤตไซเบอร์ตามมาตรฐาน NIST / ISO 27001",
        "summary": "แนวทางสำหรับผู้บริหาร IT และทีมวิศวกรในการประเมินความเสี่ยง Cloud, AI และ OT/IoT พร้อมซ้อมแผน Tabletop Exercise",
        "content": [
            "แนวคิดความปลอดภัยแบบเดิมที่เชื่อถือทุกอุปกรณ์ภายในเครือข่ายไม่เพียงพออีกต่อไปในยุค Cloud และ Hybrid Work องค์กรชั้นนำจึงปรับสู่สถาปัตยกรรม Zero Trust (Never Trust, Always Verify)",
            "โดยเฉพาะโรงงานที่มีระบบ OT และอุปกรณ์ IoT เชื่อมต่ออินเทอร์เน็ต จำเป็นต้องทำ Network Segmentation, Vulnerability Management และเชื่อมโยงแผนรับมือเหตุฉุกเฉินไซเบอร์ (IRP) เข้ากับแผนความต่อเนื่องทางธุรกิจ (BCP)",
            "การซ้อมแผนบนโต๊ะ (Tabletop Cyber Crisis Exercise) ปีละ 1–2 ครั้งช่วยให้ทีม IT ผู้บริหาร และฝ่ายสื่อสารรู้บทบาทหน้าที่ทันทีเมื่อเกิดเหตุจริง"
        ],
        "takeaways": [
            "นำกรอบ NIST CSF / ISO 27001 และ Zero Trust มาปรับใช้",
            "แยกเครือข่าย OT/IoT ออกจากเครือข่ายสำนักงานอย่างชัดเจน",
            "ซ้อม Tabletop Exercise เพื่อทดสอบความพร้อมทีมรับมือเหตุฉุกเฉิน"
        ]
    },
    {
        "category": "Project Management",
        "group": "Business & ESG",
        "icon": "kanban",
        "gradient": "from-royal-900 via-blue-700 to-cyan-600",
        "readTime": "5 นาที",
        "relatedCourseNum": 15,
        "title": "Hybrid Project Management: ผสาน Waterfall และ Agile ให้โครงการองค์กรส่งมอบตรงเวลา",
        "summary": "เทคนิคการวาง Project Charter, WBS, Risk Register และใช้ AI ช่วยติดตามความคืบหน้าโครงการลดปัญหา Scope Creep",
        "content": [
            "โครงการในองค์กรขนาดใหญ่มักมีกรอบงบประมาณและกำหนดส่งชัดเจนแบบ Waterfall แต่ความต้องการของลูกค้าและเทคโนโลยีเปลี่ยนเร็วแบบ Agile แนวทาง Hybrid Project Management จึงตอบโจทย์ที่สุด",
            "หัวใจของการบริหารโครงการให้สำเร็จคือการเขียน Project Charter ที่ชัดตั้งแต่ต้น แตกงานด้วย WBS ประเมินความเสี่ยงด้วย Risk Register และใช้ Sprint Review สั้นๆ เพื่อรับ Feedback ต่อเนื่อง",
            "ปัจจุบัน Project Manager ยังสามารถใช้ AI ช่วยร่าง WBS สรุปรายงานสถานะโครงการ และแจ้งเตือนความเสี่ยงด้านเวลาและทรัพยากรได้รวดเร็วขึ้นมาก"
        ],
        "takeaways": [
            "ใช้ Hybrid PM ผสานความชัดเจนของ Waterfall กับความยืดหยุ่นของ Agile",
            "ป้องกัน Scope Creep ด้วย Project Charter และ Change Control",
            "ใช้ AI ช่วยจัดทำ WBS และสรุปรายงานสถานะโครงการ"
        ]
    },
    {
        "category": "Leadership",
        "group": "Business & ESG",
        "icon": "crown",
        "gradient": "from-navy-900 via-indigo-800 to-ambercta-600",
        "readTime": "5 นาที",
        "relatedCourseNum": 5,
        "title": "Strategic Leadership & Change Management: นำทีมผ่านยุค AI Transformation อย่างราบรื่น",
        "summary": "ทำไมโครงการเปลี่ยนแปลงในองค์กรกว่า 70% จึงสะดุด? เรียนรู้การวิเคราะห์ Stakeholder Map และวิธีลดแรงต้านในทีม",
        "content": [
            "อุปสรรคใหญ่ที่สุดของการนำเทคโนโลยีและ AI เข้ามาใช้ในองค์กรไม่ใช่เรื่องซอฟต์แวร์ แต่คือความกังวลและแรงต้านการเปลี่ยนแปลงของบุคลากร",
            "ผู้นำยุคใหม่ต้องใช้เครื่องมือ Change Impact Map และ Stakeholder Analysis เพื่อสื่อสารให้ชัดว่าเทคโนโลยีเข้ามา 'เสริมศักยภาพ' ไม่ใช่เข้ามาแทนที่ พร้อมสร้างพื้นที่ปลอดภัยในการทดลองเรียนรู้",
            "การตั้งเป้าหมาย Quick Win ใน 90 วันแรกและให้ผู้จัดการระดับกลางทำหน้าที่โค้ชทีมด้วย GROW Model จะช่วยให้การเปลี่ยนแปลงเกิดขึ้นจริงอย่างยั่งยืน"
        ],
        "takeaways": [
            "สื่อสารวิสัยทัศน์การเปลี่ยนแปลงให้ชัด ลดความกังวลในทีม",
            "วิเคราะห์ Stakeholder และออกแบบแผนสื่อสารเฉพาะกลุ่ม",
            "ใช้ Coaching (GROW Model) พัฒนาทีมอย่างต่อเนื่อง"
        ]
    },
    {
        "category": "Business Innovation",
        "group": "Business & ESG",
        "icon": "lightbulb",
        "gradient": "from-amber-700 via-orange-600 to-rose-600",
        "readTime": "5 นาที",
        "relatedCourseNum": 2,
        "title": "Design Thinking for Business Innovation: เปลี่ยน Pain Point ลูกค้าเป็นผลิตภัณฑ์ใหม่",
        "summary": "เจาะลึก 5 ขั้นตอน Empathize–Define–Ideate–Prototype–Test เพื่อสร้างต้นแบบและทดสอบตลาดก่อนลงทุนจริง",
        "content": [
            "หลายองค์กรเสียเวลาและงบประมาณสร้างฟีเจอร์หรือบริการที่ลูกค้าไม่ได้ต้องการ Design Thinking ช่วยแก้ปัญหานี้ด้วยการเริ่มต้นจากความเข้าใจผู้ใช้จริง (Empathy)",
            "ทีมงานจะได้ฝึกทำ Customer Journey Map เพื่อระบุจุดติดขัดที่แท้จริง กำหนด Problem Statement ที่คมชัด ระดมไอเดีย และสร้าง Low-Fidelity Prototype เพื่อนำไปทดสอบรับ Feedback จากลูกค้าจริงอย่างรวดเร็ว",
            "เมื่อผสาน Design Thinking เข้ากับเครื่องมือ AI สำหรับสร้างภาพและต้นแบบ จะช่วยย่นเวลาการทดสอบแนวคิดใหม่จากหลายเดือนเหลือเพียงไม่กี่วัน"
        ],
        "takeaways": [
            "เริ่มจาก Pain Point ของลูกค้าจริงก่อนคิดโซลูชัน",
            "ทำ Low-Fidelity Prototype ทดสอบเร็วและปรับปรุงก่อนลงทุนใหญ่",
            "ผสาน AI ช่วยเร่งขั้นตอน Ideation และ Prototyping"
        ]
    },
    {
        "category": "Business Strategy",
        "group": "Business & ESG",
        "icon": "layout-dashboard",
        "gradient": "from-indigo-900 via-purple-700 to-royal-600",
        "readTime": "4 นาที",
        "relatedCourseNum": 5,
        "title": "ทบทวนโมเดลธุรกิจด้วย Business Model Canvas (BMC) ในยุคเศรษฐกิจดิจิทัล",
        "summary": "เครื่องมือหน้าเดียวที่ช่วยให้ผู้บริหารและทีม BD มองเห็นทั้ง Value Proposition, ช่องทางรายได้, โครงสร้างต้นทุน และจุดปรับตัว",
        "content": [
            "เมื่อพฤติกรรมลูกค้าเปลี่ยนเร็ว โมเดลธุรกิจที่เคยทำกำไรในอดีตอาจไม่เพียงพอในอีก 3 ปีข้างหน้า Business Model Canvas (BMC) ช่วยให้ทั้งทีมเห็นภาพรวมธุรกิจ 9 องค์ประกอบบนกระดาษแผ่นเดียว",
            "เวิร์กชอป BMC ที่ดีจะพาทีมตั้งคำถามเชิงกลยุทธ์เรื่อง Value Proposition ที่แตกต่าง โมเดลรายได้ใหม่แบบ Subscription/Service และพันธมิตรเทคโนโลยีที่ช่วยลดต้นทุน",
            "ผลลัพธ์ที่ได้คือแผนภาพโมเดลธุรกิจพร้อมสมมติฐานสำคัญที่นำไปทดสอบกับลูกค้ากลุ่มเป้าหมายได้ทันที"
        ],
        "takeaways": [
            "มองเห็นภาพรวม 9 องค์ประกอบธุรกิจในหน้าเดียว",
            "เชื่อมโยง Value Proposition ให้ตรงกับ Customer Segments",
            "กำหนดสมมติฐานเพื่อทดสอบความเป็นไปได้ทางธุรกิจ"
        ]
    },
    {
        "category": "ESG & Net Zero",
        "group": "Business & ESG",
        "icon": "leaf",
        "gradient": "from-emerald-900 via-teal-700 to-green-600",
        "readTime": "6 นาที",
        "relatedCourseNum": 7,
        "title": "ESG, Carbon Footprint & Net Zero: เริ่มต้นเก็บข้อมูล Scope 1, 2, 3 สำหรับองค์กรไทย",
        "summary": "ทำความเข้าใจแรงกดดันจากตลาดโลกและห่วงโซ่อุปทาน พร้อมขั้นตอนเริ่มต้นทำ Carbon Inventory และแผนลดการปล่อยก๊าซเรือนกระจก",
        "content": [
            "ESG และเป้าหมาย Net Zero ไม่ใช่แค่เรื่องภาพลักษณ์องค์กรอีกต่อไป แต่เป็นเงื่อนไขสำคัญในการส่งออก การเข้าถึงสินเชื่อสีเขียว (Green Finance) และการคัดเลือกคู่ค้าของบริษัทข้ามชาติ",
            "ก้าวแรกขององค์กรคือการทำความเข้าใจ GHG Protocol และการเก็บข้อมูลกิจกรรม (Activity Data) ใน Scope 1 (การเผาไหม้ตรง), Scope 2 (ไฟฟ้าที่ใช้) และ Scope 3 (ห่วงโซ่อุปทาน)",
            "การผสานระบบ IoT Energy Monitoring เข้ากับแผน ESG ช่วยให้โรงงานและอาคารสำนักงานติดตามการใช้พลังงานและวางมาตรการลดคาร์บอนที่ประหยัดต้นทุนได้พร้อมกัน"
        ],
        "takeaways": [
            "เข้าใจโครงสร้างการปล่อยก๊าซเรือนกระจก Scope 1, 2 และ 3",
            "เริ่มจัดเก็บ Activity Data ด้านพลังงานและซัพพลายเชนอย่างเป็นระบบ",
            "ใช้ IoT Energy Monitoring ช่วยลดทั้งค่าไฟและคาร์บอนฟุตพริ้นท์"
        ]
    },
    {
        "category": "Finance Skills",
        "group": "Business & ESG",
        "icon": "calculator",
        "gradient": "from-slate-900 via-royal-800 to-ambercta-600",
        "readTime": "5 นาที",
        "relatedCourseNum": 3,
        "title": "Finance for Non-Finance Managers: อ่านงบการเงิน 3 งบเพื่อการตัดสินใจทางธุรกิจ",
        "summary": "ทักษะการเงินจำเป็นสำหรับผู้จัดการและ Project Owner ในการวิเคราะห์ต้นทุน กำไร กระแสเงินสด และความคุ้มค่าการลงทุน",
        "content": [
            "ผู้จัดการฝ่ายปฏิบัติการ การตลาด หรือ IT ไม่จำเป็นต้องทำบัญชีเอง แต่จำเป็นต้องอ่านงบการเงิน 3 งบหลัก (งบกำไรขาดทุน, งบแสดงฐานะการเงิน, งบกระแสเงินสด) เพื่อสื่อสารกับผู้บริหารและฝ่ายการเงินให้เข้าใจตรงกัน",
            "ความเข้าใจเรื่องโครงสร้างต้นทุนคงที่–ต้นทุนผันแปร, Gross Margin, จุดคุ้มทุน และกระแสเงินสด ช่วยให้หัวหน้างานจัดทำงบประมาณ (Budgeting) และคัดเลือกโครงการลงทุนได้อย่างมีเหตุผล",
            "เมื่อเชื่อมโยงข้อมูลการเงินเข้ากับ BI Dashboard ผู้จัดการจะสามารถติดตาม Variance และปรับแผนธุรกิจได้ทันท่วงที"
        ],
        "takeaways": [
            "เข้าใจความเชื่อมโยงของงบกำไรขาดทุน งบดุล และงบกระแสเงินสด",
            "แยกแยะกำไรทางบัญชีกับกระแสเงินสดจริงของธุรกิจ",
            "ใช้ตัวชี้วัดทางการเงินประกอบการเสนอขออนุมัติโครงการ"
        ]
    },
    {
        "category": "Operational Excellence",
        "group": "IoT & Robotics",
        "icon": "settings",
        "gradient": "from-cyan-950 via-navy-800 to-teal-700",
        "readTime": "5 นาที",
        "relatedCourseNum": 7,
        "title": "Lean Management & Kaizen: ลดความสูญเปล่า 8 ประการในสำนักงานและโรงงาน",
        "summary": "ประยุกต์ใช้หลัก Lean, Value Stream Mapping และ PDCA เพื่อลดขั้นตอนซ้ำซ้อนและเพิ่มความเร็วในการส่งมอบงาน",
        "content": [
            "ก่อนนำระบบ Automation หรือ AI เข้ามาใช้ องค์กรควรกำจัดความสูญเปล่า (8 Wastes) ในกระบวนการทำงานเดิมก่อนด้วยหลัก Lean Management และ Kaizen",
            "การทำ Current-State Value Stream Mapping ช่วยให้ทีมมองเห็นคอขวด เวลารอคอย และงานแก้ไขซ้ำซ้อนทั้งในสายการผลิตและงานเอกสารสำนักงาน",
            "เมื่อปรับปรุงกระบวนการให้กระชับแล้ว จึงต่อยอดด้วย Digital Workflow และ AI Automation จะช่วยเพิ่มผลิตภาพได้อย่างก้าวกระโดด"
        ],
        "takeaways": [
            "ระบุและลดความสูญเปล่า 8 ประการ (DOWNTIME) ก่อนทำ Automation",
            "สร้างวัฒนธรรม Kaizen ปรับปรุงงานเล็กๆ อย่างต่อเนื่องด้วย PDCA",
            "ใช้ Value Stream Mapping ค้นหาคอขวดและ Quick Wins"
        ]
    },
    {
        "category": "IoT Architecture",
        "group": "IoT & Robotics",
        "icon": "wifi",
        "gradient": "from-blue-950 via-cyan-800 to-teal-600",
        "readTime": "5 นาที",
        "relatedCourseNum": 6,
        "title": "ออกแบบระบบ IoT ด้วย ESP32 และ MQTT: จากอุปกรณ์ทดลองสู่ Smart Business",
        "summary": "เจาะลึกเหตุผลที่ ESP32 และโปรโตคอล MQTT กลายเป็นมาตรฐานยอดนิยมสำหรับระบบ Smart Building, Smart Farm และ Monitoring",
        "content": [
            "การพัฒนาระบบ IoT ในปัจจุบันมีต้นทุนที่เข้าถึงได้ง่ายขึ้นมากด้วยไมโครคอนโทรลเลอร์ ESP32 ที่รองรับทั้ง Wi-Fi และ Bluetooth Low Energy (BLE) ในตัว พร้อมเชื่อมต่อเซนเซอร์ได้หลากหลาย",
            "โปรโตคอล MQTT แบบ Publish/Subscribe ช่วยให้การส่งข้อมูลจากอุปกรณ์จำนวนมากขึ้น Cloud Dashboard ทำได้รวดเร็ว ใช้แบนด์วิดท์ต่ำ และเสถียรแม้ในสภาพเครือข่ายจำกัด",
            "ผู้เรียนที่เข้าใจตั้งแต่ระดับ Hardware, Firmware, Network ไปจนถึง Cloud Dashboard จะสามารถออกแบบและต่อยอดโซลูชัน Smart Business ให้องค์กรได้จริง"
        ],
        "takeaways": [
            "ESP32 รองรับ Wi-Fi/BLE ครบจบในชิปเดียว ประหยัดต้นทุน",
            "MQTT เหมาะกับการสื่อสารข้อมูลเซนเซอร์จำนวนมากแบบเรียลไทม์",
            "สามารถขยายจากต้นแบบสู่ระบบ Industrial IoT ได้"
        ]
    },
    {
        "category": "STEM & TCAS Portfolio",
        "group": "Education & Student",
        "icon": "graduation-cap",
        "gradient": "from-teal-900 via-emerald-700 to-cyan-600",
        "readTime": "5 นาที",
        "relatedCourseNum": 9,
        "title": "แนวทางเตรียม TCAS รอบ Portfolio สายวิศวะและคอมพิวเตอร์ ด้วยโครงงาน AI & Robotics",
        "summary": "คำแนะนำสำหรับผู้ปกครองและนักเรียน ป.4–ม.6 ในการเลือกคอร์สเรียนเสริม 10–20 ชม. เพื่อสร้างชิ้นงานจริงที่โดดเด่นกว่าใคร",
        "content": [
            "การคัดเลือกเข้าศึกษาต่อระดับมหาวิทยาลัยในรอบ Portfolio คณะวิศวกรรมศาสตร์ วิทยาการคอมพิวเตอร์ และ AI ให้ความสำคัญกับ 'ชิ้นงานจริงและกระบวนการคิดแก้ปัญหา' มากกว่าเกียรติบัตรเข้าร่วมกิจกรรมทั่วไป",
            "นักเรียนระดับ ป.4–ม.3 ควรเริ่มปูพื้นฐานจากการคิดเชิงคำนวณ micro:bit และ Python ส่วนระดับ ม.4–ม.6 ควรต่อยอดสู่โครงงาน Smart IoT (ESP32), AI Computer Vision หรือหุ่นยนต์อัตโนมัติที่มีการเก็บผลทดสอบจริง",
            "การเรียนเสริมแบบกลุ่มเล็ก 4–5 คนในวันเสาร์–อาทิตย์ช่วยให้ผู้เรียนได้ลงมือทำจริง ปรึกษาวิศวกรอย่างใกล้ชิด และมีชิ้นงานต้นแบบพร้อมนำเสนอใน Portfolio อย่างมั่นใจ"
        ],
        "takeaways": [
            "เน้นสร้างชิ้นงานต้นแบบที่แก้ปัญหาได้จริงและอธิบายหลักการทำงานได้",
            "วางแผนต่อยอดทักษะตามช่วงวัย: micro:bit → Python → IoT → AI Vision",
            "จัดกลุ่มเรียนเสริม 4–5 คน เสาร์–อาทิตย์ เพื่อฝึกปฏิบัติอย่างใกล้ชิด"
        ]
    }
]


def load_articles():
    if os.path.exists(ARTICLES_FILE):
        with open(ARTICLES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def save_articles(data):
    with open(ARTICLES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def generate_via_gemini(next_id: int, date_str: str, iso_date: str):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None
    prompt = (
        "สร้างบทความภาษาไทยสั้นเชิงมืออาชีพ 1 บทความ เกี่ยวกับเทรนด์ทักษะแห่งอนาคตด้าน "
        "AI, IoT, Smart Factory, Robotics หรือ Digital Transformation สำหรับองค์กรในเอเชีย "
        "ตอบกลับเป็น JSON Object เท่านั้นที่มีคีย์: "
        "title, category, summary, readTime (เช่น '5 นาที'), relatedCourseNum (1-10), "
        "content (array 3 ย่อหน้า), takeaways (array 3 ข้อ)"
    )
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            text = result["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(text)
            return {
                "id": next_id,
                "date": date_str,
                "isoDate": iso_date,
                "category": parsed.get("category", "AI & Future Skills"),
                "icon": "sparkles",
                "gradient": "from-navy-900 via-royal-700 to-cyan-600",
                "readTime": parsed.get("readTime", "5 นาที"),
                "relatedCourseNum": int(parsed.get("relatedCourseNum", 1)),
                "title": parsed["title"],
                "summary": parsed["summary"],
                "content": parsed["content"],
                "takeaways": parsed["takeaways"],
                "source": "gemini-auto"
            }
    except Exception as exc:
        print(f"[WARN] Gemini API fallback to curated library: {exc}")
        return None


def main():
    parser = argparse.ArgumentParser(description="Up-Skill Asia 2-Day Article Generator")
    parser.add_argument("--force", action="store_true", help="Force publish next article immediately")
    args = parser.parse_args()

    now = datetime.now(BKK_TZ)
    data = load_articles()

    if data is None:
        # Initialize with 6 articles spaced every 2 days up to today
        initial_articles = []
        for idx in range(len(CURATED_LIBRARY)):
            tpl = CURATED_LIBRARY[idx]
            pub_dt = now - timedelta(days=idx * 2)
            initial_articles.append({
                "id": len(CURATED_LIBRARY) - idx,
                "date": format_thai_date(pub_dt),
                "isoDate": pub_dt.strftime("%Y-%m-%d"),
                "category": tpl["category"],
                "icon": tpl["icon"],
                "gradient": tpl["gradient"],
                "readTime": tpl["readTime"],
                "relatedCourseNum": tpl["relatedCourseNum"],
                "title": tpl["title"],
                "summary": tpl["summary"],
                "content": tpl["content"],
                "takeaways": tpl["takeaways"],
                "source": "curated"
            })
        data = {
            "scheduleDays": 2,
            "lastUpdated": now.isoformat(),
            "nextPublishAt": (now + timedelta(days=2)).isoformat(),
            "cursor": len(CURATED_LIBRARY),
            "articles": initial_articles
        }
        save_articles(data)
        print(f"Initialized {ARTICLES_FILE} with {len(initial_articles)} articles (2-day cadence).")
        return

    last_iso = data["articles"][0]["isoDate"] if data.get("articles") else "2000-01-01"
    last_dt = datetime.strptime(last_iso, "%Y-%m-%d").replace(tzinfo=BKK_TZ)
    days_elapsed = (now.date() - last_dt.date()).days

    if not args.force and days_elapsed < 2:
        print(f"Latest article is from {last_iso} ({days_elapsed} day(s) ago). Next publish in {2 - days_elapsed} day(s).")
        return

    next_id = max((a["id"] for a in data["articles"]), default=0) + 1
    date_str = format_thai_date(now)
    iso_date = now.strftime("%Y-%m-%d")

    new_article = generate_via_gemini(next_id, date_str, iso_date)
    if not new_article:
        cursor = data.get("cursor", len(data["articles"])) % len(CURATED_LIBRARY)
        tpl = CURATED_LIBRARY[cursor]
        new_article = {
            "id": next_id,
            "date": date_str,
            "isoDate": iso_date,
            "category": tpl["category"],
            "icon": tpl["icon"],
            "gradient": tpl["gradient"],
            "readTime": tpl["readTime"],
            "relatedCourseNum": tpl["relatedCourseNum"],
            "title": tpl["title"],
            "summary": tpl["summary"],
            "content": tpl["content"],
            "takeaways": tpl["takeaways"],
            "source": "curated-auto"
        }
        data["cursor"] = cursor + 1

    data["articles"].insert(0, new_article)
    data["lastUpdated"] = now.isoformat()
    data["nextPublishAt"] = (now + timedelta(days=2)).isoformat()
    save_articles(data)
    print(f"Published new article #{next_id}: {new_article['title']} ({date_str})")


if __name__ == "__main__":
    main()
