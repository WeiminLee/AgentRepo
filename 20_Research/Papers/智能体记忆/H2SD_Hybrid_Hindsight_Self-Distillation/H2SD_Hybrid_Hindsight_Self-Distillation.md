---
title: "H2SD: Hybrid Hindsight Self-Distillation"
arxiv: "2607.18955"
date: "2026-07-22"
tags: ["llm-generated", "paper-analyze", "rlvr", "self-distillation"]
---

# H2SD: Hybrid Hindsight Self-Distillation

> arXiv: 2607.18955 (v1, 2026-07-21)
> 作者：Qiye Cai, Yichuan Ma, Linyang Li, Peiji Li, Yongkang Chen, Qipeng Guo, Yicheng Zou, Tao Gui, Xiaocheng Feng, Bing Qin
> 单位：上海人工智能实验室、哈尔滨工业大学、复旦大学、香港中文大学
> 领域：cs.LG / cs.CL

---

## 研究问题

带可验证奖励的强化学习（RLVR，以 GRPO 为代表）显著提升了大模型在数学推理、代码生成等任务上的能力。但论文指出，大多数 RLVR 方法只给**整条轨迹**分配一个**标量结果奖励（scalar outcome reward）**，由此带来两个核心痛点：

- **监督稀疏**：一整条回答只有一个奖励信号；
- **token 级信用分配（credit assignment）薄弱**：奖励无法说明究竟是哪个 token 导致了成功或失败。在 GRPO 中，同一条回答内所有 token 都被同一个组内相对优势 $A_i$ 以相同幅度奖励或惩罚。

围绕这个瓶颈，已有几类"更稠密监督"的方案，但各有明显缺陷，论文将它们视为一个待权衡的谱系：

| 方法 | 思路 | 局限（论文原文观点） |
| --- | --- | --- |
| **OPD**（On-Policy Distillation） | 引入更强 teacher，用其 token 级 logits 稠密监督 student 采样出的轨迹 | 依赖外部更强模型，且通常要求 teacher/student **共享词表（tokenizer）** |
| **OPSD**（On-Policy Self-Distillation） | 同一模型既当 student 又当 teacher，teacher 额外条件于特权信息 $r$ | 直接匹配 teacher 分布会导致**特权信息泄露（information leakage）**与训练不稳定 |
| **RLSD** | 只用 teacher 信号**调制更新幅度**，方向由奖励决定，避免直接分布匹配 | 稳定但纠错能力弱：当采样推理**失败**时，无法提供明确的"应该往哪个方向改"的修正 |
| **SRPO** | 将成功样本路由到 GRPO、失败样本路由到自蒸馏 | 论文将其列为对照基线之一 |

**核心张力（论文的立论）**：在自蒸馏中存在一个权衡——**分布级纠错**（OPSD，能给方向但可能泄露/不稳）与**稳定的 token 级信用分配**（RLSD，稳但对失败轨迹没有纠正方向）二者难以兼得。论文进一步主张：**合适的监督策略应取决于 student 采样出的轨迹是否正确**。

## 方法概述

论文提出 **H²SD（Hybrid Hindsight Self-Distillation，混合式事后自蒸馏）**：一个"correctness-aware（按正确性感知）"的框架，**根据轨迹是否正确，让同一个 teacher 扮演不同角色**：

- **成功轨迹**：奖励已给出可靠的优化方向。teacher 收到"已被验证为正确的 student 回答 + 复述（rephrase）指令"，用它对原回答 token 的概率来**调制 RLSD 的更新幅度**——只精细化 token 级信用分配，**不改变由奖励决定的方向**，也不直接匹配 teacher 分布。
- **失败轨迹**：采样出的推理路径不可靠，负奖励只会"压低"错误动作却不告诉如何改。此时 teacher 条件于一个**参考提示（reference hint，含关键中间推理步骤 + 已被 verifier 确认的最终答案）**，最小化 **student 到 teacher 的反向 KL 散度（reverse KL）**，提供显式的分布级修正方向。

一个关键工程点：**更强的模型只用来"生成自然语言 hint"，并不直接当 teacher，因此不需要和 student 共享词表**——这规避了 OPD 的词表约束。真正的 teacher 分布仍由**当前模型**条件于 hint 产生。

## 方法架构

![[H_2SD_page1.png|600]]

如图（论文 Figure 2）所示，H²SD 的整体流程按 student 生成轨迹的**正确性进行路由（routing）**：成功轨迹走"细粒度 token 级信用分配"，失败轨迹走"hint 条件下的分布级纠正"。

**Hint 设计（4.1）**：对复杂推理任务，仅有答案级特权信息太粗，难以暴露具体推理错误或缺失的关键步骤。论文引入一个更强 LLM 作为 **hint 生成器** $h=\mathcal{H}(x)$，产出含关键中间步骤与验证过答案的自然语言 hint，仅在训练时可用。teacher 分布为 $\pi_T(\cdot\mid x,h,y_{<t})=\pi_\theta(\cdot\mid x,h,y_{<t})$，student 为 $\pi_S(\cdot\mid x,y_{<t})=\pi_\theta(\cdot\mid x,y_{<t})$。

