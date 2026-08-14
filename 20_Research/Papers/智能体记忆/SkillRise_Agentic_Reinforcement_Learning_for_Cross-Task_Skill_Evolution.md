---
date: "2026-08-11"
paper_id: "2607.26784"
title: "SkillRise: Agentic Reinforcement Learning for Cross-Task Skill Evolution"
aliases: [SkillRise]
authors: "Zhiyuan Yao, Yuxin Chen, Zhengxi Lu, Zishan Xu, Yueqing Sun, Yifu Guo, Yuquan Lu, Zhengzhou Cai, Kangning Zhang, Zhuowen Han, Zi-Han Wang, Ziang Ye, Qi Gu, Xunliang Cai, Weiwen Liu, Yongliang Shen"
institution: "浙江大学、新加坡国立大学、上海交通大学、美团"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-evolution
  - reinforcement-learning
  - cross-task
  - skill-curation
  - decoupled-credit-assignment
  - test-time-scaling
  - SkillRise
quality_score: "8.6/10"
related_papers:
  - "D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL"
  - "Branch2Skill_Efficient_Skill_Evolution_Through_Reasoning_Trees"
  - "SkillProx_Self-Evolving_Agent_Skills_via_Proximal_Textual_Gradient_Descent"
  - "Evolving_RL"
  - "SkillOS"
  - "LaMer"
  - "GiGPO"
created: "2026-08-11"
updated: "2026-08-11"
status: analyzed
---

# SkillRise: Agentic Reinforcement Learning for Cross-Task Skill Evolution

