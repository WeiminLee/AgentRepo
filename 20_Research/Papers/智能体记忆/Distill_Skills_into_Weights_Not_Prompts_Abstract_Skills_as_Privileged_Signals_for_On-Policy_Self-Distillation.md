---
date: "2026-08-11"
paper_id: "2608.09826"
title: "Distill Skills into Weights, Not Prompts: Abstract Skills as Privileged Signals for On-Policy Self-Distillation"
aliases: [Distill_Skills_into_Weights]
authors: "Yubo Jiang, Fengying Xie, Zhiguo Jiang, Haopeng Zhang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-distillation
  - self-distillation
  - privileged-information
  - on-policy
  - reinforcement-learning
  - math-reasoning
  - GRPO
quality_score: "8.4/10"
related_papers:
  - "D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL"
  - "UCOB_Credit-Aware_On-Policy_Bidirectional_Self-Distillation"
  - "Seed_Self-Evolving_On-Policy_Distillation_for_Agentic_Reinforcement_Learning"
  - "PMD_Procedural_Memory_Distillation"
  - "OPSD"
created: "2026-08-11"
updated: "2026-08-11"
status: analyzed
---

# Distill Skills into Weights, Not Prompts: Abstract Skills as Privileged Signals for On-Policy Self-Distillation

## 基础信息
- **论文ID**：2608.09826
- **作者**：Yubo Jiang, Fengying Xie, Zhiguo Jiang, Haopeng Zhang
- **机构**：未明确标注（arXiv 提交邮箱为 Yubo Jiang，推测为中国机构）
- **发布时间**：2026-08-10
- **会议/期刊**：arXiv preprint (cs.LG, cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2608.09826) | [PDF](https://arxiv.org/pdf/2608.09826)

## 摘要

### 英文摘要
Reinforcement learning with verifiable rewards yields no group-relative signal when rollout groups are uniformly correct or uniformly wrong, which account for 63.0-68.0% of groups in our experiments. We propose SKALD (Skill-Anchored Latent Distillation), an on-policy self-distillation framework that uses two context views of the same Qwen3-Base model: a question-only student and a teacher conditioned on an abstract, explicit-answer-filtered skill card. The student is trained on its own prefixes, transferring the skill-induced advantage into shared parameters without privileged input at test time. To stabilize context-induced distribution mismatch, SKALD employs an annealed exponentially tilted objective that downweights teacher-preferred tokens with very low student likelihood; as the tilt vanishes, it converges to teacher cross-entropy and recovers the forward-KL student gradient. An empirical gate activates distillation only when verified rollouts estimate a positive teacher advantage. Across five held-out mathematics benchmarks, SKALD improves overall avg@8 over GRPO by +2.46, +4.85, and +12.01 at 0.6B, 1.7B, and 4B, respectively. At 1.7B, zero-variance-only distillation recovers 84.7% of the full gain, while SKALD remains +4.06 above FLOP-matched GRPO and exceeds contextual skill exposure by +3.77. These results show that abstract skills provide dense supervision where group-relative rewards become uninformative.

### 中文翻译
可验证奖励强化学习（RLVR）在 rollout 组全部正确或全部错误时，会产生零 group-relative 信号——在我们的实验中，这类组占 63.0-68.0%。本文提出 **SKALD（Skill-Anchored Latent Distillation）**，一个 on-policy 自蒸馏框架，使用同一 Qwen3-Base 模型的两个上下文视角：一个只看到问题的 student，和一个被抽象、经过显式答案过滤的技能卡（skill card）条件化的 teacher。Student 在自己的前缀上训练，把技能带来的优势转移到共享参数中，测试时不需要特权输入。为稳定上下文引发的分布不匹配，SKALD 使用退火指数倾斜目标函数，对 student 似然极低的 teacher 偏好 token 降权；当倾斜消失时，它收敛到 teacher 交叉熵并恢复 forward-KL student 梯度。一个经验门控只在验证 rollout 估计出正 teacher 优势时才激活蒸馏。在 5 个保留数学基准上，SKALD 在 0.6B、1.7B、4B 规模上分别将 GRPO 的 avg@8 提升 +2.46、+4.85、+12.01。在 1.7B 上，仅零方差组的蒸馏恢复 84.7% 的全量增益，而 SKALD 仍比 FLOP 匹配的 GRPO 高 +4.06，比上下文技能暴露高 +3.77。这些结果表明，抽象技能在 group-relative 奖励失效处提供了密集监督。

## 1. 解决什么问题？

### 背景
在 LLM 数学推理中，RLVR（Reinforcement Learning with Verifiable Rewards）已成为主流后训练范式。GRPO 等策略优化方法通过组内比较计算优势函数来更新策略。很多工作试图通过技能蒸馏来提供更密集的监督信号，包括利用特权信息（privileged information）——在训练时给 teacher 暴露更多信息，然后蒸馏到无特权条件的 student 中。

### 问题是什么
GRPO 等组相对策略优化存在一个**代数盲点**：当 rollout 组内所有样本的奖励一致时（全部正确或全部错误），组内归一化优势为 0，该组对策略梯度无贡献。实验发现，63-68% 的训练组处于这种"零方差"状态，其中大量是全部错误的难问题组。这意味着 GRPO 在需要最多指导的困难问题上反而没有信号。

现有方法尝试两种方式提供更密集的监督：
1. **在线策略蒸馏（on-policy distillation）**：用更大的外部 teacher 模型在 student 的 rollout 上提供 token 级监督，但引入额外训练和推理依赖。
2. **特权自蒸馏（如 OPSD）**：共享参数的两视角，teacher 看到完整参考解，但完整解暴露了最终答案和特定推导，造成 teacher-student 分布巨大不匹配，且可能引入答案泄露。

核心问题：**如何在不引入更大 teacher 模型、不依赖完整参考解的前提下，让 self-teacher 在 GRPO 盲区提供密集、稳定的 token 级监督？**

## 2. 用了什么方法？

### 核心思想
SKALD 的核心思想是：用**抽象技能卡**（abstract skill card）作为 teacher 的特权信息，而不是完整参考解或更大模型——同一参数的两个上下文视角（student 只看问题，teacher 额外看技能卡），通过退火倾斜交叉熵蒸馏，把技能的优势转移到 question-only 策略的权重中，在 GRPO 的零方差组上提供密集监督。

### 方法架构
![[截屏2026-08-11 17.11.23.png|1189]]

SKALD 的架构如上图所示：
- （a）传统特权蒸馏：用更大的在线 teacher 或暴露完整参考解给 teacher 分支
- （b）SKALD：通过共享参数自蒸馏，传递显式答案过滤后的技能卡
- （c）三个 Qwen3-Base 规模上，相对 GRPO 的增益从 0.6B 的 +2.46 增长到 4B 的 +12.01

### 关键创新
1. **技能作为特权信号（Skill as Privileged Signal）** — 用抽象技能卡（原则、适用条件、常见错误）替代完整参考解作为 teacher 的特权信息，大幅降低 teacher-student 分布不匹配，同时避免答案泄露。技能卡使用更大的 Qwen3-14B 离线提取和筛选，训练时不再需要更大模型。
2. **退火倾斜交叉熵（Annealed Tilted Cross-Entropy）** — 提出 Rényi 型交叉熵目标 $\mathcal{L}^{(\tau)}_n = -\frac{1}{\tau}\log\mathbb{E}_{v\sim q_n}[p_n(v)^\tau]$，正倾斜（$\tau>0$）时，对 student 似然极低的 teacher token 降权，形成 student 依赖的 escort 目标；退火 $\tau:0.8\to0$ 后恢复 teacher 交叉熵和 forward-KL 梯度。这解决了上下文引起的分布不匹配导致的训练不稳定问题。
3. **经验门控（Empirical Gate）** — 用初始 checkpoint 的 $K=8$ 次 rollout 估计 teacher 优势 $\widehat{\Delta}^{(0)}_K(x)$，只在正优势时激活蒸馏。这过滤了技能可能无用或有害的情况，尽管 14.6% 的初始正门控在训练结束时反转，但整体增益稳健。

### 数学公式（Markdown LaTeX）

**训练损失**：结合可验证奖励与门控技能蒸馏：
$$\mathcal{L}(\theta)=\lambda_R\,\mathcal{L}_R(\theta)+\lambda_D\,\mathbb{E}_x\Big[g_K(x)\,\mathbb{E}_{\hat{y}\sim p_S}\tfrac{1}{|\hat{y}|}\sum_n\mathcal{L}^{(\tau)}_n\Big]$$

**倾斜交叉熵**：
$$\mathcal{L}^{(\tau)}_n = -\frac{1}{\tau}\log\mathbb{E}_{v\sim q_n}\!\left[e^{\tau\ell_n(v)}\right] = -\frac{1}{\tau}\log\sum_v q_n(v)p_n(v)^\tau$$

**极限性质**：$\lim_{\tau\to 0}\mathcal{L}^{(\tau)}_n=H(q_n,p_n)=\mathrm{KL}(q_n\|p_n)+H(q_n)$，与 forward-KL 的 student 梯度相同

**有效目标**：$r_n^{(\tau)}(v) = \frac{q_n(v)p_n(v)^\tau}{\sum_u q_n(u)p_n(u)^\tau}$，logit 梯度 $\nabla_{z_n}\mathcal{L}^{(\tau)}_n = p_n - r_n^{(\tau)}$，每个坐标在 $[-1,1]$ 内

**经验门控**：
$$g_K(x)=\mathbf{1}\!\left[\frac{1}{K}\sum_{i=1}^K\left[R(y_i^T)-R(y_i^S)\right] > 0\right]$$

## 3. 实验怎么设计的？

### 数据集
- **训练数据**：DAPO-Math-17k + OpenThoughts 的数学子集，共 23,691 个问题（经过 decontamination 后）
- **评估基准**（5 个，共 872 题）：
  - **MATH500** (500 题) — 数学推理标准基准
  - **AMC23** (40 题) — 美国数学竞赛 2023
  - **AIME24** (30 题) — 美国邀请数学考试 2024
  - **AIME25** (30 题) — 美国邀请数学考试 2025
  - **Minerva** (272 题) — 定量推理问题集
- **Skill 卡**：从 17,384 个候选卡中筛选出 11,382 张，合并为 1,926 个可复用技能；中位数每个技能关联 5 个问题，93.1% 的训练问题获得技能分配

### 基线方法
- **Zero-shot / Few-shot (k=2)** — 直接推理基线
- **SFT (GT-CoT)** — 用标准答案的正确思维链做监督微调
- **GRPO** — 组相对策略优化（主力基线）
- **GRPO + skill in-ctx (withdrawn)** — GRPO 训练时技能在上下文中，测试时撤回
- **OPSD** (Zhao et al., 2026b) — 在线策略自蒸馏，teacher 看完整参考解
- **EOPD** (Jin et al., 2026) — 熵感知在线策略蒸馏

### 评估指标
- **avg@8** — 8 次采样平均正确率（主要指标）
- **pass@8** — 8 次采样中至少 1 次正确的比例
- **Overall** — 问题加权微平均（problem-weighted micro-average over 872 problems）
- 采样参数：$T=0.7$, top-$p=0.95$，8 次采样

### 主要结果

**Qwen3-4B 规模**：
| 方法 | MATH500 | AMC23 | AIME24 | AIME25 | Minerva | Overall |
|------|---------|-------|--------|--------|---------|---------|
| GRPO | 61.85/83.00 | 57.81/80.00 | 14.58/33.33 | 15.00/26.67 | 39.25/54.41 | 51.37/70.30 |
| SKALD | **82.33/94.00** | 52.81/85.00 | **20.00/46.67** | **18.33/36.67** | **39.84/55.51** | **63.38/77.98** |

**Qwen3-1.7B 规模**：
| 方法 | Overall avg@8/pass@8 |
|------|---------------------|
| GRPO | 45.52/65.36 |
| GRPO + skill in-ctx (withdrawn) | 46.60/65.83 |
| OPSD (full solution) | 48.51/65.09 |
| EOPD (entropy routing) | 47.33/66.54 |
| SKALD (ours) | **50.37/68.59** |

**Qwen3-0.6B 规模**：
| 方法 | Overall avg@8/pass@8 |
|------|---------------------|
| GRPO | 28.88/50.23 |
| SKALD | **31.34/52.64** |

**关键发现**：
- SKALD 在所有三个规模上取得最佳 avg@8 和 pass@8，相对 GRPO 增益分别为 +2.46、+4.85、+12.01
- 1.7B 上三种随机种子增益一致（+4.70, +4.91, +4.94），层次 95% 区间为 [+3.92, +5.78]
- 4B 上 SKALD 相对 GRPO 增益高达 +12.01，且相对 tuned equal-FLOP GRPO 仍有 +11.19 优势

## 4. 消融实验与结论

### 消融设计
**有序组件消融**（1.7B，3 seeds）：
| 配置 | 技能 | 倾斜 | avg@8 |
|------|------|------|-------|
| OPSD (s=y*, τ=0) | ✗ | ✗ | 48.51 ± 0.28 |
| + skill abstraction (s: card) | ✓ | ✗ | 49.06 ± 0.30 |
| + tilted risk (τ: 0.8→0) | ✓ | ✓ | 49.94 ± 0.33 |
| + usefulness gate (= SKALD) | ✓ | ✓ | 50.37 ± 0.34 |

**零方差组蒸馏实验**（1.7B）：
- 仅零方差组蒸馏：49.63（+4.11 over GRPO），恢复 84.7% 全量增益
- 仅混合组蒸馏：46.31（+0.79 over GRPO）
- 这直接支持核心主张：SKALD 主要在 GRPO 信号消失处提供监督

**技能-权重对比实验**（1.7B，无技能测试协议）：
- GRPO：45.52
- GRPO + 训练时上下文技能（测试时撤回）：46.60
- SKALD（teacher 仅蒸馏）：50.37
- SKALD 比上下文暴露高 +3.77，说明**权重级转移**优于上下文级暴露后撤回

**关键对比**：从 teacher 删除技能卡后的结果从 50.37 降到 48.01，精确隔离了特权技能条件化的效果

### 关键结论
1. **技能抽象比完整解更有效**：技能卡（+0.55 over OPSD 基线）比完整参考解有更小的 teacher-student 分布不匹配（p99 KL: 0.6 vs 13.0 nats），训练更稳定
2. **退火倾斜是稳定训练的关键**：风险中性（τ=0）训练在 2/3 的 1.7B 和 3/3 的 4B 种子中发散，梯度范数达 ~4.5；倾斜运行梯度范数仅 ~0.3，所有种子收敛
3. **门控虽然粗糙但有益**：14.6% 初始正门控在训练结束时反转，但整体增益 +0.43，且硬/软/刷新变体差异不超过 0.39
4. **权重级技能内化 > 上下文技能暴露**：SKALD 比"训练时上下文+测试时撤回"高 +3.77，证明技能确实被写入参数而非仅作为临时脚手架
5. **泄露风险可控**：条件审计（2.4%→5.1% 恢复率 vs 94.2% 完整解）、卡清洗（50.24 vs 50.37）、人工审计（κ=0.83）、问题/解/技能三重去污染排除了直接答案泄露作为主要解释

## 5. 借鉴价值

### 对该领域的贡献
1. **首次提出"技能作为特权信号"的概念**：证明抽象技能卡可以作为完整参考解的更优替代，提供更稳定、更聚焦的蒸馏信号。这是对 OPSD 等特权自蒸馏范式的直接改进。
2. **退火倾斜交叉熵的理论刻画**：完整分析了 Rényi 型交叉熵的有效目标、logit 梯度有界性、stationary escort 分布，以及 annealing 到 forward-KL 的收敛性。可以作为后续在线蒸馏工作的数学基础。
3. **直接定位增益来源**：通过零方差组蒸馏实验（恢复 84.7% 全量增益），直接验证了方法在最需要的地方起作用——GRPO 的信号盲区。

### 横向对比
与 [[D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL|D2Skill]] 相比：
- D2Skill 关注**任务级和步骤级**的双粒度技能库，通过 hindsight 效用信号联合训练策略与技能库，面向通用 agentic 任务（ALFWorld/WebShop）
- SKALD 专注于**数学推理**的 RLVR 场景，把技能作为自蒸馏的特权信号而非检索增强输入
- 两者互补：D2Skill 关注技能**如何构建和维护**，SKALD 关注技能**如何内化到权重中**

与 [[UCOB_Credit-Aware_On-Policy_Bidirectional_Self-Distillation|UCOB]] 相比：
- UCOB 提出双向自蒸馏：技能条件化和无技能视角的更高回报者作为局部 teacher，解决了"固定教师假设"脆弱的问题
- SKALD 使用**单向**蒸馏（技能→无技能），但增加了经验门控来过滤技能可能无用的场景
- 在技能-学生关系上，UCOB 更灵活（双向），SKALD 更专注（加门控的单向）

与 [[Seed_Self-Evolving_On-Policy_Distillation_for_Agentic_Reinforcement_Learning|Seed]] 相比：
- Seed 从轨迹中提取**hindsight 技能**并蒸馏回策略，技能与策略**共进化**
- SKALD 使用**离线构建的**抽象技能卡（更大模型提取筛选），训练时技能卡固定
- Seed 的技能是策略自身生成的，SKALD 的技能来自外部大模型，各有优劣

与 [[PMD_Procedural_Memory_Distillation|PMD]] 相比：
- PMD 组织**三级抽象记忆**（原始轨迹、自反思策略、跨问题行为模式），通过共进化机制跨 episode 积累监督
- SKALD 的视角更窄：聚焦于**单问题的 GRPO 盲区**，利用技能卡提供密集监督
- PMD 更强调跨 episode 信号的累积，SKALD 更强调单 episode 内蒸馏质量的提升

### 局限性
1. **仅数学推理**：方法在 5 个数学基准上验证，能否推广到代码、通用 agentic 任务或其他领域尚不明确
2. **离线技能构建依赖更大模型**：使用 Qwen3-14B 构建和筛选技能卡（虽然只用于离线），不是完全自包含的
3. **仅 Qwen3-Base 系列**：三个规模来自同一模型家族，无法推断跨模型家族或不同架构的泛化性
4. **门控的工程性**：经验门控基于初始检查点的有限 rollout 估计，14.6% 反转率说明其粗糙性；虽然实验显示稳健，但更优雅的门控设计可能进一步提升
5. **约 7% 训练问题无技能分配**：技能覆盖不完全，未分配技能的问题完全依赖 GRPO 信号
6. **计算开销**：需要额外 teacher scoring 前向传递（GRPO 的 1.5 倍 FLOPs，但 1.5 倍更新的 GRPO 只追回 0.79 点）

## 我的评价

**8.4/10** — 这篇论文提出了一个优雅且有效的范式：把技能蒸馏到权重中而非作为 prompt 保留。退火倾斜交叉熵是解决特权蒸馏中分布不匹配问题的有力工具，零方差组实验直接验证了核心主张。主要弱点是仅限数学推理（且仅 Qwen3 系列），但作为技能蒸馏领域的理论和方法贡献是扎实的。

## 相关论文
- [[D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL|D2Skill]] — 双粒度技能库 agentic RL，技能构建与维护
- [[UCOB_Credit-Aware_On-Policy_Bidirectional_Self-Distillation|UCOB]] — 双向信用感知自蒸馏，解决固定教师假设脆弱问题
- [[Seed_Self-Evolving_On-Policy_Distillation_for_Agentic_Reinforcement_Learning|Seed]] — 自进化 on-policy 蒸馏，从轨迹提取 hindsight 技能
- [[PMD_Procedural_Memory_Distillation|PMD]] — 程序性记忆蒸馏，三级抽象记忆跨 episode 累积
- [[OPSD]] — 特权自蒸馏的基线方法，teacher 看完整参考解
- [[EOPD]] — 熵感知在线策略蒸馏

## 外部资源
- [arXiv 论文页](https://arxiv.org/abs/2608.09826)
- [PDF 下载](https://arxiv.org/pdf/2608.09826)
- 代码：未提及（可能后续发布）