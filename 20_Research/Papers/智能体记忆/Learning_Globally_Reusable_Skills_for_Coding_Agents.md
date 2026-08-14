---
date: "2026-08-07"
paper_id: "arXiv:2608.06153"
title: "Learning Globally Reusable Skills for Coding Agents"
authors: "Chen Yang, Jiashuo Tian, Ziqi Wang, Xinyin Liu, Meiru Ye, Junjie Chen"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-evolution
  - skill-generalization
  - skill-relation-graph
  - coding-agent
  - skill-consolidation
  - 技能进化
  - 技能泛化
quality_score: "8.1/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# Learning Globally Reusable Skills for Coding Agents

## 基础信息
- **论文ID**：arXiv:2608.06153
- **作者**：Chen Yang, Jiashuo Tian, Ziqi Wang, Xinyin Liu, Meiru Ye, Junjie Chen
- **机构**：Tianjin University（天津大学）、Tsinghua University（清华大学）
- **发布时间**：2026-08-06
- **会议/期刊**：arXiv (cs.SE, cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2608.06153) | [PDF](https://arxiv.org/pdf/2608.06153)

## 摘要

### 英文摘要
Automated skill evolution enables Large Language Model (LLM) agents to continuously improve without expensive retraining. However, existing approaches typically treat skill evolution as a sequence of local updates, overlooking relationships among skills and often producing overfitted skill updates that fail to generalize across tasks. We propose GSE, a globalized skill evolution framework that jointly optimizes skill compatibility and skill generalization. To preserve consistency across the skill bank, GSE maintains a Skill Relation Graph (SRG) that explicitly models and co-evolves inter-skill relationships. To improve generalization, GSE performs cluster-based skill consolidation to abstract reusable capabilities from local updates and employs replay-driven verification to prevent overfitting and behavioral regressions. We evaluate GSE on two representative software engineering tasks: bug-revealing test generation and false-positive bug report filtering. Across two state-of-the-art coding agents, OpenHands and mini-SWE-agent, GSE consistently achieves the best precision, recall, and F1-score. Compared with existing evolution techniques, GSE improves precision and recall by 6.1%~34.1% and 31.8%~180.0% for test generation, and by 15.4%~96.4% and 13.1%~19.8% for false-positive filtering. Deployment on an internal industrial agent further yields a 61.4% improvement in F1-score, demonstrating the effectiveness and generalizability of GSE for evolving effective skills.

### 中文翻译
自动化技能进化让 LLM agent 无需昂贵重训就能持续改进。但现有方法通常把技能进化当成**一系列局部更新**，忽略技能之间的关系，常常产出**过拟合的技能更新**，无法跨任务泛化。作者提出 **GSE**（Globalized Skill Evolution，全局化技能进化框架），**联合优化技能兼容性与技能泛化**。为保持技能库全局一致，GSE 维护一个**技能关系图（SRG）**显式建模并共同演化技能间关系；为提升泛化，GSE 做**基于聚类的技能巩固**（cluster-based skill consolidation）从局部更新中抽象可复用能力，并用**重放驱动验证**（replay-driven verification）防止过拟合与行为退化。在两项软件工程任务（**bug 暴露测试生成**与**误报 bug 报告过滤**）上，跨两个 SOTA 编码 agent（OpenHands、mini-SWE-agent），GSE 一致取得最佳 precision/recall/F1。与现有进化技术比，测试生成 precision +6.1%~34.1%、recall +31.8%~180.0%；误报过滤 precision +15.4%~96.4%、recall +13.1%~19.8%。在内部工业 agent 上部署，F1 提升 61.4%，证明 GSE 演化有效技能的普适性。

## 1. 解决什么问题？

### 背景
LLM agent 越来越多地用于自动化软件工程任务（测试生成、缺陷分析）。通过导航复杂仓库、执行命令、依据环境反馈迭代动作，agent 有潜力在大规模软件系统中自主发现缺陷。但 agent 常受限于**静态设计**：固定 prompt、工具策略、手工技能在代码任务变化时（跨语言、项目惯例、失败模式）很快不够用。为不重训就提升 agent，自动 agent 进化（尤其**技能进化**——提取并精炼可复用抽象）成为有吸引力的路线。

### 问题是什么
现有技能进化方法有两个根本缺陷：
1. **忽略技能间关系**：把技能进化当"一系列局部更新"，从单个 trace 独立推导更新并应用，**可能引入与该库其他技能不兼容的技能**。一个技能的输出假设、执行顺序、适用条件常影响其他技能——局部更新会破坏全局一致性。例：把"仓库探索技能"改成激进截断文件输出，可能同时破坏依赖完整文件内容的下游分析技能。
2. **过拟合、难泛化**：现有方法从各自 trace 生成的技能高度 case-specific，**只解决产生它的失败，却引入相关任务上的回归**。技能库里堆积碎片化、过拟合的知识。

核心要害：**技能不是独立个体，它们在一个技能库里互相依赖；技能进化必须是"全局"的，要同时保证兼容性（关系）和泛化（可复用能力）。**

## 2. 用了什么方法？

### 核心思想
GSE 把技能进化从"局部、独立"升级为"**全局、关系感知 + 泛化驱动**"：先用 SRG 显式建模技能间关系并共同演化（保兼容），再用聚类巩固把局部更新抽象成可复用能力、用重放验证挡掉过拟合（保泛化）。一句话：**不让技能孤立地长，而是让它们在一个"关系图 + 聚类巩固 + 重放验证"的全局框架里协调演进。**

### 方法架构
论文框架图（Figure 1）：

![[2608.06153_x1.png|800]]

> 图1：GSE 总览。Trace 采集（简化）→ 进化提议生成（失败诊断 + SRG 关系建模 + DSL 提议）→ 技能泛化（聚类巩固 + 重放验证）→ 候选技能库。

闭环流程：

```mermaid
graph LR
    A[Agent 执行失败] --> B[Trace 采集 + 简化]
    B --> C[失败诊断<br/>导航/推理/执行 deficiency]
    C --> D[Skill Relation Graph SRG<br/>关系感知进化提议]
    D --> E[聚类巩固<br/>抽象可复用能力]
    E --> F[重放驱动验证<br/>防过拟合/回归]
    F -->|候选技能库| G[技能库更新]
    G --> A
```

### 关键创新
1. **Skill Relation Graph（SRG）：技能库当作关系图共同演化** — 显式建模技能间关系（输出假设、执行顺序、适用条件），进化提议**关系感知**：改变一个技能时知道它依赖/被依赖哪些技能，防止局部更新破坏全局一致性。这是对"技能独立局部更新"路线的直接升级。
2. **层级失败诊断** — 把失败归因到导航（context 探索不足）/推理（代码理解错误）/执行（执行行为不当）三类 deficiency，据此决定进化方向：通用能力增强 vs 可复用问题模式。
3. **聚类巩固（Skill Consolidation）** — 把反映同一能力缺陷的局部提议聚类，合并 agent 抽取共同能力模式、去掉 case-specific 细节、消解冗余冲突更新。改技能用"受影响技能集"作聚类键，新技能按语义相似聚类。
4. **重放驱动验证（Replay-Driven Validation）** — 候选技能库必须**在相关历史案例的重放中维持或提升性能**才被接受。改技能就重放该技能先前激活的案例（最可能暴露回归/兼容问题）；新技能重放产生它的所有案例。挡住"只解决本例、破坏他例"的过拟合更新。

## 3. 实验怎么设计的？

### 数据集
两项软件工程任务：
- **Bug 暴露测试生成**：为 focal method 生成能暴露真实 bug 的单元测试。
- **误报 bug 报告过滤**：判断上游 bug 报告是否为误报（filtering）。
- 基座 agent：**OpenHands**、**mini-SWE-agent** 两个 SOTA 编码 agent。

### 基线方法
- **Human Skills**：6 位 6-10 年经验的资深质量工程师手工编写 17 条技能（调研 Anthropic Skills/SkillsBench/SWE-Skills-Bench 后人工整合）。
- **Live-SWE-agent**：SOTA 进化框架。
- **Trace2Skill**：trace→技能。

### 评估指标
- Precision、Recall、F1-score（bug 暴露测试生成 / 误报过滤）。

### 主要结果
**Bug 暴露测试生成（Table 1）**：
| 方法 | OpenHands (P/R/F1) | mini-SWE-agent (P/R/F1) |
|------|------|-----------|
| Base Agent | 0.17/0.06/0.08 | 0.48/0.19/0.28 |
| + Human Skill | 0.33/0.10/0.16 | 0.42/0.19/0.26 |
| + Live-SWE-agent | 0.31/0.17/0.22 | 0.43/0.21/0.29 |
| + Trace2Skill | 0.31/0.14/0.19 | 0.41/0.22/0.29 |
| **+ GSE** | **0.35/0.28/0.31** | **0.55/0.29/0.38** |

**误报过滤（Table 2）**：
| 方法 | OpenHands (P/R/F1) | mini-SWE-agent (P/R/F1) |
|------|------|-----------|
| Base Agent | 0.25/0.73/0.37 | 0.23/0.78/0.36 |
| + Human Skill | 0.29/0.80/0.42 | 0.25/0.81/0.38 |
| + Live-SWE-agent | 0.28/0.82/0.42 | 0.26/0.83/0.39 |
| + Trace2Skill | 0.29/0.84/0.43 | 0.25/0.84/0.39 |
| **+ GSE** | **0.55/0.95/0.70** | **0.30/0.97/0.46** |

- 测试生成：GSE 比最强基线 F1 高 40.9%（OpenHands）/31.0%（mini-SWE-agent）。
- 误报过滤：OpenHands 上 F1 0.43→0.70（+66.7%），recall 0.95。
- **工业部署**：内部 bug-triage agent（base F1 0.43，已强于开源 agent），GSE 部署后 F1 提升 61.4%。

## 4. 消融实验与结论

### 消融设计
去掉两个关键组件（用 OpenHands / 两任务）：
- **GSE_w/o_graph**：去掉 SRG，换成独立技能更新（禁用关系演化与传播）。
- **GSE_w/o_gen**：去掉全局泛化机制，提议局部验证后直接合入技能库（无聚类巩固 + 无重放验证）。

### 关键结论
| 变体 | 测试生成 F1 | 误报过滤 F1 |
|------|------|------|
| 完整 GSE | **0.31** | **0.70** |
| GSE_w/o_graph | 0.27 | 0.59 |
| GSE_w/o_gen | 0.27 | 0.54 |

1. **SRG 保全局一致性（核心洞见）**：去掉 SRG 两任务都降（0.31→0.27 / 0.70→0.59）。无关系建模时，进化提议独立生成，可能让一个技能的改变破坏依赖它的其他技能（如探索技能截断输出破坏下游分析）。**"技能库是一张关系网，不能孤立地改"** 是全文最核心的洞见。
2. **泛化机制防过拟合**：去掉后 F1 0.31→0.27 / 0.70→0.54。无聚类巩固 + 重放验证时，case-specific 提议直接合入，堆积碎片化过拟合知识，常常"解决本例、回归他例"。
3. **局部有效 ≠ 长期有效**：仅靠局部验证不够，必须全局巩固 + 重放挡回归。

## 5. 借鉴价值

### 对该领域的贡献
把技能进化从"局部、独立更新"推进到"**全局、关系感知 + 泛化驱动**"，正面回答"技能库在成长中如何保持全局一致、如何避免过拟合"。对用户研究的 skill 库建设，这是**技能进化/维护侧**的强代表：和 SkillTrace（检索）、SkillZip（压缩）互补——GSE 管"技能库怎么演化才不坏"。

### 横向对比
- 相比 **Live-SWE-agent / Trace2Skill**（局部更新）：GSE 引入 SRG 关系建模 + 聚类巩固 + 重放验证，解决"局部更新破坏全局一致性/过拟合"。
- 相比 **SkillCenter / Anything2Skill**（建库）：GSE 管**库的演化与维护**，而非一次性构建。
- 相比 **SkillTrace / SkillZip**（检索/压缩）：GSE 是"技能库演化侧"，与检索/压缩构成"建、用、演化"闭环。

### 局限性
- 领域限定软件工程（测试生成/误报过滤），通用性待验证。
- 聚类巩固依赖 merge agent 的能力，重放集选择依赖历史案例质量。
- 工业部署只验证了误报过滤单任务。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillCenter_A_Large-Scale_Source-Grounded_Skill_Library_for_Autonomous_AI_Agents|SkillCenter]] — 大规模技能库构建/管理
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]] — 技能库压缩/执行上下文
- [[SkillTrace_Traversing_a_Query-Skill_Graph_for_Composable_LLM_Agents|SkillTrace]] — 查询-技能图检索/组合
- [[EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs|EvoClawBench]] — skill 自进化反证