## 基础信息
- **论文ID**：2607.26784
- **作者**：Zhiyuan Yao, Yuxin Chen, Zhengxi Lu, Zishan Xu, Yueqing Sun, Yifu Guo, Yuquan Lu, Zhengzhou Cai, Kangning Zhang, Zhuowen Han, Zi-Han Wang, Ziang Ye, Qi Gu, Xunliang Cai, Weiwen Liu, Yongliang Shen
- **机构**：浙江大学、新加坡国立大学、上海交通大学、美团
- **发布时间**：2026-07-29
- **会议/期刊**：arXiv (cs.LG, cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2607.26784) | [PDF](https://arxiv.org/pdf/2607.26784) | [Code](https://github.com/Within-yao/SkillRise)
- **基座模型**：Qwen3-1.7B / Qwen3-4B
- **硬件**：8x NVIDIA H800

## 摘要

### 英文摘要
Large language model agents often encounter related yet distinct tasks that share reusable solution patterns. Yet standard agentic reinforcement learning treats tasks as independent episodes, while existing approaches to skill learning either focus on repeated attempts of one task or use pipelines with multiple stages that entangle extraction, retrieval, and execution. We introduce SkillRise, a unified reinforcement learning framework for learning skills across tasks. SkillRise organizes related instances into progressively challenging sequences and uses a single policy to alternate between task solving and curating an evolving skill document passed directly to the next task. Decoupled credit assignment across tasks supervises solving with the current task outcome and curation with discounted downstream outcomes. Experiments on ALFWorld, WebShop, and ScienceWorld show that SkillRise achieves the strongest Pass@1 performance among the compared methods, with gains over the strongest baseline ranging from 2.3 to 8.5 percentage points. Although trained across distinct tasks, its learned curation policy remains effective for repeated attempts on the same task. Further analysis reveals scaling at test time across tasks: performance improves with longer sequences of related tasks even when each task is attempted only once. This trend suggests that SkillRise reuses transferable skills across tasks rather than benefiting from repeated sampling of the same task. SkillRise further retains strong performance while substantially reducing the runtime overhead of skill learning pipelines with multiple stages. Together, these results provide a simple and efficient training paradigm for LLM agents to extract, refine, and reuse transferable skills across tasks.

### 中文翻译
LLM agent 经常遇到**相关联但不同**的任务，这些任务共享可复用的解决模式。然而，标准 agentic RL 将每个任务视为独立 episode，而现有技能学习方法要么聚焦于**同一任务的重复尝试**，要么使用**多阶段流水线**（将提取、检索、执行纠缠在一起）。我们提出 **SkillRise**，一个统一的跨任务技能学习 RL 框架。SkillRise 将相关实例组织成**渐进式难度序列**，使用**单一策略**在任务解决与技能策展之间交替，维护一个**进化的技能文档**直接传递给下一个任务。**解耦的跨任务信用分配**：当前任务结果监督解决，折现的下游结果监督策展。在 ALFWorld、WebShop 和 ScienceWorld 上的实验表明，SkillRise 在 Pass@1 上超越最强基线 2.3-8.5 个百分点。尽管训练时跨不同任务，学到的策展策略在**同一任务重复尝试**时仍然有效。进一步分析揭示了**跨任务测试时缩放**：即使每个任务只尝试一次，更长的相关任务序列也能提升性能——这证明 SkillRise 复用跨任务可迁移技能，而非从同一任务重复采样获益。相较于多阶段技能学习流水线，SkillRise 大幅降低运行开销的同时保持了强性能。总体而言，这项工作为 LLM agent 跨任务提取、精炼和复用可迁移技能提供了一个简单高效的训练范式。

## 1. 解决什么问题？

### 背景
LLM agent 在解决复杂长程任务时，常常遇到**相关联但不同**的任务流——例如 ALFWorld 中的 "Put object in receptacle" 系列任务，虽然具体物品和容器不同，但共享 "go to object -> take -> go to receptacle -> place" 的基础交互模式。理想情况下，agent 应该能从早期任务中提取可迁移的技能，并在后续任务中复用和精炼它们。

### 问题是什么
现有方法面临两个关键局限：

1. **标准 RL 将任务视为独立 episode**：PPO、GRPO、GiGPO 等算法每次从一个任务采样，交互完就丢掉，不跨任务传递经验。agent 被迫在每个新任务上从零探索，无法利用任务间的共享规律。

2. **现有技能学习方法存在结构性问题**：
   - **同一任务重复尝试**（如 LaMer）：只关注同一实例的反复尝试，提取的知识是实例特定的，不是为跨任务可迁移性优化的。
   - **多阶段流水线**（如 RetroAgent、SkillRL）：技能提取、存储、检索、执行分别由不同模块完成，下游性能被多个组件共同决定 —— 无法归因技能本身的质量，且有额外计算开销（SkillRise 对比显示这些方法需要 4.3-6.0x 的运行时间）。

核心问题：**能否设计一个端到端的统一 RL 框架，让单一策略在跨任务序列中同步学习"任务解决"和"技能策展"，从而高效提取和复用可迁移技能？**

## 2. 用了什么方法？

### 核心思想
SkillRise 的核心思想是：**将相关任务组成渐进式序列，用单一策略在两个角色间交替——解决问题（task solving）和策展技能（skill curation）——然后用解耦的信用分配分别优化两个角色**。技能文档是跨任务**唯一的信息通道**，策略在训练中学会如何从轨迹中提炼可迁移技能，并在后续任务中有效使用它们。

### 方法架构

![[2607.26784_method_overview_page1.png|800]]

> 图1：SkillRise 总览。(a) 相关任务实例从简单到困难排序。(b) 共享策略交替执行任务解决与技能策展，进化的技能文档作为跨任务唯一信息通道。(c) 任务解决接收当前任务奖励，技能策展接收后续任务的折现奖励；按角色和序列位置计算组相对优势。

### 三个关键设计

#### 1. 跨任务序列构建（Cross-Task Sequence Construction）
- 利用环境提供的任务族元数据，将同一族内的任务分组
- 贪心选择多样化的实例，按任务属性从简单到复杂排列
  - WebShop：按产品类别分组，按所需属性和选项数量排序请求
  - ALFWorld：按子任务类型（Pick/Clean/Heat/Cool等）分组
- 序列长度 K=3，每个序列中的任务依次执行，通过技能文档连接

#### 2. 技能进化式跨任务 Rollout（Cross-Task Rollout with Skill Evolution）
- 每个 trial 从空技能文档 S_0=∅ 开始
- 对第 i 个任务，策略先用当前文档 S_{i-1} 解决问题，生成轨迹并获得奖励：
  $$ \tau_i \sim \pi_\theta(\cdot \mid x_i, S_{i-1}), \quad r_i = R(\tau_i) $$
- 对前 K-1 个任务，同一策略切换到技能策展角色，生成修订后的文档：
  $$ S_i \sim \pi_\theta(\cdot \mid S_{i-1}, \tau_i, r_i), \quad i < K $$
- 策展时，策略重写完整文档：保留有用技能、整合成功程序或失败模式、移除实例特定细节
- **技能文档是跨任务唯一信息通道**——早期轨迹不传递给后续任务

#### 3. 解耦的信用分配与优化（Decoupled Credit Assignment and Optimization）
- **解耦信用分配**：任务解决和技能策展有不同的时间角色 —— 解决输出可以直接用当前任务奖励评估，而策展输出在任务结束后才产生，只能影响后续任务。给两者分配相同的序列级返回会混淆"任务解决质量"和"技能可迁移性"。
  - 解决阶段：$G_{i,\text{solve}}^{(n)} = r_i^{(n)}$
  - 策展阶段：$G_{i,\text{curate}}^{(n)} = \sum_{j=i+1}^{K} \gamma^{j-i} r_j^{(n)}$，$\gamma = 0.6$
- **角色感知组相对优化**：按固定序列、任务位置 i、阶段 z 分组，对同一组内的 N 个 trial 计算组内优势：
  $$ A_{i,z}^{(n)} = G_{i,z}^{(n)} - \overline{G}_{i,z} $$
  分组确保解决和策展的返回不会互为基线，同时也考虑了序列位置差异。
- 使用 PPO 式裁剪目标联合优化所有 token：
  $$ \mathcal{J}(\theta) = \mathbb{E}_{n,i,z,t}[\min(\rho_{i,z,t}^{(n)}(\theta) A_{i,z}^{(n)}, \text{clip}(\rho_{i,z,t}^{(n)}(\theta), 1-\epsilon, 1+\epsilon) A_{i,z}^{(n)})] $$

### 与现有方法的关键区别
| 维度 | SkillRise | D2Skill | LaMer | SkillRL |
|------|-----------|---------|-------|---------|
| 跨任务学习 | 显式序列，技能文档传递 | 共享技能库，检索注入 | 同一任务重复尝试 | 教师蒸馏 + 技能库检索 |
| 技能粒度 | 单一文档（sequence-local） | 双粒度（任务级 + 步骤级） | 反思文本 | 层级技能库 |
| 训练方式 | 统一 RL，解耦信用分配 | 配对 rollout 对比 | Meta-RL（跨 episode） | 多阶段：SFT + 检索 + 执行 |
| 外部组件 | 无 | 外部 reflector | 外部反思 | 外部教师 + 技能库 |
| 运行开销 | 1x | 较低 | 低 | 4.3x |

## 3. 实验怎么设计的？

### 基准环境
- **ALFWorld**：具身家庭环境，6 子任务族（Pick, Look, Clean, Heat, Cool, Pick2），TextWorld 版本
- **WebShop**：网页商品搜索购买，1000 产品版本，合成目标
- **ScienceWorld**：科学推理交互实验
- 评估：每个环境 128 个 held-out 任务实例

### 基线方法
- **Prompting 基线**：Zero-shot、ReAct、Reflexion
- **任务独立 RL 算法**：PPO、RLOO、GRPO、GiGPO
- **跨任务适应**：LaMer（Meta-RL，同一任务重复尝试）

### 实现细节
- 基座：Qwen3-1.7B / Qwen3-4B
- 每训练 batch 16 个序列，K=3，N=8 独立 trial
- 每个 trainable 方法统一处理 384 任务/update
- actor 学习率 1e-6，mini-batch 128，最大响应长度 1024 tokens，最多 150 更新
- 跨任务折现因子 γ=0.6
- 评估：采样温度 0.7，8x H800 GPU

### 主要结果

**Table 1: Pass@1 成功率 (%)**

| 方法 | ALFWorld Avg. | WebShop | ScienceWorld |
|------|:------:|:------:|:------:|
| Zero-shot | 4.4 | 1.4 | 0.8 |
| ReAct | 25.0 | 2.1 | 7.8 |
| Reflexion | 28.9 | 2.7 | 7.8 |
| PPO | 67.2 | 74.2 | 39.1 |
| RLOO | 74.2 | 76.6 | 43.0 |
| GRPO | 79.7 | 75.8 | 42.2 |
| GiGPO | 83.6 | 77.3 | 46.1 |
| LaMer | 76.7 | 74.2 | 41.4 |
| **SkillRise** | **85.9** | **84.4** | **54.6** |

**关键发现**：
- SkillRise 在所有三个基准上 Pass@1 最优，超越最强基线 GiGPO 2.3-8.5 个百分点
- 在 ScienceWorld 上增益最大（+8.5），说明复杂推理任务中跨任务技能学习更有效
- 在 ALFWorld 6 子任务中 5 个排名第一或第二

**Table 2: Pass@1/2/3 成功率 (%)**

| 方法 | ALFWorld Pass@3 | WebShop Pass@3 | ScienceWorld Pass@3 |
|------|:------:|:------:|:------:|
| GiGPO | 89.1 | 80.5 | 55.5 |
| LaMer | 91.4 | 94.5 | 46.8 |
| **SkillRise** | **92.2** | **96.1** | **61.0** |

**跨任务训练到同任务适应的泛化**：
- 尽管训练时跨不同任务，Pass@2/Pass@3 用同一任务重复尝试评估
- SkillRise 在 Pass@3 上超过 LaMer（专门训练跨 episode 适应的 Meta-RL 方法）0.8-14.2 个百分点
- 说明学到的策展策略捕捉了**通用策略**——将交互结果转化为可行动技能，超越了跨任务训练场景

## 4. 消融实验与结论

### 跨任务测试时缩放（Cross-Task Test-Time Scaling）

![[2607.26784_cross_task_test_time_scaling_page1.png|800]]

> 图2：ALFWorld 上的跨任务测试时缩放。相同 128 个 held-out 任务被划分为 K ∈ {2,4,6} 的序列，每个任务只尝试一次。

- SkillRise 随序列长度 K 单调提升：83.6% (K=2) -> 87.5% (K=6)
- LaMer、GiGPO、GRPO 无持续增长
- 与最强基线的差距从 3.9 扩大到 8.6 个百分点
- **关键洞见**：每任务只尝试一次，增益来自跨任务技能复用，而非同一任务重复采样

### 模型规模扩展

**Table 3: Qwen3 模型规模对比 (ALFWorld)**

| 方法 | 1.7B | 4B | Δ |
|------|:------:|:------:|:------:|
| GRPO | 75.0 | 79.7 | +4.7 |
| LaMer | 73.4 | 76.7 | +3.3 |
| **SkillRise** | **78.1** | **85.9** | **+7.8** |

- SkillRise 在两个规模上均最优，且随模型增大优势扩大
- 1.7B -> 4B 增益 7.8 点，远超 GRPO (+4.7) 和 LaMer (+3.3)
- 更大的模型容量特别有利于"任务执行 + 跨任务抽象"的联合学习

### 折现因子敏感性

![[2607.26784_curation_ablation_page1.png|800]]

> 图3 左：跨任务折现因子 γ ∈ {0.3, 0.4, 0.6, 0.7} 敏感性分析。所有变体训练轨迹几乎一致，收敛差异在 1 个百分点以内。

- 折现因子在 0.3-0.7 范围内鲁棒
- 说明 SkillRise 不依赖对折现因子的精细调参

### 技能策展的效果

![[2607.26784_ablation_training_page1.png|800]]

> 图3 右：SkillRise、无策展变体与 GRPO 的训练动态对比。

- 无策展变体（保留 K=3 序列但移除技能策展，防止跨任务技能传递）训练早期与 SkillRise 相似
- 后期 SkillRise 分离，领先无策展约 3 个百分点，领先 GRPO 超 6 个百分点
- **结论**：仅训练相关任务序列不足以产生增益——明确将轨迹转化为进化的技能文档是关键

### 流水线复杂度与训练效率

![[2607.26784_efficiency_comparison_page1.png|800]]

> 图4：技能学习流水线对比。左：平均成功率。右：相对于 SkillRise 的归一化运行时间。

- SkillRise 以 85.9% 匹配 RetroAgent，超越 SkillRL 12.5 个百分点
- RetroAgent 需要 6.0x 运行时间，SkillRL 需要 4.3x
- SkillRise 去除了外部教师、独立记忆维护和额外检索模块

## 5. 借鉴价值

### 核心贡献
1. **跨任务技能学习的统一 RL 公式化** — 将相关任务组织为渐进式序列，用后续任务性能直接评估技能的可迁移性
2. **解耦信用分配** — 任务解决和技能策展分别用当前任务奖励和下游折现奖励监督，避免信号混淆
3. **角色感知组相对优化** — 按序列位置 + 阶段分组计算优势，确保解决和策展的信号不互为基线
4. **跨任务测试时缩放** — 首次发现跨任务序列长度与性能的单调提升关系，证明技能可迁移性
5. **极简流水线** — 单一策略 + 单一文档，无需外部教师/记忆库/检索模块，效率远超多阶段方法

### 横向对比

**vs D2Skill**：
- 两者都试图让 agent 从训练经验中提取可复用技能，但路径不同
- D2Skill 用**双粒度技能库**（任务级 + 步骤级）+ **配对 rollout 对比** + 外部 reflector 提炼技能，技能库带 UCB 检索和效用剪枝
- SkillRise 用**单一技能文档序列传递** + **统一 RL 训练**，不需要外部 reflector 和技能库维护机制
- D2Skill 的优势在于双粒度（步骤级细粒度纠错是独特贡献），SkillRise 的优势在于端到端统一（简化设计 + 跨任务测试时缩放）
- 两者在 ALFWorld 上的表现：D2Skill (Qwen2.5-7B) 90.6%，SkillRise (Qwen3-4B) 85.9%——需注意基座模型不同

**vs Branch2Skill**：
- Branch2Skill 聚焦**技能进化效率**，用 MCTS 推理树 + 共享前缀兄弟对比来从单次搜索中提取多个步骤级更新信号，大幅减少 token 消耗（73.2%）
- SkillRise 聚焦**跨任务技能学习**，用 RL 训练策略学会在不同任务间提取和复用技能，侧重任务间迁移
- 两者互补：Branch2Skill 优化每轮技能更新的效率，SkillRise 优化跨任务序列中的技能积累

**vs SkillProx**：
- SkillProx 受近端梯度下降启发，用**前向-后向框架**：前向闭环诊断进化 + 后向效用感知近端精炼（合并/降级/移除知识单元）
- SkillRise 是用**统一 RL 目标**训练策略学会双角色（解决 + 策展），不显式分解知识单元或做效用审计
- SkillProx 的优势在于技能文本质量控制（压缩 + 去冗余），SkillRise 的优势在于跨任务技能积累的自动学习

### 局限性
1. **依赖任务族元数据**：当前假设环境提供任务分类信息，在开放任务流中自动发现任务关系仍是开放方向
2. **模型规模限制**：实验仅到 4B 参数，更大模型（7B、70B+）上的表现待验证
3. **文本环境局限**：只评估了三个文本交互环境，多模态和真实世界场景未验证
4. **验证性奖励假设**：需要可验证的二元奖励，不适用于主观/开放式任务
5. **序列长度固定**：训练时 K=3 固定，虽然测试时能扩展到 K=6，但更长的序列训练方式未探索
6. **单一文档表示**：所有技能信息压缩到一个文档中，可能会丢失细粒度信息或导致长文档中的信息噪声

## 6. 与已有笔记的对比分析

### vs D2Skill
- **共同点**：都用 RL 训练 agent 从交互中提取可复用技能，都在 ALFWorld/WebShop 上评估
- **差异点**：
  - D2Skill 的"双粒度"（任务级 + 步骤级）是独特优势，SkillRise 的单一文档无法提供步骤级纠错
  - D2Skill 需要外部 reflector 生成技能，SkillRise 完全自包含
  - D2Skill 的配对 rollout 对比是独特的信用分配机制，SkillRise 的解耦信用分配更简洁
  - SkillRise 发现了跨任务测试时缩放，D2Skill 未探索此现象
  - D2Skill 有技能库维护机制（UCB 检索 + 效用剪枝），SkillRise 没有（文档自然进化）
- **互补性**：D2Skill 的步骤级技能 + SkillRise 的跨任务序列学习结合可能更强

### vs Branch2Skill
- **共同点**：都关注技能进化，都在 ALFWorld 上评估
- **差异点**：
  - Branch2Skill 用 MCTS 推理树优化单轮技能更新效率，SkillRise 用 RL 序列优化跨任务技能积累
  - Branch2Skill 需要验证集评估技能质量，SkillRise 不需要额外验证集
  - Branch2Skill 的 token 效率极高（73.2% 减少），SkillRise 的运行效率来自端到端设计
- **互补性**：Branch2Skill 可作为 SkillRise 中技能策展阶段的高效实现

### vs SkillProx
- **共同点**：都关注技能质量控制和进化
- **差异点**：
  - SkillProx 有显式的技能压缩/去冗余机制（后向近端精炼），SkillRise 靠 RL 训练隐性学习
  - SkillProx 的闭环诊断（回滚退化编辑）是独立机制，SkillRise 的策展由 RL 训练隐式引导
  - SkillProx 在分布外泛化上更强，SkillRise 在跨任务迁移上更强
- **互补性**：SkillProx 的后向精炼可作为 SkillRise 的文档后处理步骤

## 我的评价

**总体评分：8.6/10**

SkillRise 是一篇干净、优雅的工作。它将跨任务技能学习重新形式化为一个统一的 RL 问题，用一个简洁的"序列 + 双角色 + 解耦信用分配"设计解决了多阶段流水线的复杂性问题。论文的亮点包括：

**优点**：
1. **设计简洁优雅**：单一策略 + 单一文档的设计理念非常干净，与多阶段流水线形成鲜明对比。方法部分没有花哨组件，但每个设计决策都有明确的动机。
2. **跨任务测试时缩放发现**：这是论文最有价值的洞见之一——证明训练学到的技能策展机制在测试时随着序列长度增加而持续改善，且不是来自重复采样。这为"技能学习"本身的可扩展性提供了有力证据。
3. **消融实验扎实**：折现因子敏感性范围广（0.3-0.7）都鲁棒，说明方法不依赖精细调参。无策展变体的对比直接证明了"技能策展"环节的不可替代性。
4. **效率对比有说服力**：对比 RetroAgent（6.0x）和 SkillRL（4.3x）的运行时间，展示了端到端设计的实际优势。
5. **代码开源**：GitHub 仓库公开，可复现。

**不足**：
1. **与 D2Skill 的对比不够直接**：D2Skill 使用 Qwen2.5-7B 而非 Qwen3-4B，且论文未引 D2Skill（可能因为 D2Skill 发布时间较晚）。如果能在相同基座下对比，说服力更强。
2. **模型规模偏小**：仅到 4B，虽然是计算资源限制，但结论的通用性受限。在更大模型上（7B、32B、70B）的跨任务缩放是否保持线性增长？
3. **任务序列长度受限**：训练时 K=3 固定，虽然测试时扩展到了 K=6，但训练时能否用更长的序列（如 K=5 或 K=7）？以及更长序列的信用分配是否更困难？
4. **单一文档的信息瓶颈**：所有技能压缩到一个文档中，面对多样化任务族时是否存在信息丢失或混淆？
5. **与 Branch2Skill/SkillProx 可互补但未结合**：如果能将 Branch2Skill 的树搜索效率或 SkillProx 的压缩机制结合进来，可能进一步提升。

**总体判断**：SkillRise 是跨任务技能学习方向的重要进展，其统一 RL 公式化 + 跨任务测试时缩放发现具有较高的参考价值。与 D2Skill、Branch2Skill、SkillProx 构成互补关系，后续探索三者结合的工作值得期待。

## 相关论文
- **D2Skill: Dynamic Dual-Granularity Skill Bank for Agentic RL** (arXiv:2603.28716) — 双粒度技能库 + 配对 rollout 对比
- **Branch2Skill: Efficient Skill Evolution Through Reasoning Trees** (arXiv:2608.08677) — 推理树到密集技能监督
- **SkillProx: Self-Evolving Agent Skills via Proximal Textual Gradient Descent** (arXiv:2608.07449) — 近端梯度启发的技能进化
- **Evolving-RL: Jointly Optimizing Skill Extraction and Skill-Conditioned Solving** — 评估提取技能在相关下游任务上的表现
- **SkillOS: Training a Separate Curator with Delayed Supervision** — 保持执行器冻结，训练独立策展器
- **LaMer: Meta-RL Baseline for Cross-Episode Adaptation** — 跨 episode 适应的 Meta-RL
- **GiGPO: Group-relative Policy Optimization** — 组相对策略优化（SkillRise 的基线）
- **RetroAgent: Reflection Generation + Memory Buffer + Retrieval** — 多阶段技能学习流水线
- **SkillRL: Teacher-Based Trajectory Distillation + SkillBank** — 教师蒸馏 + 层级技能库

## 外部资源
- **arXiv 页面**：https://arxiv.org/abs/2607.26784
- **PDF 下载**：https://arxiv.org/pdf/2607.26784
- **HTML 版本**：https://arxiv.org/html/2607.26784v1
- **GitHub 仓库**：https://github.com/Within-yao/SkillRise
- **DOI**：https://doi.org/10.48550/arXiv.2607.26784

