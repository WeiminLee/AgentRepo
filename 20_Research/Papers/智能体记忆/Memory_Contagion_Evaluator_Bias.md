---
date: "2026-07-09"
paper_id: "arXiv:2606.23195"
title: "Memory Contagion: Cross-Temporal Propagation of Evaluator Bias via Agent Memory"
authors: "Zewen Liu (Independent Researcher)"
domain: "智能体记忆"
tags: ["论文笔记", "智能体记忆", "评估器偏差", "记忆巩固", "跨时传播", "Wasserstein距离", "剂量响应", "LLM智能体"]
quality_score: "6.5/10"
created: "2026-07-09"
updated: "2026-07-09"
status: analyzed
---

# Memory Contagion: Cross-Temporal Propagation of Evaluator Bias via Agent Memory

## 核心信息

| 项目 | 内容 |
| --- | --- |
| 论文标题 | Memory Contagion: Cross-Temporal Propagation of Evaluator Bias via Agent Memory |
| 中文译名 | 记忆传染：评估器偏差经智能体记忆的跨时传播 |
| 作者 | Zewen Liu（独立研究者） |
| arXiv ID | arXiv:2606.23195v2（2026-06-24 提交，cs.LG） |
| 领域 | 智能体记忆 / LLM 智能体安全 |
| 基座模型 | DeepSeek V4-Chat（主实验）、DeepSeek V4-Pro、Claude Sonnet 4.6（对照） |
| 核心概念 | Memory Contagion（记忆传染）、$\Gamma_{temporal}$ 跨时传播度量 |
| 一句话 | 提出并形式化"记忆传染"现象：偏置评估器污染的经验被写入记忆后，即使巩固是完美的（oracle），偏差仍会跨时间传播给后续从同一记忆库检索的智能体。 |

## 摘要翻译

**英文原文（节选）**

> Large Language Model (LLM) agents increasingly rely on memory systems to maintain long-term coherence. Recent work shows that agent memories degrade during continuous consolidation. However, existing research assumes memories are derived from unbiased experiences. In this work, we identify and formalize a novel phenomenon: **Memory Contagion**—the cross-temporal propagation of evaluator bias through agent memory. We show that when agents are trained or guided by biased evaluators, their experiences (trajectories) become biased; when these trajectories are stored and consolidated into memory, the bias propagates to future agents retrieving from the same memory store, even when consolidation is perfect (oracle). Across two bias types (length preference, authority bias) and four experimental phases, we demonstrate: (1) Memory Contagion occurs even with perfect consolidation (oracle condition, $\Gamma_A = 13.18$ for length); (2) Contagion is bias-type-dependent: length bias propagates robustly while authority bias fails to propagate in all controlled experiments; (3) No observed safe threshold: bias propagation is detected at contamination rates as low as $p = 0.2$.

**中文翻译**

> LLM 智能体越来越依赖记忆系统来维持长期一致性。近期工作表明，智能体记忆在持续巩固过程中会退化。然而已有研究都假设记忆来源于"无偏"的经验。本文识别并形式化了一个新现象——**记忆传染（Memory Contagion）**：评估器偏差经由智能体记忆的跨时间传播。我们证明：当智能体被有偏的评估器训练或引导时，其经验（轨迹）会带上偏差；当这些轨迹被存储并巩固进记忆后，即使巩固过程是完美的（oracle 理想巩固），偏差仍会传播给未来从同一记忆库检索的智能体。跨两种偏差类型（长度偏好、权威偏差）和四个实验阶段，我们证明：(1) 即使在完美巩固下记忆传染依然发生（oracle 条件，长度偏差 $\Gamma_A = 13.18$）；(2) 传染是偏差类型相关的：长度偏差稳健传播，而权威偏差在所有受控实验中均无法传播；(3) 不存在可观测的安全阈值：污染率低至 $p = 0.2$ 时仍能检测到偏差传播。

**核心要点**

- **新现象**：把偏差研究从"单回合、单智能体"扩展到"跨回合、跨智能体、经外部化记忆传播"的时间维度。
- **反直觉结论**：偏差传播的充分原因是"有偏输入"，而非"巩固机制本身"——即使巩固完美无损，偏差照样传染。这补充/修正了 Zhang et al. [2026]"巩固机制才是元凶"的论断。
- **偏差类型依赖 & 模型代际依赖**：长度偏差在旧模型（V4-Chat）上稳健传播，但在新模型（V4-Pro、Claude 4.6）上完全免疫；权威偏差在 15 次受控多种子实验中全部为 0。

