---
date: "2026-04-22"
paper_id: "arXiv:2604.15877"
title: "Experience Compression Spectrum: Unifying Memory, Skills, and Rules"
authors: "Xing Zhang, Guanghui Wang, Yanwei Cui, Wei Qiu, Ziyuan Li, Bing Zhu, Peiyang He"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - memory-to-skill
  - 经验压缩
  - 统一框架
  - agent-memory
  - skill-discovery
quality_score: "8.5/10"
pdf_path: "2604.15877.pdf"
created: "2026-08-13"
updated: "2026-08-13"
status: analyzed
---

# Experience Compression Spectrum: Unifying Memory, Skills, and Rules

## 基础信息
- **论文ID**：arXiv:2604.15877
- **作者**：Xing Zhang, Guanghui Wang, Yanwei Cui, Wei Qiu, Ziyuan Li, Bing Zhu, Peiyang He
- **机构**：AWS Generative AI Innovation Center (Xing Zhang, Guanghui Wang, Yanwei Cui, Peiyang He); HSBC Holdings Plc., HSBC Technology Center, China (Wei Qiu, Ziyuan Li, Bing Zhu)
- **通讯作者**：Peiyang He <peiyan@amazon.com>
- **发布时间**：2026-04-17 (v1), 2026-06-25 (v2)
- **会议/期刊**：预印本 (arXiv:2604.15877v2)
- **分类**：cs.AI (Artificial Intelligence), cs.CL (Computation and Language), cs.MA (Multiagent Systems)
- **链接**：[arXiv](https://arxiv.org/abs/2604.15877) | [PDF](https://arxiv.org/pdf/2604.15877) | [本地PDF](2604.15877.pdf)

## 摘要

### 英文摘要
As LLM agents scale to long-horizon, multi-session deployments, efficiently managing accumulated experience becomes a critical bottleneck. Agent memory systems and agent skill discovery both address this challenge, extracting reusable knowledge from interaction traces, yet a citation analysis of 1,136 references across 22 primary papers reveals a cross-community citation rate below 1%. We propose the **Experience Compression Spectrum**, a unifying framework that positions memory, skills, and rules as points along a single axis of increasing compression (5--20x for episodic memory, 50--500x for procedural skills, 1,000x+ for declarative rules), directly reducing context consumption, retrieval latency, and compute overhead. Mapping 20+ systems onto this spectrum reveals that every system operates at a fixed, predetermined compression level: none supports adaptive cross-level compression, a gap we term the **missing diagonal**. We further show that specialization alone is insufficient (both communities independently solve shared sub-problems without exchanging solutions), that evaluation methods are tightly coupled to compression levels, that transferability increases with compression at the cost of specificity, and that knowledge lifecycle management remains largely neglected. We articulate open problems and design principles for scalable, full-spectrum agent learning systems.

### 中文翻译
当 LLM agent 扩展到长周期、多会话部署时，高效管理累积经验成为关键瓶颈。Agent 记忆系统和 agent 技能发现都试图解决这一挑战，从交互轨迹中提取可复用知识，但对 22 篇核心论文的 1,136 条引用分析显示，两个社区的交叉引用率不足 1%。我们提出**经验压缩谱系**（Experience Compression Spectrum），一个将记忆、技能和规则置于同一压缩轴上的统一框架（情景记忆 5--20x，程序化技能 50--500x，声明式规则 1,000x+），直接降低上下文消耗、检索延迟和计算开销。将 20+ 系统映射到该谱系后发现，每个系统都运行在固定的、预设的压缩级别上：没有任何系统支持自适应跨级别压缩，我们将这一空白称为**缺失对角线**（missing diagonal）。我们进一步表明，仅靠专业化是不够的（两个社区独立解决相同的子问题而不交换方案），评估方法紧密耦合于压缩级别，可迁移性随压缩增加而提高但以牺牲特异性为代价，以及知识生命周期管理在很大程度上被忽视。我们阐明了可扩展、全谱系 agent 学习系统的开放问题和设计原则。

## 1. 解决什么问题？

### 背景
LLM agent 在长时间运行中会积累大量交互经验（状态、动作、观察、反馈的序列）。这些经验如果全部保留，会迅速耗尽上下文窗口，导致检索延迟飙升和计算开销不可持续。为此，agent 研究社区发展出两条独立路径：**agent memory**（记忆系统，压缩原始轨迹为情景记忆以供检索）和 **agent skill discovery**（技能发现，将经验提炼为可复用的程序化技能）。两者本质都在做同一件事——从交互轨迹中提取可复用知识——但两个社区几乎互不引用，各自独立解决相同的子问题。

### 问题是什么
三个核心问题：

1. **社区隔离与重复劳动**。Memory 社区和 skill 社区各自独立解决检索、冲突检测、过期识别、下游效用评估等相同子问题，但从不交换解决方案。该论文对 22 篇核心论文的 1,136 条引用分析显示，memory 论文引用 skill 工作的比例仅为 0.7%（4/566），skill 论文引用 memory 工作的比例仅为 1.2%（7/570）。没有任何一篇 skill 综述引用过任何 memory 系统，仅有一篇 memory 综述引用过 skill 工作（且仅引用了 Voyager）。

2. **缺乏统一视角**。Memory、skills、rules 三者本质上是同一件事——经验压缩——的不同程度，但此前没有人将它们放在同一框架下理解。这导致三个社区各自发展出不兼容的评估方法、存储格式和生命周期管理策略。

3. **"缺失对角线"**。所有 20+ 被映射的系统都固定在单一压缩级别运行。没有任何系统能够根据任务需求动态选择压缩级别（如对高频任务使用 skill，对低频任务回退到 memory），也无法将知识在压缩级别之间升降级（如当足够多的 memory 证据积累时自动提升为 skill，或当 skill 过时时自动降级为 memory）。这被作者称为 **missing diagonal**。

## 2. 用了什么方法？

### 核心思想
Memory、skills、rules 并不是三个独立的研究问题，而是**经验压缩轴上压缩程度不同的三个点**。压缩越高，上下文消耗越少、检索越快、计算开销越低，但特异性（对具体场景的精确匹配能力）也越低。一个好的 agent 应当能够在全谱系上动态选择压缩级别，而不是固定在某一级。

30 秒版本：agent 记忆和 agent 技能本质上是在做同一件事——压缩经验。存储原始轨迹、压缩为情景记忆、提炼为可复用技能、抽象为声明式规则，只是压缩比不同（1x, 5-20x, 50-500x, 1000x+）。当前所有系统都只在一个压缩级别工作，没有一个能动态切换。

### 方法架构

本文是**立场/综述论文**（position paper），核心贡献是概念框架而非算法实现。论文包含四个主要部分：

**（1）经验压缩谱系的形式化定义。**

定义压缩函数 `C_L: T -> K_L`，将交互轨迹 T（状态、动作、观察、反馈的序列）映射为四个压缩级别的知识产物：

| 层级 | 名称 | 压缩比 | 知识形态 | 上下文消耗 | 检索延迟 | 特异性 | 可迁移性 |
|------|------|--------|----------|-----------|---------|--------|----------|
| L0 | Raw Trace | 1:1 | 原始交互迹 | 极高 | 极高 | 极高 | 极低 |
| L1 | Episodic Memory | 5--20x | 压缩后的情景记忆 | 高 | 高 | 高 | 低 |
| L2 | Procedural Skill | 50--500x | 可复用的程序化技能 | 中 | 中 | 中 | 中 |
| L3 | Declarative Rule | 1,000x+ | 抽象声明式规则 | 低 | 低 | 低 | 高 |

关键澄清：这四个层级**不是顺序流水线阶段**。压缩谱系描述的是输出空间，而非固定的处理顺序。一个系统可以从 L0 直接跳到 L2，也可以从 L2 降级回 L1。

**（2）社区隔离的量化引用分析。**

对 22 篇核心论文的 1,136 条引用进行分析，量化两社区隔离程度：

- Memory 论文引用 skill 工作：0.7%（4/566）
- Skill 论文引用 memory 工作：1.2%（7/570）
- 没有任何 skill 综述引用过 memory 系统
- 仅有一篇 memory 综述引用过 skill 工作（仅 Voyager）

**（3）20+ 系统的谱系映射。**

按三个标准筛选系统（从交互轨迹中学习、产生持久化知识产物、2023 年后发表），将 20+ 系统映射到压缩谱系：

- L1 聚类：10 个系统（各类 memory 系统，如 Mem0 ~15x 压缩，26,000 tokens 到 1,800 tokens）
- L2 聚类：8 个系统（各类 skill 系统，如 Trace2Skill ~100-500x 压缩，200 个任务通过 128 个子 agent 实现）
- L1--L2 跨级：2 个系统
- L3 聚类：0 个系统（没有任何系统能达到声明式规则级别）

每个系统标注了压缩级别、机制（LLM、RL、元学习、多 agent、治理、搜索）和生命周期支持（部分/无/是）。

**（4）跨级别性能证据的聚合。**

从已发表研究中聚合高压缩 vs 低压缩表示的性能对比：

| 研究 | 高压缩 | 低压缩基线 | 性能提升 |
|------|--------|-----------|---------|
| SkillRL | L2 skills | L1 轨迹检索 | +68.5pp (ALFWorld) |
| Trace2Skill | L2 skills | 人类编写的 skills | +21.5pp (SpreadsheetBench) |
| Trace2Skill | L2 skills | 无 skill 基线 | +42.1pp (SpreadsheetBench) |
| SkillsBench | 人工策展的 L2 skills | 无 skill 基线 | +16.2pp (多任务) |
| SkillsBench | 自生成的 L2 skills | 无 skill 基线 | +0.0pp (多任务) |
| EvoSkill | L2 skills | 无 skill 基线 | +5.3% (BrowseComp) |
| RuleShaping | L3 约束 | 零样本 | +7--14pp (SWE-bench) |

### 关键创新

1. **经验压缩谱系作为统一框架**。核心智力贡献是将 agent memory、skill discovery 和 rule learning 重新定义为同一个压缩轴上的不同点，而非三个独立问题。这重新框架了整个研究格局，使跨社区比较成为可能。

2. **"缺失对角线"（missing diagonal）的识别**。通过将 20+ 系统映射到谱系，揭示没有任何现有系统支持自适应跨级别压缩——即根据轨迹特征动态选择压缩级别、在证据积累时将知识向上提升（memory -> skill -> rule）、或当规则过于抽象时向下降级。这被框架化为一个元学习问题。

3. **社区隔离与共享子问题的量化证据**。首次用数据证明 memory 和 skill 社区之间 <1% 的交叉引用率，并揭示两个社区独立解决相同子问题（增长存储中的检索、冲突检测、过期识别、下游效用评估）而不共享解决方案。

4. **可测试预测与全谱系系统设计原则**。超越描述性分析，生成可证伪预测（L2 在跨域迁移上应优于 L1；L1+L2 应优于单一级别，且差距随时间扩大；可迁移性-特异性曲线应为凹形，L2 处于最佳点；L3 规则作为约束时最有效），并提出具体设计原则：级别无关的压缩核心、双向升降级机制、持续生命周期治理。

## 3. 实验怎么设计的？

### 数据集
本文是立场/综述论文，**未引入新数据集**。它聚合了来自现有文献的基准结果：

| 基准 | 使用方 | 类型 |
|------|--------|------|
| ALFWorld | SkillRL | 具身 agent 任务完成 |
| SpreadsheetBench | Trace2Skill | 电子表格操作任务 |
| BrowseComp | EvoSkill | 网页浏览 QA |
| SWE-bench | RuleShaping | 软件工程任务 |
| 多任务（多种） | SkillsBench | 多样化 agent 任务 |
| SealQA | EvoSkill | 问答 |

论文自身的实证贡献是 22 篇核心论文 1,136 条引用的引用分析，而非新的基准数据。

### 基线方法
论文聚合了多项研究中的跨级别比较：

| 研究 | 高压缩表示 | 低压缩基线 |
|------|-----------|-----------|
| SkillRL | L2 skills | L1 轨迹检索 |
| Trace2Skill | L2 skills | 人类编写的 skills / 无 skill 基线 |
| SkillsBench | 人工策展的 L2 skills | 无 skill / 自生成 L2 |
| EvoSkill | L2 skills | 无 skill |
| RuleShaping | L3 约束 | 零样本 |

论文自身的框架级比较是在 memory 和 skill 社区之间展开，展示它们独立解决相同子问题且不交叉引用。

### 评估指标
论文识别出**级别耦合的评估**（level-coupled evaluation）：

- **L1（情景记忆）**：QA 指标——F1 分数、精确匹配
- **L2（程序化技能）**：任务成功率
- **L3（声明式规则）**：无既定评估方法（LLM-as-Judge 给出"评估已解决"的假象，但实际并非如此）

论文提出统一指标：**存储知识每 token 的下游 agent 性能影响**——一个捕获"存储知识的每 token 价值"的效率指标，不受压缩级别影响。

### 主要结果

所有结果均聚合自已发表研究：

| 结果 | 数值 | 来源 |
|------|------|------|
| 跨社区交叉引用率 | <1%（memory->skill 0.7%，skill->memory 1.2%） | 本文引用分析 |
| L2 vs L1 检索（ALFWorld） | +68.5pp | SkillRL |
| L2 vs 人类编写 skills（SpreadsheetBench） | +21.5pp | Trace2Skill |
| L2 vs 无 skill（SpreadsheetBench） | +42.1pp | Trace2Skill |
| 策展 L2 vs 无 skill（多任务） | +16.2pp | SkillsBench |
| 自生成 L2 vs 无 skill（多任务） | +0.0pp | SkillsBench |
| L2 vs 无 skill（BrowseComp） | +5.3% | EvoSkill |
| L3 约束 vs 零样本（SWE-bench） | +7--14pp | RuleShaping |
| L2 跨模型尺寸迁移（35B -> 122B） | +57.7pp | Trace2Skill |
| L1 memory 压缩示例（Mem0） | ~15x（26,000 tokens -> 1,800 tokens） | 本文分析 |
| L2 skill 压缩示例（Trace2Skill） | ~100--500x（200 任务，128 子 agent） | 本文分析 |
| Skill 轨迹合并性能波动 | +/-21pp | Ni et al. (2026) |

## 4. 消融实验与结论

### 消融设计
本文是立场/综述论文，未进行自己的消融实验。但它突出强调了所综述文献中的关键消融级发现：

1. **SkillsBench：压缩保真度决定效用。**自生成 L2 skills 提供零收益（+0.0pp），而人工策展的 L2 skills 提升 +16.2pp。这说明仅靠压缩级别本身是不够的——压缩过程的**保真度**（fidelity）决定效用。压缩过程中丢失关键信息会使高级别表示变得无用。

2. **RuleShaping：L3 压缩必须保留塑形信号。**在 L3 级别，负面约束（护栏）提升 7--14pp，而正面指令反而有害。这表明 L3 压缩必须保留**塑形信号**（shaping signals），而非转化为指令性指导。

3. **Library drift（Zhang et al. 2026c）：没有生命周期管理，技能库会退化。**缺乏基于结果的退役机制和有界活跃容量，自进化技能库的性能会下降到无技能基线以下。这隔离出生命周期管理作为根本原因。

4. **Skill trace merging（Ni et al. 2026）：合并技能并不总是有益的。**包含成功轨迹信号可能导致 +/-21pp 的性能波动，说明合并策略需要仔细设计。

### 关键结论

1. **压缩级别不是唯一决定因素。**压缩保真度、塑形信号方向、生命周期管理同等重要。
2. **生命周期管理是最大盲区。**在所有被调研系统中，lifecycle management（遗忘、修订、退役）都是事后考虑，而非一等设计原则。
3. **L3 评估方法缺失。**声明式规则目前没有可靠的评估方法，LLM-as-Judge 给出虚假的安全感。
4. **跨级别动态切换是元学习问题。**确定何时将 memory 提升为 skill、何时将 skill 降级为 rule，本质上是一个需要 agent 自行学习的元决策问题。

## 5. 借鉴价值

### 对该领域的贡献
1. **统一框架**：首次将 agent memory 和 agent skill discovery 两个社区放在同一理论框架下，揭示它们本质在做同一件事——经验压缩。
2. **"缺失对角线"问题**：发现并命名了自适应跨级别压缩这一重要开放问题，为后续研究指明方向。
3. **社区隔离的量化证据**：<1% 交叉引用率是强有力的数据，推动社区交叉融合。
4. **设计原则**：提出级别无关压缩核心、双向升降级、持续生命周期治理三条具体设计原则。

### 横向对比
与 memory-to-skill 方向的已有工作相比：

- **MSCE** 实现了 memory -> skill 的转换，但固定在 L1 -> L2 这一区间，未考虑继续压缩到 L3 或动态调整。本文的压缩谱系为 MSCE 提供了理论坐标系。
- **MemHarness** 关注记忆重建质量，本文关注压缩程度，两者互补——理想系统应同时优化压缩效率和重建保真度。
- **SkillEvolBench** 评估 episodic -> procedural 的转换，正好是压缩谱系中 memory->skill 区间的实证量化。本文为 SkillEvolBench 提供了理论框架。

### 局限性
1. **概念框架，未经实验验证。**谱系作为设计工具的效用有待实验确认；四个离散级别是简化抽象（实际压缩可能是连续的，如 EvolveR 的策略 straddle L2/L3）。
2. **仅限 Scaffold 层面。**框架聚焦于 scaffold/runtime 级别的知识，排除训练时方法（RLHF、Constitutional AI），这些是互补但不同的问题。
3. **综述快照。**2026 年 Q1 的快照，领域发展迅速，系统映射可能很快过时。
4. **仅限文本 agent。**分析聚焦于文本 agent，尽管谱系自然扩展到多模态经验。
5. **无受控跨级别实验。**尚未进行保持源经验不变、仅改变压缩级别的受控实验；现有证据仅与框架预测一致，而非确认性证据。
6. **L3 无评估方法。**声明式规则缺乏既定评估方法，LLM-as-Judge 给出虚假的安全感。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]]
- [[MemHarness-paper|MemHarness]]
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]