**混合目标（4.2）**：令 $m=\mathbf{1}[R(x,y)=1]$ 表示轨迹是否正确，总损失为

$$\mathcal{L}_{\mathrm{H^2SD}}=\mathbb{E}_{x,y}\big[\, m\,\mathcal{L}_{\mathrm{RLSD}} + \gamma\,(1-m)\,\mathcal{L}_{\mathrm{RKL}} \,\big]$$

- 成功轨迹（$m=1$）：用 $\mathcal{L}_{\mathrm{RLSD}}$，其中 teacher 被提示去**复述**已验证正确的回答，用其概率计算 RLSD 的幅度权重。
- 失败轨迹（$m=0$）：用反向 KL 损失
$$\mathcal{L}_{\mathrm{RKL}}=\frac{1}{T}\sum_{t=1}^{T}D_{\mathrm{KL}}\big(p^{S}_{t,\theta}\,\|\,\mathrm{sg}[\,p^{T,h}_{t,\theta}\,]\big)$$
其中 $\mathrm{sg}[\cdot]$ 为 stop-gradient，阻断 teacher 分布的梯度；$\gamma$ 控制失败轨迹上纠正性蒸馏的强度。

**作为背景，RLSD 幅度权重的形式（3.2.2）**：$\Delta_t=\mathrm{sg}(\log P_T(y_t)-\log P_S(y_t))$ 衡量特权信息对该 token 的支持度，权重 $w_t=\exp(\mathrm{sign}(A)\cdot\Delta_t)=\big(P_T(y_t)/P_S(y_t)\big)^{\mathrm{sign}(A)}$，并对 $w_t$ 做裁剪以稳定训练。

## 关键创新

1. **按正确性路由的混合监督**：首次明确把"分布级纠正 vs 稳定 token 级信用分配"的权衡与"轨迹是否正确"绑定——成功用幅度调制（保方向）、失败用反向 KL（给方向）。
2. **成功轨迹的"复述式"teacher 信号**：让 teacher 复述 student 自己已验证正确的回答，用于幅度调制，而非强行拉向外部参考解——这保留了 student 自身有效的推理路径，只强调对正解有贡献的 token。
3. **不共享词表的 hint 机制**：强模型仅生成自然语言 hint，真正的 teacher 分布由当前模型条件于 hint 产生，从而摆脱 OPD 对 teacher/student 词表一致的硬约束。
4. **可控对比设计**：OPSD、H²SD 使用**相同的 hint**，RLSD+hint 用相同 hint 替换 RLSD 原本仅有答案的特权信息——从而把"同样的特权信息、不同的利用方式"这一变量单独隔离出来对比。

## 实验结果

**设置**：基座模型为 **Qwen3-30B-A3B-Instruct-2507**；在三个逻辑推理基准上评测——**Sudoku（6×6、8×8）、Calcudoku、Arrow Maze（5×5 至 10×10）**。hint 由 **Kimi-K2.6** 生成；框架基于 VERL + SGLang 实现，训练用 4 节点 × 8 张 NVIDIA H200 140GB。为控显存，OPSD 保留 student top-100 token 的精确概率、其余合并为尾桶。

![[main_results_intro_no_values_page1.png|600]]

**主结果（Table 1，验证准确率 %）**：H²SD 取得最强的总体表现，**Overall = 50.49**，远超所有基线（Base LLM 22.28、GRPO 24.68、RLSD 24.85、OPSD 24.01、SRPO 24.01、RLSD+hint 24.72、SDPO 仅 13.46）。优势在 Sudoku 上尤为突出：

- Sudoku 6×6：**76.50%**（次优 OPSD 35.25%）
- Sudoku 8×8：**57.25%**（次优 GRPO/OPSD 16.75%）
- Calcudoku 平均：**44.00%**（最高）
- Arrow Maze 平均：**24.20%**，且在各尺寸上均排第一

论文强调：由于 OPSD、RLSD+hint、H²SD 用**相同 hint**，它们之间的差距说明增益主要来自**"如何把特权信息转化为学习信号"**，而非信息本身。此外 SDPO 整体低于 Base LLM，在较难的 Sudoku/Calcudoku 上骤降——作者推测直接匹配"同胞条件分布"在长推理轨迹上会引入错位的 token 级监督、压制必要推理步骤。H²SD 在**留出（held-out）**的 Arrow Maze 8×8、10×10 上仍领先，显示对未见谜题尺寸的泛化。

![[sudoku6x6_accuracy_length_tradeoff_page1.png|600]]

**效率（Figure 3）**：在 Sudoku-6×6 的"准确率–生成开销"权衡上，H²SD 以**最少的平均生成 token 数取得最高 pass@1**——增益并非靠更长回答堆出来的。

**路由消融（Table 2，是否按结果路由重要吗？）**：H²SD（Sudoku6×6 76.50、8×8 57.25、Calcudoku 44.00、Arrow Maze 24.20）一致优于统一策略——"Magnitude Only"（60.00/55.50/43.17/15.60）与"Reverse-KL Only"（60.50/38.50/28.67/18.50）。而**反转路由（Reversed Routing，成功/失败对调）**在所有设置上都跌破 Base LLM（如 Sudoku6×6 仅 17.00）。

