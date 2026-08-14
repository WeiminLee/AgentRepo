---
date: "2026-07-27"
paper_id: "arXiv:2606.26669"
title: "SKILL-DISCO: Distilling and Compiling Agent Traces into Reusable Procedural Skills"
authors: "Zhongxin Guo, Danrui Qi, Hanwen Gu, Peng Cheng, Yongqiang Xiong"
domain: "自进化智能体"
tags: ["论文笔记", "自进化智能体", "技能提炼", "轨迹蒸馏", "程序性记忆", "PFSM", "SkillDisCo", "ALFWorld", "WebArena", "技能编译"]
quality_score: "8.5/10"
created: "2026-07-27"
updated: "2026-07-27"
status: analyzed
---

# SKILL-DISCO: Distilling and Compiling Agent Traces into Reusable Procedural Skills

## 核心信息

- **论文标题**：SKILL-DISCO: Distilling and Compiling Agent Traces into Reusable Procedural Skills
- **框架名称**：SkillDisCo（**Dis**tillation + **Co**mpilation）
- **作者**：Zhongxin Guo、Danrui Qi、Hanwen Gu、Peng Cheng、Yongqiang Xiong
- **机构**：--（源码 `.tex` 未包含 affiliation 字段）
- **arXiv 编号**：arXiv:2606.26669
- **发布时间**：2026-06-25
- **投稿模板**：ACL 系列（`acl.sty`，preprint 模式）
- **链接**：[arXiv](https://arxiv.org/abs/2606.26669) | [PDF](https://arxiv.org/pdf/2606.26669)
- **研究领域**：从 agent trace 提炼可复用技能 / 程序性技能发现
- **一句话概括**：把成功轨迹视为一张未知状态转移图上的路径，将「程序性技能」形式化为**可参数化的控制流子图（PFSM subgraph）**，先跨轨迹蒸馏出高覆盖的共享结构，再编译成可调用、可执行、可验证的 Python 技能。

## 摘要翻译

**英文原文：**
> Agents often repeatedly solve similar task instances from scratch, leading to unnecessary reasoning cost and long execution traces. Prior work has explored workflow reuse and executable skill induction, but it remains unclear which task scenarios admit procedural skills and how the shared procedural structure should be represented across successful traces. We study this problem in FSM-defined scenarios, where successful traces can be viewed as paths in an unknown transition graph, and formulate procedural skills as reusable parameterized control-flow subgraphs. Based on this view, we introduce SkillDisCo, a distillation-and-compilation framework that distills reusable PFSM subgraphs from successful traces and compiles them into callable, executable, and verifiable procedural skills. Experiments on ALFWorld and WebArena show that SkillDisCo improves success rates and reduces agent turns across benchmarks and model scales, demonstrating the benefits of representing shared experience as reusable execution structures.

**中文翻译：**
智能体常常从零开始反复求解相似的任务实例，造成不必要的推理开销与冗长的执行轨迹。已有工作探索过工作流复用与可执行技能归纳，但**哪些任务场景才适合抽出程序性技能**、以及**跨成功轨迹的共享程序结构应当如何表示**，仍不清楚。本文在「FSM 可定义场景」下研究该问题——此类场景中成功轨迹可视为一张未知状态转移图上的路径——并把程序性技能形式化为**可复用的参数化控制流子图**。基于这一视角，我们提出 SkillDisCo：一个"蒸馏 + 编译"框架，先从成功轨迹中蒸馏出可复用的 PFSM 子图，再把它们编译成可调用、可执行、可验证的程序性技能。ALFWorld 与 WebArena 上的实验表明，SkillDisCo 在不同基准与模型规模上同时提升成功率、降低交互轮数，说明把共享经验表示为可复用的执行结构确有收益。

**核心要点提炼：**
- **研究背景**：即便有 CodeAct 这样更强的动作表示，智能体仍在逐个任务独立求解，反复重新发现共享的低层动作模式。
- **研究动机**：现有方法（AWM、ASI）直接让 LLM 从单条成功轨迹合成技能，缺乏"什么该被跨轨迹共享"的显式结构定义，导致技能库碎片化、冗余，捕捉的是表层相似而非可复用的执行逻辑。
- **核心方法**：PFSM 视角 + 五阶段流水线（轨迹规范化 → 子目标级操作抽取 → 跨轨迹聚类合并 → 技能规格化 → 代码合成与验证）。
- **主要结果**：ALFWorld SR 96.3%→99.3%、轮数 −11.3%；WebArena SR 23.9%→29.1%、轮数 −13.1%；技能库从 ASI 的 110 条压到 **5 条**，执行错误率从 75.3% 降到 **0.0%**。
- **研究意义**：证明"提炼产物的结构表示"本身就是性能来源——压缩到 5 条技能反而远好于 43 条按轨迹逐条归纳的技能库。

## 研究背景与动机

### 领域现状

LLM 智能体越来越多地被用于需要多步推理与行动的交互式任务（ReAct、Reflexion、CodeAct、SWE-agent）。即使采用 CodeAct 这类更强的动作表示，智能体依然倾向于**独立求解每个任务实例**，在相关任务间反复重新发现相同的低层动作模式，从而抬高推理成本、拉长执行轨迹、削弱泛化稳健性。

近期的经验复用工作走了两条路：
- **AWM**（Agent Workflow Memory）：从历史轨迹中抽取可复用的**工作流**（自然语言 / 半结构化）。
- **ASI**（Agent Skill Induction）：归纳**可执行技能**，在可验证性与可组合性上优于纯文本工作流。

### 现有方法的局限性

论文明确指出两个"未被言明的前提问题"：

1. **适用范围不清（Q1：哪些场景配得上程序性技能？）** 当任务共享稳定的执行模式时，可复用技能才有意义；对开放式、实例特异的生成任务（写作、阅读理解），"程序性技能"本身就是 ill-defined 的。已有工作从未划定这条边界。

2. **缺乏共享结构的显式定义（Q2：程序性技能该用什么抽象？）** 现有方法直接用 LLM 把成功轨迹合成为技能。**没有"什么应该跨轨迹共享"的结构化标的**，归纳出的技能库就会碎片化、冗余，捕捉到的是单条轨迹的表层相似度，而不是底层可复用的执行结构。

### 研究动机

要让"从 trace 提炼 skill"这件事从**启发式 prompt 工程**变成**有定义的结构发现问题**：先给出提炼的适用边界（FSM 可定义场景），再给出提炼的目标形式（PFSM 子图），最后给出把结构变成可运行工件的编译与验证环节。

## 研究问题

**核心研究问题**：给定一组成功轨迹 $\mathcal{T}^{+}=\{\tau_1,\ldots,\tau_N\}$，如何发现一组程序性技能 $\mathcal{K}=\{K_1,\ldots,K_m\}$，使每个 $K_j$ 都是一个**能在参数绑定下匹配多条轨迹的参数化控制流子图**，并且这些技能可被智能体直接调用执行？

理想技能集需满足三条性质：
- **(i) 覆盖性（Coverage）**：每条技能由多条成功轨迹支撑，而非单次执行的偶然模式；
- **(ii) 效用性（Utility）**：技能捕捉的控制流结构确实有助于到达目标状态；
- **(iii) 紧凑性（Compactness）**：既不过度具体，也不流于平凡通用。

![[2606.26669_fig1_teaser.png|900]]

> 图1：三种经验表示的对比。左：**NL experience**（自然语言经验摘要）——"能抽象，但没有保证"；中：**Prior skill induction**（宏动作模板）——"固定模板，不自适应"；右：**SkillDisCo** 的 PFSM 技能——带观测分支的可执行程序（`if open valid` / `if o not found: go_to(next l)` / `if already open: skip`），"可执行、能随环境自适应"。这张图精准点出本文与 AWM/ASI 的差别：**分支条件**是从 trace 里提炼出来的一等公民。

## 方法概述

### 核心思想

一句话：**先给"共享结构"下定义，再让 LLM 去逼近它。**

- 把执行动态可表示为有限状态、有限动作、确定性转移的场景称为 **FSM-defined scenario**，形式化为 $\mathcal{M} = (\mathcal{S}, \mathcal{A}, \delta, \mathcal{S}_0, \mathcal{S}_{\mathrm{goal}})$。若完整转移图 $G^{*}$ 已知，任务完成就退化为图搜索；现实中 $G^{*}$ 不可得，智能体只能观察到成功轨迹。
- 标准 FSM 路径过于实例特异：同样的控制逻辑，换了物体/位置/中间状态就变成不同路径。于是引入 **Parameterized FSM（PFSM）**：

$$\widetilde{\mathcal{M}} = (\widetilde{\mathcal{S}}, \widetilde{\mathcal{A}}, \Theta, \widetilde{\delta}, \widetilde{\mathcal{S}}_0, \widetilde{\mathcal{S}}_{\mathrm{goal}})$$

其中 $\widetilde{\mathcal{S}}$ 是参数化状态集，$\widetilde{\mathcal{A}}$ 是动作 schema 集，$\Theta$ 是参数空间，$\widetilde{\delta}: \widetilde{\mathcal{S}} \times \widetilde{\mathcal{A}} \times \Theta \rightarrow \widetilde{\mathcal{S}}$ 是确定性的参数化转移函数。每个参数赋值 $\theta \in \Theta$ 把一条参数化转移实例化为一条具体 FSM 转移。

- 每条轨迹经提升函数 $\phi: \tau_i \mapsto \widetilde{G}_i$ 提升为**参数化轨迹图**；一条程序性技能就是能在参数绑定下匹配多个 $\widetilde{G}_i$ 的 PFSM 子图，即 $K_j \preceq \widetilde{G}_i$。

**论文的 Example 1（最能说明问题的例子）**：

两条 ALFWorld 轨迹
- $\tau_1$: `go_to(drawer1) → open(drawer1) → go_to(drawer2) → open(drawer2) → go_to(desk1) → go_to(bed) → take(book) → end`
- $\tau_2$: `go_to(shelf1) → go_to(shelf2) → go_to(drawer1) → open(drawer1) → go_to(drawer2) → open(drawer2) → take(mug) → end`

在标准 FSM 下是两条完全不同的路径（访问位置数量都不同），但共享同一个参数化控制流：

```
repeat  go_to(l)
        if can_open(l) then open(l)
        check_target(l, o)
until   found(o)
then    take(o)
```

**关键点**：$\phi$ 与完整 PFSM 都不可解析获得，SkillDisCo 是在**逼近**它们——用多阶段流水线近似提升函数，再用"能否编译成通过验证的可执行代码"来间接检验结构是否找对了。

### 方法框架

![[2606.26669_fig2_pipeline.png|900]]

> 图2：SkillDisCo 总览。左半 **Distillation**（蓝）三阶段把成功轨迹变成可复用 PFSM 子图；右半 **Compilation**（红）两阶段把子图变成可执行且已验证的技能，产出 Skill Library。

输入：成功轨迹集合 $\mathcal{T}^{+}$；输出：技能库 $\mathcal{K}$。

#### 蒸馏阶段（Distillation）

**Stage 1：轨迹规范化（Trace Normalization）**
- **功能**：把原始 agent 日志转成结构化、可执行的中间表示程序 $p_i$。
- **动机**：原始日志把推理文本、工具调用、观测、动作历史混在一起，**不暴露控制流结构**。
- **产物三要素**：① 原语环境调用及其配对观测；② 任务特定实体（物体、网页元素）的符号变量；③ 重复动作模式与观测条件决策的代码级控制流。
- **实现**：由 LLM 抽取全部已执行动作与观测、保序、在可能处把具体实体替换为带类型的变量，输出一段 Python-like 程序。**注意这不是最终技能**，只是中间表示。

**Stage 2：子目标级操作抽取（Subgoal-level Operation Extraction）**
- **功能**：把规范化程序切成"子目标粒度"的操作，作为技能候选。
- **动机（粒度权衡）**：整条轨迹当一条技能 → 太特异；每个原语动作当一条技能 → 失去复用收益。所以取**中间粒度**。
- **形式**：每个操作 $o=(\nu,\sigma,\mathbf{u},c)$，其中 $\nu$ 是动作导向的标识符，$\sigma$ 是自然语言摘要，$\mathbf{u}=(u_1,\ldots,u_{|o|})$ 是原语操作序列，$c$ 是对应代码片段。
- **过滤规则**：丢弃 $|o|=1$ 的单步片段（那是原语而非程序结构），只保留 $\mathcal{O}_{\mathrm{multi}} = \bigcup_i \{o\in\mathcal{O}_i: |o|\geq 2\}$。

**Stage 3：程序性技能合并（Procedural Skill Consolidation）**
- **功能**：把近似同一个 PFSM 子图的子目标操作聚成一类，每类抽象为一条技能。
- **判据**：即便具体物体、位置、动作长度不同，只要底层参数化执行结构相同就归为一类。
- **复用性打分**：

$$r_k \approx \frac{1}{N}\sum_{i=1}^{N}\mathbb{I}[K_k \preceq \widetilde{G}_i]$$

由轨迹覆盖度与操作统计估计。只有高覆盖簇才被抽象为技能——这就是**"覆盖性"约束的落地方式**，也是它跟 AWM/ASI 逐轨迹归纳的根本区别。

#### 编译阶段（Compilation）

**Stage 4：技能规格化（Skill Specification）**
PFSM 子图只是结构工件，没有调用接口、运行时接地规则、返回协议与失败处理。因此为每条技能生成规格：
1. **签名（signature）**：动作导向的技能名、带默认值的类型化参数、结构化返回类型；
2. **描述（description）**：既是机器可读 docstring，也是给 LLM 看的选择指引；
3. **行为要求（behavioral requirements）**：前置条件、后置条件、声明的副作用；
4. **元数据（metadata）**：技能抽象层级、每次调用摊销的预期原语动作数、继承自 $r_k$ 的置信度分数。

> 这套四元组规格与 [[20_Research/Papers/AgentSkill/From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]] 的 SOP 工具、以及 Anything2Skill 的 skill contract 高度同构，可视为当前"提炼产物 schema"的事实标准。

**Stage 5：合成与验证（Synthesis and Verification）**
- 依据规格合成一段用原语动作实现该行为的 Python 程序 $f_k$；执行时与环境交互并返回结构化输出。
- 在**留出集**上验证三件事：运行时正确性、后置条件满足、动作节省量。
- 失败的技能带反馈重新合成，最多重试 $R$ 次；仍失败则丢弃。
- 最终产物：每条技能都有可供智能体检视、选择、调用的文档化签名。

## 实验结果

### 实验设置

**数据集与划分（严格 induction/evaluation 分离）**

| 数据集 | 类型 | 归纳集 | 评测集 |
|--------|------|--------|--------|
| ALFWorld | 文本家务任务（导航、搜索、物体操作） | 官方 train 采样 200 个任务 | 官方 unseen 划分，134 个任务 |
| WebArena | 自建站点上的真实网页导航 | 812 个任务的前 406 个 | 后 406 个 |

所有基线使用**相同划分**。

**基线**
- 无技能增强：ReAct（AgentBench 实现）、CodeAct
- 离线工作流/技能归纳：AWM$_\text{offline}$、ASI$_\text{offline}$
- 所有技能增强变体都把技能签名与描述追加进 prompt，由 LLM 自行决定是否调用。

**指标**：成功率 SR（↑）、每回合平均轮数 Avg. Turns（↓）。

### 主要结果（RQ1，GPT-4o 归纳 + 执行）

| 方法 | ALFWorld SR (%) ↑ | ALFWorld Turns ↓ | WebArena SR (%) ↑ | WebArena Turns ↓ |
|------|------------------|------------------|-------------------|------------------|
| ReAct | 82.0 | 19.3 | 23.9 | 5.9 |
| CodeAct | 96.3 | 3.6 | 20.0 | 10.9 |
| AWM$_\text{offline}$ | 54.5 | 11.3 | 21.2 | 5.9 |
| ASI$_\text{offline}$ | 47.0 | 11.4 | 24.6 | 5.7 |
| **SkillDisCo + ReAct** | 92.4 (+12.7%) | 8.8 (−54.5%) | **29.1 (+21.6%)** | **5.1 (−13.1%)** |
| **SkillDisCo + CodeAct** | **99.3 (+3.1%)** | **3.2 (−11.3%)** | 22.9 (+14.8%) | 8.5 (−22.0%) |

三点结论：
1. **成功率全面最高**：ALFWorld 96.3→99.3；WebArena 23.9→29.1，比 ASI$_\text{offline}$ 高 4.5 个绝对点。
2. **轮数一致下降**：ALFWorld −54.5% / −11.3%，WebArena −13.1% / −22.0%。
3. **与不同智能体互补**：同一技能库同时提升 ReAct（自然语言推理）与 CodeAct（代码输出），说明它是**智能体无关的增强层**。

> ⚠️ 一个值得注意的现象：**AWM 和 ASI 的离线版在 ALFWorld 上反而远差于裸 CodeAct**（54.5 / 47.0 vs 96.3）。这正是论文要论证的"碎片化技能库反噬"效应——加了坏技能比不加更糟。

### 跨模型迁移（RQ2）

用 GPT-4o 归纳的技能库**不作任何修改**部署到其他模型：

| 模型 | ALFWorld Van.→+Sk. (Δ) | ALFWorld Turns Δ | WebArena Van.→+Sk. (Δ) | WebArena Turns Δ |
|------|------------------------|------------------|------------------------|------------------|
| Qwen3.5-4B | 61.2 → 91.0 (+48.8%) | −44.4% | 10.1 → 18.7 (**+85.3%**) | −20.4% |
| Qwen3.5-9B | 54.5 → **98.5 (+80.8%)** | −68.2% | 21.2 → 23.9 (+12.8%) | −12.0% |
| GPT-4o | 96.3 → 99.3 (+3.1%) | −11.3% | 23.9 → 29.1 (+21.6%) | −13.1% |
| GPT-4o-mini | 71.6 → 94.8 (+32.3%) | −38.0% | 18.0 → 18.0 (±0.0%) | −7.7% |
| GPT-5-chat | 91.0 → 98.5 (+8.2%) | −34.6% | 32.5 → 37.0 (+13.7%) | −8.6% |
| GPT-5-mini | 91.8 → 98.5 (+7.3%) | −33.3% | 32.5 → 33.7 (+3.8%) | −10.1% |

**最有价值的一条**：Qwen3.5-9B 用 GPT-4o 归纳的技能库在 ALFWorld 达到 **98.5%，超过了归纳者 GPT-4o 自身的 96.3%**，且成本远低。作者把这称为**程序性知识的蒸馏与迁移**（procedural-knowledge distillation and transfer）——技能库成了把强模型的程序性知识搬到小模型上的载体。

### 技能使用与执行可靠性（RQ3）

| Bench | Method | #Sk | Turns ↓ | Sk. turns | Avg. prim. steps | Max prim. steps | Err. (%) ↓ |
|-------|--------|-----|---------|-----------|------------------|-----------------|------------|
| ALFWorld | ASI$_\text{offline}$ | 110 | 11.4 | 1.4 | 0.2 | 10 | 75.3 |
| ALFWorld | **SkillDisCo** | **5** | **3.2** | 2.6 | 5.6 | 33 | **0.0** |
| WebArena | ASI$_\text{offline}$ | 146 | 5.5 | 1.3 | 2.5 | 8 | 33.9 |
| WebArena | **SkillDisCo** | **20** | **5.1** | 1.0 | 2.8 | 36 | **21.5** |

- **紧凑高覆盖**：技能数 5 vs 110（ALFWorld）、20 vs 146（WebArena），而每次调用折叠的原语步数更多（5.6 vs 0.2；2.8 vs 2.5），最大压缩步数 33/36 vs 10/8。
- **验证过的技能执行更可靠**：执行错误率 75.3% → **0.0%**（ALFWorld）、33.9% → 21.5%（WebArena）。收益不只来自"调用了技能"，而来自"调用了**能可靠执行**的技能"。

### 消融实验（RQ4，ALFWorld + CodeAct + GPT-4o）

| 配置 | #Sk | SR (%) | Turns |
|------|-----|--------|-------|
| A1：去掉蒸馏（按轨迹逐条归纳） | 43 | 53.0 (−46.6%) | 11.5 |
| A2：去掉编译（只输出自然语言过程描述） | NA | 97.0 (−2.3%) | 3.6 |
| **完整 SkillDisCo** | **5** | **99.3** | **3.2** |

- **蒸馏是成功率的主要来源**：去掉跨轨迹合并后技能库反而更大（43 条），SR 从 99.3% 崩到 53.0%，轮数 3.2→11.5。原因是库里全是重叠的、轨迹特异的变体，**技能选择变难**，导致调错变体或退回长的开环执行。
- **编译主要改善执行紧凑度**：只输出自然语言过程描述时 SR 仅小幅下降（99.3→97.0），但每回合必须把完整过程文本留在上下文里，token 膨胀。

## 深度分析

### 研究价值评估

#### 理论贡献

- **贡献1：划定了"技能提炼"的适用边界（C1）**
  - 创新点：明确 FSM-defined scenario 是程序性技能有定义的前提——有限状态、有限动作、确定性转移。
  - 学术价值：此前这个领域一直默认"任何 agent 任务都能提炼技能"，本文第一次把范围写清楚，并在 Limitations 中承认对纯 NLP 任务（文本生成、阅读理解）无效。
  - 影响范围：为后续工作提供了"这个场景该不该做技能提炼"的判断依据。

- **贡献2：给"共享结构"一个可操作的形式定义（C2）**
  - 创新点：程序性技能 = 可在参数绑定下匹配多条轨迹的 PFSM 子图 $K_j \preceq \widetilde{G}_i$，并给出覆盖率打分 $r_k$。
  - 学术价值：把"哪条 trace 值得提炼"从 LLM 的主观判断变成**跨轨迹匹配频次**这一可量化目标。
  - 与既有工作的差别：AWM/ASI 是"每条成功轨迹 → 一条技能"，本文是"多条轨迹的公共子结构 → 一条技能"。

#### 实际应用价值

- **场景1：有明确状态机的 GUI / Web / 工具链自动化**
  - 适用性：高。这些环境天然满足 FSM 假设，且重复模式密集。
  - 优势：技能库压到个位数，选择歧义小，执行错误率可降到 0。
- **场景2：把强模型的程序性知识迁移到小模型**
  - 适用性：高，且经济价值直接。Qwen3.5-9B + GPT-4o 技能库 = 98.5%，超过 GPT-4o 本身。
  - 潜在影响：为"用一次强模型归纳、长期用小模型执行"提供了实证支撑。

#### 领域影响

- **短期**：给 trace→skill 这条线提供了强基线与清晰的对照实验（尤其是 A1 消融）。
- **中期**：PFSM 子图这一表示可能成为技能库的标准中间表示，替代自由文本工作流。
- **长期**：如果 PFSM 抽取能扩展到非确定性/部分可观测环境，就打通了通用的"经验 → 程序"路径。

### 方法优势详解

#### 优势1：把"提炼质量"变成结构约束而非 prompt 技巧
- **描述**：覆盖性通过 $r_k$ 显式打分，紧凑性通过丢弃 $|o|=1$ 片段与聚类合并保证。
- **实验验证**：A1 消融——去掉合并后技能数 43、SR 53.0%，是全文最有力的一组对照。
- **对比分析**：ASI 的 110/146 条技能库 vs SkillDisCo 的 5/20 条，且错误率 75.3%→0.0%。

#### 优势2：编译 + 留出集验证形成质量闸门
- **描述**：只有通过运行时正确性、后置条件、动作节省三项验证的技能才进库，失败可带反馈重试 $R$ 次。
- **技术基础**：技能规格里的前置/后置条件为验证提供了可判定的判据。
- **意义**：这与今日阅读报告中 GovMem（[[2026-07-27阅读报告]]）"写入前需要证据治理"的结论互为呼应——**提炼流水线必须自带拒绝机制**。

#### 优势3：技能带观测分支，而非固定宏动作
- **描述**：图1 右侧显式展示 `if open valid` / `if o not found: go_to(next l)` / `if already open: skip`。
- **对比**：ASI/AWM 的宏动作模板是线性的、不自适应；PFSM 技能能按观测走不同分支，因而在环境变化时不会整体失效。

### 局限性分析

#### 局限1：只适用于程序性任务（作者自述）
- **描述**：对纯 NLP 任务（文本生成、阅读理解）无收益，因为成功依赖语言理解而非可执行过程。
- **影响**：把方法的适用面限制在导航、网页自动化、工具使用这类环境。
- **可能方案**：需要为"软性程序"（如写作套路）找到另一种共享结构定义。

#### 局限2：流水线质量强依赖编译器 LLM 的能力（作者自述）
- **描述**：整条流水线（规范化、抽取、聚类、代码合成）都由 LLM 承担；模型能力不足时会产出错误或过度具体的技能。
- **影响**：小模型无法自举——只能做"强模型归纳、小模型执行"，不能"小模型自我提炼"。
- **佐证**：这与 EvoClawBench 的负面结论一致（弱运行时自提炼会崩溃）。

#### 局限3：只有成功轨迹提供蒸馏信号（作者自述）
- **描述**：失败轨迹完全不被利用。在连前沿模型都很少成功的域，语料会稀疏到无法做语料级抽取。
- **可能方案**：与 From Agent Failures to Text Policies 的失败归因思路结合，是一个自然的补齐方向。

#### 局限4（本人补充）：FSM/确定性转移假设偏强
- WebArena 的收益（+21.6%）远小于 ALFWorld（+3.1% 但基线已 96.3%，绝对错误率下降 81%），且 WebArena 执行错误率仍有 21.5%，说明**真实网页环境并不严格满足确定性转移**，PFSM 的近似质量随环境噪声下降。

#### 局限5（本人补充）：WebArena 上 CodeAct 组合反而更弱
- SkillDisCo+CodeAct 在 WebArena 只有 22.9%，低于 SkillDisCo+ReAct 的 29.1%。论文选了每个基准上更强的组合来做迁移实验，但没有解释这种智能体-环境交互效应，"智能体无关增强层"的说法因此打了折扣。

### 适用性与场景分析

**适用**：ALFWorld 式的具身文本环境、Web/GUI 自动化、有稳定 SOP 的企业流程、CLI/工具链编排。
**不适用**：开放式内容生成、单轮问答、每次都需要全新推理路径的科研探索类任务。

## 与相关论文对比

### AWM（Agent Workflow Memory）

| 对比维度 | AWM | SkillDisCo |
|----------|-----|------------|
| 提炼粒度 | 每条成功轨迹 → 一条工作流 | 多条轨迹的公共子结构 → 一条技能 |
| 产物形式 | 文本/半结构化工作流 | 带签名与前后置条件的可执行 Python |
| 质量闸门 | 无显式验证 | 留出集验证 + 最多 $R$ 次重试，不过则丢弃 |
| ALFWorld SR | 54.5%（低于裸 CodeAct 96.3%） | 99.3% |

- **关系类型**：improves
- **本文改进**：把"逐轨迹归纳"换成"跨轨迹结构合并"，直接解决库碎片化。

### ASI（Agent Skill Induction）

| 对比维度 | ASI$_\text{offline}$ | SkillDisCo |
|----------|---------------------|------------|
| 技能库规模 | 110（ALFWorld）/ 146（WebArena） | 5 / 20 |
| 每次调用折叠原语步数 | 0.2 / 2.5 | 5.6 / 2.8 |
| 执行错误率 | 75.3% / 33.9% | 0.0% / 21.5% |
| 是否带观测分支 | 否（宏动作模板） | 是（PFSM 控制流） |

- **关系类型**：improves
- **优势**：紧凑性与可靠性同时提升；**劣势**：假设更强（需 FSM 可定义）。

### [[20_Research/Papers/AgentSkill/From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]]

- **关系类型**：related / 并行路线
- **相同点**：都把轨迹中反复出现的动作序列合成为可调用的高阶工具；都不更新模型参数。
- **不同点**：EvoSOP 侧重工具集的**生命周期管理**（构建-合并-评估-剪枝的迭代进化）；SkillDisCo 侧重**一次性提炼的结构表示与编译验证**。两者互补：SkillDisCo 的 PFSM 子图可以作为 EvoSOP 生命周期的输入表示。
- **本课题定位**：EvoSOP 更接近"skill 进化"，SkillDisCo 更接近"skill 提炼"——正是今日检索刻意区分的两条线。

### [[20_Research/Papers/智能体记忆/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE: Memory-Skill Co-Evolution]]

- **关系类型**：related
- 关系：MSCE 关注记忆与技能的协同进化，SkillDisCo 提供了"技能从何而来"这一前置环节的严格定义。

## 技术路线定位

### 所属技术路线

**非参数化经验复用（Non-parametric Experience Reuse）** 中的**结构化技能提炼**分支。核心特点：
- 不更新模型权重，产物是可读、可审计、可调用的显式工件；
- 提炼源是智能体自身的执行轨迹；
- 产物需通过执行验证才进库。

### 技术路线发展历程

```
ReAct/CodeAct（动作表示）
      ↓
AWM（轨迹 → 文本工作流）
      ↓
ASI（轨迹 → 可执行技能，但逐轨迹归纳）
      ↓
SkillDisCo（跨轨迹 PFSM 子图 + 编译验证）  ← 本文
      ↓
未来：失败轨迹利用 / 非确定性环境 / 与生命周期管理（EvoSOP 类）结合
```

### 本文在技术路线中的位置

- **承上**：继承 ASI 的"可执行技能优于文本工作流"论断。
- **启下**：给出了共享结构的形式定义与覆盖率打分，后续工作可以直接优化 $r_k$ 而不必重新论证"该提炼什么"。
- **关键节点**：首次用消融实验（A1）**量化证明**"跨轨迹合并"而非"抽取算法"才是主要收益来源（99.3% vs 53.0%）。

## 未来工作建议

### 作者建议的未来方向
1. 扩展到非程序性任务 —— 可行性中等，需要新的共享结构定义。
2. 降低对编译器 LLM 能力的依赖 —— 可行性中等，可考虑用符号方法做 Stage 1-3、只让 LLM 做 Stage 5。
3. 稀疏成功语料下的技能提炼 —— 价值高、难度高。

### 基于分析的未来方向

1. **把失败轨迹纳入蒸馏信号**
   - 动机：当前只用成功轨迹，浪费了大量信息；From Agent Failures to Text Policies 显示失败归因很难但有信息量。
   - 可能方法：用失败轨迹去**否定**候选 PFSM 子图（负例约束），而不是正向提炼。
   - 预期成果：在成功率低的域也能启动提炼。

2. **把 $r_k$ 从启发式估计换成显式子图匹配**
   - 当前 $r_k$ 由"轨迹覆盖度与操作统计"估计，本质仍是 LLM 聚类的副产品。若能用图匹配算法（如频繁子图挖掘）真正计算 $K_k \preceq \widetilde{G}_i$，理论保证会强得多。

3. **与 GovMem 式写入治理结合**
   - 当前验证只看"能不能跑通"，不看"这条技能是否只是共享 prompt 或共享工具带来的伪相关"。把依赖感知的支持度估计接进 Stage 3，可以进一步降低伪技能。

4. **解释 WebArena 上 ReAct 优于 CodeAct 的反转**
   - 这是"智能体无关"论断的最大裂缝，值得单独做一组对照。

## 我的综合评价

### 总体评分

**8.5/10** —— 问题定义清晰、形式化到位、消融实验有说服力；扣分主要在 FSM 假设偏强、只用成功轨迹、以及 WebArena 上的反转现象未被解释。

### 分项评分

| 评分维度 | 分数 | 评分理由 |
|----------|------|----------|
| 创新性 | 8/10 | PFSM 子图作为技能表示是本领域第一个明确的结构定义；但"蒸馏+编译"两段式流水线本身沿袭 ASI |
| 技术质量 | 9/10 | 形式化严谨（FSM → PFSM → 提升函数 → 子图匹配），并诚实说明 $\phi$ 与 $\widetilde{\mathcal{M}}$ 都只是近似 |
| 实验充分性 | 8/10 | 两个基准 × 6 个模型 × 4 个 RQ，划分严格；但只有 2 个环境，且缺少多次运行的方差 |
| 写作质量 | 8/10 | 结构清晰、Example 1 极具说明力；`.tex` 里大段注释掉的形式化定义说明作者做过更重的形式化但为篇幅删减 |
| 实用性 | 9/10 | 5 条技能、0% 错误率、跨模型即插即用，工程可落地性很强 |

### 重点关注

**值得关注的技术点**
1. **粒度过滤规则 $|o|\geq 2$**：极简但有效——把原语和技能分开的最小判据。
2. **技能规格的四元组（签名 / 描述 / 行为要求 / 元数据）**：可直接抄进自建提炼 pipeline。
3. **元数据里的"每次调用摊销的预期原语动作数"**：把"这条技能值不值"变成可计算量。
4. **A1 消融的量级（99.3% → 53.0%）**：这是本文最该被引用的数字。

**需要深入理解的部分**
- Stage 3 的聚类具体如何实现（论文正文只说"共享同一底层参数化执行结构时归为一类"，实现细节在 Appendix，本次未展开）。
- 留出集验证中"动作节省量"的具体阈值。

## 我的笔记

%% 用户可以在这里添加个人阅读笔记 %%

## 相关论文

### 直接相关
- [[20_Research/Papers/AgentSkill/From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP: From Atomic Actions to SOPs]] — 并行路线，侧重工具集生命周期管理
- [[20_Research/Papers/智能体记忆/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents/MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE: Memory-Skill Co-Evolution]] — 记忆与技能协同进化，本文补齐其技能来源环节

### 背景相关
- AWM (Agent Workflow Memory) — 本文主要对比基线之一
- ASI (Agent Skill Induction) — 本文主要对比基线之一
- CodeAct / ReAct — 本文的宿主智能体

### 同期相关（2026-07-27 阅读报告）
- [[2026-07-27阅读报告]] — 今日课题「从 agent trace 提炼 policy/skill」的完整精筛
- Inducing Reasoning Primitives from Agent Traces (arXiv:2606.02994) — 同一问题的极简版解法
- Skill-Pro (arXiv:2602.01869) — 用 PPO Gate 做技能验证，与本文 Stage 5 互为对照
- When Not to Write Memory / GovMem (arXiv:2607.02579) — 提炼的拒绝机制

## 外部资源

- arXiv 摘要页：https://arxiv.org/abs/2606.26669
- PDF：https://arxiv.org/pdf/2606.26669

> [!tip] 关键启示
> 从 trace 提炼技能，真正决定成败的不是抽取算法，而是**"什么该被跨轨迹共享"这一结构定义**——把逐轨迹归纳换成跨轨迹公共子图，技能数从 43 压到 5，成功率从 53.0% 拉到 99.3%。

> [!warning] 注意事项
> - FSM/确定性转移是硬前提，开放式生成任务用不了
> - 只吃成功轨迹，失败轨迹的信息被完全浪费
> - 整条流水线依赖强 LLM，小模型无法自举提炼
> - WebArena 上 SkillDisCo+CodeAct 反而弱于 +ReAct，"智能体无关"的说法有裂缝

> [!success] 推荐指数
> ⭐⭐⭐⭐⭐ 强烈推荐。做「agent trace → skill」这条线的必读之作，其 A1 消融给出了本领域最有价值的一组量化对照。
