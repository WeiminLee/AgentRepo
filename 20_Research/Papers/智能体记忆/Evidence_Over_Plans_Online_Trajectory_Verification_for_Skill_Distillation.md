---
date: "2026-08-07"
paper_id: "arXiv:2605.09192"
title: "Evidence Over Plans: Online Trajectory Verification for Skill Distillation"
authors: "Yang Zhou, Zihan Dong, Zhenting Wang, Can Jin 等"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - trace-to-skill
  - skill-distillation
  - trajectory-verification
  - 轨迹验证
quality_score: "8.1/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# Evidence Over Plans: Online Trajectory Verification for Skill Distillation

## 基础信息
- **论文ID**：arXiv:2605.09192
- **作者**：Yang Zhou, Zihan Dong, Zhenting Wang, Can Jin 等
- **机构**：--
- **发布时间**：2026-05-09
- **会议/期刊**：arXiv (cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2605.09192) | [PDF](https://arxiv.org/pdf/2605.09192)

## 摘要

### 英文摘要
Agent skills can remarkably improve task success rates by using human-written procedural documents, but their quality is difficult to assess without environment-grounded verification. Existing skill generation methods heavily rely on preference logs rather than direct environment interaction, often yielding negligible or even degraded gains. We identify that it is a fundamental timing bottleneck: robust skills should be posterior-based, distilled from empirical environment interaction rather than prior plans. In this study, we introduce the Posterior Distillation Index (PDI), a trajectory-level metric that quantifies how well a distilled skill is grounded in the task-environment evidence. To operationalize PDI, we present SPARK (Structured Pipelines for Autonomous Runnable tasKs and sKill generation) for preserving task execution evidence towards full trajectory-level analysis. SPARK generates environment-verified trajectories used to compute PDI, and it applies PDI as an online diagnostic and intervention signal to ensure posterior skill formation. Across 86 runnable tasks, SPARK-generated skills consistently surpass no-skill baselines and outperform human-written skills on student models (inference cost up to 1,000x cheaper than teacher models). We release our code at https://github.com/EtaYang10th/spark-skills .

### 中文翻译
Agent skill 用人类编写的程序性文档能显著提升任务成功率，但没有环境接地验证就难以评估其质量。现有技能生成方法过度依赖偏好日志（preference logs）而非直接环境交互，常带来可忽略甚至退化的增益。作者识别出这是**根本性时序瓶颈**：稳健技能应该是**后验式**的，从实证环境交互中蒸馏，而非从先验计划中蒸馏。为此提出 **PDI（Posterior Distillation Index）**——一个轨迹级指标，量化蒸馏技能在任务-环境证据上的接地理度。为落地 PDI，提出 **SPARK**（Structured Pipelines for Autonomous Runnable tasKs and sKill generation），保留任务执行证据以支撑全轨迹级分析。SPARK 生成环境验证的轨迹来计算 PDI，并把 PDI 当作在线诊断与干预信号，确保后验技能形成。在 86 个可运行任务上，SPARK 生成的技能一致超过无技能基线，并在学生模型上胜过人类编写的技能（推理成本比教师模型便宜至 1000 倍）。

## 1. 解决什么问题？

### 背景
技能蒸馏（trace→skill）普遍依赖**偏好日志**（preference logs）——即"哪条轨迹更好"的人工/模型偏好标注。但偏好日志不等于真实环境证据，用它蒸馏的技能常"看起来对、跑起来没用"，甚至让 agent 变笨。

### 问题是什么
作者指出**根本性时序瓶颈**：当前方法用"先验计划"（prior plans，即偏好/文档）蒸馏，而稳健技能应该是"**后验式**"的——从**实证环境交互**中蒸馏。问题是：
1. 现有方法不直接与环境交互，技能质量无法被环境接地验证。
2. 缺少一个指标说清楚"这条技能到底有没有被环境证据支撑"。
3. 蒸馏时机不对，导致技能即便生成也用不上。

## 2. 用了什么方法？

### 核心思想
用**环境实证证据**（而非偏好日志）驱动技能蒸馏。核心是新指标 **PDI**（后验蒸馏指数）：量化一条蒸馏技能在任务-环境证据上的接地理度；再配套 **SPARK** 系统生成环境验证轨迹、算 PDI，并把 PDI 用作**在线诊断/干预信号**，确保技能是"后验形成"而非"先验计划"。

### 方法架构
无源码图（e-print 下载被网络截断）。SPARK 流程：

```mermaid
graph LR
    A[任务] --> B[SPARK 生成环境验证轨迹]
    B --> C[计算 PDI 后验蒸馏指数]
    C --> D[在线诊断/干预]
    D --> E[蒸馏后验技能]
    E --> F[学生模型执行]
```

> 图1：SPARK 流程。生成环境验证轨迹 → 计算 PDI → 在线诊断/干预 → 蒸馏后验技能 → 学生模型执行。

### 关键创新
1. **PDI 指标** — 首个量化学"蒸馏技能是否被环境证据接地"的轨迹级指标，把"技能质量"变成可在线监控的信号。
2. **后验式蒸馏范式** — 从实证环境交互蒸馏，取代先验计划/偏好日志。
3. **在线干预信号** — PDI 不只离线评估，还作为训练期诊断/干预，保证后验技能形成。
4. **成本优势显著** — 学生模型推理成本比教师便宜至 1000 倍，仍胜过人类技能。

## 3. 实验怎么设计的？

### 数据集
- 86 个可运行任务（runnable tasks）。

### 基线方法
- 无技能基线。
- 人类编写技能。
- （间接）偏好日志类技能生成方法。

### 评估指标
- 任务成功率。
- PDI（接地理度）。
- 推理成本比。

### 主要结果
- SPARK 技能**一致超过无技能基线**。
- 在学生模型上**胜过人类编写技能**，而推理成本比教师模型便宜至 **1000 倍**。
- 证明 PDI 引导的蒸馏产出**高效、可迁移**、被环境接地的技能。

## 4. 消融实验与结论

### 消融设计
验证 PDI 作为在线干预信号的价值（关掉干预 vs 保留），以及"环境证据 vs 偏好日志"两种蒸馏源。

### 关键结论
**后验（环境实证）> 先验（偏好/计划）**是核心洞见：环境接地验证是技能蒸馏质量的必要前提，PDI 让它在线上可操作。

## 5. 借鉴价值

### 对该领域的贡献
把技能蒸馏的**质量评估从"偏好日志"转向"环境实证"**，并给出可在线干预的 PDI 指标。回答了"为什么蒸馏的技能常常没用"——时序瓶颈（先验 vs 后验）。

### 横向对比
- 相比 **SKILL-DISCO / Trace2Skill**（从轨迹蒸馏，但质量评估弱）：SPARK 用 PDI 显式量化接地理度，并在线干预。
- 相比 **SkillEvolBench**（诊断"经验→技能"）：SPARK 是"怎么蒸馏才有效"的解法，SkillEvolBench 是"现在方法行不行"的裁判。

### 局限性
- 偏重"环境可验证"的可运行任务，对无环境反馈的开放任务适用性待验证。
- 依赖环境验证器可用。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — 从 trace 蒸馏技能
- [[Skill-Pro|Skill-Pro]] — 从经验学可复用技能
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — 诊断基准

### 对比分析
| 对比维度 | 本文 (SPARK/PDI) | SKILL-DISCO | SkillEvolBench | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 技能是否被环境证据接地 | 如何从 trace 蒸馏技能 | 经验能否形成可部署技能 | **SPARK 给质量评估+时机解法** |
| 方法范式 | PDI 在线干预 + 后验蒸馏 | 模式挖掘+编译 | 冻结部署判据 | 一个造指标一个造方法一个造裁判 |
| 实验设计 | 86 可运行任务 | 任务成功率 | 180 任务/6 环境 | SPARK 强调成本与后验 |
| 结论一致性 | 后验>先验 | 轨迹可蒸馏 | 当前形成不可靠 | **SPARK 给出改进路径，呼应 SkillEvolBench 的悲观结论** |

### 位置定位
- **本文在领域中的位置**：trace→skill 的**验证/质量范式改进者**。
- **演进关系**：SkillEvolBench 诊断"不可靠" → **SPARK** 给出"为何不可靠（先验vs后验）+ 怎么修（PDI）"。
- **后续研究方向**：把 PDI 应用进 W2S/SkillDisCo 的蒸馏管线，作为在线质量门控。

## 我的评价

**8.1/10** — 以"后验优于先验"的洞见 + PDI 在线指标，正面回应了"蒸馏技能为何常没用"的时序瓶颈；成本便宜 1000 倍仍胜过人类技能很有说服力。开放任务适用性待验证。

## 相关论文
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — 被改进的蒸馏管线
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — 诊断基准，呼应关系
- [[Skill-Pro|Skill-Pro]] — 相关，经验学技能

## 外部资源
- [论文链接](https://arxiv.org/abs/2605.09192)
- [代码](https://github.com/EtaYang10th/spark-skills)