### 对比分析

| 维度 | Experience Compression Spectrum | MSCE | MemHarness | SkillEvolBench |
|------|------|------|------|------|
| 论文类型 | 立场/综述 | 方法 | 方法 | 基准 |
| 压缩视角 | 全谱系（L0-L3） | 仅 L1->L2 | 仅 L1（重建质量） | 仅 L1->L2 评估 |
| 动态调整 | 提出但未实现 | 部分（co-evolution） | 未涉及 | 未涉及 |
| 生命周期管理 | 识别为关键空白 | 部分 | 部分 | 未涉及 |
| 社区交叉 | 量化分析 | 未涉及 | 未涉及 | 未涉及 |
| 理论贡献 | 统一框架 | 协同进化机制 | 记忆重建理论 | 评估基准 |
| 与本文关系 | -- | 本文为 MSCE 提供理论坐标系 | 互补：压缩效率 vs 重建保真度 | 本文为 SkillEvolBench 提供理论框架 |

### 位置定位

在 memory-to-skill 研究方向中，本文处于**元层次**——它不是实现 memory-to-skill 转换的具体方法，而是为整个领域提供统一的理论框架。它解释了为什么 MSCE 的 co-evolution、SkillEvolBench 的评估、MemHarness 的重建质量都是同一压缩谱系的不同侧面，并为未来实现"缺失对角线"的全谱系系统提供了设计蓝图。

