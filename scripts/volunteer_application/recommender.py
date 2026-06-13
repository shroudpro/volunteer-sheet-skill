from __future__ import annotations

from .config import load_ranking_rules
from .models import AdmissionRecord, Recommendation, StudentProfile


def classify_record(record: AdmissionRecord, student_rank: int | None) -> tuple[str, str, str]:
    if not student_rank or not record.min_rank:
        return "待定", "待核验", "缺少用户位次或往年最低位次，无法计算概率。"
    rules = load_ranking_rules().get("default", {})
    ratio = record.min_rank / student_rank
    for key in ["rush", "match", "safe"]:
        rule = rules.get(key, {})
        if float(rule.get("min_ratio", 0)) <= ratio < float(rule.get("max_ratio", 0)):
            label = str(rule.get("label", "待定"))
            probability = f"{rule.get('min_probability')}%-{rule.get('max_probability')}%"
            basis = f"往年最低位次/用户位次={ratio:.2f}；{rule.get('note', '')}"
            return label, probability, basis
    return "待定", "待核验", f"位次比例 {ratio:.2f} 未落入默认冲稳保区间，需人工复核。"


def rank_records(profile: StudentProfile, records: list[AdmissionRecord]) -> list[Recommendation]:
    ranked_records = sorted(
        records,
        key=lambda item: (
            {"冲": 0, "稳": 1, "保": 2, "待定": 3}.get(classify_record(item, profile.rank)[0], 3),
            item.min_rank or 10**12,
            item.school_name,
            item.major_name,
        ),
    )
    recommendations: list[Recommendation] = []
    for index, record in enumerate(ranked_records, start=1):
        level, probability, basis = classify_record(record, profile.rank)
        verification = record.verification_status
        if record.source_tier == "T3" and "待核验" not in verification:
            verification = (verification + "；" if verification else "") + "T3来源，需二次核验"
        if not record.source_url and "待补充来源" not in verification:
            verification = (verification + "；" if verification else "") + "待补充来源"
        recommendations.append(
            Recommendation(
                level=level, order=index, school_name=record.school_name, school_code=record.school_code,
                major_name=record.major_name, major_code=record.major_code, year=record.year,
                min_score=record.min_score, min_rank=record.min_rank, plan_count=record.plan_count,
                probability=probability, probability_basis=basis, special_policy=record.special_policy,
                duration=record.duration, tuition=record.tuition, subject_requirement=record.subject_requirement,
                school_level=record.school_level, school_feature=record.school_feature,
                employment_direction=record.employment_direction, source_url=record.source_url,
                verification_status=verification, risk_note=record.risk_note,
            )
        )
    return recommendations
