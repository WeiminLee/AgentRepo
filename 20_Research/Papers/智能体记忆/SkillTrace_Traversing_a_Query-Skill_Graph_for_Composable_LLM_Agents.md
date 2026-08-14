---
date: "2026-08-07"
paper_id: "arXiv:2608.02356"
title: "SkillTrace: Traversing a Query-Skill Graph for Composable LLM Agents"
authors: "Yue Yao, Shengyuan Wang, Xin Chen, Minke Zhang, Jia He, Bingjun Luo, Tom Gedeon"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-retrieval
  - skill-composition
  - query-skill-graph
  - graph-retrieval
  - 技能组合
quality_score: "8.4/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# SkillTrace: Traversing a Query-Skill Graph for Composable LLM Agents

## 基础信息
- **论文ID**：arXiv:2608.02356
- **作者**：Yue Yao, Shengyuan Wang, Xin Chen, Minke Zhang, Jia He, Bingjun Luo, Tom Gedeon
- **机构**：--（Curtin/中科大等，corr. bingjunluo@outlook.com）
- **发布时间**：2026-08-03（v2 08-04）
- **会议/期刊**：arXiv (cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2608.02356) | [PDF](https://arxiv.org/pdf/2608.02356)

## 摘要

### 英文摘要
Large language model agents increasingly solve complex tasks by composing reusable skills from a library. To address this, the key challenge is not merely to retrieve individually relevant skills, but to identify a complete and executable skill composition. In this paper, we argue that this problem can be solved in a graph with three levels: compositional relations among skill queries, similarity between queries and candidates in the skill library, and the dependencies among the selected candidates. We introduce SkillTrace, which organizes the user query into a semantic hierarchy, matches skill queries and candidates, and propagates over the skill dependencies. Experiments on SkillsBench and ALFWorld demonstrate that SkillTrace achieves state-of-the-art performance, reaching a success rate of 53.17% on SkillsBench and 91.43% on ALFWorld. SkillTrace also delivers consistent improvements across different backbone language models, demonstrating the generality and robustness of graph-based skill retrieval.

### 中文翻译
LLM agent 越来越多地通过从技能库**组合可复用技能**来解决复杂任务。这里的关键挑战不只是检索出各自相关的技能，而是**找出一组完整、可执行的技能组合**。本文论证：这个问题可以在三层关系图上解决——技能查询之间的组合关系、查询与库中候选技能之间的相似性、以及被选技能之间的依赖。作者提出 **SkillTrace**：把用户查询组织成语义层次树，匹配技能查询与候选，再沿技能依赖图传播。在 SkillsBench 与 ALFWorld 上，SkillTrace 达到 SOTA——SkillsBench 成功率 53.17%、ALFWorld 91.43%，且在不同基座模型上一致提升，证明基于图的技能检索的通用性与鲁棒性。

## 1. 解决什么问题？

### 背景
技能库越来越大，把全部技能塞进 prompt 越来越不可行，于是出现"先检索一小簇任务相关技能再执行"的做法。但**现有检索方法（SkillRet、SkillRouter 等）大多把技能当作独立候选打分，返回一个 top-k 列表**。这种列表能找出"各自相关"的技能，却回答不了：它们是否互相依赖、是否冲突、是否功能冗余、是否要走特定执行顺序。

### 问题是什么
组合式技能检索（composable skill retrieval）要的不是"单个技能检索"，而是**一组能共同完成任务、且相互兼容可执行的技能**。三个核心挑战：
1. **复杂查询要分解成原子技能查询**，且保留它们之间的组合关系。
2. **查询到候选的匹配**既要语义对齐（任务功能），又要输入输出规格兼容。
3. **依赖补齐**——选中的技能可能需要查询里没明说的前置/配套技能。

现有图方法（SkillNet/AgentSkillOS/Graph-of-Skills/SkillGraph/SkillDAG）建了图，却**没有直接决定"对某个具体任务该选哪组相连技能"**——多靠固定传播、预定义更新规则或 LLM 编排，而非在依赖与上下文预算约束下联合搜索一个任务相关的可执行子图。

## 2. 用了什么方法？

### 核心思想
把组合检索建模成**图搜索**。SkillTrace 用三层边连接"查询内部结构"与"技能库组织"：查询层次树（组合关系）+ 查询-技能二部图（相似/兼容）+ 技能依赖图（依赖传播）。先分解查询、做最大权重二部匹配找出主技能作种子，再沿依赖图做个性化 PageRank 传播，取回一簇可执行技能组合。一句话：**不是问"哪个技能最相关"，而是沿图找到"哪组技能能一起把活干完"。**

### 方法架构
论文框架图（Figure 2）：

![[2608.02356_x2.png|800]]

> 图1：SkillTrace 总览。复杂查询分解为原子技能查询 → 查询-技能二部匹配找出主技能（种子）→ 在技能依赖子图上用个性化 PageRank + 选择约束遍历，检索出一簇可组合技能。

方法流程：

```mermaid
graph LR
    A[用户查询 x] --> B[层次查询树 T_x<br/>分解为原子技能查询]
    B --> C[查询-技能二部图 B_x,S<br/>最大权重二部匹配]
    C --> D[主技能集 P_x,S<br/>作为种子节点]
    D --> E[技能依赖子图 D_S<br/>个性化PageRank传播 + 选择约束]
    E --> F[可组合技能 Bundle S'_x]
    F --> G[LLM Agent 执行]
```

### 关键创新
1. **Query-Skill Graph 三层联合建模** — 把"查询分解+查询-技能匹配+技能依赖"统一进一张图，突破"独立技能打分"的局限。这是对 SkillRet/SkillRouter 独立检索路线的直接升级。
2. **最大权重二部匹配（一对一带约束）** — 防止多个原子查询选到同一技能，鼓励主技能共同覆盖查询的不同原子需求。
3. **依赖感知的个性化 PageRank 遍历** — 不止建图，而是按具体查询需求沿依赖图传播，恢复查询未明说的前置/配套技能。这是与 Graph-of-Skills 等"建图但不决定选哪组"的关键差异。
4. **跨 5 个基座模型一致有效** — DeepSeek/Kimi/Qwen/Gemini/GPT 上均优于基线，证明方法鲁棒而非依赖单一模型能力。

## 3. 实验怎么设计的？

### 数据集
- **SkillsBench**：跨领域程序性任务求解，分 Core/Extended/Extreme 三档（分别 5/26/13 个成功任务）。
- **ALFWorld**：具身多步交互，分 Easy/Medium/Hard（39/68/21 个成功任务）。

### 基线方法
- **Vanilla Skills**：把整个技能库给 agent。
- **Vector Skills**：按语义相似度独立检索技能。
- **SkillDAG**：把技能组织成 DAG。
- **Graph-of-Skills (GoS)**：沿技能关系传播相关性（最强基线）。

### 评估指标
- 任务成功率（Success Rate）。

### 主要结果
| 方法 | SkillsBench | ALFWorld |
|------|------------|----------|
| Vanilla Skills | 36.69% | -- |
| Vector Skills | 42.12% | 87.86% |
| SkillDAG | 41.38% | 90.00% |
| Graph-of-Skills | 46.49% | 86.43% |
| **SkillTrace** | **53.17%** | **91.43%** |

- SkillsBench 上比最强基线 GoS **高 6.68 个百分点**，比 SkillDAG/Vector/Vanilla 高 11.79/11.05/16.48。
- ALFWorld 上比最强基线 SkillDAG 高 1.43，比 GoS 高 5.00。
- 跨 5 个基座模型（DeepSeek-V3.2/GPT-5.6/Kimi-K2.5/Qwen3.5-397B/Gemini 3.1 Flash-Lite）均稳定优于 GoS。

## 4. 消融实验与结论

### 消融设计
依次去掉三个组件：层次查询树（HQT）、查询-技能二部图（QSBG）、技能依赖子图（SDS）。

### 关键结论
| 变体 | SkillsBench 成功率 | 说明 |
|------|-------------------|------|
| 完整 SkillTrace | **53.17%** | 5/26/13 任务 |
| 去 HQT（原查询当单检索单元） | 46.49%（-6.68） | 原子分解提升需求覆盖 |
| 去 QSBG | 43.95%（-9.22） | 结构化匹配防冗余种子 |
| 去 SDS（直接返回主技能） | **40.22%（-12.95）** | 依赖传播对补全执行最关键 |

三个组件互补：**HQT 表达原子需求、QSBG 定主技能、SDS 补全可执行组合**。其中 SDS 贡献最大（12.95），说明"恢复查询未明说的前置技能"是组合检索的核心价值。

## 5. 借鉴价值

### 对该领域的贡献
把技能组合检索从"独立 top-k 打分"推进到"查询-技能图联合搜索"，并给出**可计算、可复现**的图遍历解法（二部匹配 + 个性化 PageRank，在线复杂度 $O(QN+Q^2N+K(N+E))$）。对用户研究的 skill 库建设，这是**检索/组合侧**的强代表：回答了"技能多了之后怎么挑、怎么按依赖组队"。

### 横向对比
- 相比 **SkillNet/AgentSkillOS/SkillGraph/SkillDAG**（建图但不决定选哪组）：SkillTrace 用图搜索真正"选出任务相关可执行子图"。
- 相比 **Graph-of-Skills**（沿关系传播相关性）：SkillTrace 额外做查询分解 + 二部匹配种子选择，更贴合"组合覆盖全部需求"。
- 相比 W2S/Anything2Skill（技能**形成**）：SkillTrace 是技能库建好之后的**检索/组合**侧，与之衔接。

### 局限性
- 依赖技能库预先建好依赖图（离线构建成本 O 对技能对两两比较）。
- 二部匹配假设"每个原子查询由一个主技能满足"，对需要多技能协作的子任务可能过简化。
- 依赖图构建与技能表示（embedding）质量直接决定检索上限。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]] — 外部知识→技能，SkillBank 持久管理
- [[Workflow-to-Skill_Skill_Creation_via_Routing-Workflow-Semantics-Attachments_Decomposition|Workflow-to-Skill (W2S)]] — trace→skill 表示层升级
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — experience→skill 诊断基准
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — trace→技能

