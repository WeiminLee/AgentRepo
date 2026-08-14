---
date: "2026-07-08"
paper_id: "arXiv:2606.26294v1"
title: "The Red Queen Gödel Machine: Co-Evolving Agents and Their Evaluators"
authors: "Alex Iacob, Andrej Jovanović, William F. Shen, Daniel Burkhardt, Meghdad Kurmanji 等"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 递归自我改进
  - 协同进化
  - Gödel-Machine
  - 学习型评估器
quality_score: "8.7/10"
created: "2026-07-08"
updated: "2026-07-08"
status: analyzed
---

# The Red Queen Gödel Machine: Co-Evolving Agents and Their Evaluators

## 核心信息
- **论文ID**：arXiv:2606.26294v1
- **作者**：Alex Iacob, Andrej Jovanović, William F. Shen, Daniel Burkhardt, Meghdad Kurmanji 等（CaMLSys / Flower Labs 系）
- **发布时间**：2026-06-24
- **领域分类**：cs.AI, cs.LG, cs.MA
- **链接**：[arXiv](https://arxiv.org/abs/2606.26294) | [PDF](https://arxiv.org/pdf/2606.26294)
- **一句话**：让**评估器与被它评估的智能体一起进化**——通过"受控效用演化"把非平稳评估切成一个个平稳 epoch，从而在保留自我改进收敛保证的同时，把评估本身纳入搜索。

## 摘要翻译

### 英文摘要
Self-improving agents ... still depend on stationary evaluation fixed outside the improvement loop, unlike biological evolution ... We introduce the Red Queen Gödel Machine (RQGM), an evolutionary framework that treats evaluation as part of the search process ... via *co-evolved* learned evaluators ... The core mechanism is *controlled utility evolution*, which divides search into *evolutionary epochs* ... On verifiable coding tasks RQGM reaches 71.7% held-out pass rate with 1.35×–1.72× fewer search tokens by adding a cheap evolved code reviewer.

### 中文翻译
自我改进的智能体想把编码/推理上的局部进步变成"越改越强"的递归循环。但现有搜索方法都依赖**固定在改进循环之外的静态评估**——这与生物进化不同（每个物种都在与同样在进化的对手竞争）。这种依赖在三种情形下受限：目标任务没有直接基准（如论文写作、证明写作有产出但无评分标准）、评估缓慢或信号微弱、静态基准饱和或被 reward hacking。本文提出 **Red Queen Gödel Machine（RQGM）**，把**评估当作搜索过程的一部分**：用**协同进化的学习型评估器**（与它所引导的任务智能体一起改进）来定义搜索效用。核心机制是**受控效用演化**——把搜索切成一个个**进化 epoch**：epoch 内评估器冻结、提供平稳效用信号，只在 epoch 边界才允许更换评估器（且新评估器须在一个 held-out 真值锚上统计性地胜过旧的），换人后做**选择性擦除**（只丢弃依赖被换评估器的效用记录）。因每个 epoch 都是固定判据搜索问题，先前自我改进的收敛保证可直接套用。可验证编码任务上，RQGM 达到 **71.7% 的 held-out 通过率，且用少 1.35×–1.72× 的搜索 token**。

### 核心要点提炼
- **研究背景**：自我改进智能体（Darwin/Huxley Gödel Machine、HyperAgents）靠编辑自身代码 + 保留提升外部效用的变体来递归自我改进。
- **研究动机**：外部**静态评估**是瓶颈——无基准任务做不了、评估慢/弱信号、基准饱和或被 reward hacking。
- **核心方法**：**协同进化评估器** + **受控效用演化**（epoch 内冻结评估器、边界处按 $\epsilon$-best-belief 真值锚更换 + 选择性擦除）。
- **主要结果**：编码 71.7% 通过率、省 1.35×–1.72× token；论文写作者接受率提升 **1.78×–1.86×**；评分员真值准确率 **+9%**；对"过度宽松"评审用对抗目标去偏（原评审对 AI 论文过度接受达人类的 1.91×）。
- **研究意义**：指向"智能体与评估器互相 bootstrap、无需人工干预"的自我改进新范式，代价是放松了相对静态判据的收敛保证。

## 研究背景与动机

### 领域现状
Darwin/Huxley Gödel Machine 把自我改进建成**对不断增长的智能体档案树做搜索**：每步要么**修改**一个节点（把改动作为子节点加入），要么在某任务上**评估**节点（记二元成败）。用 **clade metaproductivity（CMP）**（一个节点子树 clade 的汇总成功率）作搜索效用，Thompson 采样选点，最终按 $\epsilon$-best-belief 分数（Beta 后验的 $\epsilon$-分位）选出最终智能体。HyperAgents 把它从编码推广到任意域的任务智能体。

### 现有方法的局限性
所有这些都假设**评估固定在改进循环之外、且平稳**。这带来三类问题：
1. **无基准任务**：论文写作、证明写作没有评分标准（但论文评审、证明评分有）。
2. **评估慢 / 弱信号**。
3. **基准饱和 / reward hacking**：智能体变强后静态基准被刷穿或被钻空子。

### 研究动机
借"红皇后假说"（物种必须不断进化才能维持相对适应度）：让**评估器也进化**。协同进化的学习型评估器能在无基准时提供搜索信号、补充基准抓不到的判据（如代码可维护性）、或提供更便宜的评估代理。

## 研究问题
**核心研究问题**：能否把"评估器"纳入自我改进的搜索循环、让它与任务智能体**协同进化**，同时**不丢失**已有自我改进方法的收敛保证？

## 方法概述

### 核心思想
把"越改越强"的循环从"智能体单方进化"升级为"**智能体 × 评估器 双方协同进化**"。难点是评估器一变，效用信号就非平稳、收敛保证失效。RQGM 的解法是**受控效用演化**：用"进化 epoch"把非平稳过程切成**分段平稳**——epoch 内评估器冻结（平稳），只在边界换人，且换人要过统计门槛 + 擦除受影响记录。

### 方法框架

#### 整体架构

![[rqgm-main-diagram-v3-corr-epsilon-tnr_page1.png|920]]

> 图1（RQGM 总览）：在一棵**多智能体工作区树**上搜索，节点里既有可学习的任务智能体，也有评估器。每步用 Thompson 采样（按 clade metaproductivity）选节点，或由 meta-agent 扩展、或做评估。评估器在真值锚上打分，任务智能体由其 epoch-local 冻结评估器（或固定基准）打分。到 checkpoint，每个冻结槽用真值锚比较在任者与挑战者，取 $\epsilon$-best-belief 最高者冻结为下一 epoch 评估器，并擦除被换评估器打过的效用记录。

对 Darwin/Huxley GM 的四点改造：
1. 每个档案节点是**多智能体工作区**（含 $K$ 个角色：任务智能体 + 评估器），而非单个智能体；
2. **评估器本身是可学习的智能体过程**；
3. 驱动搜索的**效用函数可在指定进化 epoch 改变**；
4. **评估器可在这些点被替换**。

#### 各模块详细说明

**模块1：搜索空间与效用（多智能体工作区）**
- 每节点 $a$ 是含 $K$ 个角色的可进化工作区；每个角色 $r$ 有自己的任务池 $\mathcal{D}_r$。
- 角色分两类：**evaluator-independent**（有固定基准）和 **evaluator-dependent**（开放式任务，需学习型评估器，经可替换的"评估器槽"打分）。
- 效用自底向上两级均匀平均（先对角色内任务、再对角色）：

  $$U_{\boldsymbol{j}}(a) = \frac{1}{|\mathcal{R}|}\sum_{r\in\mathcal{R}} \frac{1}{|\mathcal{D}_r|}\sum_{d\in\mathcal{D}_r} p_{r,d,\boldsymbol{j}}(a)$$

  下标 $\boldsymbol{j}$（epoch 向量）使效用 **epoch-local**。
- **数据隔离**：区分"创建节点的反馈"与"选择节点的证据"，用不相交的 train/val/test 防记忆化与过拟合。

**模块2：协同进化评估（epoch-local 平稳）**
- 假设学习型评估器 **epoch 内平稳**（评估器、产物生成协议、二元打分规则在一个 epoch 内冻结）。
- **效用转移** = 替换某槽评估器 + **选择性擦除**（只删被换槽的效用历史，保留其余；多转移同时触发时擦除还满足交换律）。
- **定理（Epoch-Local Validity）**：若 evaluator-dependent 判据在每个 epoch 内固定、且转移时擦除失效记录，则每个 epoch 都是一个**固定二元结果搜索问题** → 可直接套用 Huxley GM 的 epoch 内收敛保证。

**模块3：受控效用演化（跨 epoch 改进）**
- **真值锚 best-belief 替换**：每个 epoch 边界，各槽在**固定 held-out 真值锚**上比较在任者 vs 挑战者，按 $\epsilon$-best-belief 分数 $BB_\epsilon$ 排名，取最高者冻结为下一 epoch 评估器（平局偏向在任者以减少擦除）。
- **定理（Anchor Lower Bound）**：被提升的评估器最大化 $BB_\epsilon$——一个其锚效用以概率 $1-\epsilon$ 超过的下界，故替换很可能优于在任者。
- **摊还转移成本**：不立即重排整档，只在后续评估回访旧节点时才重评（复用缓存产物、指数间隔 checkpoint）→ **定理（Bounded Recovery）**：暴露于擦除/重评的记录数随预算 $B$ 只**线性增长** $\mathcal{O}(B)$（相比"每次评估都允许转移"的 $\mathcal{O}(B^2)$）。

> **三条保证串起来**：Epoch-Local Validity（epoch 内保证）+ Anchor-Guided Improvement（跨 epoch 改进）+ Amortized Transitions（成本线性）→ Huxley GM 的自我改进保证以**逐 epoch**方式延续到协同进化设定。

## 实验结果

### 实验设置
- 三个域（沿用 HyperAgents）：**编码**（Polyglot）、**论文写作与评审**、**证明写作与评分**。
- 对比：先前 SOTA **Huxley Gödel Machine（HGM-H）** 等。

### 主要结果
| 域            | 关键结果                                                                         |
| ------------ | ---------------------------------------------------------------------------- |
| 编码（Polyglot） | held-out 通过率 **71.7%**；靠一个**廉价的进化代码评审信号**，用少 **1.35×–1.72×** 的搜索 token 就超过基线 |
| 论文写作         | 协同进化的写作者在多样"agent-as-a-judge"面板下接受率提升 **1.78×–1.86×**                        |
| 证明评分         | 协同进化的评分员真值准确率 **+9%**                                                        |
| 论文评审去偏       | 最强基线评审对 AI 论文过度接受达人类的 **1.91×**；RQGM 用**对抗目标**发现"对 AI 与人类同样严格"的评审来纠偏         |

![[fig1_polyglot_arrows_page1.png|760]]

> 图2（Polyglot token 效率）：held-out 通过率 vs 搜索成本；箭头表示 RQGM 超过基线所省的 token。每次评估器替换（加冕虚线）后效用因选择性擦除下跌、再在新评估器下回升，阴影带标出 epoch。

![[fig4_writer_reviewer_page1.png|760]]

> 图3：论文写作者/评审协同进化的表现（写作者接受率、评审去偏）。

### 关键分析
- **即使有 verifier 也能提效**：编码本有可验证信号，但加一个便宜的进化代码评审仍显著提升搜索效率。
- **无基准也能搜索**：论文写作等无直接基准的任务，靠学习型评估器提供信号。
- **对抗目标去偏**：能纠正"过度宽松/被 AI 钻空子"的评估器。

## 深度分析

### 研究价值评估
#### 理论贡献
- **贡献1：非平稳效用下的递归自我改进**。把效用信号纳入搜索、允许目标演化，开启"学习型非平稳效用"的自我改进。
- **贡献2：受控效用演化 = 让非平稳与已有保证兼容**。分 epoch 冻结 + 边界擦除，把 Huxley GM 的保证逐 epoch 延续，并证明摊还成本线性。
- **贡献3：协同进化评估器的实证收益**。提效、无基准可搜、对抗去偏三类实证。

#### 实际应用价值
- **开放式科研/写作**：论文写作评审、证明写作评分等无标准答案任务的自动改进。
- **缓解 reward hacking**：评估器随智能体进化，减少静态基准被刷穿。

#### 领域影响
- **短期**：给自我改进智能体（Gödel Machine 系）提供"评估也进化"的范式与理论脚手架。
- **中长期**：指向"智能体×评估器互相 bootstrap、无需人工"的开放式自我改进，与"红皇后/协同进化"生态观合流。

### 方法优势详解
- **优势1：保证不丢**——epoch-local 平稳让已有收敛保证直接复用。
- **优势2：成本可控**——摊还重评 + 指数 checkpoint 把转移成本压到 $\mathcal{O}(B)$。
- **优势3：适用面广**——有/无基准任务、去偏都能覆盖。

### 局限性分析
- **局限1：放松收敛保证**——作者自陈：相对静态判据，跨 epoch 的整体收敛保证被"loosen"。
- **局限2：真值锚依赖**——评估器替换需一个固定 held-out 真值/人类偏好锚；无锚的开放域该锚从何而来是问题。
- **局限3：系统复杂 + 成本**——多智能体工作区树 + 多评估器槽 + meta-agent 编辑，工程与算力开销大；实验规模（52 实例子集级别的同类工作、三域"preliminary"）仍偏初步。
- **局限4：协同进化可能共谋**——评估器与被评者共享代码库，存在互相迎合/退化的风险（靠真值锚 + 数据隔离缓解）。

### 适用性与场景分析
- **适用**：无基准/弱信号/易饱和的开放式任务的自动改进、评估器去偏。
- **不太适用**：有可靠廉价静态基准且不担心 hacking 的任务（协同进化收益有限、复杂度不划算）。

## 与相关论文对比
### [[2607.00871v1|SEA: Self-Evolving Agents with Anytime-Valid Certificates]]
| 维度 | RQGM | SEA |
|------|------|-----|
| 关注 | 让评估器协同进化 | 让自我修改**安全可审计** |
| 机制 | 受控效用演化（epoch + 擦除） | anytime-valid 门 + 证书 + 冻结基座 |
| 保证 | 逐 epoch 收敛保证 | anytime-valid 统计有效性 |
- **关系**：`related / 互补`——都在给"自我进化"套统计纪律，一个管"评估进化"，一个管"修改准入"，可对照读。

### [[Huxley-Godel-Machine]] / [[Darwin-Godel-Machine]] / [[HyperAgents]]
- **关系**：`extends`——RQGM 在其树搜索 + CMP + best-belief 之上，加入多智能体工作区、学习型评估器、受控效用演化。

### [[2606.23195v2|Memory Contagion]]
- **关系**：`related`——Memory Contagion 揭示"评估器偏差经记忆传播"，恰是 RQGM"评估器可进化/去偏"的反面警示，建议对照。

## 技术路线定位
- **所属路线**：**自我进化 / 递归自我改进智能体**（Gödel Machine 系）。
- **发展脉络**：Gödel Machine → Darwin GM → Huxley GM（clade metaproductivity）→ HyperAgents（跨域）→ **RQGM（评估器协同进化）** → 未来：无真值锚的自监督评估进化、开放式科研自改进。

## 未来工作建议
1. **免真值锚的评估进化**：用一致性/多评估器共识替代固定人类锚，扩展到真正无监督的开放域。
2. **防共谋机制**：更强的评估器-被评者去耦，防止互相迎合导致的效用漂移。
3. **规模化验证**：把"preliminary"三域实验扩到更大规模与更多域。
4. **与记忆结合**：把 [[2606.23195v2|Memory Contagion]] 的偏差传播纳入评估器进化的约束。

## 我的综合评价
### 价值评分
**总体 8.7/10** — 选题重要（评估是自我改进的真瓶颈）、机制优雅（受控效用演化把非平稳切成分段平稳并保住保证）、有理论有跨域实证；扣分在实验仍偏 preliminary、真值锚依赖、系统复杂度高。

| 评分维度 | 分数 | 理由 |
|----------|------|------|
| 创新性 | 9/10 | "评估器协同进化 + 受控效用演化"是新范式 |
| 技术质量 | 9/10 | epoch-local 平稳 + best-belief 替换 + 线性摊还，理论扎实 |
| 实验充分性 | 7/10 | 三域实证但作者自称 preliminary，规模有限 |
| 写作质量 | 8/10 | 红皇后叙事清晰，定理与直觉交织 |
| 实用性 | 8/10 | 开放式科研/写作 + 去偏，落地面广但重 |

### 重点关注
- **值得关注**：受控效用演化（epoch + 选择性擦除）如何保住收敛保证；$\epsilon$-best-belief 锚替换；对抗目标去偏。
- **需深入理解**：三级采样层级与摊还重评的具体调度；多智能体工作区里 meta-agent 的编辑空间。

## 我的笔记
%% 个人阅读笔记 %%
- 自进化方向今日**旗舰**。与 [[2607.00871v1|SEA]]（安全自进化）、[[2606.23195v2|Memory Contagion]]（评估器偏差经记忆传播）三篇串成"评估×进化×记忆"的主题簇，值得一起读。
- 核心可借鉴点：**把非平稳问题切成分段平稳 epoch + 边界处做统计门控替换**——这套"受控演化"思路可迁移到任何"评估/奖励会漂移"的自改进系统。

## 相关论文
### 直接相关
- [[2607.00871v1|SEA: Self-Evolving Agents with Anytime-Valid Certificates]] - 安全自进化，互补
- [[Huxley-Godel-Machine]] - 直接前身（CMP + best-belief），extends
- [[HyperAgents]] - 跨域自我改进，extends

### 背景相关
- [[Darwin-Godel-Machine]] - 自编辑代码的自我改进
- [[Red-Queen-Hypothesis]] - 协同进化的生态学隐喻

### 对照
- [[2606.23195v2|Memory Contagion]] - 评估器偏差经记忆传播（反面警示）
- [[2026-07-08阅读报告|今日阅读报告]]

## 外部资源
- arXiv: https://arxiv.org/abs/2606.26294

> [!tip] 关键启示
> 自我改进的真瓶颈是**静态评估**。把评估器纳入进化、并用"受控效用演化"（epoch 内冻结 + 边界统计替换 + 选择性擦除）把非平稳切成分段平稳，就能在**保住收敛保证**的同时让"智能体和评估器互相 bootstrap"。

> [!warning] 注意事项
> - 跨 epoch 的整体收敛保证相比静态判据被放松（作者明说）。
> - 依赖固定 held-out 真值锚做评估器替换，开放域无锚时是难点。
> - 评估器与被评者共享代码库，存在互相迎合/共谋风险。

> [!success] 推荐指数
> ⭐⭐⭐⭐⭐ 自进化方向必读——"评估也要进化"这一步很关键，受控效用演化的分段平稳思路可广泛迁移。
