---
date: "2026-08-07"
paper_id: "arXiv:2606.29538"
title: "RESOURCE2SKILL: Distilling Executable Agent Skills from Human-Created Multimodal Resources"
authors: "Yijia Fan, Zonglin Di, Zimo Wen, Yifan Yang 等"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - trace-to-skill
  - multimodal-skill
  - skill-library
  - resource到技能
quality_score: "7.8/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# RESOURCE2SKILL: Distilling Executable Agent Skills from Human-Created Multimodal Resources

## 基础信息
- **论文ID**：arXiv:2606.29538
- **作者**：Yijia Fan, Zonglin Di, Zimo Wen, Yifan Yang 等
- **机构**：--
- **发布时间**：2026-06-28
- **会议/期刊**：arXiv (cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2606.29538) | [PDF](https://arxiv.org/pdf/2606.29538)

## 摘要

### 英文摘要
Skills are a useful abstraction for software agents, turning human and agent experience into reusable procedural knowledge. Yet existing skill libraries are mostly hand-written, text-centric, or derived from agent traces, leaving tutorial videos and other multimodal human resources largely underused. We present RESOURCE2SKILL, a framework that distills multimodal resources, including tutorial videos, repositories, articles, and reference artifacts, into executable skills for software agents. RESOURCE2SKILL organizes these skills as a hierarchical multimodal Skill Wiki, where each entry combines structured text, code, visual examples, metadata, and provenance. This design preserves complementary signals from different resources: videos capture temporal operations and visual effects, code captures executable tool patterns, and articles or artifacts provide conceptual and stylistic grounding. At inference time, agents retrieve and compose relevant skills from the wiki; when coverage is insufficient, the same construction operator can acquire new skills online. Across seven practical authoring domains, RESOURCE2SKILL improves average overall score by +11.9 percentage points over no-skill agents and outperforms strong harness baselines in 26 of 28 main-aggregate model-domain cells. Ablations confirm the value of multimodal skill format, hierarchical organization, source diversity, selection strategy, and online acquisition.

### 中文翻译
Skill 是软件智能体的有用抽象，把人类和智能体经验转化为可复用的程序性知识。但现有技能库大多是手写、纯文本或从 agent trace 派生的，教程视频等大量多模态人类资源未被充分利用。本文提出 **RESOURCE2SKILL**，把多模态资源（教程视频、代码仓库、文章、参考制品）蒸馏为软件智能体的可执行技能。它把这些技能组织成**分层多模态 Skill Wiki**，每个条目结合结构化文本、代码、可视化示例、元数据和出处。这种设计保留不同资源的互补信号：视频捕获时序操作与视觉效果，代码捕获可执行工具模式，文章/制品提供概念与风格支撑。推理时智能体从 wiki 检索并组合相关技能；当覆盖不足时，同一构造算子在线上获取新技能。在 7 个实际创作领域上，RESOURCE2SKILL 比无技能智能体平均提升 +11.9 个百分点，在 28 个聚合 model-domain 单元中的 26 个超过强 harness 基线。消融证实了多模态技能格式、分层组织、来源多样性、选择策略和线上获取的价值。

## 1. 解决什么问题？

### 背景
SKILL-DISCO 等已有方法证明了"从 agent trace 蒸馏技能"可行，但技能库的**输入模态单一**：要么手写、要么纯文本、要么来自 agent 执行轨迹。而真实世界里有海量**人类创建的多模态资源**——教程视频（含时序操作和视觉效果）、代码仓库（含可执行工具模式）、文章（含概念背景）——这些几乎完全没被利用。

### 问题是什么
现有技能构造忽略了这些多模态人类资源，因为：
1. 它们**模态异构**（视频/代码/文本/制品），难以统一成技能格式。
2. 不同模态承载**互补信号**：单看文本会丢"某个操作长什么样、怎么在界面上点"，单看代码会丢"为什么这么做"。
3. 现有库只能"用已有技能"，不能在新需求出现时**线上获取新技能**。

所以问题是：**如何把人类遗留的多模态资源高效转成 agent 可执行、可检索、可组合、可持续扩充的技能库？**

## 2. 用了什么方法？

### 核心思想
建立**分层多模态 Skill Wiki**：把教程视频、代码仓库、文章、参考制品蒸馏成带"文本+代码+视觉示例+元数据+出处"的多模态技能条目；推理时检索组合，覆盖不足时用同一构造算子线上获取新技能。

### 方法架构
无源码图（e-print 下载被网络截断，未取得论文原图）。核心流程手绘：

```mermaid
graph LR
    A[多模态资源<br/>视频/代码/文章/制品] --> B[蒸馏构造算子]
    B --> C[分层多模态 Skill Wiki]
    C --> D[检索+组合]
    D --> E[Agent 执行]
    E -->|覆盖不足| B
```

> 图1：RESOURCE2SKILL 流程。多模态资源 → 构造算子蒸馏 → 分层多模态 Skill Wiki → 推理时检索组合 → agent 执行；覆盖不足时回环到构造算子线上获取新技能。

### 关键创新
1. **多模态技能条目** — 单一技能同时含结构化文本、代码、视觉示例、元数据、出处，保留视频/代码/文本的互补信号（时序操作 vs 可执行模式 vs 概念背景）。
2. **分层 Skill Wiki** — 层级组织 + 检索组合，让技能库可扩展、可定位。
3. **线上技能获取** — 覆盖不足时用同一构造算子动态补新技能，库可自增长。
4. **来源多样性 + 出处** — 集成多源资源并记录 provenance，保证技能可信。

## 3. 实验怎么设计的？

### 数据集
- 7 个实际创作领域（authoring domains）。
- 输入：教程视频、代码仓库、文章、参考制品等多模态人类资源。

### 基线方法
- 无技能（no-skill）agent。
- 强 harness 基线（跨模型×领域聚合对比）。

### 评估指标
- 平均 overall score（聚合任务分数）。
- 28 个 model-domain 聚合单元上的胜率。

### 主要结果
- 比无技能 agent **平均 +11.9 个百分点**。
- 在 **26/28** 个聚合 model-domain 单元上超过强 harness 基线。
- 消融证实：多模态技能格式、分层组织、来源多样性、选择策略、线上获取**全部有价值**。

## 4. 消融实验与结论

### 消融设计
逐一拿掉：多模态格式（退化为纯文本）、分层组织（退化为扁平）、来源多样性（单源）、选择策略（随机检索）、线上获取（固定库）。

### 关键结论
每个设计维度都是净贡献——尤其**多模态格式**和**来源多样性**是与 SKILL-DISCO 类（纯文本 trace）拉开差距的来源。

## 5. 借鉴价值

### 对该领域的贡献
把技能构造的**输入模态从"文本/agent trace"扩展到"人类多模态资源"**，让教程视频等被遗忘的知识源变得可复用；并给出可线上自增长的 Skill Wiki 工程范式。

### 横向对比
- 相比 **SKILL-DISCO**（从 agent trace 蒸馏）：输入换成了人类多模态资源，且技能是多模态条目而非纯文本。
- 相比 **Anything2Skill**（外部知识→技能）：RESOURCE2SKILL 更强调多模态与分层 Wiki，Anything2Skill 强调编译成 SkillBank 契约。

### 局限性
- 依赖大量高质量人类多模态资源作输入。
- 多模态技能条目的存储/检索/渲染成本高于纯文本。
- 未与记忆类（memory→skill）方法对比，互补性未知。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — 从 agent trace 蒸馏可复用程序性技能
- [[MIND-Skill|MIND-Skill]] — 多智能体归纳演绎生成技能
- [[Anything2Skill|Anything2Skill]] — 外部知识编译成技能（同日精读）

### 对比分析
| 对比维度 | 本文 (RESOURCE2SKILL) | SKILL-DISCO | Anything2Skill | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 多模态人类资源→技能 | agent trace→技能 | 外部知识→技能 | **本文补输入模态盲区** |
| 方法范式 | 分层多模态 Skill Wiki | 模式挖掘+编译 | taxonomy 编译 SkillBank | 本文重多模态+自增长 |
| 实验设计 | 7 创作领域 | 任务成功率 | qsv/GitHub-CLI | 本文更广模态、更广域 |
| 结论一致性 | 多模态来源多样性有价值 | 文本 trace 够用 | 编译优于 RAG | **本文扩展了"技能来源"命题** |

### 位置定位
- **本文在领域中的位置**：trace→skill 路线的**输入模态扩展者**。
- **演进关系**：SKILL-DISCO（agent trace）→ Anything2Skill（外部知识）→ **RESOURCE2SKILL**（多模态人类资源），输入来源逐步多元化。
- **后续研究方向**：与 [[W2S(2606.06893)|W2S]] 的 WSA 表示结合，给多模态技能统一结构化表示；与记忆类方法对比。

## 我的评价

**7.8/10** — 补上了技能构造的"多模态人类资源"输入盲区，分层 Skill Wiki + 线上获取是扎实工程；多模态条目存储成本与评测规模是主要留白。

## 相关论文
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — 输入模态扩展
- [[Anything2Skill|Anything2Skill]] — 外部知识→技能，互补关系
- [[MIND-Skill|MIND-Skill]] — 技能生成，相关关系

## 外部资源
- [论文链接](https://arxiv.org/abs/2606.29538)