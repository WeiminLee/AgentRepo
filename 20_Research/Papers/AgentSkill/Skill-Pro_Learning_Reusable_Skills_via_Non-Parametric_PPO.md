---
date: "2026-07-27"
paper_id: "arXiv:2602.01869"
title: "Skill-Pro: Learning Reusable Skills from Experience via Non-Parametric PPO for LLM Agents"
authors: "Qirui Mi, Zhijian Ma, Mengyue Yang, Haoxuan Li, Yisen Wang, Haifeng Zhang, Jun Wang"
domain: "自进化智能体"
tags: ["论文笔记", "自进化智能体", "程序性记忆", "Skill-MDP", "语义梯度", "PPO-Gate", "非参数优化", "技能进化", "ALFWorld", "TextArena"]
quality_score: "8.9/10"
created: "2026-07-27"
updated: "2026-07-27"
status: analyzed
---

# Skill-Pro: Learning Reusable Skills from Experience via Non-Parametric PPO for LLM Agents

## 核心信息

- **论文标题**：Skill-Pro: Learning Reusable Skills from Experience via Non-Parametric PPO for LLM Agents
- **方法名称**：Skill-Pro（Skill-MDP + Non-Parametric PPO）
- **作者**：Qirui Mi、Zhijian Ma、Mengyue Yang、Haoxuan Li、Yisen Wang、Haifeng Zhang、Jun Wang
- **机构**：中科院自动化所 / 布里斯托大学 / 北大 / UCL 等
- **arXiv 编号**：arXiv:2602.01869
- **发布时间**：2026-02-02
- **代码**：https://github.com/Miracle1207/Skill-Pro
- **链接**：[arXiv](https://arxiv.org/abs/2602.01869) | [PDF](https://arxiv.org/pdf/2602.01869)
- **研究领域**：非参数化技能进化 / 程序性记忆
- **一句话概括**：把 PPO 的**信任域机制**整体搬到自然语言空间——语义梯度当梯度上升，clipped surrogate 当准入闸门，得到一个 816 token 就能装下的技能池，复用率 0.925（基线最高 0.467）。

## 摘要翻译

**英文原文：**
> LLM-driven agents excel at sequential decision-making but often rely on on-the-fly reasoning, re-deriving solutions even in recurring scenarios. This insufficient experience reuse leads to computational redundancy and instability. To bridge this gap, we propose **Skill-Pro**, a framework enabling agents to autonomously learn reusable procedural skills from interaction experiences without parameter updates. By formalizing a **Skill-MDP**, Skill-Pro transforms passive episodic narratives into executable Skills defined by activation, execution, and termination conditions to ensure executability. To achieve reliable reusability without capability degradation, we introduce **Non-Parametric PPO**, which leverages semantic gradients for high-quality candidate generation and a PPO Gate for robust Skill verification. Through score-based maintenance, Skill-Pro sustains compact, high-quality procedural memory. Experimental results across in-domain, cross-task, and cross-agent scenarios demonstrate that Skill-Pro achieves superior reuse rates and significant gains with extreme memory compression.

**中文翻译：**
LLM 驱动的智能体擅长序贯决策，但往往依赖**临场推理（on-the-fly reasoning）**，即使在反复出现的场景中也要重新推导解法。这种经验复用不足导致计算冗余和不稳定。为弥合这一差距，我们提出 **Skill-Pro**：一个让智能体在**不更新参数**的前提下从交互经验中自主学习可复用程序性技能的框架。通过形式化 **Skill-MDP**，Skill-Pro 把被动的情景式叙述转化为由**激活条件、执行流程、终止条件**定义的可执行 Skill，从而保证可执行性。为在不损失通用能力的前提下实现可靠复用，我们提出 **Non-Parametric PPO**：用**语义梯度**生成高质量候选，用 **PPO Gate** 做稳健的技能验证。配合基于打分的池维护，Skill-Pro 得以维持紧凑、高质量的程序性记忆。跨域内、跨任务、跨智能体的实验表明，Skill-Pro 在**极端记忆压缩**下取得了最优的复用率和显著的性能增益。

**核心要点提炼：**
- **研究背景**：现有记忆增强智能体本质上都是**情景记忆（episodic memory）**——把经验当"史书"存起来查阅，决策时仍要花上下文窗口去解读检索结果并重新推导，等于回到了推理密集的循环。
- **研究动机**：借人类认知中的**程序性记忆（procedural memory）**——一旦习得就能自动执行，无需有意识地重新推导。问题是：LLM 智能体能否**自主学到**这种可复用的程序性技能？（Claude Agent Skills 复用的是人工编码的流程。）
- **三大障碍**：**C1 可执行性**（经验存成了被动叙述而非可运行流程）、**C2 可复用性**（存下的流程能否被可靠调用并持续带来增益）、**C3 非参数化优化**（如何不动权重就学到可复用技能而不损伤通用能力）。
- **核心方法**：Skill-MDP 解 C1；Non-Parametric PPO（语义梯度 + PPO Gate + 打分维护）解 C2/C3。
- **主要结果**：复用率 0.925 vs 基线最高 0.467；ALFWorld 成功率 0.90；总存储 **816 token** vs 基线 40K–392K。

## 研究背景与动机

### 领域现状：情景记忆 vs 程序性记忆

![[2602.01869_fig1_episodic_vs_procedural.png|850]]

> 图1：**情景记忆 vs 程序性记忆**。情景记忆检索过去的交互作为参考，决策时刻需要推理密集的解读；程序性记忆编码可复用的程序性 Skill，直接把情境映射到动作，实现高效经验复用。

作者对现有工作的两分法：
- **参数化方法**（RL / SFT）：把经验编码进权重。有效但训练成本高、有灾难性遗忘风险、且会窄化通用能力。
- **非参数化方法**：推理时改进行为，最常见的是外部记忆——存原始轨迹、蒸馏反思、结构化图谱或工作流。

**关键批评**：这些方法"**主要以情景记忆的形式运作**"。即使记忆库很大，智能体仍要花有限的上下文窗口解读检索到的案例并重新推导方案，**实际上回到了推理密集的循环**。

### 现有方法的四类经验表示（作者的 Related Work 分类）

| 类别 | 代表 | 存储形式 |
|------|------|----------|
| (i) 情景轨迹 | Generative Agents | 原始轨迹，做 case-based reasoning |
| (ii) 抽象知识 | ExpeL / GEPA / FLEX | 摘要、高层原则、失败洞见 |
| (iii) 结构化压缩记忆 | G-Memory / HippoRAG / Larimar | 图、稠密向量、动态知识片段 |
| (iv) 工作流 | AWM | 自然语言工作流指南 |

Skill-Pro 的差异：存的是**带激活/终止条件的可执行程序单元**，而非任何形式的"待解读材料"。

## 研究问题

**核心研究问题**：LLM 智能体如何**自主地**从交互经验中学习可复用的程序性 Skill，用于未来决策——且完全不更新参数、不损伤通用能力？

## 方法概述

### 核心思想：Skill-MDP

![[2602.01869_fig2_framework.png|1024]]

> 图2：Skill-Pro 框架总览。**(左) Skill-MDP**：智能体依据状态 $s_t$ 与激活条件选择 Skill $\omega$；冻结的 LLM 把 $\omega$ 执行为多步原子动作 $a_t$ 直至终止；episode 结束后轨迹 $\mathcal{T}$ 入缓冲区。**(中) 程序性技能**：通过 refinement / generation / score-based pruning 动态管理池质量。**(右) Non-Parametric PPO**：① 语义梯度——经 hindsight attribution 导出并聚合逐轨迹梯度，生成候选 $\omega'$；② PPO Gate——用信任域验证筛选候选，只准入表现最好的合法候选。

**Skill-MDP 形式化**：

$$\mathcal{M}_{\Omega}=(\mathcal{S},\mathcal{A},\Omega,P,R,\gamma)$$

其中 $\mathcal{S}$ 是语义状态空间、$\mathcal{A}$ 是原子动作空间（**都用自然语言表示**），$\Omega=\{\omega^{(1)},\dots,\omega^{(K)}\}$ 是容量 $K$ 的技能池，即**智能体的程序性记忆**。

分层策略分解：

$$\pi_{\Omega}(\omega_t,a_t\mid s_t)=\mu(\omega_t\mid s_t,\Omega)\cdot\pi_{\text{LLM}}(a_t\mid s_t,\omega_t)$$

> **重要的定位说明**（作者主动写出）：这个分解与 Memento 等记忆增强智能体形式上相同，但**它们优化检索策略 $\mu$，本文优化技能池 $\Omega$ 本身**。本文固定 $\pi_{\text{LLM}}$ 和 $\mu$，学习目标退化为优化进化算子 $\mathcal{E}$：
> $$\Omega_{\text{new}}=\mathcal{E}(\Omega_{\text{old}},\mathcal{T}^{(B)}),\quad \max_{\mathcal{E}}\;\mathbb{E}_{\tau\sim\pi_{\Omega^*}}\Big[\sum\nolimits_t \gamma^t r_t\Big],\ \Omega^*=\mathcal{E}^{(N)}(\Omega_0)$$

### Skill 的三元结构

$$\omega=\langle \mathcal{I}_\omega,\ \pi_\omega,\ \beta_\omega\rangle$$

- **激活条件 $\mathcal{I}_\omega$**：什么时候调用。不是隐空间的分类器，而是**可观测上下文模式的自然语言描述**；$\mu$ 用它做选择。
- **执行流程 $\pi_\omega$**：激活期间要按序执行的动作，自然语言表述。LLM 在每步条件于 $(s_t,\pi_\omega)$ 生成原子动作，从而**无需从零重新推导**。
- **终止条件 $\beta_\omega$**：$\beta_\omega(s_t)=1$ 则技能结束、$\mu$ 选下一个；否则保持激活。

**论文给的实例**：
```
Name: StrategicPlanning
Activation  I_ω : 任务刚开始、无任何先验信息或反馈时
Execution   π_ω : Step 1 基于任务约束建立初始假设空间
                  Step 2 生成能最大程度降低不确定性的探索性动作
Termination β_ω : 第一个探索性动作执行完并观察到反馈后终止
```

**Skill 选择的两种实例化**：
- 相似度选择：$\omega_t=\arg\max_{\omega}\mathrm{Sim}(s_t,\mathcal{I}_\omega)$（embedding 余弦或 LLM-as-judge）。
- 价值选择：先取 top-$k$ 相似候选 $\Omega_t^{(k)}$，再 $\omega_t=\arg\max_{\omega\in\Omega_t^{(k)}}Q(s_t,\omega)$。

> 注意：**新 Skill 只在当前 Skill 终止时才选**——这正是"时序扩展（temporally extended）"带来 retrieval ratio 下降的原因。

### Non-Parametric PPO：把 PPO 三件套搬进语言空间

#### ① 语义梯度（Semantic Gradients）——对应梯度上升

与 TextGrad（用自动微分优化静态变量、面向单次响应质量）不同，语义梯度是**为序贯决策设计的**，通过 **hindsight attribution** 给出自然语言的更新方向：

$$g_i=\nabla_{\mathrm{sem}}(\tau_i,\omega)=\big(g_i^{(\mathcal{I})},\ g_i^{(\pi)},\ g_i^{(\beta)}\big)$$

即对轨迹 $\tau_i$ 中由 $\omega$ 控制的片段，把结果**归因到激活条件、执行流程、还是终止条件**，每个分量都是对应部件的自然语言改进建议。

**批级聚合**（关键设计）：单条轨迹的信号可能互相矛盾，故

$$\bar g_\omega=\text{Aggregate}(\{g_i\}_{i=1}^B)$$

Aggregate 是 LLM 驱动的整合过程，**抽取跨轨迹反复出现的失败模式与一致的改进建议，同时过滤掉冲突或轨迹特异的信号**。然后

$$\omega'=\omega\oplus\bar g_\omega$$

$\oplus$ 是 LLM 驱动的改写操作，按 $\bar g_\omega$ 的方向修订三个部件、保持整体结构不变。**这一步扮演 Non-Parametric PPO 中"梯度上升步"的角色。**

#### ② PPO Gate——对应 clipped surrogate 信任域

语义梯度是 LLM 从后验反馈生成的，**可能外推超出观测数据、引入幻觉或行为上不稳定的 Skill**。所以准入前必须验证。

把冻结的 LLM 当作底层随机策略，用旧 Skill $\omega$ 采集的轨迹评估候选 $\omega'$：

$$\rho_t(\omega')=\frac{\pi_{\text{LLM}}(a_t\mid s_t,\omega')}{\pi_{\text{LLM}}(a_t\mid s_t,\omega)}$$

