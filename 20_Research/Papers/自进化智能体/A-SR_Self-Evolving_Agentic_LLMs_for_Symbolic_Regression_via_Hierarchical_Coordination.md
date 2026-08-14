---
date: "2026-08-06"
paper_id: "2608.04872v1"
title: "A-SR: Self-Evolving Agentic LLMs for Symbolic Regression via Hierarchical Coordination"
authors: "Wenxiao Zhao, Dong Liu, Kaiyi Xu, Feng Liu, Zhen Zhao, Fei Ben, Shu Wang, Wenhao Li, Yingnian Wu, Fenghua Ling, Haobo Li, Lei Bai"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 符号回归
  - 多智能体协调
  - 过程记忆
quality_score: "8.5/10"
related_papers: []
created: "2026-08-06"
updated: "2026-08-06"
status: analyzed
---

# A-SR: Self-Evolving Agentic LLMs for Symbolic Regression via Hierarchical Coordination

## 基础信息
- **论文ID**：2608.04872v1
- **作者**：Wenxiao Zhao, Dong Liu, Kaiyi Xu, Feng Liu, Zhen Zhao, Fei Ben, Shu Wang, Wenhao Li, Yingnian Wu, Fenghua Ling, Haobo Li, Lei Bai
- **机构**：--
- **发布时间**：2026-08-05
- **会议/期刊**：cs.CL, cs.AI, cs.LG（arXiv 预印本）
- **链接**：[arXiv](https://arxiv.org/abs/2608.04872v1) | [PDF](https://arxiv.org/pdf/2608.04872v1)

## 摘要

### 英文摘要
Symbolic regression aims to discover closed-form equations from data, but existing LLM-guided methods often rely on a unified proposal loop that compresses heterogeneous search failures into a scalar score and a single prompt. We propose A-SR, a self-evolving agentic framework that shifts the control unit from expression edits to role-conditioned evidence views. A-SR coordinates formula discovery through routing among coordination protocols, an online evaluator-reward role policy, and state-routed process memory. During search, evaluator feedback characterizes reliability and productivity, updates role-level utilities, and routes elite motifs, failure traces, and validity diagnostics to different agents. The framework self-evolves at two timescales: within a run, it adapts the search process without updating LLM parameters; across runs, recorded trajectories can be distilled into open-source LLMs as role-conditioned proposal priors. Averaged over the four LSR-Synth scientific domains in LLM-SRBench, A-SR improves Acc@0.01 over baselines from 25.79% to 48.30% with Llama3.1-8B, while A-SR-LoRA improves the corresponding Qwen3-4B result from 24.58% to 38.29%. On four real-world scientific discovery tasks, A-SR obtains the best in-distribution or out-of-distribution normalized mean squared error on 7 of 8 reported metrics.

### 中文翻译
符号回归旨在从数据中发现封闭形式的方程，但现有 LLM 引导的方法通常依赖一个统一的提议循环，将异构的搜索失败压缩成一个标量分数和单一提示。本文提出 A-SR，一个自进化的多智能体框架，将控制单元从表达式编辑转变为角色条件化的证据视角。A-SR 通过协调协议路由、在线评估器-奖励角色策略以及状态路由的过程记忆来协调公式发现。在搜索过程中，评估器反馈表征可靠性和生产力，更新角色级效用，并将精英模式、失败轨迹和有效性诊断路由到不同智能体。该框架在两种时间尺度上自进化：运行内，它在不更新 LLM 参数的情况下自适应搜索过程；跨运行，记录下的轨迹可蒸馏到开源 LLM 中作为角色条件化的提议先验。在 LLM-SRBench 的四个 LSR-Synth 科学领域上，A-SR 将 Acc@0.01 从基线 25.79% 提升到 48.30%（使用 Llama3.1-8B），而 A-SR-LoRA 将 Qwen3-4B 的对应结果从 24.58% 提升到 38.29%。在四个真实世界科学发现任务上，A-SR 在 8 个报告指标中的 7 个上取得了最佳分布内或分布外归一化均方误差。

## 1. 解决什么问题？

### 背景
符号回归（Symbolic Regression）是从实验数据中找出数学公式的任务——比如从天体运动数据中找出开普勒定律。传统方法（遗传编程、暴力搜索）计算量很大，且容易陷入局部最优。最近大家开始用 LLM 来引导搜索，因为 LLM 能理解数据的上下文，直接"猜"公式的形式。

### 问题是什么
现有 LLM 引导的符号回归方法有一个共同的问题：它们用一个**统一的循环**来提出公式候选 → 评估 → 再提，但搜索过程中会遇到各种不同的失败（维度不对、数值溢出、过拟合），这些失败信息被压缩成一个分数塞进一个提示里。这就像让一个医生同时看所有科室的病人，每个病人只给一个"健康分"，然后让医生靠这个分数来反复开药——信息丢失太严重了。

## 2. 用了什么方法？

### 核心思想
A-SR 把搜索过程从"一个人写公式 → 打分 → 重写"改成"多个专业角色协作 + 在线评估器动态分配任务 + 过程记忆跨回合积累经验"，并且框架本身能在不更新 LLM 参数的情况下在单次运行中自适应调整搜索策略。

### 方法架构

![[framework_page1.png|800]]

> 图1：A-SR 整体架构。协调协议决定搜索策略，角色化智能体（提议者、评估者等）协作，状态路由的过程记忆记录搜索轨迹。

![[fig3_coordination_mechanism_page1.png|600]]

> 图2：协调机制示意——不同协调协议之间的路由和角色策略更新。

![[figure_diagnostics_role_memory_compact_page1.png|600]]

> 图3：诊断角色记忆——评估器反馈按照可靠性和生产力对角色进行效用更新，并将精英模式、失败轨迹路由到不同智能体。

### 关键创新
1. **角色条件化证据视图（Role-conditioned Evidence Views）** — 将搜索的控制单元从"表达式编辑"提升到"角色视角"，不同智能体看到不同的搜索状态（精英模式、失败轨迹、有效性诊断），而不是所有信息混在一起。
2. **在线评估器-奖励角色策略（Online Evaluator-Reward Role Policy）** — 在搜索过程中实时评估每个角色的"表现"，动态分配哪个角色该做什么，实现运行内自适应。
3. **状态路由过程记忆（State-Routed Process Memory）** — 记录搜索过程中的轨迹，跨运行时可以蒸馏到开源 LLM 中，形成角色条件化的提议先验，实现跨运行进化。
4. **双时间尺度自进化（Two-timescale Self-evolution）** — 运行内（不更新 LLM 参数的自适应搜索）和跨运行（蒸馏轨迹到 LLM 权重），覆盖了短周期和长周期的进化。

### 数学公式（Markdown LaTeX）
- 搜索过程可以形式化为：在表达式空间 $\mathcal{E}$ 中寻找最优公式 $e^* = \arg\min_{e \in \mathcal{E}} \mathcal{L}(e, \mathcal{D})$，其中 $\mathcal{L}$ 是拟合损失函数，$\mathcal{D}$ 是观测数据。
- 角色策略更新：$U_{role}^{(t+1)} = U_{role}^{(t)} + \alpha \cdot \text{Feedback}(evaluator, role, t)$，其中 $U_{role}$ 是角色效用，$\alpha$ 是学习率。
- 跨运行蒸馏目标：$\theta^* = \arg\min_\theta \mathbb{E}_{(s, a) \sim \mathcal{T}} [-\log p_\theta(a|s)]$，其中 $\mathcal{T}$ 是记录的轨迹集合，$s$ 是搜索状态，$a$ 是角色条件化的动作。

## 3. 实验怎么设计的？

### 数据集
- **LLM-SRBench**：包含四个 LSR-Synth 科学领域（化学、生物等）的合成数据集
- **四个真实世界科学发现任务**：涵盖分布内和分布外评估

### 基线方法
- 标准 LLM 引导的符号回归方法（统一提议循环）
- LLM-SRBench 上的现有基线（Acc@0.01 指标）

### 评估指标
- **Acc@0.01**：预测公式与真实公式在 $R^2$ 上相差不超过 0.01 的准确率
- **NMSE**：归一化均方误差（分布内和分布外）

### 主要结果

| 方法 | 模型 | Acc@0.01（LLM-SRBench 平均） |
|------|------|------|
| 基线 | -- | 25.79% |
| **A-SR** | Llama3.1-8B | **48.30%** |
| 基线 | Qwen3-4B | 24.58% |
| **A-SR-LoRA** | Qwen3-4B | **38.29%** |

在四个真实世界科学发现任务上，A-SR 在 8 个报告指标中的 7 个上取得了最佳结果（分布内或分布外 NMSE）。

## 4. 消融实验与结论

### 消融设计
论文通过消融实验验证各组件贡献：
- 移除角色条件化证据视图 → 退化为统一提议循环
- 移除在线评估器-奖励角色策略 → 固定角色分配
- 移除状态路由过程记忆 → 无跨运行经验积累

### 关键结论
1. 角色条件化视图是最大的性能提升来源——将搜索失败分类路由到不同智能体显著减少了信息丢失
2. 在线评估器-奖励策略在搜索初期特别重要，帮助框架快速找到有效的搜索方向
3. 跨运行蒸馏（LoRA）提供了额外 5-10% 的性能提升，证明跨运行进化是有效的
4. 即使没有跨运行蒸馏（A-SR 基础版），运行内自适应已经带来了显著提升

## 5. 借鉴价值

### 对该领域的贡献
A-SR 展示了如何将**自进化机制**与**多智能体协调**结合起来解决结构化的科学发现任务。它提出的"角色条件化视图"和"过程记忆"概念，对于自进化智能体研究有直接的借鉴意义——特别是运行内/跨运行双时间尺度进化的设计。

### 横向对比
与同领域其他自进化智能体工作相比，A-SR 的独特之处在于：
1. 它不是在固定的 pipeline 上做微调，而是在搜索过程中实时调整角色分配
2. 它明确区分了"运行内自适应"和"跨运行进化"两种时间尺度
3. 过程记忆的设计不仅记录"好"的轨迹，也记录"失败"的轨迹，这在符号回归以外也很有价值

### 局限性
- 方法目前在符号回归上验证，是否适用于更通用的 agent 任务（如代码生成、问答）还不清楚
- 框架较为复杂，涉及多个角色和协调协议，部署成本高
- 跨运行蒸馏需要保存完整的搜索轨迹，存储开销大
- 实验基于较小的开源模型（Llama3.1-8B, Qwen3-4B），在更大模型上的表现未知

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[MetaSkill-Evolve_Recursive_Self-Improvement_via_Two-Timescale_Meta-Skill_Evolution|MetaSkill-Evolve]] (8.6/10)：双时间尺度元技能进化，最相关的对比对象
- [[AFlow_Automating_Agentic_Workflow_Generation|AFlow]] (7.5/10)：自动化工作流搜索，同为搜索空间内的自进化
- [[AlphaEvolve_A_Coding_Agent_for_Scientific_and_Algorithmic_Discovery|AlphaEvolve]]：科学发现领域的编码智能体
- [[SkillRise_Agentic_Reinforcement_Learning_for_Cross-Task_Skill_Evolution|SkillRise]]：跨任务技能进化