![[sudoku_routing_entropy_comparison_page1.png|600]]

**熵动力学（Figure 4）**：反转路由会使 actor 熵在两个 Sudoku 尺寸上**迅速塌缩到接近零**，即策略探索早期崩溃——从机理上解释了为何"成功用幅度、失败用反向 KL"这一方向不可对调。

![[sudoku6x6_rephrase_interaction_page1.png|600]]

**特权上下文对比（Table 3）**：保持 H²SD 配方不变，比较四类特权信息。程序化反馈（Sudoku6×6 25.50）与仅给正确答案（27.50）提升有限；**同胞正确解（sibling solution）**大幅提升（61.75/48.50，Arrow Maze 平均 19.60）；**含过程步骤的 hint 最佳**（76.50/57.25/24.20）。说明复杂推理任务更受益于**过程级、方向性的修正信号**。

**复述何时有用（Table 4，Figure 5）**：复述（R vs NR）对 "Magnitude Only" 提升巨大（Sudoku6×6 +23.75、8×8 +32.00），对 H²SD 亦有提升（+8.00、+5.75），但对 "Reverse-KL Only" **反而下降**（-2.50、-3.50）。Figure 5 显示：在 Reverse-KL Only 上加复述会让 actor 熵急剧下降（探索大幅丧失），而 Magnitude Only 与 H²SD 保持相对稳定。结论：复述最适合用于**精化 token 级信用**而非直接决定目标分布——因为一个任务可能有多个有效解，外部参考解的推理路径可能与 student 自己的正解不同，强行反向 KL 匹配会过度约束一条已经正确的轨迹。

## 深度分析（优点 / 局限）

**优点**

- **问题定位清晰**：把 RLVR 的信用分配瓶颈与自蒸馏内部的"稳定 vs 纠正"张力讲得很明确，并给出一个简洁而自洽的解法——按正确性分流。
- **可控对比扎实**：通过"相同 hint、不同利用方式"隔离变量，令人信服地把增益归因到"信号利用方式"而非"信息本身"；路由反转、复述交互、特权上下文三组消融从多个角度支撑了核心主张。
- **机理证据**：熵曲线（Fig. 4/5）为"为何方向不能对调"提供了训练动力学层面的直接证据，而不仅是准确率数字。
- **实用性**：hint 生成器无需与 student 共享词表，降低了 OPD 式方法的落地门槛；效率上不靠加长回答取胜。

**局限（部分为本笔记的评估，非论文明述）**

- **任务范围较窄**：实验集中在 Sudoku / Calcudoku / Arrow Maze 三类**逻辑网格谜题**，Figure 1 虽称在"多种逻辑推理基准"上表现强，但论文正文表格未覆盖数学、代码等更主流的 RLVR 评测；对数学/代码/agentic 任务的迁移性论文未给出实验。
- **依赖强 hint 生成器**：最佳结果依赖 Kimi-K2.6 生成的高质量过程级 hint，Table 3 也显示信息质量对结果影响巨大；在缺乏强外部模型或难以自动验证答案的场景下，方法收益可能缩水。
- **单一基座**：仅在 Qwen3-30B-A3B-Instruct-2507 上验证，跨规模 / 跨模型族的稳健性未知。
- **超参与成本**：$\gamma$ 的敏感性、OPSD 的 top-100 概率近似对结果的影响，以及四节点 H200 的训练成本，均提示复现门槛较高。

## 与已有工作的关系

- **RLVR / GRPO**：H²SD 建立在 GRPO 的组内相对优势框架之上，成功轨迹分支本质上是"保留 GRPO/RLSD 方向 + 精化幅度"。DAPO、GSPO 等被视为 RLVR 稳定性/信用分配方向的相关工作。
- **OPD / OPSD**：H²SD 继承 OPSD"同模型自蒸馏 + 特权信息"的范式，但用"强模型生成 hint、当前模型作 teacher"绕开词表约束，并只在失败轨迹上做（反向 KL）分布匹配以缓解泄露。
- **RLSD**：直接沿用 RLSD 的幅度调制思想作为成功轨迹分支，但补上了 RLSD 缺失的"失败轨迹纠正方向"。
- **SRPO**：同样按正确性路由，但 SRPO 把失败样本送入熵加权的 SDPO；H²SD 在实验中一致优于 SRPO，作者认为差异来自成功/失败两侧更新规则的具体设计。
- **SDPO / SD-Zero / OPCD / GATES / EGRSD / CEPO**：论文将其归入"特权信息自蒸馏"与"面向 RLVR 的稳定自蒸馏"两条脉络，作为背景与对照。

## 一句话总结

H²SD 用一条朴素但有效的原则整合了自蒸馏的两派——**成功轨迹只精化 token 级信用（保方向、防泄露），失败轨迹用 hint 条件反向 KL 给出显式纠正方向**——在 Sudoku/Calcudoku/Arrow Maze 上以更低生成开销大幅超越 GRPO、OPSD、RLSD、SRPO 等基线（Overall 50.49 vs 次优约 24.85）。