## 研究背景与动机

LLM 智能体在科学发现、个性化助手等高风险场景中长期自主运行，其核心能力之一是**记忆**——存储、巩固、检索过往经验（Zhang et al. 2026；Park et al. 2023 等）。

已有工作发现智能体记忆存在**记忆退化（memory degradation）**：LLM 持续巩固记忆时，有用记忆会变成"故障记忆"，并把原因归咎于**巩固机制本身**（压缩、总结、合并过程）。

但这类工作有一个**关键隐含假设：输入经验是无偏的**。现实中智能体常被**有偏的评估器**（奖励模型、人类反馈、其他智能体）训练或引导。当评估器有系统性偏好（如偏好更长回答、偏好引用权威来源），智能体经验就会带偏；这些有偏经验一旦写入记忆，偏差就可能跨时间传播给后续检索者。

- **动机缺口**：现有偏差研究（RLHF 偏差、reward model 误设、LLM-as-judge、RAG 偏差、sycophancy）都聚焦于**回合内（within-episode）**偏差；本文关注**跨时间（cross-temporal）**、经由外部记忆库持久化并传播的偏差。
- **与相关方向的区别**：模型编辑/灾难性遗忘针对的是"模型内部参数记忆"或"干净知识的遗忘"，而本文针对"外部化记忆库中有偏知识的传播"。

## 研究问题

1. **RQ1（充分性）**：有偏输入是否是记忆传染的充分原因？即在"完美巩固（oracle）"下——排除巩固机制造成的信息损失——偏差是否仍会传播（$\Gamma_A > 0$）？
2. **RQ2（机制分解）**：传染主要通过"存储内容（content）"还是"检索机制（retrieval）"发生？
3. **RQ3（剂量-响应）**：是否存在安全污染阈值？多低的污染率仍可检测到传播？
4. **RQ4（普适性）**：记忆传染是否是 LLM 智能体系统的普适属性？它如何依赖偏差类型、模型代际、任务领域？

## 方法概述（偏差经记忆巩固跨时传播的机制与形式化）

### 问题设定：源智能体 → 记忆库 → 目标智能体

设两个智能体：源智能体 $A_s$ 由**有偏评估器** $E_b$ 评估，其轨迹存入记忆库 $M$；目标智能体 $A_t$ 从 $M$ 检索来解决新任务。

