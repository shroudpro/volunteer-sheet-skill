# Volunteer Sheet Skill

> 内置张雪峰赛博分身，高考参考志愿填报 Excel 生成 Skill。  
> 用联网 Agent 查证真实数据，用脚本做结构化、分层、校验和出表。
> 绝不凭空捏造、只用权威信息

![Skill](https://img.shields.io/badge/Codex-Skill-111827?style=flat-square)
![Output](https://img.shields.io/badge/Output-XLSX-217346?style=flat-square)
![Data](https://img.shields.io/badge/Data-Source%20Required-blue?style=flat-square)
![Decision](https://img.shields.io/badge/Final%20Decision-User-orange?style=flat-square)

## 它能做什么

`volunteer-sheet-skill` 先用对话的方式让用户提供关键信息：

高考省份、预估分数、选科、兴趣、家庭条件、未来规划、城市偏好等

然后把用户的高考画像和 Agent 联网调研到的录取数据，整理成：

```text
output/志愿填报冲稳保推荐表.xlsx
```
然后用户可以用这个志愿推荐表作为参考进行志愿规划、填报，
也可以进一步与Agent对话进行筛选、优化

核心输出是一个“多志愿”的冲稳保推荐表：

- `冲`、`稳`、`保` 是类别，不是每类只有一个志愿。
- 每一行是一个具体的 `院校 + 专业/专业类`。
- 对山东 3+3 这类 `专业(类)+院校` 模式，必须细到专业粒度。
- 分数、位次、代码、计划数必须带来源；缺来源就标注 `待核验`，不凭空补。

## Demo

![志愿填报冲稳保推荐表 Demo](./DEMO.png)

## 工作簿结构

| Sheet | 内容 |
|---|---|
| `用户画像` | 省份、年份、分数、位次、选科、家庭条件、专业偏好、风险约束 |
| `政策与批次` | 志愿规则、批次线、专项计划、提前批、公费师范等政策说明 |
| `冲稳保推荐` | 核心推荐表，多条 `冲/稳/保` 院校专业志愿 |
| `原始录取数据` | Agent 调研写入的专业录取记录和来源 |
| `院校与专业说明` | 院校层次、特色、就业方向、学制学费 |
| `来源清单` | URL、来源等级、核验状态、备注 |

## 数据原则

这个 Skill 生成的是志愿填报参考表，不替代用户和家庭的最终决策。

| 等级 | 来源类型 | 使用规则 |
|---|---|---|
| `T1` | 省教育考试院、阳光高考、学校官网招生网 | 优先使用，关键数字尽量来自这里 |
| `T2` | 掌上高考、中国教育在线等教育门户 | 可补充，关键位次建议交叉核验 |
| `T3` | 志愿填报类网站 | 只能作补充，必须标注待核验 |
| `T4` | 自媒体、营销号、SEO 内容站 | 不作为唯一来源 |

> 最低分、最低位次、院校代码、专业代码、计划数、学费和特殊政策不能靠经验编。找不到就留空或写 `待补充/待核验`。

## Codex 项目级 Skill 配置

推荐把本目录作为项目级 Skill 放到项目根目录的 `.agents/skills/` 下：

```text
your-project/
  .agents/
    skills/
      volunteer-sheet/
        SKILL.md
        README.md
        scripts/
        references/
        config/
```

PowerShell 示例：

```powershell
New-Item -ItemType Directory -Force .agents\skills | Out-Null
Copy-Item -Recurse volunteer-skills\volunteer-sheet .agents\skills\volunteer-sheet
```

配置后重新打开或刷新 Codex 会话，在请求里点名 `volunteer-sheet` 即可触发，例如：

```text
使用 volunteer-sheet。山东考生，2026 年，政史地，一模 554，
全省位次还不知道，农村家庭，省内优先，就业优先，能接受读研。
请先问我缺什么信息，然后联网查证数据，最后生成冲稳保志愿表 Excel。
```

## 使用流程

在 Skill 目录下运行：

```powershell
conda run -n base python scripts/run.py init-profile
conda run -n base python scripts/run.py extract-profile --input input\profile.xlsx
```

Agent 联网检索后写入：

```text
work/policy_notes.json
work/admission_records.json
```

再执行脚本化阶段：

```powershell
conda run -n base python scripts/run.py merge-research
conda run -n base python scripts/run.py rank
conda run -n base python scripts/run.py build-xlsx
conda run -n base python scripts/run.py validate
```

一键运行脚本化阶段：

```powershell
conda run -n base python scripts/run.py run --input input\profile.xlsx
```

## 对话示例

**用户**

```text
使用 volunteer-sheet，我是山东考生，选科政史地，一模 554，
农村家庭，省内优先，就业优先，能接受读研。帮我做冲稳保志愿表。
```

**Agent**

```text
我先补关键变量：现在缺全省位次、高考年份、学费承受上限、
是否接受师范/法学/提前批/中外合作。没有正式位次时，我只能先做预案。
```

**用户**

```text
2026 年，位次还不知道。公办优先，不考虑高收费中外合作。
师范、法学、财会、考公友好方向都能接受。
```

**Agent**

```text
我会按山东 3+3 专业(类)+院校模式处理。先检索考试院投档表、
一分一段表、招生计划和学校招生章程；每条志愿保留来源。
冲稳保是三类，每类会有多条院校专业，不会只给三个志愿。
```

**最终产物**

```text
output/志愿填报冲稳保推荐表.xlsx
```

## 目录说明

```text
volunteer-sheet/
  SKILL.md                         # Codex Skill 入口协议
  README.md                        # 当前说明
  DEMO.png                         # 输出表格示例图
  scripts/run.py                   # CLI 入口
  scripts/volunteer_application/   # Excel 生成、校验、分层逻辑
  references/                      # Agent 工作流、数据契约、张雪峰协议摘录
  config/                          # 来源等级、省份规则、冲稳保分层规则
```

## 重要声明

- 本 Skill 提供的是数据化志愿填报参考，不承诺录取结果。
- 正式填报必须以当年省教育考试院、学校招生章程、官方招生计划为准。
- `ZhangXueFeng-skill` 只提供分析框架和表达方式，不能替代真实数据核验。
- 最终是否填报、如何排序、是否接受城市/专业/学费风险，由用户和家庭决定。
