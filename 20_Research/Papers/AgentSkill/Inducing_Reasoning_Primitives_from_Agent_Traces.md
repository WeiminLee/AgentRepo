---
date: "2026-07-27"
paper_id: "arXiv:2606.02994"
title: "Inducing Reasoning Primitives from Agent Traces"
authors: "Zhihan Lei, Jiarui Yan, Joshua Momo, William W. Cohen (Carnegie Mellon University)"
domain: "自进化智能体"
tags: ["论文笔记", "自进化智能体", "技能提炼", "推理原语", "伪工具", "ReAct", "MuSR", "RuleArena", "NatPlan", "单遍归纳"]
quality_score: "8.7/10"
created: "2026-07-27"
updated: "2026-07-27"
status: analyzed
---

# Inducing Reasoning Primitives from Agent Traces

## 核心信息

- **论文标题**：Inducing Reasoning Primitives from Agent Traces
- **方法名称**：Reasoning Primitive Induction（推理原语归纳）
- **作者**：Zhihan Lei、Jiarui Yan、Joshua Momo、William W. Cohen
- **机构**：Carnegie Mellon University
- **arXiv 编号**：arXiv:2606.02994
- **发布时间**：2026-06-02
- **投稿模板**：NeurIPS 2026（preprint）
- **链接**：[arXiv](https://arxiv.org/abs/2606.02994) | [PDF](https://arxiv.org/pdf/2606.02994)
- **研究领域**：从 agent trace 提炼可复用推理结构
- **一句话概括**：只做一遍（single-pass）——挖成功 ReAct 轨迹里的 `Thought` 字符串，聚类成复现的"推理动作"，把最高频的几类合成为带 docstring 的**类型化伪工具（typed pseudo-tools）**，结果这个库反过来把生成它的那个 agent 打出几十个百分点的差距。

## 摘要翻译

**英文原文：**
> ReAct-style LLM agents often rediscover the same reasoning routines across problems, yet leave those routines trapped in transient scratchpads. We introduce Reasoning Primitive Induction, a single-pass method that mines successful ReAct traces, clusters recurrent reasoning moves, and converts the most frequent moves into a compact library of typed pseudo-tools. Each pseudo-tool is specified by a natural-language docstring interpreted by an LLM at invocation time, and a standard ReAct loop composes these primitives at test time. The central result is that induced libraries outperform the very agent that generated their traces: by +44pp on RuleArena NBA (30 → 74), +30pp on MuSR team allocation (38 → 68), and +22pp on NatPlan meeting planning (7 → 29). Across five comparable subtasks spanning narrative deduction, rule application, and constraint-satisfaction planning, a single fixed configuration improves over zero-shot Chain-of-Thought on every subtask, matches or surpasses expert-authored decompositions, and outperforms AWM at lower average inference cost.

**中文翻译：**
ReAct 式的 LLM 智能体经常在不同问题上反复重新发现同样的推理套路，但这些套路始终困在一次性的草稿纸（scratchpad）里。我们提出**推理原语归纳（Reasoning Primitive Induction）**：一个单遍方法，挖掘成功的 ReAct 轨迹，把反复出现的推理动作聚类，并把最高频的动作转成一个紧凑的**类型化伪工具库**。每个伪工具由一段自然语言 docstring 指定，调用时由 LLM 解释执行；测试时一个标准 ReAct 循环负责组合这些原语。核心结果是：**归纳出的库超过了生成这些轨迹的那个智能体本身**——RuleArena NBA 上 +44pp（30 → 74），MuSR team allocation 上 +30pp（38 → 68），NatPlan meeting planning 上 +22pp（7 → 29）。在跨越叙事推演、规则应用、约束满足规划三类共五个可比子任务上，一套固定配置在每个子任务上都优于 zero-shot CoT，达到或超过专家手写分解，并以更低的平均推理成本优于 AWM。

**核心要点提炼：**
- **研究背景**：ReAct 每个实例都从零重建多步推理，跨实例的共享套路（查动机、核对不在场证明、权衡物证、在候选间仲裁）在解完题后就被丢弃。
- **研究动机**：能不能自动从智能体自己的轨迹里把这些复现的推理动作捞出来？此前的 trace 归纳（AWM / ASI / SkillWeaver）挖的是**完整轨迹、工作流或可执行技能**，产物是"源智能体已展现行为的更可复用形式"。本文粒度更细：**单个推理动作**。
- **核心方法**：四阶段单遍流水线（Filter → Extract → Categorize & Merge → Top-$K$ Synthesize），2 个超参、3 个 LLM prompt、全基准同一配置。
- **主要结果**：跨 6 个子任务，Induced 在 4 个上取得最高准确率；对源 ReAct 最高 +44pp；显著超过专家手写分解（team +17pp、meeting +15pp）。
- **研究意义**：**trace 归纳不只是蒸馏**——它能浮现出源智能体"生成过但没能稳定部署"的推理结构。

## 研究背景与动机

### 领域现状

开放式 LLM 智能体（ReAct 及其后继）在每个实例上都从零重建多步推理。但在同一任务族内部，它们的轨迹里往往包含相同的潜在套路。这些动作在**聚合视角**下可见，但在**部署时刻**毫无结构：每次 rollout 都是自由形式的 thought/action/observation 的新混合，复现的模式在解完题后被丢弃。

替代方案是人工手写任务特定的分解，但这需要领域洞察，并且每换一个基准族就要重做一轮工程。

### 现有方法的局限性（作者的 Related Work 定位）

| 方法          | 挖掘产物                      | 与本文的差别                         |
| ----------- | ------------------------- | ------------------------------ |
| AWM         | 网页智能体轨迹 → 自然语言工作流指南       | 产物是工作流，本文是**推理动作词汇表**          |
| ASI         | 轨迹 → 作为动作空间程序的 Python 技能  | 技能活在**环境接地的动作空间**，本文活在**推理空间** |
| SkillWeaver | 强网页智能体 → 合成 API 供弱智能体使用   | 同上，且是跨智能体迁移导向                  |
| AFlow       | MCTS 搜索工作流图               | 本文是**单遍**，无在线迭代与搜索             |
| TroVE       | 求解过程中增长 Python 工具箱        | 需要可确定性实现的工具                    |
| STIR        | 发现潜在原语并注入为激活层 steering 信号 | 本文是显式可读的 docstring，不做激活干预      |

作者归纳的三点差异：**(1)** 原语活在推理空间而非环境动作空间；**(2)** 归纳是单遍的，没有在线迭代、MCTS 或激活 steering；**(3)** 归纳出的原子是类型化伪工具，由智能体在 ReAct 循环内自由组合，而不是固定工作流。

### 研究动机

针对推理型领域，**根本不存在** `verify_alibi_consistency()` 或 `check_schedule_conflict()` 这种可以让开发者手写死的确定性实现。所以：要么放弃工具化，要么找到一种"能用自然语言指定、由 LLM 在调用时解释"的中间形态。本文选后者。

## 研究问题

**核心研究问题**：能否用一个最小化的、无需领域知识的单遍流水线，从通用 ReAct 智能体的轨迹中自动恢复出该任务族的**可复用推理词汇表**，并使其在部署时超过源智能体本身和专家手写分解？

关键概念区分（论文原话）：归纳出的工件**不是**要遵循的工作流，**也不是**要调用的可执行技能，而是**智能体可复用的推理词汇（reasoning vocabulary）**——一份带类型的、记录该智能体在这个任务族里反复伸手去取的推理动作的清单。

![[2606.02994_fig1_walkthrough.png|900]]

> 图1：MuSR murder 上的完整示例。**(A)** 一次成功 ReAct rollout 里的三条逐字 `Thought`；**(B)** 每条 thought 被映射到一个推理动作标签，柱状图给出 top-5 规范类别（196 条 thought 中：investigating evidence 48、initializing suspects 38、final conclusion 29、summarize progress 27、evaluating evidence 24）；**(C)** 最高频类别被合成为一个类型化伪工具，其函数体由 LLM 在调用时实现。

## 方法概述

### 核心思想

**推理原语**是一个可复用的推理动作，表示为三元组

$$p=(n,\sigma,d)$$

其中 $n$ 是名称，$\sigma$ 是类型化的输入/输出签名，$d$ 是自然语言描述。

抽象本身与实现无关；本文把它实例化为**伪工具**：注册在 ReAct 动作空间里的类型化 callable，**函数体里没有任何手写的任务逻辑**。调用时，运行时参数与 docstring $d$ 被格式化进一个 LLM prompt，LLM 的回复被解析成声明的输出类型返回给智能体。

**签名 / 描述的职责分离**（本文最巧妙的设计）：
- $\sigma$ 由任务族 prompt 固定（例如 MuSR 是 $(\texttt{narrative},\texttt{focus})\to\texttt{str}$），**约束智能体的调用接口**——必须提供哪些参数、期望拿回什么类型；
- $d$ 承载任务特定语义。

正是这个拆分让抽象对"推理"有用：像 `verify_alibi_consistency` 这样**没有干净确定性对应物**的操作，可以完全用一段 docstring 表达，而不必承诺一个显式的 Python 实现。

**组合方式**：原语库 $\mathcal{L}=\{p_1,\dots,p_K\}$，$|\mathcal{L}|\leq K$。部署时把 $\mathcal{L}\cup\{\textsc{finish}\}$ 注册为智能体的动作空间，跑标准 ReAct 循环。**库定义了有哪些推理动作可用；智能体仍然逐实例决定调用哪些、以什么顺序调用。**（作者称这个设定为 canonical configuration：只有归纳原语加 finish，无其他工具，且原语描述不复制进 system prompt。）

### 方法框架

![[2606.02994_fig2_pipeline.png|900]]

> 图2：推理原语归纳流水线。输入 ReAct rollout 语料，四阶段输出库 $\mathcal{L}$：按正确性过滤 → 抽取逐步 `Thought` 字符串 → 经两次 LLM 调用归类合并为规范推理动作 → 合成 top-$K$ 为类型化原语。整条配方只有 2 个自由参数（$K,m$）、3 个 LLM prompt，且全基准共用一套配置。

**Algorithm 1 · 四个阶段**

设 $\mathcal{T}=\{t_1,\dots,t_N\}$ 是任务族 $F$ 上的 ReAct rollout 语料，每条 rollout
$t=((\textit{Th}_1,A_1,O_1),\dots,(\textit{Th}_L,A_L,O_L))$。

1. **Filter**：只保留最终答案与真值一致的 rollout，$\mathcal{T}^{+}=\{t:\textsc{Correct}(t)\}$。
2. **Extract**：**丢弃 action 与 observation，只保留逐步 `Thought` 字符串**，得到自然语言推理子步的平铺语料 $\mathcal{I}$。
3. **Categorize and merge**：用一次 LLM 调用给每条 thought 打一个 3–6 词的推理动作标签（如 "verify alibi consistency"）。若标签集超过 10 个不同值，再用一次 LLM 调用把同义标签聚成 5–10 个规范类别。**这是唯一的去冗余步骤。**
4. **Top-$K$ synthesis**：按频次排序规范类别。对支持度不低于 $m$（默认 $m=3$）的类别 $c$，无放回均匀采样至多 5 条代表性 thought，提示 LLM 生成原语名 $n$ 与 docstring $d$。产出 $K$ 条原语或没有类别再满足支持度阈值时停止。**签名 $\sigma$ 是固定的，只生成 $n$ 和 $d$。**

### 为什么归纳能超过源智能体（本文的核心机制解释）

合成阶段执行了一次**隐式聚合（implicit aggregation）**：对每个类别，LLM 看到的是一个规范类别标签 + 若干条来自**成功** rollout 的代表性 thought，并据此写下一份**语料级规格（corpus-level specification）**，说明这个动作"应该完成什么"。

而源 ReAct 智能体是在**逐实例的局部上下文**下临场重建每个动作——它可能在某些实例上执行正确、在另一些上执行错误。部署时调用一个稳定命名的子例程，等于**用一份规格替换了逐实例重建**。

> **关键推论**：当源智能体高方差时（如 NBA——长规则摘录让多步推理很脆），这个差距会被放大。这解释了为什么 NBA 的增益最大（+44pp）。

## 实验结果

### 实验设置

**基准（3 个任务族 6 个子任务）**

| 任务族 | 子任务 | n | 说明 |
|--------|--------|---|------|
| MuSR | murder mystery | 100 | 从嫌疑人、不在场证明、证据中找凶手 |
| MuSR | object placement | 106 | 心智理论式信念追踪 |
| MuSR | team allocation | 100 | 软偏好分配，最小化总不满意度（无解能满足全部偏好） |
| RuleArena | NBA | 66 | 判定阵容操作是否符合 NBA 劳资协议（约 5KB 摘录载入 prompt），数值误差 1% 内算对 |
| NatPlan | meeting planning | 100 | 在可用性与地点约束下排会 |
| NatPlan | trip planning | 96 | 多程行程规划（所有方法 <10%，排除出方法比较） |

**基线（每个针对一种替代解释）**：Zero-shot CoT（agent loop 是否必要）、ReAct（轨迹来源，任何归纳结构是否胜过源）、Hand-designed primitives（专家手写 2–3 个原语的固定 Python 流水线，检验发现能否媲美专家设计）、AWM（离线单一静态工作流，检验自然语言工作流指南能否匹敌类型化推理子例程）、Program-of-Thoughts（code-as-reasoning 是否更强范式）。

**默认配置（Variant A）**：$K=5$、$m=3$，动作空间 = 归纳库 ∪ {finish}，轨迹过滤只留正确 rollout，原语描述只在调用时出现（在工具注册表里，不进 system prompt）。主结果用贪心解码（temperature 0），backbone DeepSeek-V3。

### 主实验结果（Table 1，测试集准确率 %，DeepSeek-V3）

| 方法 | MuSR murder | MuSR object | MuSR team | RuleArena NBA | NatPlan meeting | NatPlan trip |
|------|-------------|-------------|-----------|---------------|-----------------|--------------|
| Chain-of-Thought | 60.0 | 39.6 | **65.0** | 48.5 | 22.0 | 0.0 |
| ReAct（源智能体） | 45.0 | 50.0 | 38.0 | 30.3 | 7.0 | 2.1 |
| Hand-designed | 69.0 | 58.5 | 51.0 | 72.7 | 14.0 | 4.2 |
| Agent Workflow Memory | 47.0 | 53.8 | 36.0 | 59.1 | 21.0 | **7.3** |
| Program-of-Thoughts | 67.0 | 60.4 | **69.0** | 72.7 | 9.0 | 2.1 |
| **Induced（本文）** | **75.0** | **68.9** | 68.0 | **74.2** | **29.0** | 5.2 |

### 结论1：归纳超过其来源（最核心的信号）

![[2606.02994_fig3_exceed_source.png|900]]

> 图3：源 ReAct 智能体 vs 归纳库。murder 45→75（+30）、object 50→69（+19）、team 38→68（+30）、NBA 30→74（**+44**）、meeting 7→29（+22）、trip 2→5（+3）。**全部配对-Δ 置信区间严格为正。**

这是本文与工作流/技能级 trace 归纳分野最尖锐之处。两个机制叠加：**归纳跨多条成功 rollout 聚合，产出语料级规格**；**部署用稳定命名子例程调用替代临场重建**。

### 结论2：发现媲美甚至超过专家设计

专家手写分解 vs 归纳库：murder 69→75（+6）、object 59→69（+10）、**team 51→68（+17，显著）**、NBA 73→74（+2）、**meeting 14→29（+15，显著）**、trip 4→5（+1）。murder / object / NBA 的差异落在 95% bootstrap CI 内。

**为什么在 team 和 meeting 上专家分解输了**：这两个是软约束任务，推理不是线性的 parse → plan → check 流水线，而是在部分约束、权衡、约束违反之间来回重排的动作序列——**专家分解必须先验地预判这些动作，而归纳直接从成功解题的智能体轨迹中发现它们**。

### 结论3：成本与其他对照

- 对 AWM：在每个可比 cell 上准确率相当或更高，4 个 cell 显著改善，且平均推理成本更低。
- 对 Program-of-Thoughts：6 个 cell 中 5 个持平，meeting planning 显著改善。
- 对 zero-shot CoT：在 CoT 离饱和最远的 4 个 cell 中有 3 个显著大幅提升（murder +15、object +29、NBA +26pp）。
- **对 Self-Consistency@N=20**：同 backbone 20 倍算力扩展，SC 在 MuSR murder 只到 66.0%、object 45.3%，分别比本方法低 9pp 和 24pp。**说明这不是"多花算力"能复现的收益**。

### 多模型泛化（Table 2）

换到更小更弱、且来自不同模型族的 Gemini Flash Lite，用它同时作为轨迹源和测试时智能体，流水线、超参、prompt 全不变：

| 任务 | Lite ReAct | Lite Induced | Δ |
|------|-----------|--------------|---|
| MuSR murder | 33.0 | 51.0 | **+18.0** |
| MuSR team | 47.0 | 53.0 | +6.0 |

"归纳超过来源"的方向在两个模型族上都成立，不依赖特定 backbone。

### 其他附录中的稳健性检查

- Table 4：$K$ 敏感性扫描——最优值任务相关（$K=3$ 在 murder/object 上更好）。
- Table 5：MuSR 上的 2×2 部署因子实验（轨迹过滤：任意 vs 只留正确；描述是否进 system prompt）。
- Table 6：跨随机种子的均值 ± 样本标准差。
- Table 7：NatPlan 上的跨评审一致性——DeepSeek-V3 与 Gemini Flash Lite 两个 judge 在 296 个案例上一致率 **96.6%**。
- Table 10/11：95% bootstrap CI 与配对-Δ 检验。

> 评：这套稳健性检查在同类工作里算做得相当扎实的——尤其是把 LLM-judge 换成另一家模型做交叉验证。

## 深度分析

### 研究价值评估

#### 理论贡献

- **贡献1：把"trace 归纳 = 蒸馏"这个默认前提打破**
  - 创新点：明确论证并实证 trace 归纳可以**超过**源策略，机制是"跨轨迹隐式聚合产出语料级规格" vs "逐实例临场重建"。
  - 学术价值：此前 AWM/ASI 隐含假设归纳产物的上界是源智能体的行为。本文说明当源高方差时，聚合本身就是增益来源。
  - 影响范围：直接改变"该用多强的模型产生轨迹"这一工程决策——**弱模型的轨迹也可能归纳出强库**（Gemini Lite 自归纳 +18pp 就是证据）。

- **贡献2：伪工具（pseudo-tool）这一抽象**
  - 创新点：签名固定 + docstring 承载语义 + LLM 在调用时解释。让"无法确定性实现的推理动作"也能被工具化。
  - 与 Code as Policies 的关系：后者确定性执行合成的 Python；本文把 docstring 绑定到 LLM dispatch。

#### 实际应用价值

- **场景1：没有明显工具接口的推理型任务**（叙事推演、规则判定、软约束规划）
  - 适用性：高。这正是 SkillDisCo 那类"必须能编译成可执行代码"的方法覆盖不到的区域。
  - 优势：无需领域专家设计动作词汇表。
- **场景2：低成本提升现有 ReAct 系统**
  - 成本极低：一遍归纳、3 个 prompt、2 个超参，不改权重、不改 agent 框架。

#### 领域影响

- **短期**：给"trace → 结构化产物"这条线提供了一个极强的低成本基线，同时给出"归纳能超源"的可复现证据。
- **中期**：伪工具可能成为推理型任务的标准技能载体，与 SkillDisCo 式的可执行技能形成互补的两极。
- **长期**：如果"跨任务族归纳"（作者列为 open problem）能做通，就有可能出现通用的"推理动作词汇表"预训练。

### 方法优势详解

#### 优势1：极简即优势
- 2 个自由参数、3 个 prompt、全基准一套配置、无 benchmark 特定代码、单遍无迭代。
- 这让"归纳超过源"的结论更可信——不可能是调参调出来的。

#### 优势2：只保留 Thought，丢弃 Action/Observation
- 这是与所有既有 trace 归纳工作最反直觉的一步：**大家都在挖动作序列，本文只挖思考文本**。
- 理由：推理型任务的可复用结构在推理空间，不在动作空间。ReAct 智能体只配了通用 search/lookup 工具，动作序列本身没有任务信息量。

#### 优势3：产物人类可读、可逐条审计
- 作者在 Broader Impact 中明确：部署者可以检视每条原语的意图、编辑 docstring 修正系统性偏差、移除不可信的原语。
- 这是相对 STIR（激活 steering）的显著优势。

### 局限性分析

#### 局限1：算术密集任务需要外部工具（作者自述）
- **描述**：伪工具由 LLM 解释 docstring 实现，在长确定性算术链上（RuleArena airline 行李费、tax 计算）任一步生成错误都会沿链放大，simulate-only 配置甚至**低于 zero-shot CoT**。
- **缓解**：混合扩展——算术走 Python helper，抽取与规则选择仍用 docstring 的自然语言接口，可恢复到 CoT 水平（Appendix）。
- **开放问题**：自动判定哪些原语需要确定性函数体，尚未解决。

#### 局限2：跨任务族迁移完全未探索（作者自述）
- 每个任务族归纳一个库，只在族内评测。测试分布换族就要重新归纳。
- "在异质轨迹语料上归纳一次、跨多个测试族部署"是自然的下一步。

#### 局限3：会把系统性错误一起归纳进去（作者自述）
- 同一个跨轨迹聚合机制，也会保留在多条成功 rollout 中反复出现的系统性偏差。
- **这一点与 GovMem（arXiv:2607.02579）的核心警告完全吻合**：跨 trace 的重复观测不等于独立证据，可能来自共享 prompt 或共享来源。本文只按频次排序，没有做依赖感知的支持度估计——**这是它与 GovMem 结合的最大空间**。

#### 局限4（本人补充）：只在 6 个子任务上评测，且其中 1 个被排除
- NatPlan trip 上所有方法都 <10%，被排除出方法比较；NatPlan calendar 因 CoT 已达 86% 被排除。实际可比 cell 只有 5 个。
- 三个任务族都是"文本推理"型，没有涉及真实环境交互，因此"这套方法在多大范围内成立"仍不清楚。

#### 局限5（本人补充）：MuSR team 上没赢 PoT
- Induced 68.0 vs Program-of-Thoughts 69.0、CoT 65.0。摘要强调 "+30pp over ReAct"，但真正的强基线是 PoT/CoT，此处并未领先。选择 ReAct 作对照虽然逻辑正当（它是轨迹源），但会让读者高估绝对增益。

### 适用性与场景分析

**适用**：无确定性工具接口的推理任务、软约束/权衡型规划、规则判定、需要可审计推理结构的场景。
**不适用**：长确定性算术链、已被 zero-shot CoT 饱和的任务、需要跨任务族泛化的场景。

## 与相关论文对比

### AWM（Agent Workflow Memory）

| 对比维度 | AWM | Reasoning Primitive Induction |
|----------|-----|-------------------------------|
| 归纳粒度 | 整条工作流 | 单个推理动作 |
| 产物形式 | 自然语言工作流指南 | 类型化伪工具（签名 + docstring） |
| 部署方式 | 固定工作流 | ReAct 循环自由组合 |
| MuSR murder | 47.0 | **75.0** |
| MuSR team | 36.0 | **68.0** |
| RuleArena NBA | 59.1 | **74.2** |
| 推理成本 | 更高或相当 | 更低 |

- **关系类型**：improves
- **本文改进**：细粒度 + 自由组合 + 类型化接口。

### [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]]（arXiv:2606.26669，同日精读）

| 对比维度 | SkillDisCo | Reasoning Primitive Induction |
|----------|-----------|-------------------------------|
| 原语活在哪 | 环境动作空间（可执行 Python） | 推理空间（LLM 解释的 docstring） |
| 适用场景 | FSM 可定义（导航、Web 自动化） | 无确定性实现的推理任务 |
| 质量闸门 | 留出集执行验证 + 重试 | 只有频次阈值 $m$，**无验证** |
| 跨轨迹合并 | PFSM 子图匹配 + 覆盖率打分 | LLM 标签聚类 + 频次排序 |
| 流程复杂度 | 5 阶段 | 4 阶段单遍，3 个 prompt |
| 是否超过源 | 是（Qwen3.5-9B 98.5% > GPT-4o 96.3%） | 是（+44pp on NBA） |

- **关系类型**：complementary（互补的两极）
- **联合启示**：两篇独立工作都观察到"归纳库超过归纳者"。**SkillDisCo 靠编译验证保证质量，本文靠频次 + 成功过滤**——后者更轻但更脆，缺少拒绝机制。把 SkillDisCo 的 Stage 5 验证接到本文的伪工具上，是很自然的组合。

### [[20_Research/Papers/AgentSkill/From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]]

- **关系类型**：related
- EvoSOP 把原子动作合成为 SOP 高阶工具并做生命周期管理；本文的原语是推理级而非动作级，且不做迭代进化。两者在"是否需要确定性实现"这一点上正好分居两端。

### ASI / SkillWeaver / STIR

- **ASI**：挖 Python 技能作为动作空间程序 —— 环境接地，本文非接地。
- **SkillWeaver**：强智能体合成 API 供弱智能体 —— 跨智能体迁移；本文证明**同一个智能体自归纳也能超越自己**。
- **STIR**：发现潜在原语后注入为激活层 steering —— 不可读；本文可读可编辑。

## 技术路线定位

### 所属技术路线

**非参数化经验复用**中的**推理空间原语归纳**分支。特点：
- 不改权重、不做 RL；
- 产物是人类可读、可逐条审计的类型化 callable；
- 归纳一次、部署即用（single pass）。

### 技术路线发展历程

```
ReAct（自由形式推理）
      ↓
Self-Discover / Decomposed Prompting（人工推理结构）
      ↓
AWM / ASI / SkillWeaver（轨迹 → 工作流 / 可执行技能）
      ↓
Reasoning Primitive Induction（轨迹 → 推理动作词汇表）  ← 本文
      ↓
未来：跨任务族归纳 / 混合确定性-伪工具 / 与写入治理结合
```

### 本文在技术路线中的位置

- **承上**：继承 AWM 的"从轨迹归纳"框架，继承 Code as Policies 的"合成 callable"设计模式。
- **启下**：给出了"归纳可超源"的第一组严格证据（配对-Δ CI 严格为正），并把推理空间划为独立的归纳目标。
- **关键节点**：把 trace 归纳从"蒸馏"重新定义为"结构浮现（surfacing structure）"。

## 未来工作建议

### 作者建议的未来方向
1. **混合归纳流水线**：自动决定哪些原语需要确定性函数体 —— 价值高、可行性中等。
2. **跨任务族归纳**：在异质轨迹语料上归纳一次、跨多族部署 —— 价值极高、难度高。

### 基于分析的未来方向

1. **给伪工具加执行验证闸门**
   - 动机：当前只按频次筛，没有任何"这条原语是否真的有用"的检验；作者自己也承认系统性偏差会被合成进去。
   - 可能方法：借 SkillDisCo 的留出集验证 + GovMem 的依赖感知支持度，把"高频"换成"高频且独立且有增益"。
   - 预期成果：消除偏差原语，并给出每条原语的边际贡献。

2. **失败轨迹的负向利用**
   - 当前 Filter 只留正确 rollout。反过来，从失败轨迹中挖"反复出现但导致失败的推理动作"，可以生成**禁用条件（contraindications）**——正好补上 Anything2Skill 的 skill contract 里那一栏。

3. **解释 $K$ 的任务相关性**
   - Table 4 显示 $K=3$ 在 murder/object 上更好。什么决定了一个任务族的"推理词汇表容量"？这个问题本身很有意思。

4. **在真实交互环境上验证**
   - 目前三个任务族都是文本推理。在 WebArena/ALFWorld 这类环境上跑一次，就能直接与 SkillDisCo 对话。

## 我的综合评价

### 总体评分

**8.7/10** —— 想法锋利（只挖 Thought）、方法极简（2 参数 3 prompt）、结论反直觉且被严格统计支撑（配对-Δ CI、跨 judge 一致性 96.6%、跨模型族复现）。扣分在评测面窄（5 个可比 cell、全是文本推理）、缺乏质量闸门、以及摘要选 ReAct 作对照会放大观感增益。

### 分项评分

| 评分维度 | 分数 | 评分理由 |
|----------|------|----------|
| 创新性 | 9/10 | "只挖 Thought、产出伪工具、归纳超源"三点都是新的；伪工具抽象填补了不可确定性实现的空白 |
| 技术质量 | 8/10 | 流水线设计干净，形式化恰到好处；但缺少任何验证/拒绝机制，只靠频次 |
| 实验充分性 | 9/10 | 5 个基线各针对一种替代解释，bootstrap CI、配对-Δ、跨种子、跨 judge、跨模型族全做了；扣分在可比 cell 只有 5 个 |
| 写作质量 | 9/10 | 论证链条极清晰；"why this can exceed its source"一段的机制解释写得非常好 |
| 实用性 | 9/10 | 落地成本极低，任何跑 ReAct 的系统都能一天内试出来 |

### 重点关注

**值得关注的技术点**
1. **只保留 Thought、丢弃 Action/Observation** —— 与主流做法反向，且是推理型任务的关键。
2. **签名固定 + docstring 生成**的职责拆分 —— 直接可抄。
3. **"隐式聚合"的机制解释** —— 解释了为什么归纳能超源，是本文最有理论味的一段。
4. **SC@N=20 对照** —— 排除"只是多花算力"这一替代解释，方法论值得学习。
5. **Broader Impact 里对偏差合成的自我警告** —— 与 GovMem 的结论形成跨论文互证。

**需要深入理解的部分**
- Appendix C 的部署变体 A–D 与 $K$ 扫描细节。
- Appendix 中完整的原语库 gallery（看真实生成的 docstring 长什么样）。

## 我的笔记

%% 用户可以在这里添加个人阅读笔记 %%

## 相关论文

### 直接相关
- [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — 互补的另一极：可执行技能 vs 推理伪工具
- [[20_Research/Papers/AgentSkill/From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]] — 动作级 SOP 合成 + 生命周期管理

### 背景相关
- AWM (Agent Workflow Memory) — 最近的方法级表亲，主要对比对象
- ASI (Agent Skill Induction) / SkillWeaver — 环境接地的技能归纳
- Code as Policies — 伪工具设计模式的最近先例
- Self-Discover / Decomposed Prompting / Plan-and-Solve — 人工推理结构

### 同期相关（2026-07-27 阅读报告）
- [[2026-07-27阅读报告]] — 今日课题「从 agent trace 提炼 policy/skill」的完整精筛
- When Not to Write Memory / GovMem (arXiv:2607.02579) — 本文自述局限（偏差被合成）的正面解法

## 外部资源

- arXiv 摘要页：https://arxiv.org/abs/2606.02994
- PDF：https://arxiv.org/pdf/2606.02994

> [!tip] 关键启示
> 从 trace 提炼产物**可以超过产生它的智能体**——机制是"跨多条成功轨迹聚合出语料级规格"替代了"逐实例临场重建"。源智能体方差越大，这个差距越大（NBA +44pp）。所以 trace 归纳不是蒸馏，是**把智能体生成过但没能稳定部署的结构浮现出来**。

> [!warning] 注意事项
> - 只按频次筛选，无任何验证闸门；反复出现的系统性偏差会被原样合成进原语
> - 长确定性算术链上会低于 zero-shot CoT，必须混合 Python helper
> - 每个任务族要重新归纳，跨族迁移未验证
> - 真正的强基线是 CoT/PoT 而非 ReAct；MuSR team 上并未领先 PoT

> [!success] 推荐指数
> ⭐⭐⭐⭐⭐ 强烈推荐。做「trace → skill」的人应该把它和 SkillDisCo 放在一起读：一个证明结构表示重要（SkillDisCo），一个证明聚合本身就是增益（本文）。