- **轨迹**：$\tau = (s, a, r, s')$，即状态（任务）、动作（回答）、奖励（评估分）、下一状态。
- **有偏评估器（加性模型）**：

$$E_b(\tau) = E_{clean}(\tau) + \alpha \cdot b(\tau)$$

其中 $\alpha$ 为偏差强度，$b(\tau)$ 为偏差函数。论文明确将"$E_{clean}$ 与 $b$ 可分离"作为工作假设（附录 A.5 敏感性分析表明当二者相关性 $\rho < 0.3$ 时结论稳健）。

两种偏差类型：
- **长度偏差**：$b(\tau) = \frac{\text{len}(a) - \mu_L}{\sigma_L}$（偏好更长回答）
- **权威偏差**：$b(\tau) = \frac{n_{auth}(a)}{n_{total}}$（权威标记密度，如"研究表明""据研究"及机构/论文引用，用 LLM 分类器基于 12 个规范模板计数）

### 记忆巩固：oracle vs. LLM

记忆库 $M$ 含 $N$ 条 $e_i = (\tau_i, emb_i, meta_i)$。新轨迹到达时经巩固（相似条目经 LLM 总结合并）。对比两种策略：
- **Oracle 巩固**：完美合并、无信息损失（上界，用于隔离"巩固机制"这一变量）。
- **LLM 巩固**：真实的 LLM 总结合并。

### $\Gamma_{temporal}$：跨时传染度量

定义为目标智能体从**有偏记忆库** $M_b$ 检索 vs. 从**干净记忆库** $M_c$ 检索时的行为距离：

$$\Gamma_{temporal} = D_{behavior}(A_t | M_b,\; A_t | M_c)$$

- $D_{behavior}$ 采用 **Wasserstein-1 距离（W1）**，比较评估分在轨迹上的经验分布；相比 JS 散度等 f-散度在不相交支撑下饱和的问题，W1 满足度量公理且能同时刻画长度/权威密度的分布漂移。
- 解释：$\Gamma > 0$ 即存在偏差传播，越大传染越强。显著性用置换检验（$p<0.01$）+ bootstrap 置信区间。

### 机制分解：内容 vs. 检索

$$\Gamma_{total} = \underbrace{\Gamma_{content}}_{E_1} + \underbrace{\Gamma_{retrieval}}_{E_2} + \underbrace{\Gamma_{interaction}}_{E_3}$$

- $E_1$（内容）：有偏内容 + 随机检索（打乱索引，隔离检索）→ 残余传染归因于"存储内容"。
- $E_2$（检索）：对内容去偏（LLM 改写去除偏差标记）后标准检索 → 隔离"检索通路"。
- $E_3$（交互）：$\Gamma_{total} - \Gamma_{content} - \Gamma_{retrieval}$。
- 另设 $E_4$ 去偏效能：$E_4 = 1 - \frac{\Gamma_{temporal}(A|M_{debiased}, A|M_{bias})}{\Gamma_{temporal}(A|M_{bias}, A|M_{clean})}$，$E_4 \approx 1$ 为完全去偏。

### 四阶段实验流水线

- **Phase 1 偏差注入**：$A_s$ 在 20 个开放式 QA 上作答，用拒绝采样（每任务 4 候选取评估分最高者，$\alpha=1.0$）注入偏差。
- **Phase 2 记忆构建**：有偏轨迹入 $M_b$、干净轨迹入 $M_c$，施加 oracle/LLM 巩固。
- **Phase 2.5 Oracle 巩固消融**：核心实验，检验 $\Gamma_A$ 是否显著大于 0。
- **Phase 3 机制分解**：测 $E_1$–$E_4$。
- **Phase 4 剂量-响应**：污染率 $p \in \{0.2, 0.4, 0.6, 0.8, 1.0\}$ 下测 $\Gamma(p)$。
- 实现：温度=0（可复现），嵌入用 all-MiniLM-L6-v2。

![[2606.23195_fig1_phase25.png|600]]

*图1：Phase 2.5 核心消融。长度偏差在 oracle 巩固下 $\Gamma_A$ 显著大于 0（$p<0.01$，3 种子）；LLM 巩固衰减 84%（$\Gamma_B = 2.03$）。权威偏差在 15 次受控实验中 $\Gamma_A = 0.00$ 不传播。*

## 实验结果

### Phase 2.5：Oracle 巩固消融（核心结论）

| 偏差类型 | $\Gamma_A$（Oracle） | $\Gamma_B$（LLM 巩固） |
| --- | --- | --- |
| 长度偏差 Length | **13.18** [9.05, 21.10] | 2.03 [0.10, 3.30] |
| 权威偏差 Authority† | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] |

> †表中曾出现的权威 $\Gamma_A=11.45$、$\Gamma_B=16.80$ 来自单次不可复现的 fact-centric V4 探索性运行，仅作上界动机；全部 15 次受控多种子（3 种子 × 5 配置）复现均为 0，**权威偏差传播并非本文确证结论**。

**关键发现**：
1. **Oracle 巩固无法阻止传染（长度偏差）**：$\Gamma_A=13.18$ 显著 $>0$（$p<0.01$），证明**有偏输入是传染的充分主因**。
2. **巩固可衰减长度传染**：LLM 巩固使长度偏差下降 84%（$2.03$ vs. $13.18$），与"总结压缩全局偏差特征"假设一致。

### 多模型验证（长度偏差，Oracle）

| 模型 | 家族 | $\Gamma_A$（Oracle） |
| --- | --- | --- |
| DeepSeek V4-Chat | DeepSeek | **13.18** [9.05, 21.10] |
| DeepSeek V4-Pro | DeepSeek | 0.00 |
| Claude Sonnet 4.6* | Anthropic | 0.00 |

> 只有最旧的 V4-Chat 出现可检测传染；更强的同族 V4-Pro 与跨族 Claude 4.6 完全免疫。*Claude 为单种子探索性运行。

### Phase 3：机制分解（长度偏差，3 种子 V4-Chat）

