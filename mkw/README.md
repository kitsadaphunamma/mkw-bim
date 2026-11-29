# MKW BIM – เครื่องมือของ MKW Engineering & Solution บน Lapin

repository นี้ fork มาจาก [Lapin](https://github.com/Ciuntuc-BIM-Studio/lapin) (โปรแกรม BIM ฟรี โอเพนซอร์ส MIT ของ Ciuntuc BIM Studio)
งานของ MKW อยู่ในโฟลเดอร์ `mkw/` เท่านั้น ส่วนอื่นเป็นโค้ด Lapin เดิม จึงกด **Sync fork** ดึงอัปเดตจาก Lapin ได้ตลอดโดยไม่ชนกัน

## มีอะไรบ้าง

| โฟลเดอร์ | คืออะไร |
|---|---|
| `tools/MKW_Tools.py` | ปุ่มใน Lapin (My tools กลุ่ม MKW): **Type มาตรฐาน MKW**, **กำแพงกันดิน MKW** (คสล. มีครีบค้ำ ค่าเริ่มต้นกรณี 001 RW02-A1), **ปริมาตรคอนกรีต MKW** – ใช้งานด้วยการกดปุ่ม ไม่ต้องสั่งผ่าน AI |
| `tools/install-mkw-tools.bat` | ติดตั้งปุ่มและแม่แบบเข้า Lapin เดสก์ท็อปบน Windows (`%APPDATA%\ro.ciuntucbimstudio.lapin`) |
| `templates/MKW Template.lapin` | แม่แบบโปรเจกต์: ชั้น ฐานราก −1.50 / ชั้น 1 / ชั้น 2 +3.00 / หลังคา +6.00 + Type มาตรฐาน 23 รายการ |
| `extensions/` | คลังส่วนขยาย MKW สำหรับ File > Extensions… > Catalog… (`index.json`) |

Type มาตรฐาน MKW: ประตู D1–D5 · หน้าต่าง W1–W5 · ผนัง WL1–WL5 (อิฐมอญ อิฐมวลเบา คสล.) · เสา C1–C3 · คาน B1–B3 · พื้น S1–S2

## โปรแกรม MKW BIM (ตัวติดตั้งชื่อ MKW)

Lapin ฉบับแบรนด์ MKW: ชื่อ **MKW BIM** ไอคอน MKW สีน้ำเงิน-ส้ม ใช้ได้ทุกโมดูลเหมือน Lapin (`products/mkw.json`, ไอคอน `desktop/brands/mkw/icons`)
GitHub สร้างตัวติดตั้งให้เองทุกครั้งที่แก้ (`.github/workflows/build-windows-mkw.yml`):
**Actions → Build Windows (MKW BIM) → run ล่าสุด → Artifacts → `mkw-windows-x64`** (มี `MKW BIM_…_x64-setup.exe`, zip พกพา และโฟลเดอร์ `mkw`)
ติดตั้งคู่กับ Lapin เดิมได้ (แยกโปรแกรมและแยกโฟลเดอร์ผู้ใช้ `%APPDATA%\com.mkwsolutionssale.bim`)

## ติดตั้ง (Windows)

1. ติดตั้ง Lapin เดสก์ท็อปจาก https://lapinbim.com/download/ (`Lapin-Windows-x64-setup.exe`) แล้วเปิด 1 ครั้ง
2. ดาวน์โหลด repository นี้ (Code > Download ZIP) แตกไฟล์ แล้วดับเบิลคลิก `mkw/tools/install-mkw-tools.bat`
3. ใน Lapin: File > Preferences > ติ๊ก **Developer extras** → Ctrl+K พิมพ์ `Script` → Mine > MKW_Tools > **Run** ครั้งเดียว
4. ปุ่มขึ้นใน **My tools** กลุ่ม MKW · โปรเจกต์ใหม่: File > New from template… > MKW Template

หรือติดตั้งผ่านคลังส่วนขยาย: File > Extensions… > Catalog… > เลือก `mkw/extensions/index.json` > Install

## เหล็กเสริม (IfcReinforcingBar)

Lapin รุ่นฟรีส่งออกเหล็กเสริมเป็น IFC ไม่ได้ แต่ลิงก์ IFC ที่มีเหล็กได้ (File > Import > Link IFC… แล้ว VV > ติ๊ก Rebar)
MKW สร้างไฟล์ IFC เหล็กจากรายการคำนวณของแต่ละงานแล้วลิงก์เข้าโมเดล (ตัวสร้างอยู่ในชุดคำนวณของแต่ละโครงการ ไม่ได้เผยแพร่ที่นี่)

## สัญญาอนุญาต

โค้ดในโฟลเดอร์ `mkw/` © MKW Engineering & Solution Co., Ltd. เผยแพร่ภายใต้ MIT เช่นเดียวกับ Lapin
Lapin © Ciuntuc BIM Studio – ดู `LICENSE` ที่รากของ repository (ต้องคงข้อความนี้ไว้ตามเงื่อนไข MIT)