### 具体对比

**与 [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]] 的对比**

MSCE 实现了 memory -> skill 的转换（L2 policies），但本质上是**固定压缩级别**的操作——从 episodic memory 压缩到 procedural skill。Experience Compression Spectrum 提供了 MSCE 所缺失的**理论框架**：MSCE 的 co-evolution 可以理解为在压缩谱系上从低压缩向高压缩移动，但 MSCE 没有考虑继续压缩到 declarative rules 或动态调整压缩级别。换句话说，MSCE 是"压缩谱系中 L1->L2 段的一个具体实现"，而本文是"整个压缩谱系的地图"。

**与 [[MemHarness-paper|MemHarness]] 的对比**

MemHarness 强调"记忆是重建的不是回放的"，这与本文的压缩谱系形成互补：MemHarness 关注记忆的**重建质量**（重建的保真度），而本文关注记忆的**压缩程度**（压缩的激进程度）。两者结合意味着理想的 agent 记忆系统应当同时优化压缩效率和重建保真度——压缩得太激进会丢失重建所需的细节，压缩得太保守会浪费上下文。这恰好对应了本文 SkillsBench 发现的关键洞见：自生成 L2 skills（高压缩但低保真度）毫无收益，而策展 L2 skills（高压缩且高保真度）提升显著。

