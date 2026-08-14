---
date: "2026-07-29"
paper_id: "arXiv:2607.14408v1"
title: "Reward-Free Evolving Agents via Pairwise Validator"
authors: "Minghao Liu, Yu Wang, Jiayun Wang, Wei Wei"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 无奖励进化
  - 成对验证器
  - 写入治理
  - accept-reject-gate
  - Soft-Elo
  - Adaptive-Focus
  - GEPA
  - ADRS
  - ShinkaEvolve
quality_score: "7.8/10"
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# Reward-Free Evolving Agents via Pairwise Validator

## 核心信息

- **论文标题**：Reward-Free Evolving Agents via Pairwise Validator
- **方法名称**：Pairwise Validator Gate（两个 flavor：**Adaptive Focus** / **Soft Elo**）
- **作者**：Minghao Liu、Yu Wang、Jiayun Wang、Wei Wei（通讯 mh.liu.cs@gmail.com）
- **机构**：**Accenture**（埃森哲，单一机构；致谢称 internal funding）
- **arXiv 编号**：arXiv:2607.14408v1
- **发布时间**：2026-07-15（cs.AI，A PREPRINT，29 页）
- **链接**：[arXiv](https://arxiv.org/abs/2607.14408) | [PDF](https://arxiv.org/pdf/2607.14408)
- **代码**：论文未提供仓库链接（仅提到实现是 `accept_or_reject(parent, child)` 回调、`gepa_hook.py`）
- **一句话概括**：把自进化循环 accept/reject 门上的**标量 reward 换成一个冻结 LLM 的成对二元判决**（"child 比 parent 好吗"），以绕开构造可靠 per-step reward 所需的领域专家与标注；在 GEPA / ADRS / ShinkaEvolve 三个已发表引擎上验证，代价是 **1.7×–2.4× 的 LLM 调用量**。

> ✅ 本笔记基于 arXiv PDF 全文（29 页，正文 9 页 + 附录 A–I）逐节核对，非仅摘要推断。所有数字取自 Table 2–10、Figure 3–5。

## 摘要翻译

**英文原文：**
> A self-evolving agentic loop repeatedly proposes a tweaked version of an agent (its prompt template or program) and accepts or rejects the change based on a per-iteration quality signal. Designing that signal is often the costly part of the project: a reliable scalar reward requires domain expertise and labeled examples that are themselves as expensive to assemble as the agent's underlying task. We propose replacing the scalar at the accept/reject gate with a **pairwise validator**: a frozen LLM that, given the parent and child candidate, returns a binary verdict on which is better. Pairwise judgment is generally easier and more stable than absolute scoring, due to its contrastive nature, which mitigates the need for strict scale calibration. The validator also requires no training of its own. We integrate the validator into three published self-evolving engines (GEPA, ADRS, ShinkaEvolve) and report two flavors: **Adaptive Focus**, which retains the engine's existing val-set parent selection, and **Soft Elo**, which lets the validator's verdicts drive parent selection so that val-set rewards drop as well. Across multiple agents and two artifact substrates (prompt and code), our method matches or exceeds the full-reward baseline on the majority of settings we evaluate, and the pattern survives a cross-family validator swap. The pairwise gate is thus a drop-in replacement for per-step reward design at competitive task accuracy without the labeling cost.

**中文翻译：**
自进化智能体循环反复提出 agent（其 prompt 模板或程序）的一个改动版本，并依据**逐迭代的质量信号**接受或拒绝该改动。设计这个信号常常是整个项目最贵的一环：一个可靠的标量 reward 需要领域专家和带标注的样本，而这些样本的收集成本本身就与 agent 的底层任务相当。我们提出把 accept/reject 门上的标量替换为一个**成对验证器**：一个冻结的 LLM，给定 parent 与 child 候选，返回"哪个更好"的**二元判决**。成对判断通常比绝对打分更容易、更稳定——因为它的对比性质弱化了对严格量纲校准的需求；且该验证器**自身无需训练**。我们把验证器集成进三个已发表的自进化引擎（GEPA、ADRS、ShinkaEvolve），并给出两个 flavor：**Adaptive Focus** 保留引擎已有的基于验证集的 parent 选择；**Soft Elo** 让验证器的判决同时驱动 parent 选择，从而连验证集 reward 也一并去掉。跨多个 agent 与两种制品基底（prompt 与 code），我们的方法在**多数**设定上匹配或超过全奖励基线，且该模式在**跨模型族的验证器替换**下依然成立。因此成对门是 per-step reward 设计的一个 drop-in 替代，在有竞争力的任务精度下免除了标注成本。

**核心要点提炼：**
- **研究背景**：GEPA / ADRS / ShinkaEvolve / AlphaEvolve / AFlow 这一类"不重训基座、只改 harness"的自进化循环，**统一依赖一个标量 reward** 驱动逐迭代方向与变异选择。
- **研究动机**：作者点出一个**实践不对称性**——"收集少量好坏输出的例子很容易，但收集足够多干净样本以定义可靠的 per-step reward 很难"。对很多真实任务，标注一个样本比跑一次 agent 还贵。
- **核心方法**：用 RLAIF / LLM-as-judge 的既有结论（冻结 LLM 的成对判断与人类高一致）把 reward 从**门**上抽掉；两个 flavor 按"抽掉多少 reward"分级。
- **主要结果**：GEPA prompt 进化 20 行**全部** 20 行的 per-row best ≥ 全奖励基线；跨 Haiku 4.5 / Gemma-4 验证器替换仍成立（4/4 与 3/4）；code 基底 6/10 cell 胜出。
- **代价**：train-reward-free 家族 ~1.7× 基线调用量，Soft Elo / Plain Elo ~2.4×。

## 研究背景与动机

### 领域现状：所有已发表引擎都吃标量 reward

作者的 related work 把自进化框架归为一个共同循环——**propose → accept/reject → select**：

| 引擎 | 制品基底 | parent 选择机制 |
|------|---------|----------------|
| GEPA [1] | prompt | 反思式 LLM 变异 + 验证集上的 Pareto 选择 |
| ADRS [4] | code | 并行 program database，用**完整任务评估器**选 parent |
| ShinkaEvolve [15] | code | 反思式采样 + novelty pressure |
| AlphaEvolve [12] / OpenEvolve [19] | code | 同类循环，更大规模 |
| AFlow [27] | workflow graph | — |
| Darwin Gödel Machine [26] | 整个 agent 代码库 | — |

作者的判断很干脆：**"Every published variant requires a scalar reward to drive selection."**

### 与"成对判断 + 自进化"已有工作的界线（这段写得很诚实）

作者主动划清了五条最近的先例，说明它们都**没有**把成对判断放到 per-step 门上：

- **CodeFavor** [17]：从合成进化数据学 code preference model，但用在**进化循环之外**。
- **ExPairT-LLM** [25]：成对判决 code 候选，但在**静态 benchmark** 场景。
- **ScoreFlow** [22]：在 workflow 优化里用成对偏好，但作用于**任务表现**，不是 reward 替代。
- **MADE** [29]：也做 reward-free 进化，但走的是**另一种机制**（LLM judges 驱动进化）。
- **Feedback Descent** [16]：把 LLM 文本反馈当梯度式信号，**在循环外**。

> **"No prior system places a pairwise validator at the per-iteration accept/reject step as a replacement for the per-step task reward. That is the gap we address."** —— 这句话是本文全部新颖性的落点，而且是个**位置性**（where）而非机制性（how）的新颖性主张。

## 研究问题

**核心研究问题**：一个 few-shot 的 LLM 验证器，能否在自进化循环的 accept/reject 决策上**替代 per-step 任务 reward**？

## 方法概述

### 框架总览：按"抽掉多少 reward"分三档

![[fig1_framework_overview.png|900]]

> 图 1：框架总览。自进化循环为 **(1) Propose → (2) Accept/reject → (3) Select**，红星标出本文重新设计的两步。三列从左到右按"抽掉的 reward 递增"：**全奖励基线**在门上用 $\mathbb{1}\{r(c)>r(p)\}$、在选择上用验证集 reward 的 Pareto，train + val reward 都用；**Adaptive Focus（ours）**只换门（Validator + rubric），保留验证集 Pareto 选择，故只丢掉 train reward；**Soft Elo（ours）**门用纯 Validator、选择改为 Elo 评分的 softmax，train + val reward 全丢，成为真正 reward-free。底部箭头即"More reward dropped"这条轴。

### 符号与数据划分

候选制品 $f\in\mathcal{F}$（一个 prompt 或一段代码）。第 $t$ 轮引擎从候选池选出 parent $f_{t,p}$，变异器提出 child：

$$f_{t,c}\sim\mathcal{M}(\cdot\mid f_{t,p})$$

$\mathcal{M}$ 是引擎特有的（如 GEPA 的反思式 LLM 编辑），**全文固定不动**。每个引擎另带一个 per-step 任务 reward $r:\mathcal{F}\to\mathbb{R}$。

数据分三池：**验证池 $\mathcal{V}$（每 benchmark 仅 12–30 例）**、train 池 $\mathcal{T}$（喂变异器，门也从中抽 minibatch $\mathcal{T}_t$）、held-out test（只用于最终报告）。

> ⚠️ **$|\mathcal{V}|\in[12,30]$ 是刻意设置的低数据 regime**，作者明说"比典型自进化设置用的验证集小得多，因为标注更多样本很贵"。这个选择后面会直接决定它相对 GEPA 的优势来源（见"消融与机制"）。

**全奖励基线的门**：

$$a_t^{\text{full}}=\mathbb{1}\{r(f_{t,c})>r(f_{t,p})\}$$

### 验证器门（核心公式）

用一个训练无关的成对验证器 $V_\phi$ 替换 $r$：

$$a_t^{V_\phi}=\mathbb{1}\{V_\phi(f_{t,c},f_{t,p},\mathcal{E})=\texttt{better}\}$$

其中 $V_\phi$ 是**冻结 LLM**，**greedy 解码（$T=0$）**，返回 better / worse 二元判决；$\mathcal{E}$ 是配置相关的额外上下文，也是本文的**主要设计杠杆**。

**关键实现细节（三点，都很重要）**：
1. 每轮验证器对 minibatch $\mathcal{T}_t$ 中**每个样本各出一个判决**，$|\mathcal{T}_t|=3$。
2. **聚合规则**：门在 **child 赢得的判决数 ≥ parent 的判决数**时接受（原文 "accepts when the child wins at least as many verdicts as the parent"，多数投票）。→ **平局归 child**，这是一个结构性的 pro-admission 偏置，见局限性分析。
3. 门**复用** Levels 2–3 已产生的 parent/child 输出，不额外发 task-LM 调用，所以门的边际成本只是 $b$ 次 judge 调用。

$\mathcal{E}$ 的四种取法：**Direct**（$\mathcal{E}=\emptyset$）、**Few-shot (no rewards)** / **Few-shot (with rewards)**（附 $N=3$ 个来自 $\mathcal{V}$ 的示例，带或不带 reward 标签）、**Adaptive Focus**（自调整 rubric）。

### Adaptive Focus（只 train-reward-free）

把 $\mathcal{E}$ 做成一份**周期性刷新的 rubric**，这是该配置唯一改动的东西；parent 选择仍走引擎默认的验证集 reward 规则。三档 rubric 逐级变宽：

1. **Accuracy**：哪个回答的最终答案更好。
2. **Soundness**：哪个回答在给出更好答案的同时有清晰推理链。
3. **Holistic**：哪个整体更强——正确性、推理、完整性、清晰度、格式一起权衡。

**刷新机制**：每 **10 轮**由一次 meta-LLM 调用刷新 active rubric。meta-LLM 看到最近 10 轮的门决策 + 少量近期 (parent, child) 输出片段，输出下一窗口用哪档 rubric。初始化为 Accuracy，**无固定 schedule**；作者观察到 rubric 倾向于随运行**逐渐漂向 Holistic**。

> 评：这是本文最"轻"的创新——本质是 rubric 的三选一 + 周期性 meta 调用。但它在 20 行里拿到不少 per-row best，说明**门看什么（rubric focus）比门怎么算更重要**。

### Soft Elo（完全 reward-free）

门用 $\mathcal{E}=\emptyset$，并把引擎默认的 parent 选择换成 Elo 评分系统。Elo 更新由**同一个 train minibatch $\mathcal{T}_t$** 上的验证器判决驱动，**不用任何验证集 reward**。

![[fig4_soft_elo_pipeline.png|900]]

> 图 4：Soft Elo / Plain Elo 的对局结构与更新规则。**左**：每轮 child 打 $(1+E)=4$ 场成对对局——对 parent 一场，加 $E=3$ 个随机抽取的 archive 成员；每条边跑 $b=|\mathcal{T}_t|=3$ 次 greedy 验证器调用，故**每轮 12 次验证器调用**。**右**：每个判决触发一次 Elo 更新；**Plain Elo** 用 $k=64$、$c_t\equiv1$（均匀步长，更"反应过度"）；**Soft Elo** 用 $k=32$ 并按 agent 的 token 置信度 $c_t$ 缩放（低置信判决少动评分）。图中给出算例：$k=64,c_t=1,R_C=1500,R_{par}=1520$，child 赢 2/3 → $S=0.667$、$E[S]=0.471$、$\Delta R_C=+12.5$。所有对局结束后按 $\text{softmax}(R_i/200)$ 抽下一个 parent。**注**：$k$ 是每判决的评分点步长，不是调用量乘子——两个变体都发 12 次调用。

每个候选带评分 $R$，初始化 **1600**。child 的期望得分与更新：

$$\hat S_c=\frac{1}{1+10^{(R_o-R_c)/400}},\qquad R_c\leftarrow R_c+k\,c_t\big(S(x)-\hat S_c\big)$$

其中 $S(x)\in\{0,\tfrac12,1\}$（对手更好 / 平 / child 更好），$k=32$ 是基础步长，而 $c_t\in[0,1]$ 是**逐轮置信权重**：

$$c_t=\frac{1}{|y|}\sum_{i=1}^{|y|}p(y_i\mid y_{<i},x)$$

即 **agent 上一轮响应的平均 per-token 概率**（滞后一轮），同一轮内所有判决共享这个标量。$R_o$ 对称更新，$4|\mathcal{T}_t|$ 次更新后 child 以当前评分入池。

> 🔴 **这是全文对本课题最关键的一句技术事实**：$c_t$ 需要 **per-token 概率**。作者明确写道——"When the agent does not expose per-token probabilities — so $c_t$ cannot be computed — we fall back to **Plain Elo**"（$c_t=1$、$k=64$ 以部分补偿缺失的置信加权）。也就是说，**Soft Elo 本身继承了与 Skill-Pro PPO Gate 相同的 logprob 依赖**，闭源 API 上只能退到 Plain Elo。详见"与相关论文对比"。

### 引擎集成（可移植性的实证）

门实现为**一个 `accept_or_reject(parent, child)` 回调**，落在 child 生成后、任何 task-side 打分完成后、但在引擎把 child 提交进种群**之前**；作者称"每个引擎只需几行、且完全可逆"：

- **GEPA**：在 subsample 接受检查之后、完整验证评估之前。
- **ADRS**：在候选被加入 program database 之前。
- **ShinkaEvolve**：在并行 sampler 的等价接受点。

所有引擎超参（种群大小、变异算子、采样温度）保持各自默认，**只动 accept/reject 规则**（以及 Soft Elo 的 parent 选择规则）。

> 评：这个"一个回调 + 三处落点"的设计是本文**最有工程价值的部分**，也是"可移植门控组件"这个定位真正成立的地方。

## 关键创新

1. **把成对判断放到 per-step 门上**——不是新机制，而是**新位置**。前人（CodeFavor / ExPairT / ScoreFlow / Feedback Descent）都把成对信号用在循环外或静态评测里。
2. **按"抽掉多少 reward"分级的两个 flavor**——Adaptive Focus（丢 train reward）与 Soft Elo（丢 train + val reward）构成一条可选的降级阶梯，工程上可按"手里还剩多少标注"选档。
3. **rubric 的周期性自调整**——门的注意力维度本身也是被进化的对象（Accuracy → Soundness → Holistic），且经验上自发漂向 Holistic。
4. **验证器判决驱动的 Elo parent 选择**——用 $(1+E)$ 场对局让评分在没有 held-out reward 锚定的情况下仍保持信息量。

## 实验结果

### 实验设置

- **10 个任务 / 三族**：检索与指令遵循——HotpotQA、HoVer、IFBench、PUPA（均用 **GEPA**）；数学——AIME（15 题）、LiveBench-Math（30 题）（GEPA）；代码进化——circle_packing、signal_processing、txn_scheduling（**ADRS**）+ julia_prime_counting（**ShinkaEvolve**）。
- **5 个 agent 配置**：Qwen3-8B、Qwen3-8B (thinking)、Qwen3-32B、Gemma-4、gpt-oss-20b。
- **预算**：HotpotQA 350 iter / HoVer 375 / IFBench 200 / PUPA 125 / 数学 100；ADRS 500、ShinkaEvolve 400。
- **算力**：单节点 8×H100 80GB + vLLM 托管开源模型；Claude Haiku 4.5 走 Anthropic API（仅用于两组验证器替换实验）。
- **报告协议**：prompt/数学基底报告**最佳验证 checkpoint 上的 test 分**；code 基底报告**最终轮 test 分**（两种基底口径不同，作者标注了）。

### 主结果 1：GEPA prompt 进化（Table 2，20 行）

关键读法：**"per-row best across the validator slate 在全部 20 行都 ≥ 全奖励 GEPA"**。注意这是**跨 6 个变体取最大**后的比较，不是单一方法逐行取胜。

| Model | Task | Full-reward GEPA | Direct | FS(no rw) | FS(with rw) | **Adaptive Focus** | Plain Elo | **Soft Elo** |
|---|---|---|---|---|---|---|---|---|
| Qwen3-8B | HotpotQA | 77.0 | 77.2 | 73.5 | 75.5 | **78.5** | 64.3 | 59.3 |
| | IFBench | 78.3 | 83.9 | 78.9 | 86.7 | **88.9** | 85.6 | 86.1 |
| | HoVer | 50.0 | 50.0 | 52.0 | 54.0 | 52.0 | 58.0 | **60.0** |
| | PUPA | 62.1 | 60.6 | 60.9 | 57.0 | **63.6** | 58.7 | 58.7 |
| Qwen3-8B (think) | HotpotQA | 77.4 | 78.3 | 80.6 | **82.1** | 79.2 | 81.0 | 75.0 |
| | IFBench | 82.8 | 86.7 | 79.4 | **92.2** | 89.2 | 88.3 | 82.2 |
| | HoVer | 52.0 | 51.0 | 51.5 | 52.0 | **64.0** | 52.0 | 58.0 |
| | PUPA | 79.2 | 78.2 | 77.4 | **80.2** | 66.0 | 61.4 | 64.6 |
| Qwen3-32B | HotpotQA | 84.4 | 88.7 | 87.3 | **91.3** | 88.0 | 83.1 | 87.8 |
| | IFBench | 75.6 | 82.8 | 82.2 | 83.3 | **87.2** | 83.9 | 80.6 |
| | HoVer | 58.0 | 52.0 | 52.0 | 56.0 | **60.0** | 56.0 | 58.0 |
| | PUPA | 66.8 | 67.6 | 65.2 | 68.8 | 68.5 | **76.0** | 67.8 |
| Gemma-4 | HotpotQA | 75.7 | **79.0** | 71.9 | 75.5 | 78.9 | 78.4 | 73.7 |
| | IFBench | 88.9 | 84.3 | 73.9 | 85.6 | 91.7 | 89.4 | **93.9** |
| | HoVer | 48.0 | 52.0 | 46.0 | **58.0** | 56.2 | 56.0 | **58.0** |
| | PUPA | 71.8 | 69.2 | 71.9 | 72.2 | 73.1 | **75.4** | 72.2 |
| gpt-oss-20b | HotpotQA | 86.9 | 80.3 | 88.9 | 84.4 | 80.1 | 86.9 | **89.1** |
| | IFBench | 86.7 | 87.2 | 83.9 | **91.7** | **91.7** | 81.7 | 87.2 |
| | HoVer | 64.0 | 56.0 | 60.0 | **68.0** | 62.0 | 58.0 | 58.0 |
| | PUPA | 58.8 | 62.7 | 63.2 | **72.3** | 68.8 | 65.1 | 66.4 |

**三个最亮的 cell**：Soft Elo 在 HoVer (Qwen3-8B) **+10.0**；Adaptive Focus 在 IFBench (Qwen3-32B) **+11.6**；Few-shot (with rewards) 在 PUPA (gpt-oss-20b) **+13.5**。

> 🔴 **最重要的一处诚实数据（作者未强调，但表里很显眼）**：**Few-shot (with rewards) 是最强的单一消融，独占 20 行中 8 行的 per-row best**——多于两个 flagship 方法中任何一个。而这个变体**恰恰是要用 reward 标签的**（把带 reward 标签的示例喂给验证器）。也就是说，本文自己的表格显示"**有一点 reward 标签仍然更好**"。作者对此的表述是"a competitive alternative to the per-task rubric rotation when a small set of reward labels is available"——这是一个被轻描淡写的重要发现。

> ⚠️ **Soft Elo 的两个灾难 cell**：HotpotQA (Qwen3-8B) **59.3 vs 77.0（−17.7）**、Qwen3-8B (thinking) PUPA **64.6 vs 79.2（−14.6）**。完全 reward-free 档位的方差明显大于只丢 train reward 的档位。这两个 cell 在"per-row best"的口径下被完全掩盖了。

### 主结果 2：数学（Table 3，作者自称仅为 robustness check）

| Model | Task | Full-reward | Direct | FS(no rw) | FS(with rw) | Adaptive Focus | Plain Elo | Soft Elo |
|---|---|---|---|---|---|---|---|---|
| Qwen3-8B (think) | AIME | 40.0 | 53.3 | 53.3 | **60.0** | **60.0** | **60.0** | 46.7 |
| | LB-Math | **33.3** | **33.3** | 26.7 | 26.7 | **33.3** | 26.7 | 23.3 |
| Gemma-4 | AIME | 26.7 | **33.3** | 26.7 | **33.3** | **33.3** | 26.7 | 26.7 |
| | LB-Math | 33.3 | 30.0 | 30.0 | 33.3 | 30.0 | 33.3 | **36.7** |

AIME 只有 15 题、LB-Math 30 题，**一题 = 6.7% / 3.3%**。所谓 "+20.0" 实际是**多做对 3 道题**。Qwen3-8B / Qwen3-32B / gpt-oss-20b 因分数触底被排除。作者自己给了 small-$N$ caveat，这一表基本不承载结论。

### 主结果 3：跨族验证器替换（Table 4）——最有说服力的一组

agent 固定 Qwen3-8B，把 $V_\phi$ 换成 **Claude Haiku 4.5** 或 **Gemma-4**，以排除"自评artifact"（同一模型既提案又评判）：

- **Haiku 4.5 验证器**：4/4 任务的 per-row best ≥ 基线。Adaptive Focus HotpotQA +3.5；FS(with rw) IFBench +8.9、HoVer +7.1；FS(no rw) PUPA +7.0。
- **Gemma-4 验证器**：**3/4**。Direct HotpotQA +1.2；Soft Elo IFBench +10.0；FS(no rw) HoVer +10.0；**PUPA 未达标 −2.0**（最好变体 60.1 vs 基线 62.1）。

> 这是本文我最认可的实验：跨两个**外族**验证器仍然成立，说明增益不是自配对幻觉。**Gemma-4 PUPA 的失手被作者主动surface并写进 limitations**（归因为"验证器自身在该任务类型上能力不足"），态度诚实。

> ⚠️ 但注意 Soft Elo 在 Haiku 验证器下 HotpotQA 跌到 **59.1**（基线 77.0），与自配对时的 59.3 几乎一样差——**Soft Elo 在 HotpotQA 上的崩塌是稳定复现的，不是噪声**。

### 主结果 4：代码基底（Table 5）——这里出现了对本课题最关键的反转

ADRS / ShinkaEvolve **不维护 held-out 验证池**，parent 选择直接由**完整任务评估器**驱动——而那恰恰是 $V_\phi$ 本想替换掉的昂贵对象。所以这里的消融轴不是 $\mathcal{E}$，而是**"parent 选择还得保留多少 reward 信号"**：

| Engine | Task | Validator | Full-reward | Pointwise | Direct (ours) | Direct + easy rw | **Direct + full rw** |
|---|---|---|---|---|---|---|---|
| ADRS | circle_packing | Qwen3-8B | 1.92 | 1.87 | 1.94 | 2.00 | **2.25** |
| | circle_packing | Haiku 4.5 | 2.05 | 1.84 | 1.92 | 2.16 | **2.25** |
| | signal_processing | Qwen3-8B | **0.62** | 0.61 | 0.61 | 0.61 | 0.61 |
| | signal_processing | Haiku 4.5 | **0.63** | 0.59 | 0.62 | **0.63** | **0.63** |
| | txn_scheduling | Qwen3-8B | **3937.0** | 3322.3 | 3663.0 | 3597.1 | 3921.6 |
| | txn_scheduling | Haiku 4.5 | **3787.9** | 3174.6 | 3257.3 | 3289.5 | 3636.4 |
| Shinka | circle_packing | Qwen3-8B | 1.79 | 1.12 | 1.88 | 2.23 | **2.26** |
| | circle_packing | Haiku 4.5 | 1.91 | 1.39 | 1.87 | 1.90 | **2.26** |
| | julia_prime_counting | Qwen3-8B | 99.70 | 99.72 | 99.75 | 99.74 | **99.78** |
| | julia_prime_counting | Haiku 4.5 | 99.73 | 99.76 | 99.75 | **99.77** | 99.75 |

**四个变体**：*Pointwise* = 单候选绝对打分（LLM-as-judge 模式，**非成对**，作为对照）；*Direct* = 纯成对门 + **完全不用 reward**；*Direct + easy reward* = parent 选择用廉价代理 harness；*Direct + full reward* = parent 选择用引擎完整评估器 + 成对门。

> 🔴 **本文最重要的一个结构性事实**：**扛起跨基底结论的是 "Direct + full reward"（10 cell 中赢 5 个）**，即**保留了完整 reward 评估器、只把成对门加在上面**的那个变体。纯 reward-free 的 "Direct" 一个 cell 也没赢。作者自己的结论句是：*"That Direct + full reward carries most wins suggests the pairwise gate, not the parent-selection swap, is the load-bearing change in this regime."*
>
> 换个说法：**在代码基底上，本文并没有证明"可以不要 reward"，而是证明了"在已有 reward 之上再加一道成对门有增益"**。这与标题的 "Reward-Free" 存在实质张力。

**Pointwise 全线最差**（ShinkaEvolve circle_packing 掉到 1.12 / 1.39），这是对"成对 > 绝对打分"这一核心假设的**唯一直接内部对照**，且支持了论点。

### 成本代价（Appendix H，Figure 5）

per-cell 总 LLM 调用量的解析式：

$$\text{Full-reward}=I+2bI+Ma,\qquad \text{Validator-gated}=I+2bI+Ma+d\cdot b\cdot(1+E)$$

其中 $I$ = 迭代数、$b=|\mathcal{T}_t|=3$、$M=|\mathcal{V}|$、$a$ = 接受数、$d$ = 门调用数、$E$ = Elo archive 对局数（Elo 档 3，其余 0）。

6 任务中位数：

| Condition | LLM 调用 / cell | 相对基线 |
|---|---|---|
| Full-reward baseline | 2,397 | 1.0× |
| Adaptive Focus | 3,947 | ~1.65× |
| Direct | 3,995 | ~1.67× |
| Few-shot (no rw / with rw) | 4,040 | ~1.69× |
| Plain Elo | 5,802 | ~2.42× |
| **Soft Elo** | **5,832** | **~2.43×** |

> 作者的缓和说明是合理的：门 prompt 短、可 prefix-cache、只产生**单个 verdict token**，所以 wall-clock 与 token 花费的比值比调用量比值**平坦得多**。但这句话没有给出实测数字，属于未量化的辩护。

## 消融与机制分析

### 泛化优势的真正来源：低数据 regime，而非成对判断本身

作者的核心机制主张是：本文变体在**验证集早期饱和**的 cell 上展现出**更小的 validation-to-test gap**。三个 cell 为证：HoVer (Gemma-4) Soft Elo **+10.0**；AIME (Qwen3-8B thinking) Adaptive Focus / Plain Elo **+20.0**（3 题）；IFBench (Qwen3-8B) Adaptive Focus **+10.6**。

![[fig2_qa_trajectories.png|900]]

> 图 2：validation-to-test gap 最明显的三个 cell 的 GEPA 逐迭代轨迹（HoVer/Gemma-4、AIME/Qwen3-8B-thinking、IFBench/Qwen3-8B）。实线为 running validation-best 轨迹，右边缘 marker 为各变体最佳 test 分。可以看到**全奖励 GEPA（红）的验证轨迹爬到面板顶部，但其 test marker 却明显偏低**——这就是过拟合小验证池的直接图像证据。

**作者自己给出的归因（关键的自我限定）**：*"We read this as a property of our deliberate low-data regime ($|\mathcal{V}|\in[12,30]$) rather than a flaw in GEPA itself"*——验证池小 → 验证 reward 是 test 表现的噪声代理 → 任何在 $\mathcal{V}$ 上选择的引擎都会被拉向"任何能推动这个池子的东西"。而成对门**在决策时不依赖 $\mathcal{V}$**，故对此 regime 不敏感。

> 🔴 **这个归因削弱了论文的普适性主张**：优势很大程度来自"**基线被刻意放在一个小验证池上过拟合**"，而不是"成对判断携带了标量 reward 不具备的泛化信号"。后者作者只写成 conjecture（*"conjecture that pairwise comparison carries generalization signal that scalar validation or training rewards do not"*）。若把 $|\mathcal{V}|$ 放大到常规规模，这个优势是否存在，论文**没有做**这个实验——这是我认为最该补的一个消融。

### Soft Elo 的 $k$ 扫描（Appendix A）：没有单调趋势

$k\in\{16,32,64,128\}$ × 6 任务 × 3 seed。作者的结论很坦白：**看不到清晰的单调趋势**，且"**同一任务内跨 $k$ 的差异通常小于同一 $k$ 下跨 seed 的差异**"。正文的 $k=32$ 是默认值而非调优最优。

> ⚠️ 这句话的另一面是：**seed 方差 > 超参效应**。例如 HotpotQA $k=16$ 三个 seed 是 57.9 / **74.4** / 59.4——极差 16.5 个点。而正文 Table 2 全部是**单点数字、无标准差、无多 seed**。这意味着 Table 2 里 3–5 个点的胜负差**很可能落在 seed 噪声内**。这是本文实验最严重的方法学缺陷。

### Few-shot 示例数扫描（Appendix B）：同样无单调趋势

$N\in\{1,3,5,8\}$ × 3 agent × 4 任务。per-row winner 分散在四个 $N$ 上，HoVer / PUPA 最吵（如 Gemma-4 HoVer：$N{=}1$ 时 34.0，$N{=}3$ 时 60.0）。作者只声称"headline 结果不依赖特定 $N$"，没有推荐值。

### Prompt 迁移（Appendix G，Table 9/10）——一个漂亮的副产物

- **跨 agent 迁移基本保住**：Qwen3-8B 上进化的 prompt 迁到 Qwen3-8B(thinking) / Gemma-4 / gpt-oss-20b，三个 cell 直接**超过目标 agent 自己的全奖励基线**：HotpotQA→Q3-8B(think) **+2.5**、HoVer→Gemma-4 **+14.0**、PUPA→gpt-oss-20b **+25.0**（83.8 vs 58.8）。
- **跨任务迁移彻底失败（这是好事）**：HotpotQA 的 prompt 在 HoVer 上只有 **10.0**，PUPA 的 prompt 在 HoVer 上 **0.0**。说明循环学到的是**任务特定结构**而非泛泛好话。
- **唯一例外 IFBench**：多个非 IFBench prompt 也能通过，作者归因为 IFBench 的程序化约束检查过于宽松——**这是评估器的性质，不是迁移的性质**。

> 结论一句话：**validator-gated 进化产出的是"任务专用、模型可移植"的 prompt**。这个结论对 L1（prompt 层）的可迁移性讨论直接有用。

### 单轮解剖（Appendix E，Figure 3）：门在哪里省钱

五级结构：L1 反思变异（1 次 LLM 调用）→ L2 parent subsample 评估（$b$ 次 task-LM）→ L3 child subsample 评估（$b$ 次）→ **L4 验证器门（$b$ 次 validator）** → L5 完整验证池评估（$M$ 次 task-LM）。

**两条 no 分支都直接跳到下一轮**：subsample 未改善则跳过整轮；门拒绝则**跳过 L5 的完整验证池评估**。这解释了为什么门的净成本增幅（1.7×）远小于"多一层判断"的直觉——它同时**挡掉了最贵的 L5**。

## 局限性分析

### 作者承认的四个 regime（写得很清楚）

1. **饱和（saturation）**：基线已接近 agent 天花板，门无空间可利用（signal_processing 全 slate 在基线 0.01 内）。
2. **小 $N$ 测试集**：单题即移动分数，per-cell delta 读作噪声（AIME 15 题 / LB-Math 30 题）。
3. **agent 能力缺口**：agent 根本不具备该任务能力时，门无法凭空变出能力（数学行整体触底）。
4. **验证器能力不匹配**：验证器自身在该任务类型上吃力时判决不可靠（**Gemma-4 PUPA** 是唯一被点名的失手 cell）。

作者结论句给了一个恰当的自我定位：*"a few-shot pairwise validator does not replace a per-step reward universally, but on cells where the per-step reward is the costly object, the substitution holds up."*

### 局限 5（本人补充）：**完全没有讨论 judge bias / false-pass**

我在全文（含附录）grep 了 bias、false-pass、position bias、self-preference、order effect、symmetry 等关键词——**除了"成对判断比绝对打分更稳定"这一句援引 RLHF [6] 的定性论断外，没有任何一处分析验证器判决的系统性偏置**。具体缺失：

- **没有位置偏置（position bias）检查**。$V_\phi(f_{t,c},f_{t,p},\mathcal{E})$ 的调用签名里 child 在前、parent 在后，**顺序固定**。LLM-as-judge 的位置偏置是被反复证实的现象，而作者**没有做左右交换的对称性检验**，也没有把 $(c,p)$ 与 $(p,c)$ 两次调用取一致性。
- **没有测 false-pass 率**。门的错误分为两类：把变差的 child 放进来（false pass）与把变好的 child 挡在外面（false reject）。这两类的代价完全不对称，论文**一次都没有分开度量过**。
- **平局归 child 是结构性的 pro-admission 偏置**。规则是"child 赢得的判决数 **≥** parent 的"就接受。在 $b=3$、判决集 $S(x)\in\{0,\frac12,1\}$ 下，这意味着**所有平局都放行**。这个选择在论文里没有任何论证或消融。
- **$c_t$ 是 agent 的自信度，不是 validator 的自信度**。Soft Elo 用 agent 上一轮响应的平均 token 概率给**验证器的判决**加权——这两者在概念上是错位的：agent 说得越流利，validator 的判决就被赋予越大权重。而"流利但结论翻转"恰恰是 [[20_Research/Papers/自进化智能体/The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|Blind Curator]] 点名的典型 false-pass 失败类。**这个加权方向可能恰好放大了最危险的那类错误。**

### 局限 6（本人补充）：无多 seed / 无置信区间的主表

正文 Table 2–5 全是单点数字。而附录 A 的 $k$ 扫描自己证明了**跨 seed 方差大于跨超参差异**（HotpotQA 同一 $k$ 下 seed 极差 16.5 点）。因此 Table 2 中大量 2–5 点的"胜出"缺乏统计支撑。对比 [[20_Research/Papers/自进化智能体/Self-Evolving_Agents_with_Anytime-Valid_Certificates|SEA]] 的 anytime-valid 证书与错误预算记账，本文在统计纪律上差了一个量级。

### 局限 7（本人补充）："per-row best" 口径高估了方法

Table 2 的"20/20 行达标"是**跨 6 个变体取最大值**后与单一基线比。若固定一个方法逐行比：Adaptive Focus 与 Soft Elo 各有多行低于基线（Soft Elo 最差 −17.7）。**部署时你必须先选定一个变体，而这个选择本身需要验证集——也就是需要 reward 标签**。这是一个隐含的循环依赖，论文未讨论。

### 局限 8（本人补充）：标题的 "Reward-Free" 强于内容

- prompt 基底上，**最强的单一变体是 Few-shot (with rewards)（8/20 行最佳），它需要 reward 标签**。
- code 基底上，**扛起结论的是 Direct + full reward，它保留了完整评估器**。
- 真正 fully reward-free 的档位（Direct / Soft Elo）在 code 基底 0/10 胜出，在 prompt 基底方差最大。

> 综合起来，本文更准确的标题应是"**成对门可以显著减少对 per-step reward 的依赖**"，而非"reward-free"。

## 与相关论文对比

### 与 [[20_Research/Papers/自进化智能体/Skill-Pro_Learning_Reusable_Skills_via_Non-Parametric_PPO|Skill-Pro]] 的 PPO Gate：它是那个"闭源可用的替代品"吗？

这是我读这篇的**首要动机**：Skill-Pro 的 PPO Gate 是目前最强的准入闸门（消融显示去掉它复用率 −76.0%），但它需要 token 级 logprob 计算
$$\rho_t(\omega')=\frac{\pi_{\text{LLM}}(a_t\mid s_t,\omega')}{\pi_{\text{LLM}}(a_t\mid s_t,\omega)}$$
因而**在闭源 API 上不可用**。本文是否补上了这个洞？

