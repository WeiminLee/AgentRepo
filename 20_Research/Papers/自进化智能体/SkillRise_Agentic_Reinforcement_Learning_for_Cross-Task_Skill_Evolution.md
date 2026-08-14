---
date: "2026-08-03"
paper_id: "2607.26784"
title: "SkillRise: Agentic Reinforcement Learning for Cross-Task Skill Evolution"
authors: "Zhiyuan Yao, Yuxin Chen, Zhengxi Lu, Zishan Xu, Yueqing Sun, Yifu Guo, Yuquan Lu, Zhengzhou Cai, Kangning Zhang, Zhuowen Han, Zi-Han Wang, Ziang Ye, Qi Gu, Xunliang Cai, Weiwen Liu, Yongliang Shen"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 技能进化
  - 跨任务迁移
  - 强化学习
  - 技能文档
quality_score: "9.0/10"
related_papers: []
created: "2026-08-03"
updated: "2026-08-03"
status: analyzed
---

# SkillRise: Agentic Reinforcement Learning for Cross-Task Skill Evolution

## 基础信息
- **论文ID**：2607.26784
- **作者**：Zhiyuan Yao, Yuxin Chen, Zhengxi Lu, Zishan Xu, Yueqing Sun, Yifu Guo, Yuquan Lu, Zhengzhou Cai, Kangning Zhang, Zhuowen Han, Zi-Han Wang, Ziang Ye, Qi Gu, Xunliang Cai, Weiwen Liu, Yongliang Shen
- **机构**：Meituan
- **发布时间**：2026-07-29
- **会议/期刊**：ICLR 2026 (投稿？)
- **链接**：[arXiv](https://arxiv.org/abs/2607.26784) | [PDF](https://arxiv.org/pdf/2607.26784)

## 摘要

### 英文摘要
Large language model agents often encounter related yet distinct tasks that share reusable solution patterns. Yet standard agentic reinforcement learning treats tasks as independent episodes, while existing approaches to skill learning either focus on repeated attempts of one task or use pipelines with multiple stages that entangle extraction, retrieval, and execution. We introduce SkillRise, a unified reinforcement learning framework for learning skills across tasks. SkillRise organizes related instances into progressively challenging sequences and uses a single policy to alternate between task solving and curating an evolving skill document passed directly to the next task. Decoupled credit assignment across tasks supervises solving with the current task outcome and curation with discounted downstream outcomes. Experiments on ALFWorld, WebShop, and ScienceWorld show that SkillRise achieves the strongest Pass@1 performance among the compared methods, with gains over the strongest baseline ranging from 2.3 to 8.5 percentage points. Although trained across distinct tasks, its learned curation policy remains effective for repeated attempts on the same task. Further analysis reveals scaling at test time across tasks: performance improves with longer sequences of related tasks even when each task is attempted only once. This trend suggests that SkillRise reuses transferable skills across tasks rather than benefiting from repeated sampling of the same task. SkillRise further retains strong performance while substantially reducing the runtime overhead of skill learning pipelines with multiple stages.

### 中文翻译
大语言模型智能体经常遇到相关但不同的任务，这些任务共享可复用的解决模式。然而，标准的智能体强化学习将每个任务视为独立 episode，现有技能学习方法要么专注于同一任务的重复尝试，要么使用多阶段管道纠缠提取、检索和执行。我们提出 SkillRise，一个统一的跨任务技能学习强化学习框架。SkillRise 将相关实例组织成渐进挑战序列，使用单一策略在任务求解和整理不断进化的技能文档之间交替，文档直接传递给下一个任务。跨任务的解耦信用分配用当前任务结果监督求解，用折扣的后续任务结果监督整理。在 ALFWorld、WebShop 和 ScienceWorld 上的实验表明，SkillRise 在所有对比方法中取得了最强的 Pass@1 性能，超出最强基线 2.3-8.5 个百分点。进一步分析揭示了跨任务测试时扩展能力：随着相关任务序列变长，性能持续提升，即使每个任务只尝试一次。SkillRise 还大幅降低了多阶段技能学习管道的运行时开销。

## 1. 解决什么问题？

### 背景
LLM agent 在实际部署中经常遇到一系列**相关但不同**的任务。比如一个购物助手需要处理不同品类、不同要求的商品搜索任务——它们共享"搜索→筛选→比较→下单"的通用流程，但具体商品和约束各不相同。理想情况下，agent 应该能从解决前一个任务中提取可迁移的技能，用于后续任务，随着经验积累变得越来越强。

然而，标准 RL 训练把每个任务当作独立 episode，任务结束后就丢弃经验。现有技能学习要么聚焦同一任务反复尝试（学到的东西绑定具体实例），要么用多阶段管道（提取→存储→检索→执行），但每个阶段都引入额外开销和耦合。

### 问题是什么
核心问题：**如何让 agent 从一系列相关任务的交互中自动提取、精炼和复用可迁移的技能？**

三个关键挑战：
1. **跨任务迁移**：技能不能绑定到具体实例，必须能泛化到不同但相关的任务
2. **端到端训练**：避免多阶段管道的复杂耦合，让技能学习自然融入任务求解过程
3. **信用分配**：技能整理（curation）发生在任务求解之后，其效果体现在后续任务上——如何把后续任务的成功/失败归因到前面整理的技能？

## 2. 用了什么方法？

### 核心思想
SkillRise 的核心思想极其简洁：**把相关任务排成序列，让同一个策略在"求解任务"和"整理技能文档"之间交替**。求解时用当前技能文档指导行为，整理时根据交互轨迹更新文档。技能文档是跨任务的唯一信息通道，后续任务的表现自然检验了技能的迁移价值。

![[method_overview_page1.png|800]]

> **图1：SkillRise 整体框架**。(a) 将相关任务实例从简单到困难排列成序列。(b) 同一策略在求解每个任务和整理技能文档之间交替，技能文档是跨任务的唯一信息通道。(c) 解耦信用分配：任务求解接收当前任务奖励，技能整理接收后续任务的折扣回报。

### 方法架构

**跨任务序列构建**：
- 将同一任务族中的不同实例按难度排列成有序序列 $x = (x_1, ..., x_K)$
- 例如 WebShop 按产品类别分组，按属性数量排序

**技能进化滚动（Cross-Task Rollout）**：
- 每条序列从空文档 $S_0 = \varnothing$ 开始
- 对第 $i$ 个任务：策略使用当前文档 $S_{i-1}$ 求解任务，得到轨迹 $\tau_i$ 和奖励 $r_i$
- 然后策略切换到**整理模式**，根据 $S_{i-1}$、$\tau_i$ 和 $r_i$ 生成修订后的文档 $S_i$
- 只有 $S_i$ 传递给下一个任务，之前的轨迹不保留

**解耦信用分配**：
- 任务求解只接收当前任务奖励：$G_{i,\text{solve}} = r_i$
- 技能整理接收后续任务的折扣回报：$G_{i,\text{curate}} = \sum_{j=i+1}^K \gamma^{j-i} r_j$
- 这确保了两种行为收到不同的、与角色匹配的学习信号

**角色感知的组相对优化**：
- 对同一序列位置和同一角色的 $N$ 条 trial 计算组内优势
- 任务求解和技能整理的优势不互相作为基线，避免信号干扰

### 关键创新
1. **跨任务技能学习的端到端 RL 框架** — 核心贡献。用单一策略在同一序列中交替求解和整理，技能文档是唯一跨任务通道。这比多阶段管道（提取→存储→检索→执行）简洁得多，且避免了各阶段之间的耦合。

2. **解耦跨任务信用分配** — 关键设计洞察。任务求解只对当前任务负责，技能整理对后续任务负责。折扣因子 $\gamma$ 控制信用分配的时间范围，$\gamma=0.6$ 时表现最优且对选择不敏感。

3. **跨任务测试时扩展（Cross-Task Test-Time Scaling）** — 重要发现。在测试时，即使每个任务只尝试一次，随着序列变长，技能文档被持续精炼，性能单调提升（$K=2$ 时 83.6% → $K=6$ 时 87.5%）。这证明 agent 学到的是可迁移的技能，而不是重复采样同一任务的收益。

### 数学公式（Markdown LaTeX）

**跨任务序列**：
$$\mathbf{x} = (x_1, \ldots, x_K) \sim \mathcal{G}$$

**技能条件求解**：
$$\tau_i \sim \pi_\theta(\cdot \mid x_i, S_{i-1}), \quad r_i = R(\tau_i)$$

**技能整理**：
$$S_i \sim \pi_\theta(\cdot \mid S_{i-1}, \tau_i, r_i), \quad i < K$$

**解耦回报**：
$$G_{i,z}^{(n)} = \begin{cases} r_i^{(n)}, & z = \text{solve} \\ \sum_{j=i+1}^K \gamma^{j-i} r_j^{(n)}, & z = \text{curate}, i < K \end{cases}$$

**角色感知优势**：
$$A_{i,z}^{(n)} = G_{i,z}^{(n)} - \frac{1}{N}\sum_{n=1}^N G_{i,z}^{(n)}$$

## 3. 实验怎么设计的？

### 数据集
- **ALFWorld**：具身家庭 agent 任务（6 个子任务族：Pick, Look, Clean, Heat, Cool, Pick2）
- **WebShop**：商品搜索和购买任务（1,000 商品版本）
- **ScienceWorld**：科学推理交互实验
- 每个环境评估 128 个 held-out 任务实例

### 基线方法
- **提示基线**：Zero-shot, ReAct, Reflexion
- **任务无关 RL**：PPO, RLOO, GRPO, GiGPO
- **元 RL 基线**：LaMer（同一任务反复尝试，用文本反思改进）

### 评估指标
- **Pass@1**：首次尝试成功率
- **Pass@2/Pass@3**：多次尝试成功率（测试技能文档的跨任务泛化能力）

### 主要结果

**Pass@1 结果**：
| 方法 | ALFWorld | WebShop | ScienceWorld |
|------|----------|---------|-------------|
| GiGPO (最强基线) | 83.6% | 77.3% | 46.1% |
| **SkillRise** | **85.9%** | **84.4%** | **54.6%** |
| 提升幅度 | +2.3pp | +7.1pp | +8.5pp |

**跨模型规模**：
- Qwen3-1.7B：SkillRise 78.1% vs GRPO 75.0%（+3.1pp）
- Qwen3-4B：SkillRise 85.9% vs GRPO 79.7%（+6.2pp）
- 更大模型带来更大收益（+7.8 vs +4.7），说明额外容量对跨任务技能学习特别有用

**跨任务测试时扩展**：
- $K=2$：83.6% → $K=4$：85.2% → $K=6$：87.5%（单调提升）
- 最强基线 GiGPO 无此趋势

## 4. 消融实验与结论

### 消融设计
- **跨任务折扣因子 $\gamma$**：改变 $\gamma \in \{0.3, 0.4, 0.6, 0.7\}$
- **技能整理效果**：去掉整理阶段，但保留序列结构

### 关键结论
1. **$\gamma$ 不敏感**：所有变体收敛在 1 个百分点的差异内，说明方法对折扣因子选择不脆弱
2. **技能整理是核心**：去掉整理后性能下降约 3 个百分点，说明仅靠序列训练不够
3. **端到端设计效率远超多阶段管道**：SkillRise 达到匹配或超越 RetroAgent 的性能，但训练时间仅为其 1/6，为 SkillRL 的 1/4

## 5. 借鉴价值

### 对该领域的贡献
1. **跨任务技能学习的简洁范式**：将"求解→整理→传递"作为端到端 RL 目标，不需要外部记忆库、检索模块或教师模型。这是对"自进化智能体"最直接的方法贡献
2. **跨任务测试时扩展的发现**：首次证明跨任务序列长度与性能的单调正相关关系，为"测试时扩展"提供了新维度
3. **解耦信用分配的设计**：为多任务 RL 中不同行为角色的学习信号分配提供了通用框架

### 横向对比
- vs **LaMer（同一任务反复尝试）**：SkillRise 跨任务训练优于同任务反复尝试，说明学到的是可迁移的技能而非实例绑定知识
- vs **RetroAgent / SkillRL（多阶段管道）**：SkillRise 性能匹配或超越，但训练时间仅为 1/4-1/6，证明了端到端简洁设计的优势
- vs **GRPO / GiGPO（任务无关 RL）**：SkillRise 在所有三个基准上一致超越，且差距随模型规模增大而扩大

### 局限性
1. 目前仅验证了文本环境（ALFWorld、WebShop、ScienceWorld），在更复杂的视觉或代码环境中的表现待验证
2. 技能文档是纯文本格式，表达能力有限；可能需要更结构化的技能表示
3. 序列长度 $K=3$ 训练，但测试时最长 $K=6$，更长的序列效果未知

## 我的评价

**9.0/10** — 这篇论文对"自进化智能体"这个研究方向有直接且重要的贡献。它用极其简洁的端到端方案解决了跨任务技能学习问题，避免了多阶段管道的复杂耦合。跨任务测试时扩展的发现尤其令人兴奋——它表明 agent 可以通过在任务序列中持续整理技能文档来实现"越用越强"的自进化，而不需要任何额外的微调。解耦信用分配的设计优雅且通用。强烈推荐精读。

## 相关论文
- [[RecHarness_A_Bandit-Routed_Agentic_Harness_for_Self-Evolving_Recommender_Systems|RecHarness]] — 同样关注自进化，但通过 bandit 路由控制搜索方向，SkillRise 通过技能文档传递
- [[MARS_Autonomous_Repair_for_Multi-Agent_Systems_via_Monte-Carlo_Tree_Search|MARS]] — 多智能体系统中的失败修复，与 SkillRise 的"从失败中提取技能"互补
- [[SeekBrain_An_Autonomous_Multi-Agent_System_for_Accelerating_Neuroscience_Discovery|SeekBrain]] — 同样从论文-代码对中提取分析方案（类似技能文档），但领域专一
- [[LaMer]] — 同一任务反复尝试的元学习基线，SkillRise 在跨任务设定下超越它

## 外部资源
- [arXiv: 2607.26784](https://arxiv.org/abs/2607.26784)