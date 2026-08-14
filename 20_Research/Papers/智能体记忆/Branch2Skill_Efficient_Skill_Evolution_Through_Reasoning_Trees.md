---
date: "2026-08-11"
paper_id: "2608.08677"
title: "Branch2Skill: Efficient Skill Evolution Through Reasoning Trees"
aliases: [Branch2Skill]
authors: "Yanwei Ren, Haotian Zhang, Likang Xiao, Jiaxing Huang, Jiayan Qiu, Baosheng Yu, Quan Chen, Liu Liu"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-evolution
  - MCTS
  - reasoning-tree
  - token-efficiency
  - skill-optimization
  - shared-prefix
quality_score: "8.2/10"
related_papers: []
created: "2026-08-11"
updated: "2026-08-11"
status: analyzed
---

# Branch2Skill: Efficient Skill Evolution Through Reasoning Trees

## 基础信息
- **论文ID**：2608.08677
- **作者**：Yanwei Ren, Haotian Zhang, Likang Xiao, Jiaxing Huang, Jiayan Qiu, Baosheng Yu, Quan Chen, Liu Liu
- **机构**：[从论文获取]（Affiliations 1-6，含悉尼大学等合作机构）
- **发布时间**：2026-08-09
- **会议/期刊**：arXiv (cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2608.08677) | [PDF](https://arxiv.org/pdf/2608.08677)

## 摘要

### 英文摘要
Skill evolution improves agent skills through feedback over time, with failed trajectories often providing informative signals by revealing incomplete or misleading behaviors. However, existing methods mainly rely on single trajectories, where early reasoning errors can propagate through subsequent steps and weaken the feedback available for skill refinement. Consequently, improving skills requires repeated cycles of rollout, diagnosis, and update, incurring substantial token costs. To address this challenge, we introduce Branch2Skill, an efficient framework that transforms a single reasoning tree into dense supervision for skill evolution. For each task or problem, Branch2Skill performs Monte Carlo tree search under a fixed budget to obtain diverse reasoning trajectories, then compares an elite path with sibling alternatives sharing the same prefixes to extract step-wise evidence about which reasoning patterns to retain, revise, or avoid. Finally, Branch2Skill distills multi-step evidence into reusable updates, allowing one reasoning tree to provide supervision across multiple reasoning steps and reducing the need for repeated rollout-update cycles. Across six benchmarks covering reasoning and agentic tasks, Branch2Skill consistently improves task performance while enhancing skill evolution efficiency. For example, with GPT 5.5 as the target model, Branch2Skill uses 73.2% fewer tokens than SkillOpt, while achieving superior performance. These results demonstrate that reasoning trees can support not only more effective trajectory search, but also richer supervision for more efficient skill improvement. Code will be published.

### 中文翻译
技能进化（skill evolution）通过反馈提升 agent 技能，失败的轨迹往往能揭示不完整或误导性的行为模式。然而，现有方法主要依赖单条轨迹，其中早期的推理错误会传播到后续步骤，削弱可用于技能精化的反馈信号。因此，改进技能需要重复的 rollout、诊断和更新循环，耗费大量 token。为解决这一挑战，我们提出 Branch2Skill，一个高效的框架，将单个推理树转化为密集监督信号用于技能进化。对于每个任务/问题，Branch2Skill 在固定预算下执行蒙特卡洛树搜索（MCTS）获得多样化的推理轨迹，然后比较精英路径与共享相同前缀的同级备选路径，提取步骤级的证据——哪些推理模式应保留、修改或避免。最后，Branch2Skill 将多步证据蒸馏为可复用的更新，使一个推理树能跨多个推理步骤提供监督，减少重复 rollout-update 循环的需求。在覆盖推理和 agentic 任务的六个基准上，Branch2Skill 一致提升了任务性能并提高了技能进化效率。例如，以 GPT-5.5 为目标模型，Branch2Skill 比 SkillOpt 少用 73.2% 的 token，同时取得了更优性能。

## 1. 解决什么问题？

### 背景
LLM agent 通过积累经验、随时间改进能力来解决多样化任务。直接更新模型参数成本高且不切实际，因此社区转向**外部化学习**——使用可复用的工件来存储经验。**技能（skill）** 就是这种工件：命名、可加载的任务特定程序/脚本/规则包，agent 可为某类工作调用。技能进化（skill evolution）通过执行反馈来修订技能，失败的轨迹特别有价值，因为它们揭示了策略在哪不完整、有误导性或不足。

### 问题是什么
现有方法（如 SkillOpt、SkillAdaptor）主要从**单条轨迹**中提取证据来改进技能。但单条轨迹暴露的只是模型推理分布中的一条路径：
1. **早期推理错误会传播**：一旦早期决策进入有缺陷的推理状态，后续步骤可能只是继承原错误前提或进行局部修补，而不是产生可学习的教训。把这些步骤当作独立反馈，可能会编码症状而非根源。
2. **监督信号稀疏**：虽然定位第一个可操作的故障可以减少歧义（如 SkillAdaptor），但证据仍然仅限于一条轨迹。要获得额外的失败信号，就需要新的生成、诊断或更新循环，导致**高 token 成本**。
3. **重复的 rollout-update 循环**：每条轨迹只产生一个可靠的更新信号，改进技能需要反复执行"生成→诊断→更新"循环，token 消耗巨大。

核心问题：**能否利用单个推理树中的多条轨迹（尤其是共享前缀的同级分支）来获得更密集的监督信号，从而减少 token 消耗、提高技能进化效率？**

## 2. 用了什么方法？

### 核心思想
Branch2Skill 的核心思想是：**用 MCTS 构建单个推理树，然后通过对比精英路径与共享前缀的同级分支，从一次搜索中获得多个步骤级的技能更新信号**。这样做的好处是：不需要为每个信号单独做 rollout，一个推理树就能提供跨多个推理步骤的密集监督。

### 方法架构
论文框架图（Figure 3）：

![[截屏2026-08-11 17.06.48.png|1186]]

> 图3：Branch2Skill 总览。每个更新步，当前技能固定，目标模型为每个采样问题构建一个推理树。PUCT 在高分节点和少访问备选之间分配搜索。搜索结束后，收集精英路径和每个选定步骤的兄弟节点。技能模型（优化器）通过 Append、Replace、Delete 操作修订当前技能。在固定验证集上直接评估，性能不下降则接受候选，否则恢复前一个技能。

方法流程（Figure 4 的 ALFWorld 示例）：

![[branch2skill_fig4.png|800]]

> 图4：ALFWorld 任务上基于树的证据提取示例。Branch2Skill 对比正确路径与暴露不同执行错误的备选分支，将这些局部对比转换为 Add、Replace、Delete 编辑来修订技能。

### 关键创新
1. **共享前缀兄弟对比（核心创新）** — 从 MCTS 树中选出精英路径后，在每个深度对比该步骤与共享相同前缀的同级备选。因为共享前缀，下游结果的差异可直接归因于该深度做出的决策——比独立轨迹之间的对比更局部、更精确。不需要额外的错误归因模型。
2. **单树多步密集监督** — 一个推理树在多个深度都有割裂的对比信号，因此一个树的搜索就能为多个推理步骤提供更新证据。而不是像现有方法那样每条轨迹只产生一个信号。这使得 token 效率大幅提升（73.2% 的减少）。
3. **三步技能修订操作** — Append（添加缺失规则/前提条件）、Replace（修复冲突的指导）、Delete（删除误导/冗余的指导）。结合多个树的证据，帮助技能模型区分重复性弱点与孤立错误。
4. **非回归验证门** — 候选技能在固定验证集上直接评估（不用树搜索），要求所有指定指标都不下降。没有下降则接受，否则丢弃。保留下验证性能最强的检查点用于最终评估。

### 数学公式（Markdown LaTeX）
- **PUCT 选择分数**：
    $$\operatorname{PUCT}(u,v)=Q(v)+c_{\mathrm{puct}}P(v\mid u)\frac{\sqrt{\max(1,N(u))}}{1+N(v)}$$
  其中 $Q(v)$ 是节点 $v$ 的平均备份分数，$N(\cdot)$ 是访问次数，$P(v\mid u)$ 是创建时的先验概率，$c_{\mathrm{puct}}$ 控制探索程度。

- **精英路径与兄弟节点集**：
    $$\pi^{\star} = \left(S_{1}^{i_{1}^{\star}},\ldots,S_{L}^{i_{L}^{\star}}\right)$$
    $$\mathcal{B}_{d} = \Bigl\{S_{d}^{j} \Bigm| \operatorname{pa}(S_{d}^{j})=\operatorname{pa}(S_{d}^{i_{d}^{\star}}),j\neq i_{d}^{\star}\Bigr\}$$
  其中 $\operatorname{pa}(\cdot)$ 表示父节点。$\mathcal{B}_{d}$ 是与精英路径选定步骤共享父节点的所有同级备选。

- **非回归验证门**：
    $$\mathcal{K}_{t+1}=\begin{cases}
    \widehat{\mathcal{K}}_{t+1}, & \mathbf{g}(\widehat{\mathcal{K}}_{t+1};\mathcal{V})\succeq\mathbf{g}(\mathcal{K}_{t};\mathcal{V}), \\
    \mathcal{K}_{t}, & \text{otherwise},
    \end{cases}$$
  其中 $\succeq$ 要求所有指定验证指标都不下降。

## 3. 实验怎么设计的？

### 数据集
六个基准，覆盖推理和 agentic 任务：
- **SearchQA**：噪声证据问答，1400 测试
- **SpreadsheetBench**：现实工作簿操作，280 测试
- **OfficeQA**：企业文档推理（SkillOpt 对齐分割），172 测试
- **DocVQA**：文档图像问答，374 测试
- **LiveMathematicianBench (LiveMath)**：研究级数学推理，124 测试
- **ALFWorld**：具身规划与工具使用，134 测试

训练集和验证集都很小（每个基准 20-80 训练，18-200 验证），总训练 token 消耗仅 141.3M。

### 基线方法
- **No skill**：无技能基线
- **Human skill**：人工编写技能
- **LLM skill**：从模型参数知识生成一次技能
- **Trace2Skill**：从轨迹蒸馏局部经验
- **TextGrad**：文本梯度优化
- **GEPA**：反思式 prompt 进化
- **SkillOpt**：有界编辑 + 验证集门控（最接近的基线）

### 评估指标
各基准的标准任务准确率（%），加上绝对增益（相对于 No skill 的百分点变化）。

### 主要结果
**主结果（Table 2，部分摘要）**：

| 模型 | 方法 | SearchQA | Spreadsheet | OfficeQA | DocVQA | LiveMath | ALFWorld |
|------|------|----------|-------------|----------|--------|----------|----------|
| GPT-5.5 | No skill | 77.7 | 41.8 | 33.1 | 78.8 | 37.6 | 83.6 |
| | SkillOpt | 80.4 | 76.4 | 72.1 | 91.2 | 54.8 | 95.5 |
| | **Branch2Skill** | **83.9** | **77.5** | 70.9 | **92.2** | **60.5** | **96.3** |
| GPT-5.4 | No skill | 76.9 | 41.4 | 50.0 | 77.6 | 36.8 | 75.4 |
| | SkillOpt | 78.5 | 61.4 | 62.8 | 90.4 | 44.0 | 91.0 |
| | **Branch2Skill** | **82.8** | **66.8** | **65.1** | **91.2** | **50.8** | **91.8** |
| GPT-5.4-nano | No skill | 55.8 | 23.5 | 16.3 | 30.8 | 23.2 | 34.3 |
| | SkillOpt | 74.8 | 42.5 | 12.2 | 80.2 | 27.2 | 69.4 |
| | **Branch2Skill** | **80.1** | **48.2** | 29.7 | **84.2** | **31.5** | **71.6** |

**关键发现**：
- Branch2Skill 在 30 个设置中排名最好或并列 26 个，超越 SkillOpt 的 27 个
- 平均分从 50.8 提升到 69.1（SkillOpt 为 66.0），平均增益 18.3 点（SkillOpt 15.3 点）
- 优势在 LiveMath 最大（+5.6 点）和 OfficeQA（+4.7 点）
- 最弱模型 GPT-5.4-nano 上，超越 No skill 达 26.9 点，超越 SkillOpt 6.5 点

**效率结果**：
- 跨 6 个 GPT-5.5 实验，Branch2Skill 使用 141.3M 进化 token，比 SkillOpt 的 526.7M 减少 **73.2%**
- 总测试增益从 117.8 提升到 128.7（+9.3%）
- 每百万 token 增益从 0.224 提升到 0.911（**4.07 倍**）
- 在 LiveMath 上 token 从 23.2M 降到 6.7M（减少 71.1%）

## 4. 消融实验与结论

### 消融设计
消融实验（Table 3）在 SearchQA 和 LiveMath 上进行，控制三个搜索参数 + 证据选择方法：

| 因素 | 设置 | SearchQA | LiveMath |
|------|------|----------|----------|
| 最大深度 | 2→6 | 78.5→83.9 | 52.4→60.5 |
| 子节点数 | 1→3 | 79.3→83.9 | 53.2→60.5 |
| 迭代预算 | 10→40 | 78.3→83.9 | 57.3→60.5 |
| 选择方法 | 单路径 | 81.0 | 46.8 |
| | 整树 | 78.3 | 45.2 |
| | **Branch2Skill** | **83.9** | **60.5** |

### 关键结论
1. **搜索深度和广度都重要**：深度 2→6 提升 5.4/8.1 点，子节点数 1→3 提升 4.6/7.3 点——更宽的搜索提供更多对比信号。
2. **证据选择方法最关键**：在 LiveMath 上，Branch2Skill 的共享前缀对比比单路径（仅精英路径，无兄弟对比）高出 **13.7 点**，比整树（所有节点都发给优化器）高出 **15.3 点**。这说明**结构化对比优于原始数据量**——不是节点越多越好，而是恰当地对比共享前缀的兄弟节点才能提取精确信号。
3. **整树策略反而更差**（在 LiveMath 上 45.2 < 单路径 46.8），说明无筛选的噪声会稀释有用信号。
4. **跨模型和跨数据集的迁移有效**：从 GPT-5.4 进化的技能冻结后应用到 GPT-5.5 和 GPT-5.4-mini，LiveMath 分别提升 18.9 和 21.6 点。从 OlympiadBench 进化的数学技能迁移到 Omni-MATH 也有稳定提升。
5. **非回归验证门有效**：验证曲线非递减，确保每次修订至少不损伤已有能力。

## 5. 借鉴价值

### 对该领域的贡献
Branch2Skill 的核心贡献是**将推理树搜索从"提高当前问题解决率"扩展到"为持久技能进化提供密集监督"**。具体来说：
- 证明了 MCTS 的兄弟分支对比可以作为技能更新的**结构化信号源**，不需要额外归因模型
- 实现了**一次搜索、多层更新**，大幅提高了技能进化的 token 效率（73.2% 减少 + 4.07 倍增益/ token）
- 验证了**共享前缀对比**比单路径或整树策略更有效——不是数据量的问题，而是对比结构的问题
- 跨 6 个基准、5 个目标模型的一致性提升，表明该方法有良好的泛化性

### 横向对比
- 相比 **SkillOpt**（最接近的基线）：SkillOpt 从单条轨迹中提取一个更新信号，需要反复 rollout→诊断→更新循环。Branch2Skill 用 MCTS 的一个推理树提取多个信号，token 减少 73.2% 且性能更好。
- 相比 **SkillAdaptor**：SkillAdaptor 定位第一个可操作故障然后定向修订，每条轨迹只产生一个信号。Branch2Skill 在同一树的多个深度收集对比信号。
- 相比 **SkillCAT**：SkillCAT 对比成功和失败轨迹，但独立轨迹可能在此之前已多处发散。Branch2Skill 的兄弟节点共享前缀，对比更精确归因。
- 相比 **SkillGrad / TextGrad**：这些方法用梯度/动量迭代优化，但每条轨迹只有一条信号。Branch2Skill 通过树结构获得更密集的监督。
- 相比 **SkillHone**：SkillHone 关注跨会话的持久决策历史，用角色分离的子 agent 做持续维护。Branch2Skill 关注**单次进化步的效率**——用 MCTS 密集采样来减少 rollout 次数。两者互补：Branch2Skill 让每次进化更高效，SkillHone 让进化过程可持久维护。

### 局限性
- 仅评估了 GPT-5.5 作为 skill model（优化器），其他模型作为 skill model 的效果未充分探索
- 树搜索的迭代预算（40）和子节点数（3）相对较小，更大规模搜索的效果未知
- 训练集非常小（20-80 个样本），在大规模训练集上的表现未验证
- 技能更新仅限于自然语言描述，未探索代码/结构化技能表示
- 使用 GPT-5.5 作为 skill model 时成本较高（虽然总 token 减少了），依赖强模型做优化

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillHone_A_Harness_for_Continual_Agent_Skill_Evolution_Through_Persistent_Decision_History|SkillHone]] — 基于持久决策历史的持续技能进化 harness
- [[SkillOpt-Lite|SkillOpt-Lite]] — 更快更好的 agent 自进化（未直接笔记，但 SkillOpt 是基线）
- [[SkillAdaptor|SkillAdaptor]] — 从轨迹中自适配技能（未直接笔记，但文中引用）
- [[SkillCAT|SkillCAT]] — 对比评估 + 拓扑感知技能自进化（未直接笔记，但文中引用）
- [[Trace2Skill|Trace2Skill]] — 从轨迹蒸馏局部经验为可迁移技能

