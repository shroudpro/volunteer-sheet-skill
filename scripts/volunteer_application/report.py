from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.table import Table, TableStyleInfo

from .models import ResearchDataset


RECOMMENDATION_HEADERS = [
    "层次", "序号", "院校名称", "院校代码", "专业/专业类", "专业代码", "数据年份",
    "往年最低分", "往年最低位次", "计划招生数", "录取概率", "概率依据", "特殊政策",
    "学制", "学费", "选科要求", "院校层次", "院校特色", "就业方向简析", "数据来源",
    "核验状态", "风险提示",
]

RAW_HEADERS = [
    "院校名称", "院校代码", "专业/专业类", "专业代码", "省份", "年份", "批次", "选科要求",
    "最低分", "最低位次", "计划招生数", "学费", "学制", "特殊政策", "院校层次", "院校特色",
    "就业方向", "来源名称", "来源等级", "来源URL", "核验状态", "风险提示",
]

WIDTHS = {
    "层次": 8, "序号": 8, "院校名称": 18, "院校代码": 12, "专业/专业类": 26, "专业代码": 14,
    "数据年份": 12, "往年最低分": 12, "往年最低位次": 14, "计划招生数": 12, "录取概率": 12,
    "概率依据": 42, "特殊政策": 26, "学制": 10, "学费": 16, "选科要求": 22,
    "院校层次": 18, "院校特色": 34, "就业方向简析": 42, "数据来源": 44,
    "核验状态": 24, "风险提示": 36, "项目": 22, "内容": 68, "标题": 30, "详情": 70,
    "来源URL": 44, "来源名称": 22, "来源等级": 12, "批次": 20, "年份": 10, "省份": 12,
    "最低分": 10, "最低位次": 14, "就业方向": 42,
}


def asdict_model(model: Any) -> dict[str, Any]:
    return model.model_dump()


def profile_rows(dataset: ResearchDataset) -> list[list[Any]]:
    profile = asdict_model(dataset.profile)
    labels = {
        "province": "省份", "exam_year": "高考年份", "score": "分数", "rank": "全省位次",
        "subject_type": "科类/首选科目", "selected_subjects": "选科", "family_condition": "家庭条件",
        "tuition_budget": "学费承受能力", "rural_or_special_eligibility": "农村/专项资格",
        "city_preference": "城市偏好", "province_preference": "省内外偏好",
        "accept_postgraduate": "是否接受读研", "accept_normal": "是否接受师范",
        "accept_medical": "是否接受医学", "accept_police": "是否接受警校",
        "accept_early_batch": "是否接受提前批", "accept_sino_foreign": "是否接受中外合作",
        "major_preferences": "专业方向偏好", "rejected_majors": "不可接受专业",
        "employment_priority": "是否优先就业", "notes": "备注",
    }
    return [[label, profile.get(key, "")] for key, label in labels.items()]


def recommendation_rows(dataset: ResearchDataset) -> list[list[Any]]:
    rows = []
    for item in dataset.recommendations:
        rows.append([
            item.level, item.order, item.school_name, item.school_code, item.major_name, item.major_code,
            item.year, item.min_score, item.min_rank, item.plan_count, item.probability,
            item.probability_basis, item.special_policy, item.duration, item.tuition, item.subject_requirement,
            item.school_level, item.school_feature, item.employment_direction, item.source_url,
            item.verification_status, item.risk_note,
        ])
    return rows


def raw_rows(dataset: ResearchDataset) -> list[list[Any]]:
    rows = []
    for item in dataset.admission_records:
        rows.append([
            item.school_name, item.school_code, item.major_name, item.major_code, item.province, item.year,
            item.batch, item.subject_requirement, item.min_score, item.min_rank, item.plan_count, item.tuition,
            item.duration, item.special_policy, item.school_level, item.school_feature, item.employment_direction,
            item.source_name, item.source_tier, item.source_url, item.verification_status, item.risk_note,
        ])
    return rows


def policy_rows(dataset: ResearchDataset) -> list[list[Any]]:
    return [
        [item.province, item.year, item.batch, item.title, item.detail, item.source_tier, item.source_url, item.verification_status]
        for item in dataset.policy_notes
    ]