### 对比分析
| 对比维度 | 本文 (SkillTrace) | Anything2Skill | W2S | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 技能库如何检索/组合 | 外部知识如何编译成技能 | trace 如何蒸馏成技能 | **SkillTrace 是"库建好之后怎么用"的一环** |
| 方法范式 | 查询-技能图搜索 | taxonomy 编译 + SkillBank | RWSA 运行时规格 | 检索/组合 vs 形成/管理 |
| 实验设计 | SkillsBench+ALFWorld 成功率 | qsv/GitHub-CLI | 任务成功率 | SkillTrace 强调组合与依赖 |
| 结论一致性 | 图检索+依赖传播才是组合关键 | 编译优于纯 RAG | trace 当作可执行规格 | **三者互补：形成→管理→检索组合** |

### 位置定位
- **本文在领域中的位置**：skill 库**检索/组合侧**的改进者（图搜索路线）。
- **演进关系**：技能形成（SKILL-DISCO/W2S）→ 技能管理（Anything2Skill SkillBank）→ **技能检索组合（SkillTrace）**，构成"技能生命周期"的完整闭环。
- **后续研究方向**：① 把 SkillTrace 的查询-技能图与 Anything2Skill 的 SkillBank 接起来，库建好即带依赖图；② 与 W2S 结合，用可执行运行时规格补强技能间输入输出兼容性判定；③ 服务端离线预建依赖图 + 在线图搜索，是规模化技能库检索的实用范式。

## 我的评价

**8.4/10** — 以"组合不是独立检索、而是图搜索"的洞见 + 三层 Query-Skill 图 + 二部匹配/PageRank 可计算解法，正面回答了"技能库大了怎么挑、怎么按依赖组队"。消融清晰（SDS 贡献 12.95），跨 5 模型一致有效。局限是依赖预建依赖图、一对一匹配假设偏简化。

## 相关论文
- [[Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]] — 技能库管理，检索/组合的衔接对象
- [[Workflow-to-Skill_Skill_Creation_via_Routing-Workflow-Semantics-Attachments_Decomposition|Workflow-to-Skill (W2S)]] — 技能表示，可补强兼容性判定
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — 技能形成诊断，前置环节

## 外部资源
- [论文链接](https://arxiv.org/abs/2608.02356)