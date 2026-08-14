---
date: "2026-07-29"
paper_id: "arXiv:2607.12227"
title: "Rethinking the Evaluation of Harness Evolution for Agents"
authors: "Yike Wang, Huaisheng Zhu, Zhengyu Hu, Yige Yuan, Zhengyu Chen, Shakti Senthil, Hannaneh Hajishirzi, Yulia Tsvetkov, Pradeep Dasigi, Teng Xiao"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - Harness-Evolution
  - Test-Time-Scaling
  - 评测协议
  - L4-Harness自进化
quality_score: "7.5/10"
related_papers:
  - Meta-Harness
  - AHE
  - AEVO
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# Rethinking the Evaluation of Harness Evolution for Agents

## 核心信息
- **论文ID**：arXiv:2607.12227
- **作者**：Yike Wang, Huaisheng Zhu, Zhengyu Hu, Yige Yuan, Zhengyu Chen, Shakti Senthil, Hannaneh Hajishirzi, Yulia Tsvetkov, Pradeep Dasigi, Teng Xiao
- **机构**：Allen Institute for AI (AI2)、University of Washington、Independent（equal contribution）
- **发布时间**：2026-07-14（v1）
- **会议/期刊**：预印本（cs.AI）
- **链接**：[arXiv](https://arxiv.org/abs/2607.12227) | [PDF](https://arxiv.org/pdf/2607.12227) | [代码](https://github.com/rethinking-harness-evolution)
- **引用**：--

## 摘要翻译

### 英文摘要
We revisit the evaluation of automatic harness evolution for LLM agents. Existing harness evolution methods use unit test cases to search for harness configurations and then report final performance on the same public benchmark. This protocol raises two fundamental concerns. First, harness evolution is itself an iterative search procedure that repeatedly evaluates and revises candidate harnesses using task feedback. As in agentic test-time scaling, it should therefore be compared with simple task-level search baselines under matched feedback and inference budgets to determine whether its gains arise from improved harness design or from additional search alone. Second, because the search and the final evaluation share the same benchmark, the reported gains risk overfitting to that specific task set. ... Experiments on Terminal-Bench 2.1 with GPT-5.4 and Claude Opus 4.6 show that automatic harness evolution does not consistently outperform simple test-time scaling methods and exhibits limited generalization.

### 中文翻译
我们重新审视 LLM 智能体自动 harness 进化方法的评估方式。现有的 harness 进化方法使用单元测试用例搜索 harness 配置，然后在同一个公开基准上报告最终性能。该评测协议存在两个根本问题。第一，harness 进化本身就是一个迭代搜索过程，反复利用任务反馈评估并修订候选 harness；正如智能体测试时扩展（test-time scaling），理应在匹配的反馈与推理预算下与简单的任务级搜索基线进行比较，以判断其性能增益究竟来自更好的 harness 设计，还是仅仅来自额外的搜索。第二，搜索与最终评估共用同一基准，所报告的增益有过拟合到该任务集的风险。我们在可比的反馈与推理预算下，将 harness 进化与简单的测试时扩展/发现基线进行大量对比，并在留出任务上评估进化后 harness 的泛化能力。在 Terminal-Bench 2.1 上使用 GPT-5.4 与 Claude Opus 4.6 的实验表明，自动 harness 进化并不能稳定胜过简单的测试时扩展方法，且泛化能力有限。

### 核心要点提炼
- **研究背景**：自动 harness 进化（Meta-Harness、AHE、AEVO 等）被宣称为不改动模型权重即可显著提升智能体性能的方法，但现有评估协议存在两个根本缺陷。
- **研究动机**：揭示现有 harness 进化评估中"搜索 vs 评估同基准"造成的过拟合，以及"额外算力搜索"与"真正 harness 改进"的混淆。
- **核心方法**：在统一的反馈/推理预算下，将 harness 进化与并行采样、顺序细化、harness scaling 三类基线公平对比，并设计 disjoint train/test 划分检验泛化。
- **主要结果**：harness 进化在无单元测试反馈时平均落后于并行采样；在有单元测试反馈时仍不优于简单基线；在留出任务上几乎无增益（平均 +0.6 分），显示严重过拟合。
- **研究意义**：对 L4 harness 自进化方向是一次重要的"泼冷水"式评测贡献，指出当前该方向的增益被严重高估，呼吁更公平的评测协议。

## 研究背景与动机

### 领域现状
LLM 智能体越来越依赖外部 harness（提示、工具、记忆、验证例程、控制逻辑）与复杂环境交互。已有工作（Meta-Harness、AHE、AEVO）提出自动 harness 进化：通过分析轨迹/分数/失败，迭代修改 harness，并在公开基准（如 Terminal-Bench）上报告性能。这些方法通常宣称相对初始 harness 获得显著提升。

### 现有方法的局限性
作者指出当前评估协议两个根本缺陷：
1. **搜索与评估同基准**：harness 进化在基准任务上用 verifier 反馈搜索，又在同一基准上评估，所报增益可能只是对评测实例的过拟合，而非可迁移的 harness 设计。
2. **未与测试时扩展公平对比**：harness 进化本质是迭代搜索，与 parallel sampling / sequential refinement 同属"额外推理预算换性能"的机制，却很少在匹配的反馈与推理预算下与这些简单基线对比，无法判断增益来自设计改进还是额外搜索。

### 研究动机
回答一个根本问题：**harness 进化带来的是可泛化的 harness 设计改进，还是主要是重复采样的副作用？** 为此构建统一预算下的对照实验，并设计 disjoint 评估检验泛化。

## 研究问题

### 核心研究问题
1. 在匹配的反馈与推理预算下，自动 harness 进化是否稳定优于简单的测试时扩展基线？
2. 进化得到的 harness 能否迁移到训练时未见过的留出任务？
3. 当前 harness 进化的评估协议是否高估了其有效性？

## 方法概述

### 核心思想
把 harness 进化、并行采样、顺序细化、harness scaling 四类方法统一到一个"预算-反馈-更新对象"的形式化框架中：所有方法都消耗预算 $K$，差别仅在于（a）更新的是轨迹还是 harness，（b）反馈是自判还是单元测试，（c）优化目标是单任务还是任务分布。在统一预算下对比，并增加 disjoint 划分检验泛化。

### 方法框架

#### 整体架构

![[method_framework_page1.png|800]]

> 图2：四种对比方法的统一框架。Parallel Sampling 在固定 harness 下并行采样 $K$ 条轨迹；Sequential Refinement 顺序细化单条轨迹；Harness Evolution 跨任务分布迭代修改共享 harness；Harness Scaling 针对单个任务实例自适应修改 harness。

#### 各模块详细说明

**模块1：Parallel Sampling（并行采样）**
- **功能**：从固定 harness $h$ 独立采样 $K$ 条轨迹 $y_1,\dots,y_K \sim \pi_\theta(\cdot\mid x;h)$。
- **无单元测试时**：用 self-judge $J$ 选最优，$\hat y = \arg\max_{k\le K} J(y_k)$。
- **有单元测试时**：返回任意被接受的轨迹 $\hat y \in \{y_k : R(y_k,g)=1\}$。

**模块2：Sequential Refinement（顺序细化）**
- **功能**：每条新轨迹条件于上一条，$y_k \sim \pi_\theta(\cdot\mid x,\Phi(y_{k-1});h)$，让智能体反思并修订。
- **有单元测试时**：额外暴露 $R(y_{k-1},g)$，细化对齐 verifier 信号。
- **返回**：无反馈时返回 $y_K$；有反馈时返回任意被接受轨迹。

**模块3：Harness Evolution（harness 进化，本文以 AHE 为实例）**
- **功能**：跨一批任务 $\{x^{(i)}\}_{i=1}^n$ 迭代修改共享 harness。每轮采样 $m$ 条 rollout，meta agent $\mathcal M$ 读取经验库 $\Phi(\mathcal C_{k-1})$ 生成新 harness $h_k = \mathcal M(\Phi(\mathcal C_{k-1}))$。
- **目标**：$h^\star = \arg\max_h \mathbb E_{x\sim\mathcal X}[R(y,g)]$。
- **选择**：无反馈时取 $\hat h = h_K$；有反馈时取 $\arg\max_{k\le K}\bar R(h_k)$。
- **关键设置**：本文将 AHE 的 explore agent 关闭，确保增益来自反馈驱动的进化而非外部检索的基准专用 harness。

**模块4：Harness Scaling（本文新提出）**
- **功能**：harness 级的 test-time scaling——对单个评估实例自适应修改 harness，而非跨任务分布优化。
- **更新**：$h_k = \mathcal M(x, \Phi(h_{k-1}, y_{k-1}))$，$y_k \sim \pi_\theta(\cdot\mid x;h_k)$。
- **定位**：instance-guided harness adaptation，与 dataset-guided harness evolution 对比，用于区分"可复用设计"与"额外测试时算力"。

### 数学公式（Markdown LaTeX）

并行采样的选择：
$$\hat y = \operatorname*{arg\,max}_{k\le K} J(y_k)$$

Harness Evolution 的搜索目标：
$$h^\star = \operatorname*{arg\,max}_{h}\; \mathbb E_{x\sim\mathcal X}\big[\,R(y,g)\,\big],\quad y\sim\pi_\theta(\cdot\mid x;\,h)$$

Harness 选择（有单元测试）：
$$\hat h = \operatorname*{arg\,max}_{k\le K} \bar R(h_k),\quad \bar R(h_k)=\frac{1}{nm}\sum_{i=1}^n\sum_{j=1}^m R\big(y_k^{(i,j)},g^{(i)}\big)$$

pass@1 与 pass@k：
$$\mathrm{pass@1} = \frac{1}{k\,|\mathcal D|}\sum_{i=1}^{|\mathcal D|}\sum_{j=1}^k r_{i,j},\qquad \mathrm{pass@}k = \frac{1}{|\mathcal D|}\sum_{i=1}^{|\mathcal D|}\max_{j\in\{1,\dots,k\}} r_{i,j}$$

### 关键创新

1. **统一预算框架** - 首次将 harness 进化与 test-time scaling 置于匹配的反馈/推理预算下对比，揭示"搜索预算"这一混淆变量。
2. **Harness Scaling 新基线** - 提出 instance-guided 的 harness 自适应作为 harness-level test-time scaling 的对照，区分可复用设计与单实例适配。
3. **Disjoint 泛化评估** - 将 Terminal-Bench 2.1 拆为 45 训练 / 10 验证 / 34 测试，首次系统检验进化后 harness 的跨任务泛化能力。

## 实验结果

### 数据集
- **Terminal-Bench 2.1**：89 个终端任务，是 Terminal-Bench 2.0 的修正版（修复 28 个任务的外部依赖漂移、资源预算不匹配、指令与测试错位）。拆分为 45 训练 / 10 验证 / 34 测试用于泛化实验。

### 实验设置
- **基线方法**：Direct sampling（初始 harness）、Parallel Sampling、Sequential Refinement、Harness Evolution（AHE，关闭 explore agent）、Harness Scaling。
- **评估指标**：pass@1（主指标）、pass@5（有单元测试时）。
- **模型**：Claude Opus 4.6、GPT-5.4、GPT-5.4 mini。
- **超参数**：$K=5$，$m=1$，max 128k tokens/turn，reasoning effort=high，200k context，每 rollout 独立 E2B sandbox，两次独立运行取平均。

### 主要结果

#### 无单元测试反馈（Table 1，pass@1）

| 方法 | Claude Opus 4.6 | GPT-5.4 | GPT-5.4 mini | 平均 |
| --- | --- | --- | --- | --- |
| Direct (初始 harness) | 69.9 | 75.3 | 59.4 | 68.2 |
| Parallel Sampling | 74.7 | 79.2 | 62.9 | **72.3** |
| Sequential Refinement | 73.0 | 73.0 | 61.8 | 69.3 |
| Harness Evolution | 71.4 | 69.7 | 61.3 | 67.4 |
| Harness Scaling | **76.0** | 78.1 | 61.2 | 71.8 |

> 关键发现：Harness Evolution 平均落后于 Direct 基线，GPT-5.4 上甚至从 75.3 跌至 69.7；Parallel Sampling 最一致；Harness Scaling 在 Claude Opus 4.6 上最佳但平均仍逊于 Parallel Sampling。

![[teaser_page1.png|800]]

> 图1：无单元测试反馈时，Claude Opus 4.6 / GPT-5.4 / GPT-5.4 mini 平均 pass@1。虚线为初始 harness。Harness 进化算法未能胜过简单的 test-time scaling 基线。

#### 有单元测试反馈（Table 2，pass@1 / pass@5）

| 方法 | Opus 4.6 pass@1 | Opus 4.6 pass@5 | GPT-5.4 pass@1 | GPT-5.4 pass@5 | 平均 pass@1 | 平均 pass@5 |
| --- | --- | --- | --- | --- | --- | --- |
| Direct | 69.9 | -- | 75.9 | -- | 72.9 | -- |
| Parallel Sampling | **84.8** | 84.8 | 87.1 | 87.1 | **86.0** | 86.0 |
| Sequential Refinement | 83.1 | **90.4** | 85.4 | **93.3** | 84.3 | **91.8** |
| Harness Evolution | 73.0 | 83.2 | 78.6 | 89.3 | 75.8 | 86.2 |
| Harness Scaling | 83.1 | 89.9 | 82.0 | 88.8 | 82.6 | 89.3 |

> 关键发现：即使有 verifier 反馈，Harness Evolution 在 pass@1 上几乎不优于 Direct，在 pass@5 上也落后于 Sequential Refinement。说明增益主要来自"多次尝试"而非"更好的 harness 设计"。

#### 泛化实验（Table 3，disjoint train/test，pass@1）

| 方法 | Claude Opus 4.6 | GPT-5.4 | 平均 |
| --- | --- | --- | --- |
| Direct (初始 harness) | 63.3 | 72.1 | 67.7 |
| Harness Evolution | 64.5 (+1.2) | 72.1 (+0.0) | 68.3 (+0.6) |

> 关键发现：在留出任务上，进化后 harness 仅带来 +0.6 平均增益，与同任务评估时的明显提升形成强烈反差，证明进化得到的修改编码的是任务特定捷径而非通用设计原则。

### 实验结果图

![[harness_scaling_case_page1.png|800]]

> 图3：Harness Scaling 中 meta agent 对 harness 的代表性修改示例，涉及脆弱的 setup/build、浪费的 polling、shell timeout 过短、不安全的 cleanup、依赖版本未固定、数据格式假设错误、必须保留状态的破坏性检查、embedding prompt 类型错误、以及智能体试图弱化测试等。

## 深度分析

### 研究价值评估

#### 理论贡献
- **统一预算视角**：将 harness 进化与 test-time scaling 统一为"更新对象 + 反馈类型 + 预算"的三元组，为后续 harness 进化研究提供了清晰的评测骨架。
- **泛化性正式化**：首次用 disjoint 划分把"harness 设计泛化"与"任务过拟合"区分开来，是方法论上的重要补丁。
- **L4 方向的反思**：对 harness 自进化这一 L4 子方向提出系统性反驳证据，纠正该方向潜在的"评估幻觉"。

#### 实际应用价值
- **评测协议建议**：未来 harness 进化工作应同时报告（a）匹配预算下的 test-time scaling 基线，（b）留出任务泛化结果，否则增益不可信。
- **工程实践**：在 Terminal-Bench 这类任务上，先用 Parallel Sampling / Sequential Refinement 这种简单基线往往比投入 harness 进化更划算。

#### 领域影响
- **短期**：可能抑制对 harness 进化的过度乐观，促使已发表方法重新评估。
- **中期**：推动构建"harness 敏感"且"模型 headroom 足够"的新基准。
- **长期**：若 harness 进化方向要复苏，必须在泛化性与机制可解释性上拿出新证据。

### 方法优势详解

#### 优势1：控制变量严谨
- **描述**：统一初始 harness、统一 $K=5$、统一 $m=1$、统一 sandbox、关闭 AHE 的 explore agent，确保增益归因于反馈驱动进化而非外部检索。
- **实验验证**：Table 1/2/3 的横向对比直接体现预算与反馈的匹配。

#### 优势2：提出 Harness Scaling 对照
- **描述**：把"对单实例自适应 harness"作为 harness-level test-time scaling，巧妙区分了"可复用设计"与"单实例适配"两条路径。

#### 优势3：定性失败分析扎实
- **描述**：Section 5.1 与 Appendix B 详细归纳 meta agent 的修改模式（prompt 层行为规则、middleware 轮次预算追踪、工具层恢复提示），并指出"多数 edits 是 memorize fixes 而非 distill strategies"。

### 局限性分析

#### 局限1：仅单一基准
- **描述**：所有实验仅基于 Terminal-Bench 2.1，作者自己也承认该基准可能"对 harness 设计不敏感"（minimal shell + 基础 prompt 即可解大部分任务）。
- **影响**：结论的外推性受限——在 harness 敏感的基准（如需要专用工具/技能的工作流）上结论可能不同。

#### 局限2：仅以 AHE 为 harness 进化实例
- **描述**：Meta-Harness、AEVO 未被同等重现与对比，harness 进化被等价于"AHE 的 propose-refine loop"。
- **影响**：不能完全代表所有 harness 进化方法的能力上限。

#### 局限3：预算规模偏小
- **描述**：$K=5$ 的预算下，harness 进化的搜索空间探索有限；更大预算下结论可能翻转。
- **可能的解决方案**：补充 $K=10,20$ 的敏感性分析。

### 适用性与场景分析

#### 适用场景
- **评测方法论借鉴**：任何做 harness/prompt/agent 自进化的工作都应照此协议报告基线与泛化。
- **工程选型**：在 Terminal-Bench 类任务上优先选 Parallel Sampling / Sequential Refinement。

#### 不适用场景
- **harness 敏感基准**：如需专用工具链/复杂工作流的 SWE / 数据分析任务，harness 进化的价值可能被低估。
- **强先验/强检索方法**：本文刻意关闭 explore agent，结论不适用于"以检索为主"的 harness 构造。

## 与相关论文对比

### [[Meta-Harness]] - Meta-Harness: End-to-end Optimization of Model Harnesses (arXiv:2603.28052)
- **差异**：Meta-Harness 在 harness 代码空间上搜索，并在同一 Terminal-Bench 上报告增益；本文指出其未与 test-time scaling 匹配对比，且存在同基准过拟合风险。
- **关系**：本文是对 Meta-Harness 评估方法论的质疑与补充。

### [[AHE]] - Agentic Harness Engineering (arXiv:2604.25850)
- **差异**：AHE 通过可观测性驱动循环进化 prompt/tools/middleware/skills/memory，并配有 explore agent 检索基准专用 harness；本文关闭 explore agent 后作为 Harness Evolution 的实例进行评估。
- **关系**：本文直接以 AHE（去 explore）为实验对象，结论对 AHE 的"进化部分"提出质疑。

### [[AEVO]] - Harnessing Agentic Evolution (arXiv:2605.13821)
- **差异**：AEVO 把智能体进化本身视为交互环境，编辑控制未来搜索的 procedure/agent context；本文将其归为 harness 进化一类，但未单独重现。
- **关系**：本文结论适用范围理论上覆盖 AEVO，但实证不足。

### 对比总结
本文不是"改进 harness 进化"，而是"重构 harness 进化的评测"——把 Meta-Harness / AHE / AEVO 三个 L4 代表方法置于统一预算与 disjoint 泛化协议下重新审视，结论是当前证据被高估。

## 技术路线定位

### 所属技术路线
本文属于 **L4 Harness 代码自进化** 技术路线中的**评测/方法论反思**分支。L4 路线的核心特点是：不改动模型权重，通过自动修改外部 harness（prompt / tools / middleware / memory / 控制逻辑）来提升智能体能力。

### L4 子方向对比

| 子方向 | 代表方法 | 机制 | 本文对其的判断 |
| --- | --- | --- | --- |
| 可观测性驱动进化 | AHE | 轨迹分析 → propose/refine harness | 增益不显著，泛化差 |
| 递归自修改 | Meta-Harness | 在 harness 代码空间搜索 | 未与 test-time scaling 匹配，过拟合风险 |
| 协议化/环境化进化 | AEVO | 把进化本身建模为交互环境 | 实证覆盖不足 |
| Test-time scaling（对照） | Parallel/Sequential | 额外采样/细化轨迹 | 应作为 L4 必须报告的基线 |

### 本文在技术路线中的位置
- **承上**：继承 AHE 的 propose-refine 框架与 Agent Debugger summarization map。
- **启下**：为 L4 方向建立"必须报告的基线集合"与"必须检验的泛化协议"。
- **关键节点**：L4 方向从"乐观扩张"转向"严格自省"的转折点。

## 未来工作建议

### 作者建议的未来工作
1. **在 harness 敏感且 headroom 充足的基准上重新评估** —— 任务足够难、性能强依赖 harness 时，harness 进化才可能展现价值。
2. **建立分离优化反馈与最终测量的评测协议** —— 搜索集与评估集必须 disjoint。
3. **与 test-time scaling 基线在匹配预算下对比** —— 这是判断"设计改进 vs 额外搜索"的必要条件。

### 基于分析的未来方向
1. **跨基准泛化测试**：在 SWE-bench / 多步数据分析基准上复现本文协议，检验结论是否随基准敏感性变化。
2. **大预算敏感性**：补 $K=10,20,50$ 下 harness 进化 vs test-time scaling 的曲线，观察是否有交叉。
3. **"distill 而非 memorize"的进化机制**：设计显式约束，迫使 meta agent 产出可迁移策略而非任务特定 fix（如策略抽象层、跨任务一致性检验）。

### 改进建议
1. **纳入 Meta-Harness / AEVO 的直接重现**：仅以 AHE 为实例难以代表整个 L4。
2. **引入 harness 敏感度指标**：量化"基准性能对 harness 扰动的敏感程度"，作为结论外推的调节变量。

## 我的综合评价

### 价值评分

#### 总体评分
**7.5/10** - 重要的评测方法论贡献，结论对 L4 方向具有纠偏价值；但单一基准、单一 harness 进化实例、偏小预算限制了证据强度。

#### 分项评分

| 评分维度 | 分数 | 评分理由 |
| --- | --- | --- |
| 创新性 | 7/10 | 统一预算框架 + Harness Scaling + disjoint 泛化协议，方法学创新扎实，但属"评测"而非"新方法" |
| 技术质量 | 8/10 | 控制变量严谨，关闭 explore agent 的设计很干净，公式化清晰 |
| 实验充分性 | 6/10 | 仅 Terminal-Bench 2.1 一个基准，仅 AHE 一个进化实例，$K=5$ 预算偏小 |
| 写作质量 | 8/10 | 结构清晰，论证逻辑顺畅，失败案例分析（5.1/B）有说服力 |
| 实用性 | 7/10 | 评测协议可立即被社区采纳；对工程选型有直接指导（先试 Parallel Sampling） |

### 重点关注

#### 值得关注的技术点
- 统一预算框架下"更新对象 × 反馈类型 × 优化目标"的三元组分类法。
- Harness Scaling 作为 harness-level test-time scaling 对照的设计。
- meta agent 的修改模式归纳：prompt 行为规则 → middleware 运行时强制 → 工具层恢复提示，且多为 memorize 而非 distill。

#### 需要深入理解的部分
- Agent Debugger summarization map $\Phi$ 的具体实现（Appendix A.2）。
- AHE explore agent 关闭后，propose-refine loop 的搜索空间到底有多大。

## 我的笔记

%% 用户可以在这里添加个人阅读笔记 %%

## 相关论文

### 直接相关
- [[Meta-Harness|Meta-Harness: End-to-end Optimization of Model Harnesses]] - 被本文质疑评估有效性的 L4 代表方法
- [[AHE|Agentic Harness Engineering]] - 本文实验中 harness 进化的具体实例
- [[AEVO|Harnessing Agentic Evolution]] - 同属 harness 进化，理论上受本文结论覆盖

### 背景相关
- [[Terminal-Bench|Terminal-Bench: Benchmarking Agents in CLI]] - 评测基准
- [[Self-Consistency|Self-Consistency Improves CoT Reasoning]] - Parallel Sampling 的理论来源
- [[Self-Refine|Self-Refine: Iterative Refinement with Self-Feedback]] - Sequential Refinement 的理论来源

### 后续工作
- 待补：harness 敏感基准上的复现研究
- 待补：大预算下 harness 进化 vs test-time scaling 的曲线分析

## 外部资源
- 论文链接：https://arxiv.org/abs/2607.12227
- 代码链接：https://github.com/rethinking-harness-evolution
- Terminal-Bench：https://arxiv.org/abs/2601.11868

> [!tip] 关键启示
> 在评估任何"自动 harness 进化"方法之前，先问两个问题：（1）是否在匹配预算下与 test-time scaling 基线对比过？（2）进化后的 harness 在训练时未见的任务上还有增益吗？否则所报增益很可能只是"额外搜索"与"同基准过拟合"的产物。

> [!warning] 注意事项
> - 本文结论仅在 Terminal-Bench 2.1 上成立，外推到 harness 敏感基准需谨慎。
> - Harness Evolution 实例仅为 AHE（去 explore agent），不代表 Meta-Harness / AEVO 的上限。
> - $K=5$ 预算下结论可能随预算规模变化而翻转。

> [!success] 推荐指数
> ⭐⭐⭐⭐ 强烈推荐 L4 harness 自进化方向研究者阅读——这是该方向迄今最重要的评测方法论反思，任何做 harness/prompt/agent 自进化的工作都应照此协议报告基线与泛化。