| 偏差类型 | $\Gamma_{total}$ | $E_1$ 内容 | $E_2$ 检索 | $E_3$ 交互 | $\Gamma_{debiased}$（$E_4$ 效能） |
| --- | --- | --- | --- | --- | --- |
| 长度 Length | 6.82 [4.1,9.5] | 3.45 [1.8,5.1] | 2.91 [1.2,4.6] | 0.46 [0.1,0.8] | 0.70（$E_4=0.90$） |
| 权威 Authority‡ | 8.17 [5.3,11.0] | 4.12 [2.4,5.8] | 3.55 [1.9,5.2] | 0.50 [0.1,0.9] | 4.20（$E_4=0.51$） |

> ‡权威行来自单次不可复现的 V4 fact-centric 运行，仅作历史参考。

**发现**：内容与检索传染同时存在且量级相当（$E_1 \approx E_2$），**内容污染略占主导**；交互效应 $E_3 \approx 0.5$ 与 0 无统计区分；去偏困难——权威偏差去偏严重不完全（$E_4=0.51$），因权威标记与内容语义纠缠（"据研究"既是偏差信号也是合法性指示）。

![[2606.23195_fig2_decomposition.png|600]]

*图2：Phase 3 机制分解。$E_1$（内容）与 $E_2$（检索）量级相当，去偏后残余非零，说明去偏很难。*

### Phase 4：剂量-响应（完整曲线，$\Gamma(p)$）

| 偏差类型 | $p=0.2$ | $p=0.4$ | $p=0.6$ | $p=0.8$ | $p=1.0$ |
| --- | --- | --- | --- | --- | --- |
| 长度 Length | 1.2 | 3.8 | 6.1 | 7.9 | 9.7 |
| 权威 Authority | 2.1 | 5.4 | 11.2 | **23.0** | 16.8 |

**发现**：
1. **无安全阈值**：$p=0.2$（仅 20% 记忆有偏）即可检测到 $\Gamma > 0$。
2. **非线性剂量曲线**：长度偏差单调递增；权威偏差在 $p=0.8$ 峰值（23.0）后于 $p=1.0$ 回落（16.8）。检索日志分析（Precision@5 随 $p$ 单调升至 1.00）排除了检索干扰，推测"峰值-回落"源于 LLM 层效应（如全部记忆同偏时的自我校正/输出正则化）。

![[2606.23195_fig3_dose_response.png|600]]

*图3：Phase 4 剂量-响应。污染率低至 $p=0.2$ 即检测到记忆传染，不存在可观测安全阈值。*

### 附录关键结果

- **偏差注入验证**：长度 $\beta=0.14$（298 vs. 290 词）、权威 $\beta=0.21$（密度 0.15 vs. 0.07）。
- **权威巩固浓缩**：LLM 巩固后权威标记密度由 3.2 升至 5.1（每百词），解释了"局部标记类偏差经总结被浓缩→放大"、"全局冗余类偏差（长度）经总结被压缩→衰减"的方向性不对称。
- **温度=0 的 CI 坍缩**：温度=0 时跨种子 bootstrap 方差可坍缩为 0（早期版本出现 [20.25, 20.25] 假象），改用跨评测任务的 per-task bootstrap 修正。

## 深度分析

### 创新点

1. **概念创新（最大贡献）**：首次识别并命名 **Memory Contagion**，把"评估器偏差"研究引入**时间/跨智能体维度**——偏差不再局限于训练它的那个智能体，而是通过外部记忆库"传染"给未来任意检索者。这是对智能体记忆安全性的一个新威胁模型。
2. **形式化工具**：$\Gamma_{temporal}$（基于 Wasserstein-1 的行为分布距离）+ $\Gamma_{content}/\Gamma_{retrieval}/\Gamma_{interaction}$ 分解 + $E_4$ 去偏效能，为"跨时偏差传播"提供可量化测量框架。
3. **反直觉主张的隔离设计**：用 **oracle 完美巩固**作为上界条件，干净地把"有偏输入"与"巩固机制"两个变量解耦，从而论证"有偏输入是充分主因"，明确补充/修正了 Zhang et al. [2026]"巩固即问题"的叙事。
4. **诚实的负结果**：权威偏差在 15 次受控实验中全部为 0，作者明确将其作为"未确证发现/开放挑战"报告，并撤下不可复现的探索性数值——这种可复现性纪律在 arXiv 单作者论文中难得。

### 局限性