### 对比分析
| 对比维度 | 本文 (GSE) | SkillCenter | SkillZip | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 技能库如何全局演化不坏 | 库如何建大/管理 | 预算内暴露最小可执行上下文 | **GSE 是"库的演化/维护"环节** |
| 方法范式 | SRG 关系建模 + 聚类巩固 + 重放验证 | 多源管线 + SkillGate | 节级图 + 契约保持压缩 | 演化 vs 建库 vs 压缩 |
| 关系建模 | **显式 SRG 共同演化** | 无（独立技能） | 节级依赖图 | GSE 聚焦技能间关系 |
| 泛化 | 聚类巩固 + 重放防过拟合 | 规模 | 可执行性 | GSE 强调跨任务泛化 |
| 结论一致性 | 全局一致 + 泛化才有效 | 质量受控可规模化 | 压缩保可执行 | **建库→压缩→检索→演化的闭环** |

### 位置定位
- **本文在领域中的位置**：技能**进化/维护侧**的改进者（全局关系感知 + 泛化驱动路线）。
- **演进关系**：技能形成（SKILL-DISCO/W2S/Search2Skill 越界获取）→ 技能管理（SkillCenter）→ 技能检索组合（SkillTrace）→ 技能压缩执行（SkillZip）→ **技能全局演化（GSE）**，构成"技能生命周期"的完整闭环。
- **后续研究方向**：① 把 GSE 的 SRG 与 SkillTrace 的查询-技能图统一，让演化同时更新检索图；② 与 SkillZip 结合，技能演化时同步做压缩维护；③ 把 SRG 的"关系感知进化"推广到 agent 通用技能库（非仅软件工程）。

## 我的评价

**8.1/10** — 以"技能库是关系网、进化必须全局"的洞见 + SRG 关系建模 + 聚类巩固 + 重放验证，解决了技能进化"局部更新破坏全局一致性/过拟合"的双重问题。消融清晰（去 SRG 保兼容、去泛化防过拟合），跨 2 agent + 工业部署均有证据。局限是软件工程领域限定、依赖 merge/验证 agent 质量。

## 相关论文
- [[SkillCenter_A_Large-Scale_Source-Grounded_Skill_Library_for_Autonomous_AI_Agents|SkillCenter]] — 技能库管理，GSE 演化库的载体
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]] — 技能压缩/执行，与演化互补
- [[SkillTrace_Traversing_a_Query-Skill_Graph_for_Composable_LLM_Agents|SkillTrace]] — 检索/组合，与演化构成闭环
- [[EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs|EvoClawBench]] — skill 自进化反证，对照关系

## 外部资源
- [论文链接](https://arxiv.org/abs/2608.06153)
- [PDF](https://arxiv.org/pdf/2608.06153)