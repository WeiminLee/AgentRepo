---
date: "2026-08-01"
paper_id: "2607.21971"
title: "Teaching LLMs to Self-Evolve: Cultivating Core Meta-Skills with Reinforcement Learning"
authors: "Shujin Wu, Cheng Qian, Xiusi Chen, Heng Ji (UIUC)"
domain: "AI-Agents"
tags:
  - 论文笔记
  - AI-Agents
  - RL-PostTraining
  - Self-Evolution
  - Meta-Skills
  - Test-Time-Scaling
  - Code-Generation
quality_score: "8.8/10"
related_papers:
  - "AlphaEvolve"
  - "OpenEvolve"
  - "SCoRe"
  - "RISE"
  - "Self-Refine"
  - "Reflexion"
created: "2026-08-01"
updated: "2026-08-01"
status: analyzed
---

# Teaching LLMs to Self-Evolve: Cultivating Core Meta-Skills with Reinforcement Learning

## 基础信息
- **论文ID**：arXiv:2607.21971
- **作者**：Shujin Wu, Cheng Qian, Xiusi Chen, Heng Ji (UIUC)
- **机构**：University of Illinois Urbana-Champaign (UIUC)
- **发布时间**：2026-07-24
- **会议/期刊**：COLM 2026 (Conference on Language Modeling)
- **链接**：[arXiv](https://arxiv.org/abs/2607.21971) | [PDF](https://arxiv.org/pdf/2607.21971)

## 摘要

### 英文摘要
Test-time scaling through iterative self-evolution with environment feedback, as demonstrated by AlphaEvolve, shows remarkable performance gains. We hypothesize that the success of such evolution frameworks hinges on meta-skills, such as self-reflection with environment feedback, that enable effective multi-round refinement, yet are largely neglected by traditional post-training. To bridge this gap, we present MetaEvolve, a framework designed to develop these meta-skills via a data synthesis pipeline, evolution-aware reinforcement learning (RL), and inference-time evolutionary search. Concretely, we ground MetaEvolve in coding, where program execution provides natural, continuous reward signals beyond binary correctness. Building on these signals, we synthesize evolution trajectories as training data, each containing a current program, its fitness score (combining correctness and efficiency), and a history of prior attempts, and train the model via RL with verifiable rewards derived from test case execution. By training on large-scale code data, we aim to inspire generalizable domain-agnostic meta-skills that can transfer broadly to open-ended problems where such rich training signals are scarce. Across seven coding benchmarks, MetaEvolve outperforms the strongest baseline by 10.01% absolute on in-distribution tasks and 24.12% on out-of-distribution tasks. On open-ended algorithm optimization problems entirely outside the training domain, it further achieves a 46.9% relative improvement. These results demonstrate that explicitly cultivating self-evolution meta-skills offers a principled path toward more capable and autonomously self-evolving AI.

### 中文翻译
测试时扩展（test-time scaling）通过在迭代自我进化中利用环境反馈（如 AlphaEvolve 所示）展现了显著的性能提升。我们假设，这类进化框架的成功依赖于**元技能（meta-skills）**——例如基于环境反馈的自我反思——这些技能能够实现有效的多轮优化，但传统的后训练（post-training）方法在很大程度上忽视了它们。为了弥补这一差距，我们提出了 **MetaEvolve**，一个通过数据合成流水线、进化感知的强化学习（RL）和推理时进化搜索来培养这些元技能的框架。具体来说，我们将 MetaEvolve 落地在编程领域，其中程序执行提供了超越二元正确性的自然、连续的奖励信号。基于这些信号，我们合成了进化轨迹作为训练数据，每条轨迹包含当前程序、其适应度分数（结合正确性和效率）以及先前尝试的历史，并通过基于测试用例执行的可验证奖励来训练 RL 模型。通过在大型代码数据上训练，我们旨在激发通用的、与领域无关的元技能，使其能够广泛迁移到缺乏丰富训练信号的开放性问题中。在七个编程基准测试上，MetaEvolve 在分布内任务上比最强基线高出 10.01% 的绝对改进率，在分布外任务上高出 24.12%。在完全超出训练领域的开放式算法优化问题上，它进一步实现了 46.9% 的相对改进。

## 1. 解决什么问题？

### 背景
大语言模型（LLM）在测试时扩展方面取得了显著进展——即模型在推理阶段通过多轮迭代来改进自己的答案，而不是一次生成最终答案。AlphaEvolve 等框架展示了这种方法的威力：模型根据环境反馈不断优化自己的解决方案，甚至能发现超越人类知识的新结果。

然而，这些方法大多依赖于**外部的搜索算法或固定的提示策略**（如进化算法框架），而模型本身并没有被训练成"会自我进化"的。换句话说，进化能力是框架带来的，不是模型内在的。

### 问题是什么
传统后训练（无论是单轮 RL 还是多轮 RL）优化的是**单次任务完成**——让模型在单次输出中给出正确答案，而不是训练模型在**多轮反馈驱动下持续改进**的能力。关键问题在于：

1. **元技能缺失**：自我反思、从历史尝试中学习、将外部反馈转化为具体改进——这些"自我进化"的核心元技能没有被作为直接的优化目标来训练
2. **奖励信号粗糙**：传统 RL 通常只关注最终答案的正确性（二元奖励），缺乏能指导模型逐步改进的细粒度信号
3. **训练-推理失配**：模型在训练时从未接触过"拿着已有方案和反馈，想办法改进"的场景，但推理时却需要它做这件事

## 2. 用了什么方法？

### 核心思想
MetaEvolve 通过 RL 显式地训练 LLM 的"自我进化元技能"——让模型学会**反思当前方案的不足、从历史尝试中汲取教训、利用环境反馈来写出更好的方案**。具体做法是：在编程领域（代码执行提供天然细粒度奖励信号），构造大量"进化轨迹"训练数据，然后用 RL 训练模型学会在这些轨迹上持续改进。

### 方法架构

#### 整体框架

![[2607.21971_approach_page1.png|800]]
> 图1：MetaEvolve 数据生成流水线概述。Step 1：对每个问题采样多个回答并应用两阶段多样性过滤；Step 2：将每个问答对格式化为包含当前程序、适应度分数和合成进化历史的上下文提示。

MetaEvolve 由两个核心阶段组成：

**阶段 1：数据合成流水线（Data Synthesis Pipeline）**

1. **响应采样与多样性过滤**：
   - 从 PRIME-RL/Eurus-2-RL-Data 训练集（25k+ 编程题，涵盖 TACO、APPS、Codeforces、CodeContests）入手
   - 每道题采样 10 个候选回答
   - **两阶段多样性过滤**：
     - **题目级过滤**：计算每道题作答池的多样性分数（综合字符长度差异、行数差异、字符集差异），剔除过于同质或过于嘈杂的题目
     - **回答级过滤**：用贪心选择算法，权衡质量（正确性）和多样性，保留高信息量的回答
     - 从 25k+ 对缩减到约 6k+ 对高质量多样化数据

2. **上下文提示格式化**：
   - 每个训练样本的输入包含四个关键部分：
     - 题目描述
     - 当前程序 + 其适应度分数（综合正确性和运行效率）
     - 合成的进化历史（1-3 个先前尝试，按性能升序排列）
     - 要求模型改进的指令
   - **进化历史合成**：从同一道题的回答池中采样 N ∈ [1,3] 个回答，按性能排序后作为"历史进化轨迹"
   - 适应度分数公式：
     $$ \text{Score} = \min\left(\frac{1}{(\text{speed} + 10^{-6}) \times 1000}, 1.0\right) \times \text{correctness} $$

**阶段 2：RL 训练**

- 使用 **GRPO（Group Relative Policy Optimization）** 进行训练
- 奖励函数设计：
$$ r = \begin{cases}
    -1 & \text{if } \text{Score}(P_1) \geq \text{Score}(P_2) \\
    \text{Score}(P_2) - \text{Score}(P_1) & \text{otherwise}
\end{cases} $$
- 如果没有改进则惩罚（-1），有改进则奖励改进幅度

**推理时进化搜索**：采用与 AlphaEvolve 相同的进化搜索算法（10 轮进化、每轮 20 个父程序、保留 Top-5），唯一区别在于 backbone LLM 被替换为 MetaEvolve 训练后的模型。

### 关键创新
1. **元技能显式训练** — 首次将"自我进化元技能"（自我反思、从历史学习、利用反馈改进）作为直接的 RL 优化目标，而不是依赖这些能力从训练中偶然涌现
2. **进化轨迹数据合成** — 提出从静态数据集中构造多轮进化轨迹的方法，无需昂贵的在线多轮交互即可训练模型学习迭代改进
3. **进化感知奖励设计** — 奖励函数不仅惩罚退化（-1），还根据改进幅度给予连续奖励，直接激励模型产生渐进式改进
4. **跨领域迁移验证** — 在编程数据上训练，但验证了元技能可迁移到数值计算、信号处理等完全不同的领域

### 数学公式（Markdown LaTeX）

多样性分数（两阶段过滤中使用的核心度量）：
$$ \text{Diversity}(c_1, c_2) = 0.1 \times \Delta_{\text{length}} + 10 \times \Delta_{\text{lines}} + 0.5 \times \Delta_{\text{charset}} $$

回答选择分数（权衡质量与多样性）：
$$ \text{Score}_{\text{selection}} = 0.3 \times \text{correctness} + 0.7 \times \text{diversity} $$

适应度分数（综合正确性和效率）：
$$ \text{Score} = \min\left(\frac{1}{(\text{speed} + 10^{-6}) \times 1000}, 1.0\right) \times \text{correctness} $$

RL 奖励函数：
$$ r = \begin{cases}
    -1 & \text{if } \text{Score}(P_1) \geq \text{Score}(P_2) \\
    \text{Score}(P_2) - \text{Score}(P_1) & \text{otherwise}
\end{cases} $$

## 3. 实验怎么设计的？

### 数据集
**训练数据来源**：PRIME-RL/Eurus-2-RL-Data 训练集，包含 25k+ 编程题，来自：
- TACO、APPS、Codeforces、CodeContests

**评测基准（7 个编程基准）**：
- **分布内（In-Distribution）**：APPS、TACO、CodeContests、Codeforces（与训练数据同源）
- **分布外（Out-of-Distribution）**：Atcoder、Leetcode、USACO（训练时完全未见）
- **每个基准随机采样 50 个测试用例**

**开放性问题（Open-ended）**：
- AlgoTune 基准的 8 个任务，涵盖线性代数、信号处理、科学计算

### 基线方法
1. **Best-of-N** — 采样多个解，选择执行分数最高的
2. **Self-Refine（单轮/多轮）** — 模型基于自身输出和分数进行自我修正
3. **Reflexion** — 结合语言自我反思和情景记忆的迭代改进
4. **AlphaEvolve** — 最强基线，使用进化搜索算法和连续性评估器反馈进行迭代改进
5. 所有方法均使用 **Qwen3-14B** 作为 backbone

### 评估指标
- **平均改进率（Average Improvement Rate）**：初始程序和最终程序之间综合分数的相对增益
- **综合分数（Combined Score）**：结合正确性和运行效率的归一化分数
- **程序新颖性指标**：AST Edit Distance（↑ 越高越新颖）、CodeBLEU（↓ 越低越新颖）、Combined Novelty Score
- **AlgoTune Score**：多个任务加速比（speedup）的调和平均
- **错误恢复率（Error Recovery Rate）**：初始程序错误时，经过多轮进化最终被纠正的比例

### 主要结果

**七编程基准测试结果（10 轮进化）**：

| 方法 | APPS | TACO | CodeContests | Codeforces | Atcoder | Leetcode | USACO |
|------|------|------|-------------|-----------|---------|----------|-------|
| Best-of-N | 3.99% | 2.91% | 1.72% | 4.20% | 14.02% | 6.48% | 2.12% |
| Self-Refine（单轮） | 1.57% | 0.91% | 0.10% | 2.63% | 0.66% | 0.00% | 2.83% |
| Self-Refine（多轮） | 0.57% | 0.87% | 0.51% | 2.69% | 0.97% | 0.01% | 4.68% |
| Reflexion | 0.19% | 0.36% | 0.43% | 1.03% | 0.37% | 0.00% | 2.26% |
| AlphaEvolve | 42.21% | 33.93% | 24.89% | 19.06% | 27.01% | 39.88% | 36.36% |
| **MetaEvolve** | **59.77%** | **50.62%** | **31.96%** | 17.77% | **57.70%** | **68.87%** | **49.03%** |

**关键发现**：
- 在分布内任务上，MetaEvolve 比最强基线 AlphaEvolve 平均高出 **10.01%**
- 在分布外任务上，提升更大，平均高出 **24.12%**（Atcoder +30%、Leetcode +29%、USACO +13%）

**AlgoTune 开放性问题结果（50 轮进化）**：

| 方法 | affine | convolve2d | eigenvectors | fft_cmplx | fft_conv | lu_fact | poly_real | psd_cone | **AlgoTune Score** |
|------|--------|-----------|-------------|-----------|----------|---------|-----------|----------|-------------------|
| AlphaEvolve | 1.072× | 291.338× | 1.432× | 1.228× | 1.015× | 1.300× | 1.014× | 1.795× | **1.392×** |
| **MetaEvolve** | **6.945×** | 78.128× | **1.474×** | **1.558×** | **1.346×** | **1.311×** | **2.457×** | **1.914×** | **2.045×** |

MetaEvolve 在 8 个任务中赢了 7 个，总体加速比提升 46.9%。

**程序新颖性分析**：

| 指标 | 模型 | APPS | TACO | CodeContests | Codeforces | Atcoder | Leetcode | USACO |
|------|------|------|------|-------------|-----------|---------|----------|-------|
| AST Edit Dist. ↑ | AlphaEvolve | 0.523 | 0.543 | 0.539 | 0.560 | 0.511 | 0.516 | **0.609** |
| | **MetaEvolve** | **0.565** | **0.557** | **0.564** | **0.586** | **0.569** | **0.537** | 0.606 |
| Combined Novelty ↑ | AlphaEvolve | 0.574 | 0.584 | 0.577 | 0.606 | 0.561 | 0.575 | 0.643 |
| | **MetaEvolve** | **0.626** | **0.607** | **0.621** | **0.641** | **0.624** | **0.590** | **0.651** |

MetaEvolve 在几乎所有基准上产生更多结构多样的程序，表明它学会了探索根本不同的策略，而非局部修补。

## 4. 消融实验与结论

### 消融设计

**消融 1：进化超参数（在 10 个 TACO 问题上）**
- 进化轮数：5、10、15
- 每轮采样数：10、20、30
- 保留 Top-N：2、5、7
- 结论：10 轮、20 个采样、保留 Top-5 最优

**消融 2：训练数据中正确/错误种子程序比例**
- 控制变量：50:50、60:40、80:20 三种比例
- 保持总数据量不变

| 比例 | APPS | TACO | CodeContests | Codeforces | Atcoder | Leetcode | USACO |
|------|------|------|-------------|-----------|---------|----------|-------|
| 50:50 | 48.72% | 36.54% | 18.25% | 21.45% | **59.71%** | 66.21% | 33.18% |
| 60:40 | 49.65% | 38.38% | 27.74% | **23.09%** | 59.18% | 51.35% | 36.52% |
| **80:20** | **59.77%** | **50.62%** | **31.96%** | 17.77% | 57.70% | **68.87%** | **49.03%** |

**消融 3：错误恢复能力**
- 对比：AlphaEvolve vs. 仅在错误种子上训练的变体 vs. MetaEvolve
- 在 APPS 上 MetaEvolve 恢复率达到 10%，在 Codeforces 上达到 18.18%，远超其他方法

### 关键结论
1. **80:20 的正确/错误种子比例最优** — 更多正确种子让模型专注于"从好到更好"的进化轨迹，少量错误种子提供"从错误恢复"的补充训练。单纯增加错误样例并不能提升错误恢复能力
2. **错误恢复是元技能综合培养的副产品** — 专门训练错误恢复的变体没有任何提升，说明错误恢复能力来自"学会诊断失败、推理替代方案、重构方案"的完整元技能集
3. **进化搜索的超参数比预期更鲁棒** — 10 轮、20 样本、Top-5 保留是最佳配置
4. **程序新颖性提升** — MetaEvolve 不仅改进了性能，还学会了产生结构更多样的程序，说明它探索了更广泛的策略空间

## 5. 借鉴价值

### 对该领域的贡献
1. **首次提出"元技能显式训练"范式** — 将自我反思、从历史中学习、利用反馈改进这三个核心能力作为直接优化目标，而非依赖偶然涌现
2. **高效的数据合成方法** — 从静态数据集中构造进化轨迹，避免了昂贵的在线多轮交互，降低了训练成本
3. **跨领域迁移验证** — 在编程上训练、在数值计算和信号处理上验证，证明了元技能的领域无关性
4. **程序新颖性分析框架** — 引入 AST Edit Distance、CodeBLEU 等指标系统性地评估进化过程中的程序多样性

### 横向对比
| 对比维度 | AlphaEvolve | Self-Refine/Reflexion | SCoRe/RISE | **MetaEvolve** |
|---------|------------|---------------------|------------|----------------|
| 进化能力来源 | 外部搜索框架 | 提示策略 | 多轮 RL | **显式元技能训练** |
| 模型是否学会进化 | ❌ 框架驱动 | ❌ 提示驱动 | 部分 | **✅ 模型内在能力** |
| 奖励信号粒度 | 连续分数 | 二元/无 | 整体奖励 | **细粒度改进奖励** |
| 跨领域迁移 | 有限 | 有限 | 未验证 | **已验证** |
| 训练效率 | 无训练 | 无训练 | 在线 RL 昂贵 | **离线合成高效** |

### 局限性
1. **领域局限**：核心方法在编程领域验证，迁移到其他领域（如数学、科学发现）的泛化性尚需更多验证
2. **Codeforces 上未超越 AlphaEvolve**：在最具挑战性的 Codeforces 上表现略差（17.77% vs 19.06%），说明对需要根本性算法突破的问题，元技能训练帮助有限
3. **计算成本**：RL 训练 + 推理时进化搜索（10 轮 × 20 样本）的计算开销仍然较大
4. **进化历史合成依赖**：训练数据质量依赖于响应池的多样性和质量，如果响应池本身不够多样，合成的进化轨迹可能不够真实
5. **单轮训练框架的限制**：虽然数据合成让模型在单轮训练中学习多轮进化，但缺乏真正的在线交互，可能限制了某些动态学习能力的培养

## 我的评价

**8.8/10** — 一篇思路清晰、实验扎实、结果令人信服的工作。核心贡献在于将"自我进化元技能"从隐性涌现能力转变为显式训练目标，并设计了高效的数据合成方法来实现这一目标。跨 7 个基准 + 开放性问题的大规模验证增强了结论的可信度。如果能进一步展示在非编程领域（如数学推理、科学发现）上的迁移效果，将更具说服力。

## 相关论文
- [[AlphaEvolve|AlphaEvolve]] — 最直接的基线，MetaEvolve 在其进化搜索框架上替换了 backbone 模型
- [[OpenEvolve|OpenEvolve]] — 提供进化搜索算法的开源实现
- [[SCoRe|SCoRe]] — 多轮在线 RL 训练自修正，但限于两轮
- [[RISE|RISE]] — 将自我改进视为多轮 MDP 的 RL 框架
- [[Self-Refine|Self-Refine]] — 基于提示的自我修正基线
- [[Reflexion|Reflexion]] — 结合语言反思和情景记忆的迭代改进
- [[DeepSeek-R1|DeepSeek-R1]] — 相关工作，观察单轮 RL 可偶然引发自修正行为

## 外部资源
- [arXiv 论文](https://arxiv.org/abs/2607.21971)