| 维度 | Skill-Pro PPO Gate | Pairwise Validator（本文） |
|---|---|---|
| 判据 | clipped surrogate $J(\omega')$，**数值** | 冻结 LLM 的**二元判决**多数投票 |
| 是否需 logprob | **需要**（$\rho_t$） | **门本身不需要**；但 **Soft Elo 的 $c_t$ 需要** |
| 评估方式 | **离线反事实**——不执行新候选，只算两次似然 | **在线**——必须真实跑出 child 的输出才能比较 |
| 需要新 rollout | **不需要** | **需要**（L2/L3 各 $b$ 次 task-LM 调用） |
| 数学保证 | 有信任域语义（$J\le0$ 全拒） | 无；纯经验判决 |
| 拒绝准则 | $J\le 0$ 拒绝 | child 判决数 < parent 判决数才拒绝（**平局放行**） |
| 变异面 | L2（skill/context） | L1（prompt）+ L4（harness code） |
| 成本 | 两次前向 | $b$ 次 judge 调用（Elo 档 $(1+E)b=12$ 次） |

**我的判断：它是一个可部署的准入门，但不是 PPO Gate 的功能替代品。理由有三，按重要性排序：**

1. **最本质的差异是"反事实"能力的丢失**。PPO Gate 的精妙之处在于**不需要执行新候选**——用同一个冻结 LLM 对历史轨迹算两次动作似然，就能离线预判"换掉这条 skill 会怎样"。而成对验证器**必须先真实跑出 child 的输出**（Figure 3 的 Level 3，$b$ 次 task-LM 调用）才有东西可比。这不是实现细节，而是**范式差异**：前者是 off-policy 反事实评估，后者是 on-policy 实测比较。**"离线反事实"这个能力在本文里根本不存在。**
2. **Soft Elo 并未摆脱 logprob 依赖**。作者明确写了 $c_t$ 是 agent 响应的平均 per-token 概率，并给出 fallback：*"When the agent does not expose per-token probabilities... we fall back to Plain Elo"*。所以在闭源 API 上，你能用的是 **Plain Elo（$c_t\equiv1$, $k=64$）**，不是 Soft Elo。**Soft Elo 与 PPO Gate 共享同一个部署限制**——这是我原先假设里最容易搞错的一点。
3. **门的粒度与对象不同**。PPO Gate 治理的是**技能池的写入**（该不该把这条 skill 存进程序性记忆），带一个"$J\le0$ 全拒"的保守缺省。本文的门治理的是**进化轨迹上的一步是否被接受**，缺省是"平局放行"。前者默认拒绝、后者默认接受——**在写入治理的语义上，两者的保守性正好相反**。

**它真正补上的那个洞**：如果只要一个**不需要 logprob、不需要标注、几行代码可插入任意引擎**的 accept/reject 门，那么 **Direct / Adaptive Focus 档确实可用，且在闭源 API 上完全可行**（本文用 Claude Haiku 4.5 做验证器就是活证据）。这在 L1/L4 变异面上是实用的。但它换不来 PPO Gate 的离线反事实与信任域语义。

> **给 L1–L5 阶梯的定位建议**：不要把本文写成"PPO Gate 的闭源版"。更准确的叙事是——**PPO Gate 与 Pairwise Validator 是准入治理的两个不同象限**：前者"离线反事实 + 数值信任域 + 默认拒绝 + 要 logprob"，后者"在线实测 + 二元判决 + 默认接受 + 只要 API"。这个对立本身就是"写入治理 > 生成"这条论点的好材料：**同一个门，保守性缺省的方向不同，行为差异是结构性的**。

### 与 [[20_Research/Papers/自进化智能体/The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|Blind Curator]]：它继承了 false-pass 风险吗？

**答案：是，而且论文完全没有讨论。这是我读出的最大的开放风险。**

Blind Curator 的结论是：把 LLM judge 建模为真结果 $y\in\{0,1\}$ 上的二元通道，$\rho_{F\to P}=\Pr[\tilde y=1\mid y=0]$（隐藏失败）。**对称噪声只是优雅衰减**（统计量向 $1/2$ 压缩，$\kappa=1-2\rho$，符号保留），但 **false-pass 偏置是位移**，一旦 $\rho_{F\to P}$ 越过尖锐阈值 $\pi_\tau=(1-\tau)/2$，**任何样本量下都不再有技能被退役**——是**悬崖，不是斜坡**。

本文的处境与该前提高度重合：

| Blind Curator 的危险条件 | 本文是否满足 |
|---|---|
| 治理决策由 LLM judge 驱动 | ✅ 门完全是 $V_\phi$ 的判决 |
| 无参考答案 / 必须用 LLM judge | ✅ 四个 NLP 任务中 PUPA（PII 脱敏）、IFBench 部分维度天然无干净参考；Holistic rubric 更是显式引入"完整性/清晰度/格式"等无参考维度 |
| 错误不对称（false-pass ≠ false-reject） | ✅ 且本文**从未分开度量** |
| 存在依赖"看见失败"的治理组件 | ⚠️ **部分** |

**关键的机制差异（这决定了风险不是简单照搬）**：Blind Curator 的悬崖发生在**退休（retirement）**机制上——curator 需要"看见失败"才能退役坏技能。而本文的循环**没有退休机制**：候选只被接受或拒绝，接受后进池，**池里没有淘汰**。所以 Blind Curator 那个精确的 $(1-\tau)/2$ 阈值定理**不能直接套用**。

**但风险以另一条通道进入，而且可能更直接**：

1. **门本身就是一个 false-pass 表面**。false pass 在这里的含义是"把实际变差的 child 判为 better 并放行"。这直接污染候选池，且 **child 一旦入池就永久留存**（无退休机制），污染是**单调累积**的。Blind Curator 的洞察"有偏 judge 不只是加噪声，而是静默关掉治理"在这里的对应形式是：**有偏验证器不只是让进化变慢，而是让候选池单向漂移**。
2. **平局归 child 的规则把偏置写进了缺省**。$b=3$、$S(x)\in\{0,\frac12,1\}$、"child 赢 ≥ parent 才接受"——这在结构上就是一个偏向放行的门。等价于人为抬高了 $\rho_{F\to P}$。
3. **$c_t$ 的加权方向可疑（重复但值得强调）**。用 **agent 的** token 自信度给 **validator 的** 判决加权，意味着 agent 越流利、判决权重越大。Blind Curator 明确把"流利但结论翻转（fluent but flipped conclusions）"列为典型 false-pass 类。**Soft Elo 的置信加权恰好在这类样本上给出最大权重。**
4. **Soft Elo 把偏置从门放大到选择**。门的 false pass 只影响一个候选；而 Elo 评分驱动 parent 的 softmax 采样，偏置会**沿着进化轨迹复利**。这或许正是 Soft Elo 在 HotpotQA 上稳定崩塌到 59.3 / 59.1（两个不同验证器下都一样）的机制性解释——**论文把这两个 cell 报了出来但没有做任何归因**。

**本文有什么部分性缓解？**——有两个，但都不够：

- **跨族验证器替换（Table 4）** 是最接近偏置检查的实验：它证明增益不是自配对幻觉。但**"两个验证器都能涨"不等于"两个验证器都没有 false-pass 偏置"**——如果两者共享同类偏置（LLM judge 的偏置在模型族间高度相关是已知现象），这个检查是通不过 Blind Curator 那套审计的。
- **成对格式本身**确实比绝对打分更抗量纲漂移（Pointwise 全线最差是内部证据）。但成对格式**不消除位置偏置与自我偏好**，而这两者恰恰是不对称的。

> 🔴 **我的结论**：Blind Curator 提出的 **defect-injection 离线审计**（部署前测 $\rho_{F\to P}$，判定身处悬崖哪侧）**正是本文缺失的那块**，而且是**廉价、可加、不改动方法**的。把它加到本文的门上，只需要在已知正确性的样本上注入退化 child、测门的放行率。这是我认为这两篇论文最该做的组合，也是本文最明确的一个 follow-up。作者列出的三个 open follow-up（更广的跨基底覆盖、验证器能力与 agent 能力的交互、与多目标 Pareto 的 head-to-head）**都没有提到偏置审计**——这是他们的盲点，不是我的过度解读。

### 与 SEA（[[20_Research/Papers/自进化智能体/Self-Evolving_Agents_with_Anytime-Valid_Certificates|Anytime-Valid Certificates]]）

- **关系类型**：complementary，且形成一组**尖锐对照**。
- 两者都在 accept/reject 门上做文章，但方向相反：**SEA 加统计纪律**（anytime-valid 门 + 对固定错误预算记账的可审计证书，明确控制 false-commit 概率）；**本文减信号依赖**（把 reward 换成 judge，不提供任何错误率保证）。
- **可组合性很好**：本文的成对判决完全可以作为 SEA 的 anytime-valid 门所需的"稠密、无需人工评分的信号"。SEA 自己就说明这类门"只能在冻结基座本就能产生的行为里做选择"，需要稠密信号喂给它。**"成对判决 + anytime-valid 记账"是一个显而易见且有价值的组合**——本文的门给信号，SEA 的框架给错误预算。
- **对本课题的启示**：本文证明了"门可以不要 reward"，SEA 证明了"门应该带证书"。**两者合起来才是完整的写入治理**，单独任何一个都不够。

### 与 MADE / Feedback Descent

- **MADE** [29]（arXiv:2511.19489，"Evolution without an oracle"）是**最直接的竞品**——同样做 reward-free 进化，用 LLM judges 驱动。本文只用一句话带过（"explores reward-free evolution through a different mechanism"），**没有任何实验对比**。这是 related work 里最明显的缺口。
- **Feedback Descent** [16] 用 LLM 文本反馈作梯度式信号，但在循环外。本文的差异是位置（在门上）而非信号形式。

## 技术路线定位

### 所属技术路线

**自进化循环的准入治理（admission governance）**分支中的**信号替代**方向。核心特征：不改变异算子、不改基座、**只改门的判据来源**。

与同分支其他工作的判据对比：

| 方案 | 门的判据 | 需要什么 | 保证 |
|---|---|---|---|
| GEPA / ADRS / ShinkaEvolve（基线） | 标量 task reward | 标注 + 领域专家 | 无（但信号可信） |
| Skill-Pro PPO Gate | clipped surrogate $J>0$ | token logprob | 信任域语义 |
| SEA | anytime-valid 检验 | 稠密信号 | **错误预算记账 + 证书** |
| Blind Curator（诊断） | —— | defect-injection 审计 | 阈值判据 $(1-\tau)/2$ |
| **本文** | **成对二元判决多数投票** | **只需一个冻结 LLM API** | **无** |

**本文在这张表里的独特位置**：**门槛最低（只要一个 API）、保证最弱（完全没有）**。这个组合决定了它的使用场景——**原型期与无标注冷启动**，而不是需要审计的生产部署。

### 技术路线发展历程

```
GEPA / AlphaEvolve / ShinkaEvolve（标量 reward 驱动的自进化循环）
      ↓
RLHF / RLAIF / LLM-as-judge（成对偏好可替代标量 reward——但用在策略训练里）
      ↓
CodeFavor / ExPairT / ScoreFlow / Feedback Descent（成对信号进入 agent 场景，但在循环外或静态评测）
      ↓
Pairwise Validator（本文）← 把成对判决搬到 per-iteration accept/reject 门上
      ↓
未来：成对门 + 偏置审计（Blind Curator）+ 错误预算证书（SEA）= 可审计的无奖励准入
```

### 本文在技术路线中的位置

- **承上**：把 RLAIF / LLM-as-judge 在**策略训练**中已被接受的结论（成对偏好可替代标量 reward），平移到**harness 进化**的门上。这个平移本身是自然的，工程落点（一个回调 × 三个引擎）是扎实的。
- **启下**：它把"门的信号从哪来"这个问题彻底摆到台面上，同时**留下了"门的信号有多可信"这个更难的问题完全没碰**。下一篇该做的就是把 Blind Curator 的审计与 SEA 的证书接到这个门上。
- **关键节点**：**首次证明 accept/reject 门可以完全不看 reward 而循环仍能推进**（虽然"完全"这个词在 code 基底上被自己的数据打了折扣）。

### 对 L1–L5 阶梯的具体用法

- **落在哪一级**：门本身属于 **L5（改进机制本身）**，但被治理的变异面是 **L1（prompt，GEPA）** 与 **L4（harness code，ADRS/ShinkaEvolve）**。它是一个**横跨变异面的可插拔 L5 组件**——这一点比它的精度数字更有价值。
- **支持"写入治理 > 生成"**：论文全程**固定变异算子 $\mathcal{M}$ 不动**，只改门与选择，就能在 20 行上匹配或超过基线。这是"瓶颈在评估器不在变异算法"的一个干净的正面证据——**因为它把变异算法作为控制变量焊死了**。
- **支持"瓶颈是评估器"的最强单点证据**：Table 5 的 **Pointwise 全线最差**（ShinkaEvolve circle_packing 1.12 vs 成对门 1.88）。同一个循环、同一个变异器、同一个 LLM，**只把门的评估形式从"绝对打分"换成"成对比较"，结果差出 0.76**。这是我在整篇里最想拿去讲的一个数字。
- **但要诚实地讲出张力**：这篇同时也是"**门的可信度尚未被治理**"的最好例子。它把评估器的**成本**问题解决了，却把评估器的**可信度**问题原封不动地留下了——而 Blind Curator 已经证明后者是会出悬崖的。**"评估器是瓶颈"这句话有两层：贵，以及不可信。本文只处理了第一层。**

## 我的综合评价

### 总体评分

**7.8/10** —— 工程价值明确高于科学严谨度。

**加分项**：问题选得准（reward 设计确实是自进化项目最贵的一环）；三引擎集成 + 一个回调的设计是真正可移植的；跨族验证器替换是负责任的对照；Pointwise 对照直接支撑了"成对 > 绝对打分"的核心假设；成本分解（Appendix H 解析式 + Figure 5）罕见地透明；附录 A/B 两个扫描**主动暴露了自己的方差问题**，这种诚实不常见。

**扣分项**：主表无多 seed / 无置信区间，而自己的附录证明 seed 方差 > 超参效应；"per-row best across slate" 的口径系统性高估方法；标题的 "Reward-Free" 强于内容（最强单变体要 reward 标签，code 基底赢家保留完整评估器）；泛化优势被作者自己归因于刻意的小验证池，却未做大验证池对照；**judge 偏置零讨论**；与最直接的竞品 MADE 无实验对比。

### 分项评分

| 评分维度 | 分数 | 评分理由 |
|---|---|---|
| 创新性 | 6.5/10 | 新颖性是**位置性**的（把成对判决放到 per-step 门上），机制上是 LLM-as-judge 的直接应用。Adaptive Focus 的三档 rubric 轮换偏轻；Soft Elo 的 Elo 设计更实质但 $c_t$ 的选择可疑 |
| 技术质量 | 7/10 | 公式清晰、集成点明确、成本给了解析式；但门的聚合规则（平局归 child）无论证，$c_t$ 用 agent 自信度加权 validator 判决存在概念错位 |
| 实验充分性 | 7.5/10 | 覆盖面很好（10 任务 / 5 agent / 3 引擎 / 2 基底 / 2 外族验证器 / 2 个扫描 / 迁移实验）；但无多 seed 主表、无显著性检验、无大验证池对照、无偏置审计、无 MADE 对比 |
| 写作质量 | 8.5/10 | related work 的五条界线划得非常干净；四个 limitation regime 明确；主动 surface Gemma-4 PUPA 失手；附录组织清楚。扣分在标题与内容的张力 |
| 实用性 | 8.5/10 | 几行代码插入任意引擎、闭源 API 可用（Haiku 4.5 已验证）、成本上限 2.4× 且可 prefix-cache。无标注冷启动场景下这是**立刻能用**的东西 |

### 重点关注

**值得直接搬走的技术点**
1. **`accept_or_reject(parent, child)` 单回调设计** + 三个引擎的具体落点（GEPA 在 subsample 检查后/完整验证前；ADRS 在入 program database 前；ShinkaEvolve 在并行 sampler 等价点）。这是可移植门控组件的教科书写法。
2. **门拒绝时跳过 L5 完整验证池评估**（Figure 3 的 no 分支）——这是净成本只有 1.7× 而非更高的真正原因，门**同时挡掉了最贵的一级**。
3. **Pointwise vs 成对的直接对照**（Table 5）——讲"评估形式决定进化质量"时最干净的单点证据。
4. **成本解析式** $I+2bI+Ma+d\cdot b\cdot(1+E)$——任何自进化系统做预算估算都能直接用。
5. **跨 agent prompt 迁移超过目标 agent 自身基线**（PUPA→gpt-oss-20b **+25.0**）——"小模型学、大模型用"的又一个证据点。

**必须带着怀疑读的部分**
- Table 2 的"20/20 行达标"：是跨 6 变体取 max 的口径。
- 任何数学行的 delta：一题 6.7%。
- Soft Elo 的所有正面 cell：同一方法在 HotpotQA 上跨两个验证器稳定崩塌 −17.7 / −17.9。
- "泛化优势来自成对比较"：作者自己写成 conjecture，并把主因归给小验证池。

## 我的笔记

%% 用户可以在这里添加个人阅读笔记 %%

## 相关论文

### 直接相关
- [[20_Research/Papers/自进化智能体/Skill-Pro_Learning_Reusable_Skills_via_Non-Parametric_PPO|Skill-Pro]] — 最强准入闸门（PPO Gate），本文**不是**它的功能替代（丢了离线反事实能力，且 Soft Elo 同样要 logprob）
- [[20_Research/Papers/自进化智能体/The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|Blind Curator]] — 本文未处理的 false-pass 风险的精确刻画；其 defect-injection 审计是本文最该补的一块
- [[20_Research/Papers/自进化智能体/Self-Evolving_Agents_with_Anytime-Valid_Certificates|SEA]] — 门的统计纪律与错误预算证书；与本文正交可组合（本文给信号，SEA 给保证）

### 背景相关
- GEPA (arXiv:2507.19457) — prompt 进化主基线
- ADRS (arXiv:2510.06189) / ShinkaEvolve (arXiv:2509.19349) — code 进化两个基线引擎
- RLHF (Christiano 2017) / Constitutional AI / LLM-as-judge (MT-Bench) / Chatbot Arena — "成对判断可替代标量 reward"的理论来源
- Elo (1978) — Soft Elo 的评分系统来源
- MADE (arXiv:2511.19489) — **最直接的 reward-free 进化竞品，本文未做实验对比**
- Feedback Descent (arXiv:2511.07919) / CodeFavor / ExPairT-LLM / ScoreFlow — 成对信号的四种"循环外"用法

### 同期相关
- [[10_Daily/2026-07-28阅读报告]] — 本文的三选精筛来源（原始 triage 理由已指出"与 judge bias 结论正好对读"）

## 外部资源

- arXiv 摘要页：https://arxiv.org/abs/2607.14408
- PDF：https://arxiv.org/pdf/2607.14408
- 代码：论文未提供

> [!tip] 关键启示
> 把 accept/reject 门上的标量 reward 换成冻结 LLM 的成对二元判决，循环仍能推进——**证明了自进化的门可以完全不看 reward**。而最有力的单点证据不是精度表，是 Table 5 的 **Pointwise 全线最差**（circle_packing 1.12 vs 成对门 1.88）：同一循环、同一变异器、同一 LLM，**只把门的评估形式从"绝对打分"换成"成对比较"就差出 0.76**。这是"瓶颈在评估器、不在变异算法"最干净的实证。

> [!warning] 注意事项
> - **"Reward-Free" 弱于标题**：prompt 基底最强单变体 Few-shot (with rewards) 需要 reward 标签（8/20 行最佳）；code 基底赢家 Direct + full reward 保留完整评估器（5/10 cell），纯 reward-free 的 Direct **0/10**。作者自己承认成对门"而非 parent 选择替换"才是 load-bearing 的改动。
> - **Soft Elo 仍需 token logprob**：置信权重 $c_t$ 是 agent 响应的平均 per-token 概率；无 logprob 时只能退到 Plain Elo。**与 Skill-Pro PPO Gate 共享同一部署限制**。
> - **Soft Elo 稳定崩塌**：HotpotQA (Qwen3-8B) 自配对 59.3、Haiku 验证器 59.1，均 vs 基线 77.0。跨两个验证器复现，不是噪声，论文未归因。
> - **主表无多 seed / 无置信区间**，而附录 A 自证 seed 方差 > 超参效应（HotpotQA 同一 $k$ 下 seed 极差 16.5 点）。Table 2 中 2–5 点的胜负大概率落在噪声内。
> - **judge 偏置零讨论**：全文无位置偏置检查（child/parent 顺序固定、无左右交换对称性检验）、无 false-pass / false-reject 分别度量。**且平局归 child**（"child 赢 ≥ parent 即接受"）是结构性 pro-admission 偏置，无论证无消融。
> - **$c_t$ 的加权方向可疑**：用 **agent 的** token 自信度给 **validator 的** 判决加权 → agent 越流利、判决权重越大。而"流利但结论翻转"正是 Blind Curator 点名的典型 false-pass 类。
> - 优势主因被作者归给刻意的小验证池（$|\mathcal{V}|\in[12,30]$），**大验证池对照未做**。

> [!success] 推荐指数
> ⭐⭐⭐⭐ 推荐。做自进化准入治理的人应该读，但要**当作"门控组件工程"而非"科学结论"来读**：它给了一个几行代码、闭源 API 可用、无需标注的 accept/reject 门，成本上限 2.4×；它没给任何错误率保证，也没检查自己那个 judge 会不会 false-pass。**与 Blind Curator 配对阅读价值最大**——后者正好是前者盲点的精确刻画。