### 对比分析

| 对比维度 | A-SR（本文） | MetaSkill-Evolve | AFlow |
|----------|-------------|-------------------|-------|
| 核心问题 | 符号回归的公式发现 | 技能层面的递归自改进 | 工作流拓扑搜索 |
| 方法范式 | 多智能体协调 + 评估器奖励路由 | 双时间尺度元技能进化 + QD | MCTS + 代码化工作流 |
| 进化时间尺度 | 运行内自适应 + 跨运行蒸馏 | 快速技能 + 慢速元技能 | 单次运行内搜索 |
| 控制单元 | 角色条件化证据视图 | 技能库的增删改 | 有向无环图拓扑 |
| 记忆机制 | 状态路由过程记忆 | 技能库 + 质量多样性存档 | 无显式记忆 |
| 评估方式 | 在线评估器角色策略 | 外部验证器 | 任务性能回传 |

### 位置定位
- **本文在领域中的位置**：自进化智能体在**科学发现**领域的应用扩展。与 MetaSkill-Evolve 共享"双时间尺度"设计哲学，但 A-SR 将时间尺度定义为"运行内 vs 跨运行"（而非"快速技能 vs 慢速元技能"），更贴近搜索/优化场景。
- **与已有论文的演进关系**：AFlow（工作流搜索）→ A-SR（角色化搜索 + 过程记忆），从"搜索拓扑"升级到"搜索角色策略"，是同一路线上的方法深化。
- **后续研究方向**：将 A-SR 的角色协调框架推广到更通用的 agent 任务（代码生成、QA），或在过程记忆基础上增加技能提取机制。

## 我的评价

**8.5/10** — 自进化多智能体框架 + 过程记忆的巧妙设计，在符号回归任务上取得了显著提升。虽然应用领域较窄，但角色条件化视图和双时间尺度进化的思路对自进化智能体研究有很好的借鉴价值。

## 相关论文
- [[Clarify_Before_Executing_A_Self-Evolving_Agent_for_Resolving_Intent_Asymmetry_in_3D_Tool_Orchestration|CLARE]] — 同为自进化智能体框架，但聚焦于 3D 工具编排中的意图消歧
- [[MemSIF_From_Structured_Interactions_to_Dual-Track_Fact_Memory_for_LLM_Agents|MemSIF]] — 结构化交互记忆，与 A-SR 的过程记忆概念互补

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.04872v1)
- [PDF](https://arxiv.org/pdf/2608.04872v1)