### 对比分析（重点：Branch2Skill vs SkillHone）

| 对比维度 | Branch2Skill | SkillHone | 差异分析 |
|----------|-------------|-----------|----------|
| 核心问题 | 单次进化步的 token 效率 | 跨会话的持续维护 | **效率和连续性是两个正交维度** |
| 方法范式 | MCTS + 兄弟对比 + 三步编辑 + 验证门 | 决策历史 + 角色分离子 agent + 脱敏反馈 | 树搜索 vs 历史增强 |
| 信号来源 | 推理树的兄弟节点对比 | 练习探针的脱敏评估报告 | 结构化对比 vs 聚合评估 |
| 更新粒度 | 多步密集信号/树 | 单步诊断/修订/评估/决策 | 每树多个信号 vs 每轮一个决策 |
| 效率指标 | 73.2% token 减少，4.07x 增益/ M token | 15.8 点 GAIA 提升 vs 商业检索 | 面向 token 效率 vs 面向决策质量 |
| 跨会话能力 | 无（单轮进化） | 有（持久决策历史） | Branch2Skill 不解决跨会话问题 |
| 评估领域 | 推理 + agentic（6 基准） | 深度研究（GAIA, WebWalkerQA） | 领域互补 |
| 验证机制 | 非回归验证门（固定验证集） | 脱敏练习反馈 + 评估侧子 agent | 固定验证集 vs 动态脱敏评估 |