即"若在同一状态 $s_t$ 用 $\omega'$ 替换 $\omega$，历史动作 $a_t$ 的似然会怎么变"。**不训练 value function**，优势用 return-to-go 减 running baseline：

$$G_t=\sum_{k=t}^{T-1}\gamma^{k-t}r_k,\qquad \hat A_t=G_t-\bar R$$

$$L^{\text{CLIP}}(\omega')=\hat{\mathbb{E}}_{\tau\sim\mathcal{B}}\Big[\tfrac{1}{|\tau|}\sum_{t\in\tau}\min\big(\rho_t\hat A_t,\ \mathrm{clip}(\rho_t,1-\epsilon,1+\epsilon)\hat A_t\big)\Big]$$

**Best-of-$N_c$ 选择**：

$$\omega_{\text{new}}=\arg\max_{\omega'}J(\omega'),\quad \text{s.t. } J(\omega_{\text{new}})>0$$

正分表示该候选在信任域约束下预期优于旧 Skill；**$J\le 0$ 全部拒绝**。这是本文的核心质量闸门。

#### ③ 打分维护——对应经验回放的容量管理

池容量固定为 $K$，无差别添加会增加存储与选择开销。除 PPO Gate 外，还按**在线得分**（advantage-style Skill gain）保留或剪枝，度量每个 Skill 的经验贡献。

## 实验结果

### 实验设置

- **基准**：ALFWorld（train / OOD 分离）、TextArena 的 **Mastermind-v0 / Hard / Extreme**（三难度层，测跨任务复用）、附录另加 **BFCL v4**（函数调用）。
- **基线**：RAG（原始轨迹）、ExpeL（蒸馏洞见）、A-MEM（简洁笔记）、AWM（结构化工作流）、G-Memory（混合表示）+ 推理型 ReAct / CoT / State（无记忆）。**全部用同一冻结 LLM，无微调。**
- **Backbone**：TextArena 上用 Gemma-2-9B **学** Skill，然后跨 Gemma-3-4B / Qwen3-32B / LLaMA-3.3-70B **复用**；ALFWorld 全程 Qwen3-32B。
- **指标三维**：复用率（域内/跨任务/跨智能体）、性能（episodic return）、效率（Total Stored Tokens、Avg Tokens per Unit、ΔPrompt Tokens/Step、Retrieval Ratio）。每设置 50 episodes。

### 表1：复用率与效率（最惊人的一组数字）

| 方法            | 域内复用率 ↑   | Hard      | Extreme   | Gemma-3-4B | Qwen3-32B | **总存储 token ↓** | 每单元 token       | ΔPrompt/Step ↓ | Retrieval Ratio |
| ------------- | --------- | --------- | --------- | ---------- | --------- | --------------- | --------------- | -------------- | --------------- |
| RAG           | 0.349     | 0.441     | 0.467     | 0.111      | 0.146     | 116,527         | 2675 (T)        | 2698           | 1.0             |
| ExpeL         | 0.285     | 0.242     | 0.258     | 0.254      | 0.270     | 294,447         | 642(I)+4568(T)  | 5210           | 1.0             |
| A-MEM         | 0.020     | 0.017     | 0.015     | 0.020      | 0.018     | 200,129         | 1210 (N)        | 1214           | 1.0             |
| AWM           | 0.080     | 0.063     | 0.075     | 0.073      | 0.060     | 391,706         | 602(W)+2914(T)  | 3658           | 0.049           |
| G-Memory      | 0.091     | 0.170     | 0.092     | 0.360      | 0.264     | 40,510          | 100(I)+334(PT)  | 434            | 0.097           |
| **Skill-Pro** | **0.925** | **0.825** | **0.900** | **0.850**  | **0.875** | **816**         | **102 (Skill)** | **273**        | 0.591           |

**读法**：总存储 816 token —— 比 G-Memory 小 **50 倍**、比 AWM 小 **480 倍**；同时域内复用率是最强基线（RAG 0.467）的近 2 倍。这是"极端记忆压缩"的字面含义。

> 唯一反向的指标是 Retrieval Ratio（0.591 > AWM 0.049）。但注意 AWM 的低 retrieval ratio 伴随的是 0.08 的复用率——它几乎不用记忆。Skill-Pro 的 0.591 低于 RAG/ExpeL/A-MEM 的 1.0，来源正是 Skill 的时序扩展性（一次选择覆盖多步）。

### 表2：性能主结果

| 方法 | ALFWorld Train | ALFWorld OOD | Mastermind v0 | Hard | Extreme | Gemma-3-4B | Qwen3-32B | LLaMA-3.3-70B |
|------|---------------|--------------|---------------|------|---------|-----------|-----------|---------------|
| State | 0.312 | 0.262 | 0.388 | 0.336 | 0.272 | 0.414 | 0.497 | 0.613 |
| RAG | 0.480 | 0.402 | 0.521 | 0.344 | 0.241 | 0.404 | 0.558 | 0.620 |
| CoT | 0.600 | 0.620 | 0.531 | 0.381 | 0.254 | 0.417 | 0.470 | 0.542 |
| ReAct | 0.580 | 0.640 | 0.557 | 0.405 | 0.263 | 0.408 | 0.425 | 0.604 |
| ExpeL | 0.680 | 0.740 | 0.424 | 0.305 | 0.239 | 0.429 | 0.483 | 0.575 |
| A-MEM | 0.520 | 0.640 | 0.471 | 0.310 | 0.253 | 0.388 | 0.570 | 0.542 |
| AWM | 0.700 | **0.900** | 0.546 | 0.299 | 0.294 | 0.417 | 0.592 | 0.550 |
| G-Memory | 0.681 | 0.812 | 0.577 | 0.406 | **0.356** | 0.428 | 0.475 | 0.535 |
| **Skill-Pro** | **0.900** | **0.909** | **0.606** | **0.463** | 0.333 | **0.444** | **0.615** | **0.647** |

8 个 cell 中 Skill-Pro 拿下 7 个最优（Extreme 上 G-Memory 0.356 > 0.333）。ALFWorld Train 0.900 相对 AWM 0.700 是 +20pp。

> 注意标准差普遍很大（ALFWorld OOD 0.909±0.287），这是本文实验最弱的一环。

### 表3：消融（这是本文最有信息量的表）

| 变体 | 复用率 ↑ | 性能 ↑ | Online Score ↑ | PPO Gate 通过率 |
|------|---------|--------|----------------|----------------|
| **Skill-Pro (Full)** | **0.925** | **0.606** | **0.0406** | 59.49% |
| w/o Skill（只用 state） | N/A | 0.388 (**−36.0%**) | N/A | N/A |
| w/o NP-PPO（固定种子技能） | 0.563 (−39.1%) | 0.482 (−20.5%) | 0.0265 (−34.7%) | N/A |
| w/o SG（语义梯度→轨迹摘要） | 0.306 (−66.9%) | 0.530 (−12.5%) | 0.0015 (**−96.3%**) | 41.54% (−30.2%) |
| w/o PPO Gate（全部准入） | 0.222 (−76.0%) | 0.453 (−25.2%) | 0.0011 (**−97.3%**) | 100% |
| w/o Score（FIFO 替换） | 0.131 (**−85.8%**) | 0.439 (−27.6%) | **−0.0064** (−115.8%) | 57.18% |

![[2602.01869_fig3_training_curves.png|850]]

> 图3：Skill-Pro 与消融变体的训练曲线（200 iterations，平均回报的平滑均值 ± 标准差）。

**三条结论**：
1. **语义梯度决定候选质量**：换成轨迹摘要后 PPO Gate 通过率从 59.49% 掉到 41.54%，Online Score 掉 96.3%。
2. **PPO Gate 决定稳定性**：无闸门时全部候选准入（通过率 100%），训练曲线明显失稳。有意思的是 **w/o SG 比 w/o PPO Gate 更稳定**——因为前者的候选仍要过信任域验证。
3. **打分维护决定长期收益能否留住**：FIFO 变体退化最严重（复用率 −85.8%），且 Online Score 变为**负值**。尽管 Gate 通过率仍高，FIFO 会用"未经检验的新人"替换掉高性能 Skill，导致长期性能崩塌。

> 评：这套消融把"生成 → 验证 → 保留"三段各自的失效模式分离得非常干净，是我今天读的三篇里消融设计最好的。

### 技能进化的可视化

**图4 · 进化谱系**：`HypothesisElimination` 在 200 次迭代中演化出 v1→v13（refinement 事件发生在 iteration 1, 24, 28, 41, 125, 142, 145, 148, 165, 168, 175, 180, 183, 187, 200），`StrategicPlanning` 演化出 v1→v8。灰条表示 Skill 生命期，虚线表示父 Skill 演化为子 Skill 的时刻。

**图5 · 技能分布**：跨 backbone 的使用画像不同（Gemma2-9B 更依赖 `FBInference`），但**跨难度（Base → Extreme）技能分布保持不变**，`StrategicPlanning` 在各 agent 上激活水平一致，起到"标准化程序原语"的作用。

### 附录：BFCL v4 函数调用泛化

| 方法 | Accuracy |
|------|----------|
| State | 0.233±0.025 |
| CoT | 0.367±0.023 |
| ReAct | 0.383±0.023 |
| **Skill-Pro** | **0.433±0.050** |

作者称学到的技能捕获了"结构化参数校验、系统性约束检查"这类可迁移的执行逻辑。**但注意：只对比了三个推理基线，没有对比任何记忆基线**，说服力弱于主实验。

## 深度分析

### 研究价值评估

#### 理论贡献

- **贡献1：Skill-MDP —— 把 options framework 的语言化落地做实**
  - 创新点：$\omega=\langle\mathcal{I},\pi,\beta\rangle$ 本质是经典 **options**（initiation set / policy / termination）的自然语言版本，但把 option policy 交给冻结 LLM 解释执行。
  - 学术价值：给"LLM agent 的分层决策"提供了一个干净的形式化，并明确把优化目标从 $\mu$（检索）转到 $\Omega$（池），这个区分本身就有价值。
  - 影响范围：任何 memory-augmented agent 都能重用这个坐标系来说明自己在优化什么。

- **贡献2：Non-Parametric PPO —— 首个把 clipped surrogate 用作语言技能准入闸门的工作**
  - 创新点：$\rho_t=\pi_{\text{LLM}}(a_t|s_t,\omega')/\pi_{\text{LLM}}(a_t|s_t,\omega)$ 是精巧的一步——**把"换 Skill"当成"换策略"，用同一个冻结 LLM 算两次似然就能做反事实评估，完全离线、不需要新 rollout**。
  - 学术价值：这是我见过的把 RL 机制迁移到 prompt/技能空间最完整的一次（TextGrad 只做了梯度，没做信任域）。
  - 局限：需要 backbone 暴露 token logprob，闭源 API 上不可用。

#### 实际应用价值

- **场景1：长期运行的 agent 记忆系统**
  - 816 token 的技能池意味着可以**整池常驻 prompt**，彻底绕过检索。这在成本敏感的生产系统里是决定性的。
- **场景2：跨 backbone 技能迁移**
  - 用 Gemma-2-9B 学、在 LLaMA-3.3-70B 上用还能涨（0.604→0.647），说明技能是模型无关的程序知识。**用小模型批量学技能、给大模型用**是很现实的降本路径。

#### 领域影响

- **短期**：给"记忆该存什么"这个问题一个强答案——存**可执行流程**而非可解读材料。表1 的 480 倍压缩比会被反复引用。
- **中期**：PPO Gate 这类"离线反事实准入闸门"可能成为技能写入的标准组件，替代目前普遍的"LLM 自评"。
- **长期**：如果 Skill 能做成隐式表示（作者在附录讨论了这个方向），就真正逼近人类程序性记忆。

### 方法优势详解

#### 优势1：三段式质量控制，且每段都被消融验证有效
生成（语义梯度）→ 验证（PPO Gate）→ 保留（在线打分），且消融显示**去掉任一段都掉 20%+ 性能**。对比 [[20_Research/Papers/AgentSkill/Inducing_Reasoning_Primitives_from_Agent_Traces|推理原语归纳]]只有频次阈值一个闸门，Skill-Pro 的写入治理是三篇里最严的。

#### 优势2：批级聚合过滤矛盾信号
Aggregate 明确"抽取跨轨迹反复出现的模式、过滤冲突或轨迹特异信号"。这与推理原语归纳的"隐式聚合"是同一个洞察，但 Skill-Pro 把它写成了显式的算子。

#### 优势3：终止条件带来的时序扩展
只在 Skill 终止时重选，直接降低 retrieval ratio（0.591 vs 1.0）。**这是三篇论文中唯一显式建模"技能持续多久"的**——SkillDisCo 的 FSM 隐含了这一点，推理原语则完全没有。

### 局限性分析

#### 局限1：PPO Gate 需要 token 级 logprob
- **描述**：$\rho_t$ 的计算要求能对 $\pi_{\text{LLM}}(a_t|s_t,\omega)$ 求值。这在开源权重上没问题，但在只返回文本的闭源 API 上无法实现。
- **影响**：方法的适用面被 backbone 类型限制。论文全部实验都用开源模型（Gemma / Qwen / LLaMA），这不是偶然。
- **可能缓解**：用 LLM-as-judge 的偏好比较近似 $\rho_t$，但会丢掉信任域的数学保证。

#### 局限2：标准差极大，统计显著性未做
- ALFWorld OOD：Skill-Pro 0.909±0.287 vs AWM 0.900±0.042。**均值差 0.009，标准差差 7 倍** —— 这个 cell 上"最优"的声明基本没有意义，且 Skill-Pro 的方差大得反而是个问题。
- Mastermind v0 的 0.606±0.234 vs G-Memory 0.577±0.052 同理。
- 论文没有做任何配对检验或置信区间。**对比推理原语归纳那篇（bootstrap CI + 配对-Δ + 跨 judge 一致性），这里的统计严谨度明显不足。**

#### 局限3：评测环境窄且偏游戏
- 主实验只有 ALFWorld + Mastermind。Mastermind 是猜数字类逻辑游戏，技能池只有 3–8 个 Skill（816/102 ≈ 8）就够——这**天然有利于"极端压缩"的叙事**。
- 在真实、开放的任务上，8 个 Skill 显然不够，而 $K$ 增大后 PPO Gate 的 $O(K)$ 验证成本和选择开销如何变化，论文没讨论。
- BFCL 的补充实验只对比推理基线，没对比记忆基线。

#### 局限4（本人补充）：复用率作为主指标有自我实现的风险
- "Experience Reuse Rate"定义为每 episode 中存储记忆被复用的概率。Skill-Pro 的 Skill 池只有 8 条且直接注入决策 prompt，**几乎必然被"复用"**；而 RAG 有 116K token 的库，检索命中特定条目的概率天然低。
- 这个指标在不同记忆规模之间**不可直接比较**。0.925 vs 0.467 的差距有一部分是定义带来的，不全是方法优势。作者应该报告"复用且带来正增益的比率"。

#### 局限5（本人补充）：$\mu$ 和 $\pi_{\text{LLM}}$ 全程冻结
- 作者明确只优化 $\Omega$。但技能池质量与检索策略是耦合的——一个好 Skill 若激活条件写得让 $\mu$ 选不中，就等于不存在。论文把这个交互完全排除在外了。

### 适用性与场景分析

**适用**：开源 backbone、有明确 reward 信号的序贯决策、技能集合规模有限、成本敏感的长期运行系统。
**不适用**：闭源 API backbone（PPO Gate 失效）、无 reward 信号的开放任务（$\hat A_t$ 无法估计）、需要成百上千技能的场景。

## 与相关论文对比

### 三篇 trace→skill 论文横向对比（今日课题核心）

| 维度 | Skill-Pro（本文） | [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills\|SkillDisCo]] | [[20_Research/Papers/AgentSkill/Inducing_Reasoning_Primitives_from_Agent_Traces\|推理原语归纳]] |
|------|------------------|-------------|-----------------|
| arXiv | 2602.01869 | 2606.26669 | 2606.02994 |
| 技能形式 | 三元组 $\langle\mathcal{I},\pi,\beta\rangle$，自然语言 | 概率 FSM + 可执行 Python | 类型化伪工具（签名 + docstring） |
| 活在哪个空间 | 语言化动作空间 | 环境动作空间 | 推理空间 |
| 归纳方式 | **在线迭代**（200 iters） | 离线 5 阶段 | **离线单遍** |
| 质量闸门 | **PPO Gate（信任域反事实）+ 在线打分** | 留出集执行验证 + 重试 | 仅频次阈值 $m$ |
| 是否需 reward | 需要 | 需要（执行成功即验证） | 只需正确性标签做过滤 |
| 是否需 logprob | **需要** | 不需要 | 不需要 |
| 记忆规模 | 816 token / ~8 Skill | 技能库（未报告 token） | $K=5$ 原语 |
| 跨模型迁移 | 验证（Gemma 学 → LLaMA 用 ↑） | 验证（GPT-4o 学 → Qwen3.5-9B 用超越教师） | 验证（Gemini Lite 自归纳 +18pp） |
| 统计严谨度 | 弱（大方差，无检验） | 中 | **强（bootstrap CI + 配对-Δ）** |
| 是否超越源 | 是（跨 agent 复用涨点） | **是**（98.5% > 教师 96.3%） | **是**（+44pp） |

- **关系类型**：complementary（三者构成完整的设计空间）
- **本文的独特位置**：**唯一做在线迭代进化 + 唯一有数学化准入闸门 + 唯一显式建模技能时长**。

### 与 AWM 的直接对比

Skill-Pro 全面压过 AWM：复用率 0.925 vs 0.080（11.6 倍）、存储 816 vs 391,706 token（480 倍）、ΔPrompt 273 vs 3658。**唯一 AWM 不输的是 ALFWorld OOD（0.900±0.042 vs 0.909±0.287）**，且它的方差小得多。

### 与 TextGrad

- **关系类型**：improves
- TextGrad 用自动微分优化静态变量、面向单次响应质量；本文的语义梯度面向**序贯决策**，并把归因拆到 Skill 的三个部件上，且额外加了信任域验证——TextGrad 没有 gate。

### 与 EvoSOP

- **关系类型**：related
- 两者都做"生成 → 评估 → 淘汰"的生命周期管理。差别在评估机制：EvoSOP 用性能统计，Skill-Pro 用 PPO 式反事实优势估计——**后者能在不实际执行新 Skill 的情况下预判其价值**，这是本质区别。

## 技术路线定位

### 所属技术路线

**非参数化经验复用**中的**在线技能进化**分支。核心特征：
- 权重完全冻结，学习发生在离散的技能池上；
- 学习信号是自然语言（语义梯度），但**准入判据是数值的**（clipped surrogate）；
- 迭代式而非单遍。

### 技术路线发展历程

```
Options / HRL（参数化的 initiation-policy-termination）
      ↓
Voyager / ExpeL（LLM agent 的技能库与洞见库，无质量闸门）
      ↓
AWM / ASI（轨迹 → 工作流 / 可执行技能）
      ↓
TextGrad（自然语言作为梯度）
      ↓
Skill-Pro（语言化 options + PPO 信任域准入）  ← 本文
      ↓
未来：隐式程序性记忆 / 联合优化 μ 与 Ω / 无 logprob 的 gate 近似
```

### 本文在技术路线中的位置

- **承上**：把 options framework 语言化，把 TextGrad 的"文本梯度"推广到序贯决策。
- **启下**：确立了"技能写入需要数学化闸门"这一范式。这是对当前普遍做法（LLM 自评是否该写入）的实质性升级。
- **关键节点**：**首次证明 PPO 的信任域机制可以在完全非参数的语言空间中复现其稳定化作用**（图3 的训练曲线是直接证据）。

## 未来工作建议

### 作者建议的未来方向
1. **隐式程序性表示**（附录讨论）：当前 Skill 是显式可读的，人类程序性记忆是隐式的。—— 价值高，但与可审计性冲突。
2. **更强的 Skill 检索策略 $\mu$**：作者明确说可以换成 RL-based（Memento / MemRL）。

### 基于分析的未来方向

1. **无 logprob 的 PPO Gate 近似**
   - 动机：当前实现锁死在开源权重上。
   - 可能方法：用小规模 rollout 的经验胜率、或 LLM 对 $(s_t,a_t,\omega')$ 的偏好打分近似 $\rho_t$；再用 bootstrap 估计置信度替代 clip。
   - 预期成果：把方法解放到闭源 API。

2. **联合优化 $\mu$ 与 $\Omega$**
   - 当前 $\mu$ 冻结，但激活条件的写法直接决定 Skill 能否被选中。可以把 $\mathcal{I}_\omega$ 的语义梯度目标改为"提高被正确选中的概率"。

3. **技能池规模的伸缩性研究**
   - $K$ 从 8 涨到 100 时，PPO Gate 的验证成本、选择准确率、Online Score 分布如何变化？这是能否用于真实开放任务的关键。

4. **与 SkillDisCo 的混合**
   - 用 Skill-Pro 的三元组 + PPO Gate 做技能治理，用 SkillDisCo 的 PFSM 做技能**表示**。前者的 $\pi_\omega$ 是自然语言步骤序列，后者是概率状态机——**后者显然更适合承载"步骤"这一部分**。这是三篇论文里最值得做的组合。

5. **报告"有效复用率"**
   - 当前复用率指标偏向小记忆库。应报告"复用且导致正优势的比率"，才能公平对比不同记忆规模的方法。

## 我的综合评价

### 总体评分

**8.9/10** —— 今日三篇中方法完成度最高的一篇。PPO Gate 是真正的创新（不是把 RL 词汇贴到 prompt 工程上，而是把 clipped surrogate 的数学作用真正复现了），消融设计干净，816 token 的压缩比极具冲击力。扣分主要在统计严谨度（方差巨大且无检验）和评测面窄（两个环境、~8 个技能）。

### 分项评分

| 评分维度 | 分数 | 评分理由 |
|----------|------|----------|
| 创新性 | 9/10 | Skill-MDP 是稳健的形式化；PPO Gate 的离线反事实准入是真新东西；语义梯度按 Skill 三部件归因也很巧 |
| 技术质量 | 9/10 | 三段式治理每段都有明确的数学或算法定义，且消融证明缺一不可 |
| 实验充分性 | 7/10 | 消融和可视化很好，跨 agent/跨任务都覆盖了；但只有两个主环境、标准差极大、无显著性检验、BFCL 只对比推理基线 |
| 写作质量 | 8/10 | C1/C2/C3 的问题拆解清晰，与 Memento 的定位说明很诚实；公式排版略挤 |
| 实用性 | 9/10 | 有开源代码；816 token 常驻 prompt 在生产上是决定性优势；小模型学→大模型用的路径很实在 |

### 重点关注

**值得关注的技术点**
1. **PPO Gate 的重要性比 $\rho_t=\pi(a_t|s_t,\omega')/\pi(a_t|s_t,\omega)$** —— 用同一冻结 LLM 两次前向就能离线评估"换技能"的效果，不需要新 rollout。这个 trick 可以直接搬到任何 prompt/技能优化系统。
2. **语义梯度按 $(\mathcal{I},\pi,\beta)$ 三路归因** —— 比"给一段改进建议"精细得多，直接可抄。
3. **w/o Score (FIFO) 是最严重的消融** —— 说明**保留机制比生成机制更重要**。这个结论反直觉且很有价值：大家都在卷怎么生成好技能，本文说怎么别把好技能挤掉才是瓶颈。
4. **w/o SG 比 w/o PPO Gate 更稳定** —— 验证闸门的价值高于生成质量。
5. **跨难度技能分布不变** —— 程序性知识确实捕获了任务无关的结构。

**需要深入理解的部分**
- 附录 Score-Based Maintenance 的完整 advantage-style Skill gain 定义（正文被截断）。
- 附录 Case Study：语义梯度的真实文本长什么样、Skill 如何具体引导原子动作。
- 附录 metrics 中 Experience Reuse Rate 的精确定义（这直接影响表1 的可比性判断）。

## 我的笔记

%% 用户可以在这里添加个人阅读笔记 %%

## 相关论文

### 直接相关
- [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — 可执行 FSM 技能，表示更强、治理更弱
- [[20_Research/Papers/AgentSkill/Inducing_Reasoning_Primitives_from_Agent_Traces|推理原语归纳]] — 单遍极简，统计最严
- [[20_Research/Papers/AgentSkill/From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]] — 同样做技能生命周期管理，评估机制不同

### 背景相关
- AWM (Agent Workflow Memory) — 主要记忆基线，被全面压过
- ExpeL / A-MEM / G-Memory — 情景记忆的三种代表形式
- TextGrad — 语义梯度的直接前身
- Memento / MemRL — 优化检索策略 $\mu$ 的方向，与本文正交
- Options Framework (Sutton et al.) — Skill 三元组的理论源头
- Claude Agent Skills — 人工编码程序的现实参照

### 同期相关
- [[2026-07-27阅读报告]] — 今日课题「从 agent trace 提炼 policy/skill」完整精筛
- When Not to Write Memory / GovMem (arXiv:2607.02579) — 写入治理的另一条路（依赖感知支持度 vs 信任域验证）

## 外部资源

- arXiv 摘要页：https://arxiv.org/abs/2602.01869
- PDF：https://arxiv.org/pdf/2602.01869
- 代码：https://github.com/Miracle1207/Skill-Pro

> [!tip] 关键启示
> PPO 的信任域机制可以在**完全非参数的语言空间**里复现其稳定化作用——用同一个冻结 LLM 算两次动作似然，就能离线判断"换掉这条技能"是否会带来正优势，$J\le 0$ 直接拒绝。更反直觉的是消融结论：**保留机制（打分剪枝）比生成机制（语义梯度）更关键**，FIFO 会用未经检验的新技能挤掉已验证的好技能，导致长期性能崩塌。

> [!warning] 注意事项
> - PPO Gate 需要 token 级 logprob，闭源 API backbone 上无法实现
> - 标准差极大（ALFWorld OOD 0.909±0.287 vs AWM 0.900±0.042），多个"最优"声明缺乏统计支撑
> - 复用率指标偏向小记忆库，0.925 vs 0.467 的差距不全是方法优势
> - 只在 ALFWorld + Mastermind 两个环境验证，技能池仅约 8 条；规模伸缩性未讨论

> [!success] 推荐指数
> ⭐⭐⭐⭐⭐ 强烈推荐。做 agent 记忆写入治理的人必读——PPO Gate 是目前"该不该把这条经验写进记忆"这个问题最优雅的答案。
