---
date: "2026-08-12"
paper_id: "2608.03874"
title: "ContinualSkillBench: Can LLM Agents Truly Evolve Their Capabilities?"
authors: "Tianyi Guan, Yiding Wang, Haotong Yang, Siyuan Cao, Shirui Liu, Yi Hu, Jiaqi Li, Muhan Zhang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - 基准
  - skill-evolution
  - continual-learning
quality_score: "8.4/10"
related_papers: ["SkillLearnBench", "MetaSkill-Evolve", "SESA", "MUSE-Autoskill", "Comprehensive Survey on Agent Skills"]
created: "2026-08-12"
updated: "2026-08-12"
status: analyzed
---

# ContinualSkillBench: Can LLM Agents Truly Evolve Their Capabilities?

## 基础信息
- **论文ID**：arXiv:2608.03874
- **作者**：Tianyi Guan, Yiding Wang, Haotong Yang, Siyuan Cao, Shirui Liu, Yi Hu, Jiaqi Li, Muhan Zhang
- **机构**：--
- **发布时间**：2026-08-04
- **分类**：cs.AI, cs.CL, cs.LG
- **链接**：[arXiv](https://arxiv.org/abs/2608.03874) | [PDF](https://arxiv.org/pdf/2608.03874)

## 摘要

### 英文摘要
Modern agent frameworks equip large language models with external skill libraries to solve complex tasks. However, it remains unclear whether these systems can effectively evolve their skills and whether the resulting skills improve task-solving capabilities. To bridge this gap, we introduce ContinualSkillBench, a dynamic evaluation framework for in-context continual skill learning. It covers five representative domains, each containing 100 interconnected subtasks ordered by increasing difficulty and opportunities for cross-task skill reuse. Our experiments show that sequential execution generally improves performance, but the gains vary substantially across models and domains. Moreover, in-context learning performs comparably to explicit skill maintenance on average, suggesting that much of the improvement arises from adaptation to prior context and feedback rather than reusable skill abstraction alone. Explicit skills nevertheless provide selective benefits for tasks requiring reusable procedures or precise outputs. We further find that less capable models tend to accumulate larger, more fragmented collections of task-specific skills. These findings show that current in-context skill evolution mechanisms can support continual adaptation, but still struggle to consistently consolidate experience into robust and transferable skills.

### 中文翻译
现代智能体框架为 LLM 配备外部技能库来解决复杂任务。然而，**这些系统能否真正进化它们的技能？技能的进化是否真的提升了任务解决能力？** 这两个问题仍不清楚。本文提出 ContinualSkillBench，一个用于上下文内持续技能学习的动态评估框架。它覆盖 5 个代表性领域，每个领域包含 100 个相互关联的子任务，按难度递增和跨任务技能复用机会组织。实验表明：顺序执行通常能提升性能，但增益在不同模型和领域间差异很大。此外，上下文学习与显式技能维护在平均表现上相当，说明**大部分提升来自于对先前上下文和反馈的适应，而非可重用的技能抽象本身**。显式技能仍然在需要可重用过程或精确输出的任务上提供选择性优势。还发现：能力较弱的模型倾向于积累更大、更碎片化的任务特定技能集合。这些发现表明，当前的上下文内技能进化机制可以支持持续适应，但仍难以持续地将经验巩固为稳健和可迁移的技能。

## 1. 解决什么问题？

### 背景
现在很多 agent 框架（如 EvoAgent、MetaSkill-Evolve、MUSE-Autoskill）都宣称能让智能体"进化技能"——从一个任务中学到的技能，用到下一个任务上，持续积累。但问题是：**这种进化是真的吗？** 还是说只是智能体记住了上下文，看起来像进化了？

### 问题是什么
1. **"进化"效果被夸大了吗？** 很多论文说技能进化有效，但有没有可能是上下文记忆（context adaptation）带来的假象？
2. **显式技能 vs 隐式上下文**：把技能存到技能库（显式维护）vs 让 LLM 在上下文中自然学习（隐式适应），哪个更有效？
3. **跨任务迁移**：技能进化到底能不能跨任务迁移？还是每个任务都重新学？
4. **模型能力的影响**：弱模型和强模型在技能进化上的表现有什么不同？

## 2. 用了什么方法？

### 核心思想
设计一个**动态评估框架**，在 5 个领域各设 100 个递进难度的子任务，让智能体边做任务边学技能，看它到底能不能真正进化——然后对比"显式技能维护"和"隐式上下文学习"的效果，拆解出"进化"的真实来源。

### 框架设计

![[2608.03874_benchmark_sunburst_5_domains_fixed_page1.png|700]]

> 图1：5 个评测领域的旭日图（sunburst），展示各领域的任务结构和子任务分布。

#### 5 个评测领域
| 领域 | 描述 | 子任务数 |
|------|------|---------|
| 领域 1 | 100 个递进子任务 |
| 领域 2 | 100 个递进子任务 |
| 领域 3 | 100 个递进子任务 |
| 领域 4 | 100 个递进子任务 |
| 领域 5 | 100 个递进子任务 |

每个领域的 100 个子任务按难度递增排列，且存在跨任务技能复用的机会。

#### 两种实验条件

![[2608.03874_pipeline_preview_vector_page1.png|700]]

> 图2：评测流程概览，展示两种条件（显式技能维护 vs 隐式上下文学习）的对比设计。

| 条件 | 描述 |
|------|------|
| **Explicit Skill Maintenance（显式技能维护）** | 从完成的任务中提取技能，显式存入技能库，后续任务从库中检索技能 |
| **In-Context Learning（隐式上下文学习）** | 不显式维护技能，仅靠 LLM 的上下文窗口自然适应 |

### 关键创新
1. **"拆解进化"的视角** — 不只是问"进化有没有效"，而是拆解"有效的原因是什么"（上下文适应 vs 真正的技能抽象）
2. **5 域 × 100 子任务的大规模设计** — 覆盖足够多的任务和难度层次，让进化有机会发生
3. **显式 vs 隐式对比** — 直接对比两种机制，揭示出"进化"的主要来源是上下文适应而非技能抽象
4. **弱模型的碎片化现象** — 发现弱模型会积累大量碎片化技能，这一发现对技能库管理有启发

## 3. 实验怎么设计的？

### 数据集
- 5 个代表性领域，每个 100 个子任务
- 共 500 个子任务，按难度递增排序
- 子任务间存在技能复用机会

### 基线方法
- **No-Skill**：无技能基线
- **Explicit Skill Maintenance**：显式技能维护
- **In-Context Learning**：隐式上下文学习
- 不同 LLM 模型（GPT-4、GPT-5 等）

### 评估指标
- 任务成功率
- 技能复用率
- 技能库大小/碎片化程度

### 主要结果

![[2608.03874_skill_pool_size_openai_page1.png|700]]

> 图3：技能库大小随任务执行的变化——弱模型积累更多碎片化技能。

![[2608.03874_skill_calls_frequency_openai_page1.png|700]]

> 图4：技能调用频率分布——大多数技能只被调用少数几次。

| 发现 | 详情 |
|------|------|
| **顺序执行普遍提升性能** | 但不同模型和领域间差异很大 |
| **上下文学习 ≈ 显式技能维护** | 两者平均表现相当，说明"进化"效果主要来自上下文适应 |
| **显式技能仍有用** | 在需要可重用过程或精确输出的任务上，显式技能有明显优势 |
| **弱模型积累碎片化技能** | 弱模型会产生大量小而碎的任务特定技能，而非通用技能 |

![[2608.03874_window_effect_heatmap_local_page1.png|700]]

> 图5：上下文窗口大小对技能进化效果的影响热力图。

![[2608.03874_maintenance_hint_prompt_page1.png|700]]

> 图6：显式技能维护中的提示策略设计。

## 4. 消融实验与结论

### 消融设计
- **显式 vs 隐式**：对比真正的技能库维护和仅靠上下文适应
- **模型规模**：不同能力的 LLM 在技能进化上的差异
- **任务难度**：不同难度层级的技能进化效果

### 关键结论
1. **"进化"的大部分收益来自上下文适应** — 这一发现非常重要，说明很多论文报告的"技能进化效果"可能被高估了
2. **显式技能不是没用，而是有选择性优势** — 在需要精确输出的任务上，显式技能库比纯上下文学习好；但在开放任务上两者差不多
3. **弱模型反而积累更多技能** — 但都是碎片化的，因为它们没法把经验抽象成通用技能
4. **持续进化仍是一个挑战** — 目前的机制能支持持续适应，但难以持续巩固经验成为稳健可迁移的技能

## 5. 借鉴价值

### 对该领域的贡献
1. **质疑"进化"的实证** — 首次通过对照实验拆解了"技能进化"效果的真实来源
2. **方法论贡献** — 显式 vs 隐式的对比设计可以成为后续 skill 进化研究的标准方法论
3. **碎片化现象的发现** — 对 skill 库管理有直接指导意义

### 横向对比
- **VS SkillLearnBench**：SkillLearnBench 评测"持续学习"（同任务迭代改进），ContinualSkillBench 评测"持续进化"（跨任务技能积累和迁移）。两者互补，SkillLearnBench 更关注"方法质量"，ContinualSkillBench 更关注"进化机制"
- **VS MetaSkill-Evolve**：MetaSkill-Evolve 提出双时间尺度元技能进化的方法，ContinualSkillBench 质疑这些方法的效果是否真的来自"进化"
- **VS SESA**：SESA 声称自对弈+技能进化有效，ContinualSkillBench 的分析提出了"是否是上下文适应假象"的质疑

### 局限性
1. **只有 5 个领域**：虽然每个领域 100 任务，但领域的多样性不够
2. **评测框架而非方法**：作为基准，没有提出新的技能进化方法
3. **上下文学习 vs 显式技能的边界**：在实验中，两种条件可能不是完全正交的

## 6. 与已有笔记的对比分析

### 同领域已有笔记
| 对比维度 | 本文（ContinualSkillBench） | SkillLearnBench | MetaSkill-Evolve | SESA |
|----------|---------------------------|----------------|-----------------|------|
| **核心问题** | 进化是真的吗？ | 如何评测持续学习？ | 如何递归进化技能？ | 如何自对弈进化技能？ |
| **方法范式** | 动态评估框架 | 三层评测基准 | 双时间尺度元技能 | 自对弈生成问题 |
| **贡献类型** | 对比验证者/质疑者 | 对比验证者 | 方法提出者 | 方法提出者 |
| **关键发现** | 进化≈上下文适应 | 自我反馈会漂移 | 元技能进化有效 | 自对弈+技能有效 |
| **与本文关系** | 本文本身 | 互补基准 | 被质疑对象 | 被质疑对象 |

### 位置定位
- **本文在领域中的位置**：**质疑者/验证者**——不是提出新方法，而是对已有"进化"方法的有效性提出质疑和实证验证
- **与已有论文的演进关系**：MetaSkill-Evolve/SESA（声称进化有效）→ ContinualSkillBench（质疑有效性的来源）→ 未来（需要更严谨的进化机制验证方法）
- **后续研究方向**：结合 SkillLearnBench 的评测维度和 ContinualSkillBench 的对比设计，可以设计更有说服力的进化机制验证实验

## 我的评价

**8.4/10** — 一篇重要的"降温"论文。在 agent skill 进化被过度宣传的背景下，通过精巧的对照实验揭示"大部分进化效果来自上下文适应"这一事实，具有重要的方法论价值。但 5 个领域的覆盖范围和对"显式 vs 隐式"的严格区分还有改进空间。

## 相关论文
- [[A_Comprehensive_Survey_on_Agent_Skills_Taxonomy,_Techniques,_and_Applications|A Comprehensive Survey on Agent Skills]] — 综述引用
- [[SkillLearnBench_Benchmarking_Continual_Learning_Methods_for_Agent_Skill_Generation_on_Real-World_Tasks|SkillLearnBench]] — 互补基准
- [[MetaSkill-Evolve_Recursive_Self-Improvement_via_Two-Timescale_Meta-Skill_Evolution|MetaSkill-Evolve]] — 被质疑的方法
- [[Self-Play_Meets_Skill_Evolution_SESA|SESA]] — 被质疑的方法

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.03874)
- [PDF](https://arxiv.org/pdf/2608.03874)