### 位置定位
- **Branch2Skill 在领域中的位置**：技能**进化效率**的代表——用推理树搜索从单次采样中获得更多更新信号，大幅减少 token 消耗。
- **SkillHone 在领域中的位置**：技能**持续维护**的代表——用持久决策历史让跨会话进化不丢失上下文。
- **演进关系**：两者互补。Branch2Skill 解决"进化快不快"（token efficiency），SkillHone 解决"进化能不能持续"（maintainability）。理想情况下，可以将 Branch2Skill 的密集信号提取技术嵌入 SkillHone 的持续进化框架。
- **后续研究方向**：① Branch2Skill + SkillHone 结合——让每次进化步既高效（Branch2Skill）又可持久维护（SkillHone）；② 将兄弟对比技术扩展到多技能互依共进化场景；③ 将树搜索应用于更复杂的领域（如编码、多模态）。

## 我的评价

**8.2/10** — 以"MCTS 推理树 + 共享前缀兄弟对比"为核心，将单次搜索转化为多步密集技能更新信号，大幅提升 token 效率（73.2% 减少，4.07x 增益/ token），在 6 基准上一致超越 SkillOpt。消融实验清晰证明了结构化对比优于单路径或整树。与 SkillHone 互补——一个追求效率，一个追求可维护性。局限是仅评估 GPT-5.5 作为 skill model、训练集规模较小。

## 相关论文
- [[SkillHone_A_Harness_for_Continual_Agent_Skill_Evolution_Through_Persistent_Decision_History|SkillHone]] — 持续技能进化，与 Branch2Skill 互补（维护 vs 效率）
- [[SkillOpt|SkillOpt]] — 最接近的基线，Bound-and-Validate 技能优化
- [[SkillAdaptor|SkillAdaptor]] — 从轨迹中定位首个故障并定向修订
- [[SkillCAT|SkillCAT]] — 对比评估 + 拓扑感知技能自进化
- [[Trace2Skill|Trace2Skill]] — 从轨迹蒸馏局部经验

## 外部资源
- [论文链接](https://arxiv.org/abs/2608.08677)
- [代码链接] 将发布（论文中声明）