**与 [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] 的对比**

SkillEvolBench 评估 episodic experience -> procedural skills 的转换，正是压缩谱系中 memory -> skill 区间的实证量化。本文的压缩谱系为 SkillEvolBench 的评估提供了**理论坐标系**：SkillEvolBench 测量的是 L1->L2 压缩的"转换质量"，而本文给出了压缩比的量级参考（5-20x vs 50-500x）。结合本文的 missing diagonal 概念，SkillEvolBench 的评估可以扩展为：不仅评估 L1->L2 的转换质量，还应评估 agent 是否能够在 L1 和 L2 之间动态切换。

## 我的评价

**8.5/10** -- 一篇高质量的立场论文，用统一框架重新框架了 agent memory 和 skill discovery 两个社区的关系，<1% 交叉引用率的量化数据极具说服力，"missing diagonal" 问题为后续研究指明了清晰方向。扣分项在于：作为概念框架未经验证，压缩比的具体数值（5-20x, 50-500x）需要更多实证支持，且对 missing diagonal 的解决方案未做任何探讨。对 memory-to-skill 方向而言，这篇论文提供的不是新的方法，而是理解整个领域的地图——有了这张地图，我们能更清楚地看到 MSCE 处于什么位置、SkillEvolBench 在测量什么、以及"缺失对角线"才是真正的突破口。

## 相关论文
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]] -- 压缩谱系中 L1->L2 段的具体实现
- [[MemHarness-paper|MemHarness]] -- 互补视角：记忆重建的保真度 vs 压缩程度
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] -- 压缩谱系 L1->L2 区间的实证评估基准
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]] -- 技能库的图压缩方法，与本文压缩谱系直接相关
- [[MemRefine_LLM-Guided_Compression_for_Long-Term_Agent_Memory|MemRefine]] -- L1 级别的 LLM 引导压缩方法

## 外部资源
- [arXiv](https://arxiv.org/abs/2604.15877)
- [PDF](https://arxiv.org/pdf/2604.15877)
- [HTML (experimental)](https://arxiv.org/html/2604.15877v2)
- 代码：暂无公开代码仓库
- 项目页面：暂无