---
date: "2026-08-07"
paper_id: "arXiv:2606.09316"
title: "Anything2Skill: Compiling External Knowledge into Reusable Skills for Agents"
authors: "Qianjun Pan, Yutao Yang, Junsong Li, Jie Zhou 等"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - trace-to-skill
  - external-knowledge
  - skillbank
  - RAG整编
quality_score: "7.7/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# Anything2Skill: Compiling External Knowledge into Reusable Skills for Agents

## 基础信息
- **论文ID**：arXiv:2606.09316
- **作者**：Qianjun Pan, Yutao Yang, Junsong Li, Jie Zhou 等
- **机构**：--
- **发布时间**：2026-06-08
- **会议/期刊**：arXiv (cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2606.09316) | [PDF](https://arxiv.org/pdf/2606.09316)

## 摘要

### 英文摘要
Retrieval-augmented generation (RAG) enables agents to access external knowledge at inference time, but it primarily retrieves fragmented declarative evidence, leaving agents to repeatedly infer task procedures from passages, manuals, examples, logs, or trajectories. This raises a fundamental question: can skills extracted from external knowledge bases be installed into an agent, enabling it to rapidly approximate domain expertise? In this paper, we propose Anything2Skill, a taxonomy-guided framework that compiles heterogeneous external knowledge into reusable, retrievable, and executable skills for agents. Given a corpus of knowledge records, Anything2Skill first decomposes each record into evidence windows and performs plan-and-expand skill extraction under a skill-tree prior. The extracted candidates are then converted into structured skill contracts that specify invocation conditions, contraindications, action moves, workflow steps, constraints, output specifications, supporting evidence, and confidence scores. To construct a deployable procedural memory, Anything2Skill manages the extracted skills in a persistent SkillBank through taxonomy-aware compilation, registry-level reconciliation, lifecycle tracking, versioned updates, and visible skill-tree projection. At inference time, agents retrieve both task-specific passages from the original knowledge base and relevant procedural skills from the SkillBank, allowing RAG to provide declarative evidence while compiled skills provide reusable procedural guidance. Experiments on qsv and GitHub-CLI show that Anything2Skill combined with RAG achieves 98.85% and 94.10% success rates, respectively, substantially outperforming RAG-only agents.

### 中文翻译
RAG 让智能体在推理时访问外部知识，但主要检索到零散的声明性证据，迫使智能体反复从段落、手册、示例、日志或轨迹中推断任务流程。这引出核心问题：**能否把从外部知识库提取的技能安装进智能体，让它快速逼近领域专家？** 本文提出 **Anything2Skill**——taxonomy 引导的框架，把异构外部知识编译成可复用、可检索、可执行的智能体技能。给定知识库语料，先每条记录分解成 evidence windows，并在 skill-tree 先验下做 plan-and-expand 技能提取；候选再转成结构化技能契约（调用条件、禁忌、动作、工作流步骤、约束、输出规格、支持证据、置信度）。为了构建可部署的程序性记忆，Anything2Skill 通过 taxonomy-aware 编译、registry 级协调、生命周期跟踪、版本化更新、可见 skill-tree 投影来管理一个持久 SkillBank。推理时智能体既从原知识库检索任务相关段落（RAG 提供声明性证据），又从 SkillBank 检索程序性技能（提供可复用流程指导）。在 qsv 和 GitHub-CLI 上，Anything2Skill + RAG 分别达到 98.85% 和 94.10% 成功率，显著优于纯 RAG agent。

## 1. 解决什么问题？

### 背景
RAG 是 agent 访问外部知识的主流方式，但它只检索**零散的声明性证据**（passages/manuals/logs），不产出可复用的程序性流程。结果是：agent 每次遇到同类任务都要**重新推断**流程，无法把"文档里的隐性流程"沉淀成能力。

### 问题是什么
RAG 的局限是"**知识访问**"而非"**能力复用**"：检索到的碎片化证据不能直接变成可执行流程。核心问题是——**能否把外部知识里的隐性程序性知识，编译成可安装、可检索、可执行的技能，让 agent 从"查资料"升级为"有领域流程能力"？** 这需要：
1. 从异构知识记录提取结构化程序性技能。
2. 持久管理（可增删改、版本化）。
3. 推理时与 RAG 协同（声明性证据 + 流程指导）。

## 2. 用了什么方法？

### 核心思想
Anything2Skill 用 **taxonomy 引导的两阶段编译**：先把知识记录分解成 evidence windows，在 skill-tree 先验下做 plan-and-expand 提取；再把候选转成结构化技能契约（调用条件/禁忌/动作/流程/约束/输出/证据/置信度），存进持久 SkillBank。推理时 RAG 提供声明性证据、SkillBank 提供流程指导，二者协同。

### 方法架构
无源码图（e-print 下载被网络截断）。编译管线：

```mermaid
graph LR
    A[知识库语料] --> B[分解 evidence windows]
    B --> C[skill-tree 先验下 plan-and-expand 提取]
    C --> D[结构化技能契约]
    D --> E[持久 SkillBank<br/>taxonomy编译/版本化/生命周期]
    E --> F[推理时检索]
    F --> G[Agent 执行]
    A --> H[RAG 检索声明性证据]
    H --> G
```

> 图1：Anything2Skill 管线。知识记录→evidence windows→plan-and-expand 提取→结构化技能契约→持久 SkillBank；推理时 RAG（声明性证据）+ SkillBank（流程指导）协同供 agent 执行。

### 关键创新
1. **taxonomy 引导 + skill-tree 先验提取** — 不盲提，用分类学结构约束技能提取，保证结构化。
2. **结构化技能契约** — 明确调用条件/禁忌/动作/流程/约束/输出/证据/置信度，让技能可验证、可执行。
3. **持久 SkillBank** — taxonomy-aware 编译 + registry 协调 + 生命周期 + 版本化，是可部署的程序性记忆。
4. **RAG + SkillBank 协同** — 声明性证据与程序性指导双通道，解决"只查资料不沉淀能力"。

## 3. 实验怎么设计的？

### 数据集
- 两个外部知识库驱动的 CLI 工具域：**qsv**（CSV 处理）、**GitHub-CLI**（GitHub 操作）。

### 基线方法
- 纯 RAG agent（无技能编译）。

### 评估指标
- 任务成功率。

### 主要结果
| 配置 | 成功率 |
|---|---|
| 纯 RAG | 较低（基线） |
| **Anything2Skill + RAG** | qsv **98.85%** / GitHub-CLI **94.10%** |

- Anything2Skill + RAG 显著超越纯 RAG，证明"把隐性流程编译成显式技能"有效。

## 4. 消融实验与结论

### 消融设计
验证各环节贡献：taxonomy 引导、skill-tree 提取、结构化契约、SkillBank 管理、与 RAG 的协同。

### 关键结论
**把潜在程序性知识编译成显式技能**是把 RAG agent"从知识访问推向能力复用"的有效方式——RAG 给事实、技能给流程，缺一不可。

## 5. 借鉴价值

### 对该领域的贡献
把 trace→skill 的输入从"agent 执行轨迹"扩展到"外部知识库"，并给出可部署的 SkillBank 工程范式（taxonomy 编译/版本化/生命周期）。与 RAG 的协同是"记忆 + 流程"组合的实用示范。

### 横向对比
- 相比 **SKILL-DISCO**（agent trace→技能）：Anything2Skill 从外部知识编译，非 trace。
- 相比 **RESOURCE2SKILL**（多模态人类资源→技能）：Anything2Skill 更偏文本外部知识 + 结构化契约，RESOURCE2SKILL 重多模态 Wiki；两者都做"外部来源→技能"。

### 局限性
- 只在 qsv/GitHub-CLI 两个工具域验证，领域泛化待测。
- 依赖高质量外部知识语料。
- 与 RAG 的协同权重未深入消融。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — agent trace→技能
- [[RESOURCE2SKILL_Distilling_Executable_Agent_Skills_from_Human-Created_Multimodal_Resources|RESOURCE2SKILL]] — 多模态资源→技能
- [[MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]] — memory skill 学习

### 对比分析
| 对比维度 | 本文 (Anything2Skill) | RESOURCE2SKILL | SKILL-DISCO | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 外部知识编译成技能 | 多模态资源→技能 | agent trace→技能 | **输入来源多元化的一员** |
| 方法范式 | taxonomy 编译 + SkillBank | 分层多模态 Wiki | 模式挖掘+编译 | 重结构化契约 vs 重多模态 |
| 实验设计 | qsv/GitHub-CLI | 7 创作领域 | 任务成功率 | 工具域更聚焦 |
| 结论一致性 | 编译优于纯 RAG | 多模态来源多样有价值 | 轨迹可蒸馏 | **三者共同扩展"技能来源"** |

### 位置定位
- **本文在领域中的位置**：trace→skill 的**外部知识输入扩展者**。
- **演进关系**：SKILL-DISCO（agent trace）→ Anything2Skill（外部知识）→ RESOURCE2SKILL（多模态资源），技能来源从"内部轨迹"走向"外部世界"。
- **后续研究方向**：与 [[Evidence_Over_Plans|SPARK/PDI]] 结合，给 SkillBank 的技能加环境接地验证；与 [[W2S(2606.06893)|W2S]] 的 WSA 契约定标。

## 我的评价

**7.7/10** — 把"外部知识→技能"做成 taxonomy 编译 + 持久 SkillBank 的工程范式，RAG 协同思路实用。域覆盖窄（仅两 CLI 工具）是主要留白。

## 相关论文
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — agent trace→技能，扩展关系
- [[RESOURCE2SKILL_Distilling_Executable_Agent_Skills_from_Human-Created_Multimodal_Resources|RESOURCE2SKILL]] — 多模态资源→技能，互补关系
- [[MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]] — 相关，记忆技能

## 外部资源
- [论文链接](https://arxiv.org/abs/2606.09316)