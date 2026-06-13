from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook, load_workbook

from .models import StudentProfile


PROFILE_FIELDS = [
    ("province", "省份", "山东"),
    ("exam_year", "高考年份", 2026),
    ("score", "高考分数", 554),
    ("rank", "全省位次", 60000),
    ("subject_type", "科类/首选科目", "政史地 / 3+3"),
    ("selected_subjects", "选科", "政治、历史、地理"),
    ("family_condition", "家庭条件", "普通农村家庭"),
    ("tuition_budget", "学费承受能力", "优先公办，谨慎高收费"),
    ("rural_or_special_eligibility", "农村/专项资格", "待确认"),
    ("city_preference", "城市偏好", "优先省内/青岛济南"),
    ("province_preference", "省内外偏好", "优先省内"),
    ("accept_postgraduate", "是否接受读研", "接受"),
    ("accept_normal", "是否接受师范", "接受"),
    ("accept_medical", "是否接受医学", "不优先"),
    ("accept_police", "是否接受警校", "待确认"),
    ("accept_early_batch", "是否接受提前批", "接受但需复核"),
    ("accept_sino_foreign", "是否接受中外合作", "不接受高收费"),
    ("major_preferences", "专业方向偏好", "就业优先"),
    ("rejected_majors", "不可接受专业", ""),
    ("employment_priority", "是否优先就业", "是"),
    ("notes", "备注", ""),
]


def init_profile_template(path: Path) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "用户画像"
    sheet.append(["字段", "填写值", "示例/说明"])
    for key, label, example in PROFILE_FIELDS:
        sheet.append([label, "", example])
    sheet.column_dimensions["A"].width = 24
    sheet.column_dimensions["B"].width = 36
    sheet.column_dimensions["C"].width = 48
    path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(path)


def _coerce_int(value: object) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(float(str(value).strip()))
    except ValueError:
        return None


def extract_profile(path: Path) -> StudentProfile:
    workbook = load_workbook(path, read_only=True, data_only=True)
    sheet = workbook["用户画像"] if "用户画像" in workbook.sheetnames else workbook.active
    values: dict[str, object] = {}
    label_to_key = {label: key for key, label, _ in PROFILE_FIELDS}
    for row in sheet.iter_rows(min_row=2, values_only=True):
        label = str(row[0] or "").strip()
        if label in label_to_key:
            values[label_to_key[label]] = row[1] if row[1] is not None else ""
    for key in ["exam_year", "score", "rank"]:
        values[key] = _coerce_int(values.get(key))
    return StudentProfile(**values)