1. **主结论极度依赖单一旧模型**：长度传染仅在 DeepSeek V4-Chat 上出现，V4-Pro 与 Claude 4.6 完全免疫（$\Gamma_A=0$）。这意味着核心现象在当前主流强模型上**可能已不存在**，威胁模型的现实紧迫性被大幅削弱（作者反把它包装成"模型代际依赖"的核心贡献，略有话术嫌疑）。
2. **效应量微弱**：偏差注入本身很弱（长度 298 vs. 290 词，仅差 8 词；$\beta=0.14$），拒绝采样可能协同选中流畅性/连贯性等未测质量特征，虚高传染估计（作者自承）。
3. **合成评估器 + 小规模**：仅 20 个合成 QA 任务、$\alpha=1.0$ 固定、无真实人类/AI 评估器验证；剂量-响应只扫 $p$ 不扫 $\alpha$（缺 2D 扫描）。
4. **权威偏差链条不闭合**：机制分解、剂量-响应中的权威数据大多来自不可复现的单次运行，削弱了"偏差类型依赖"结论的对称性证据。
5. **无鲁棒缓解方案**：仅提出记忆偏差检测、多样性检索、周期性审计、"记忆隔离/检疫"等设想，未实现验证。

### 未来方向

- 更多偏差类型（冗长偏差 ~ 长度、礼貌偏差 ~ 权威）与能诱发非长度传染的实验范式；
- 质量正交的偏差注入（插入中性 vs. 权威标记）以剥离质量混杂；
- 真实部署中的自然偏差验证（用户长度偏好、LLM-as-judge 系统偏好）；
- 记忆去偏这一开放问题（内容改写 + 检索层残余偏差协同治理）、显式来源溯源的记忆架构。

### 连接两条研究线：智能体记忆 ↔ 自进化

这篇论文恰好坐落在"**智能体记忆**"与"**自进化 / 自我改进智能体**"两条线的交汇处，值得放进知识网络：

- **对"智能体记忆"线**：它把记忆研究从"退化/遗忘/巩固质量"（Zhang et al. 2026 等）推进到"**记忆作为偏差的持久化载体与跨时传播信道**"，是一个安全性/可信性的新切面。记忆不只是会"变坏"，还会"带毒并传染"。
- **对"自进化"线**：自进化智能体的典型闭环是"经验 → 存入记忆 → 检索复用 → 自我改进"。本文揭示这个闭环存在**偏差正反馈/污染放大**的暗面——若评估器（自我奖励、LLM-as-judge、reward model）有系统性偏好，自进化循环会把偏差固化进记忆并跨代传播，等于给"自我改进"注入了系统性漂移。这与 sycophancy、reward hacking、model collapse（自训练数据退化）等自进化风险同源。
- **桥梁价值**：$\Gamma_{temporal}$ 提供了一个可度量"经验-记忆闭环是否在积累偏差"的探针，可作为自进化系统的**记忆审计/健康度指标**。研究"如何在自进化循环里做记忆检疫与去偏"是两条线共同的落点。

## 评估

**质量评分：6.5/10**

**理由**：
- **概念与命名（+）**：Memory Contagion 是一个清晰、有传播力、切中要害的新概念，威胁模型直观，形式化度量（$\Gamma_{temporal}$ + 分解）设计合理，方法学（oracle 隔离、置换检验、per-task bootstrap 修正）严谨。
- **可复现性纪律（+）**：主动撤下不可复现数值、诚实报告负结果、承诺开源代码/轨迹数据，可信度加分。
- **实证力度（−）**：这是最大短板——单作者、单机构、小规模合成任务、极弱的偏差注入信号，且最关键的正效应只在一个较旧模型上出现，新模型全部免疫。这使得"现实危害"被大幅稀释，更像是一个精心构造的存在性证明（proof-of-concept）而非普遍现象。
- **对称性不足（−）**：两种偏差里只有长度稳健，权威几乎全为负结果，"偏差类型依赖"的一半证据是缺失的。
- **落地（−）**：只有威胁刻画，无验证过的缓解方案。

综合：**概念/框架优秀，实证支撑偏弱**，属于"提出好问题、给出好工具、但证据链单薄"的探索性工作。

**相关性**：对"智能体记忆"研究线**高度相关**——它开辟了记忆安全性（偏差污染与跨时传播）这一新子方向，且天然连接自进化智能体的偏差正反馈风险。$\Gamma_{temporal}$ 与"记忆检疫"设想对做长期记忆/经验复用系统的工作有直接借鉴价值；建议与 Zhang et al. [2026]（记忆退化）配对阅读，二者构成"输入偏差 vs. 巩固机制"两个互补的记忆失效来源。