def source_rows(dataset: ResearchDataset) -> list[list[Any]]:
    seen = set()
    rows = []
    for item in dataset.admission_records:
        key = (item.source_url, item.source_name)
        if key in seen:
            continue
        seen.add(key)
        rows.append([item.source_name, item.source_tier, item.source_url, item.verification_status, item.risk_note])
    for item in dataset.policy_notes:
        key = (item.source_url, item.title)
        if key in seen:
            continue
        seen.add(key)
        rows.append([item.title, item.source_tier, item.source_url, item.verification_status, "政策来源"])
    return rows


def apply_style(ws, headers: list[str], table_name: str) -> None:
    fill = PatternFill("solid", fgColor="1F4E78")
    font = Font(color="FFFFFF", bold=True)
    border = Border(
        left=Side(style="thin", color="D9D9D9"), right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"), bottom=Side(style="thin", color="D9D9D9"),
    )
    for cell in ws[1]:
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = border
    for row in ws.iter_rows(min_row=2):
        max_lines = 1
        for cell in row:
            header = headers[cell.column - 1]
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            cell.border = border
            width = WIDTHS.get(header, 20)
            max_lines = max(max_lines, len(str(cell.value or "")) // max(10, int(width * 1.4)) + 1)
        ws.row_dimensions[row[0].row].height = min(240, max(28, max_lines * 18))
    for index, header in enumerate(headers, start=1):
        ws.column_dimensions[ws.cell(row=1, column=index).column_letter].width = WIDTHS.get(header, 18)
    ws.freeze_panes = "A2"
    if ws.max_row >= 2:
        ref = f"A1:{ws.cell(row=ws.max_row, column=ws.max_column).coordinate}"
        table = Table(displayName=table_name, ref=ref)
        table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True, showColumnStripes=False)
        ws.add_table(table)


def append_sheet(workbook: Workbook, title: str, headers: list[str], rows: list[list[Any]], table_name: str) -> None:
    ws = workbook.create_sheet(title)
    ws.append(headers)
    for row in rows:
        ws.append(row)
    apply_style(ws, headers, table_name)


def build_workbook(dataset: ResearchDataset, output_path: Path) -> None:
    workbook = Workbook()
    workbook.remove(workbook.active)
    append_sheet(workbook, "用户画像", ["项目", "内容"], profile_rows(dataset), "ProfileTable")
    append_sheet(
        workbook, "政策与批次",
        ["省份", "年份", "批次", "标题", "详情", "来源等级", "来源URL", "核验状态"],
        policy_rows(dataset), "PolicyTable",
    )
    append_sheet(workbook, "冲稳保推荐", RECOMMENDATION_HEADERS, recommendation_rows(dataset), "RecommendationTable")
    append_sheet(workbook, "原始录取数据", RAW_HEADERS, raw_rows(dataset), "RawAdmissionTable")
    append_sheet(
        workbook, "院校与专业说明",
        ["院校名称", "专业/专业类", "院校层次", "院校特色", "就业方向简析", "学制", "学费"],
        [[r[2], r[4], r[16], r[17], r[18], r[13], r[14]] for r in recommendation_rows(dataset)],
        "CollegeMajorTable",
    )
    append_sheet(workbook, "来源清单", ["来源名称", "来源等级", "来源URL", "核验状态", "备注"], source_rows(dataset), "SourceTable")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(output_path)


def validate_workbook(path: Path) -> list[str]:
    errors: list[str] = []
    workbook = load_workbook(path, read_only=True, data_only=True)
    required = ["用户画像", "政策与批次", "冲稳保推荐", "原始录取数据", "院校与专业说明", "来源清单"]
    for sheet_name in required:
        if sheet_name not in workbook.sheetnames:
            errors.append(f"缺少 sheet：{sheet_name}")
    if "冲稳保推荐" in workbook.sheetnames:
        ws = workbook["冲稳保推荐"]
        headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]
        missing = [header for header in RECOMMENDATION_HEADERS if header not in headers]
        if missing:
            errors.append(f"冲稳保推荐缺少列：{missing}")
        seen = set()
        for row in ws.iter_rows(min_row=2, values_only=True):
            record = dict(zip(headers, row))
            key = (record.get("院校名称"), record.get("专业/专业类"))
            if key in seen:
                errors.append(f"重复志愿：{key[0]} {key[1]}")
            seen.add(key)
            for field in ["院校代码", "专业代码", "往年最低分", "往年最低位次", "数据来源"]:
                if record.get(field) in (None, ""):
                    errors.append(f"{key[0]} {key[1]} 缺少核心字段：{field}")
    pattern = re.compile(r"^\s*$")
    return errors
