"""
Seed script — يملأ قاعدة البيانات بـ 100 موظف تجريبي (بيانات واقعية) عشان تجرب
الواجهة على حجم بيانات حقيقي بدل ما تدخلهم يدوي واحد واحد.

الاستخدام:
    python seed_data.py            # يضيف 100 موظف فوق الموجود
    python seed_data.py --reset    # يمسح كل الموظفين الحاليين ويبدأ من جديد
"""

import random
import sys
from models import EmployeeManager

FIRST_NAMES = [
    "أحمد", "محمد", "محمود", "مصطفى", "عمر", "علي", "حسن", "حسين",
    "كريم", "خالد", "طارق", "شريف", "ياسر", "وليد", "عادل", "سامح",
    "إبراهيم", "يوسف", "عبدالله", "عبدالرحمن", "أمير", "هشام", "رامي", "سيد",
    "فاطمة", "مريم", "سارة", "نور", "ياسمين", "منى", "دينا", "هبة",
    "إيمان", "رانيا", "نهى", "ريهام", "أسماء", "شيماء", "سلمى", "آية",
]

LAST_NAMES = [
    "السيد", "عبدالعزيز", "إبراهيم", "حسنين", "الشريف", "منصور", "فؤاد",
    "جمال", "عبدالغني", "الجندي", "زكريا", "حلمي", "عثمان", "توفيق",
    "رزق", "الديب", "سلامة", "نصار", "عبدالمجيد", "متولي", "الحداد",
    "فهمي", "عبدالوهاب", "رمضان", "قناوي", "شعبان", "البنا", "خليفة",
]

DEPARTMENTS = [
    "Production", "Maintenance", "Quality Control", "Logistics",
    "Packaging", "HR", "Finance", "Security", "Warehouse", "Engineering",
]


def make_employees(n=100):
    people = []
    used_names = set()
    while len(people) < n:
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        if name in used_names:
            continue
        used_names.add(name)

        age = random.randint(20, 60)
        department = random.choice(DEPARTMENTS)

        # رواتب واقعية تقريبًا حسب القسم (بالجنيه المصري، أرقام تقريبية للتجربة فقط)
        base = {
            "Production": (6000, 11000),
            "Maintenance": (7000, 13000),
            "Quality Control": (7000, 12000),
            "Logistics": (6500, 11500),
            "Packaging": (5500, 9500),
            "HR": (8000, 15000),
            "Finance": (9000, 17000),
            "Security": (5000, 8500),
            "Warehouse": (6000, 10500),
            "Engineering": (10000, 20000),
        }[department]
        salary = random.randint(*base)

        people.append((name, age, salary, department))
    return people


def main():
    reset = "--reset" in sys.argv
    manager = EmployeeManager()

    if reset:
        existing = manager.list_employees()
        for emp in existing:
            manager.delete_employee_by_id(emp.id)
        print(f"تم حذف {len(existing)} موظف قديم.")

    people = make_employees(100)
    for name, age, salary, department in people:
        manager.add_employee(name, age, salary, department)

    total = len(manager.list_employees())
    print(f"تم إضافة {len(people)} موظف جديد. إجمالي الموظفين الآن: {total}")


if __name__ == "__main__":
    main()
