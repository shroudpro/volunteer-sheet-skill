# 联网 Agent 志愿填报工作流

本 skill 默认 agent 可以联网搜索，但没有浏览器插件、没有默认 skills。脚本只做数据结构化、排序、出表和验证；具体事实必须由 agent 联网查证后写入 `work/*.json`。

## 1. 先收集用户必要信息

运行模板生成：

```powershell
conda run -n base python scripts/run.py init-profile
```

让用户填写 `input/profile.xlsx`，至少补齐：

- 省份、高考年份、分数、全省位次、科类/选科。
- 家庭条件、学费承受能力、是否农村/专项资格。
- 城市偏好、省内外偏好、是否接受读研。
- 是否接受师范、医学、警校、提前批、中外合作。
- 专业偏好、不可接受专业、是否就业优先。

读取用户画像：

```powershell
conda run -n base python scripts/run.py extract-profile --input input\profile.xlsx
```

生成：

```text
work/student_profile.json
```

## 2. 必须联网检索的数据

对用户所在省份和目标方向，检索并写入：

- `work/policy_notes.json`
  - 本省当年批次线。
  - 志愿填报规则。
  - 提前批、专项计划、公费师范、地方专项、高校专项等政策。
  - 新高考转换年份和往年数据口径变化。
- `work/admission_records.json`
  - 院校名称、院校代码。
  - 专业/专业类、专业代码。
  - 往年最低录取分数、最低录取位次、年份。
  - 计划招生数。
  - 学制、学费、选科要求。
  - 特殊招生政策：公费师范、提前批、大类招生、实验班、中外合作、专项计划等。
  - 院校层次和特色。
  - 就业方向简析。
  - 数据来源 URL、来源名称、来源等级、核验状态。

## 3. 数据源等级

- `T1`：省教育考试院、教育部阳光高考、学校官网招生网。具体录取数据和政策优先采用。
- `T2`：掌上高考、中国教育在线、各省招生考试信息网。可以引用，关键数字建议与 T1 交叉验证。
- `T3`：高考100、赶考猫、志愿填报类 APP。只能作补充，必须标注待核验。
- `T4`：自媒体、营销号、百度知道、SEO 内容站。不可作为唯一来源。

具体录取分数、位次、招生代码不能没有来源。只有单一来源时，`verification_status` 写“单一来源，待二次核验”。

## 4. JSON 格式

`work/policy_notes.json`：

```json
[
  {
    "province": "山东",
    "year": 2026,
    "batch": "普通类常规批",
    "title": "山东新高考3+3专业+院校平行志愿",
    "detail": "普通类常规批按专业(类)+院校填报，正式数量以当年考试院文件为准。",
    "source_url": "https://www.sdzk.cn/",
    "source_tier": "T1",
    "verification_status": "待按当年考试院文件复核"
  }
]
```

`work/admission_records.json`：

```json
[
  {
    "school_name": "山东师范大学",
    "school_code": "10445",
    "major_name": "汉语言文学（师范类）",
    "major_code": "050101",
    "province": "山东",
    "year": 2025,
    "batch": "普通类常规批",
    "subject_requirement": "不限/以当年招生计划为准",
    "min_score": 580,
    "min_rank": 32000,
    "plan_count": 120,
    "tuition": "5280元/年",
    "duration": "四年",
    "special_policy": "师范类",
    "school_level": "省属重点师范大学",
    "school_feature": "师范底盘强，省内教师系统认可度高",
    "employment_direction": "中小学教师、考编、读研后教育系统",
    "source_url": "https://www.sdzk.cn/",
    "source_name": "山东省教育招生考试院",
    "source_tier": "T1",
    "verification_status": "示例数据，正式使用需替换为真实来源",
    "risk_note": "师范类需关注教师编制竞争和地域"
  }
]
```

## 5. 运行脚本

```powershell
conda run -n base python scripts/run.py merge-research
conda run -n base python scripts/run.py rank
conda run -n base python scripts/run.py build-xlsx
conda run -n base python scripts/run.py validate
```

输出：

```text
output/志愿填报冲稳保推荐表.xlsx
```

## 6. 质量底线

- 不编造院校代码、专业代码、最低分、最低位次。
- 不把旧高考分数和新高考分数直接比较，优先用位次。
- 冲稳保推荐必须能追溯到来源 URL。
- `冲`、`稳`、`保` 是 `层次` 列里的分组类别，不是三个单独志愿；每个类别下应保留多条院校-专业志愿，除非真实数据不足。
- 高收费、中外合作、提前批、公费师范、专项计划必须单独标注。
- 如果数据不够，宁可留空或标注“待补充”，不能用经验补数字。
