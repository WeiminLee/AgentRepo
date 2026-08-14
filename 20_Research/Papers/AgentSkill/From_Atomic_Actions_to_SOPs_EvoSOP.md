---
date: "2026-07-09"
paper_id: "arXiv:2607.07321"
title: "From Atomic Actions to Standard Operating Procedures: Iterative Tool Optimization for Self-Evolving LLM Agents"
authors: "Haipeng Ding, Yuexiang Xie, Zhewei Wei, Yaliang Li, Bolin Ding (中国人民大学 / 阿里巴巴集团)"
domain: "AgentSkill"
tags: ["论文笔记", "AgentSkill", "工具优化", "技能积累", "EvoSOP", "SOP", "工具合成", "非参数学习", "ReAct"]
quality_score: "8.2/10"
created: "2026-07-09"
updated: "2026-07-09"
status: analyzed
---

# From Atomic Actions to Standard Operating Procedures: Iterative Tool Optimization for Self-Evolving LLM Agents

## 核心信息

- **论文标题**：From Atomic Actions to Standard Operating Procedures: Iterative Tool Optimization for Self-Evolving LLM Agents
- **框架名称**：EvoSOP
- **作者机构**：Haipeng Ding、Yuexiang Xie、Zhewei Wei、Yaliang Li、Bolin Ding（中国人民大学 & 阿里巴巴集团）
- **arXiv 编号**：arXiv:2607.07321
- **研究领域**：自进化智能体 / 工具优化 / 技能积累
- **一句话概括**：把智能体执行轨迹中反复出现的原子动作序列合成为可复用的"标准作业流程（SOP）"高阶工具，并通过"构建—合并—评估—剪枝"的迭代生命周期持续优化工具集，实现无需更新模型参数的自进化。

## 摘要翻译

**英文原文：**
> Tool utilization enables Large Language Model (LLM) agents to interact with the real world and resolve complex tasks. However, existing agent frameworks predominantly rely on static toolsets composed of granular atomic actions (e.g., basic file I/O or single-turn search), which forces agents to reinvent low-level logic for every recurring workflow, leading to increased reasoning overhead and failure rates. In this study, we propose that agents can achieve self-evolution by synthesizing these atomic actions into reusable Standard Operating Procedures (SOPs), which function as callable higher-order tools that encapsulate multi-step logic. We further introduce EvoSOP, a framework that empowers agents to extract SOPs from execution trajectories and iteratively optimize the toolset through a systematic lifecycle of construction, merging, evaluation, and pruning. Extensive experiments demonstrate that EvoSOP significantly boosts task success rates while substantially reducing the number of interaction rounds compared to baselines. Our analysis also reveals that iterative tool optimization fosters reliable and efficient tool-use patterns, providing a scalable pathway for the development of self-evolving agents.

**中文翻译：**
工具的使用让大语言模型（LLM）智能体能够与真实世界交互并解决复杂任务。然而现有智能体框架大多依赖由细粒度原子动作（如基础文件读写、单轮搜索）组成的静态工具集，这迫使智能体在每个反复出现的工作流中都要重新拼装底层逻辑，导致推理开销和失败率上升。本文提出：智能体可以通过将这些原子动作合成为可复用的**标准作业流程（Standard Operating Procedures, SOP）** 来实现自进化——SOP 作为封装了多步逻辑的、可调用的高阶工具存在。作者进一步提出 **EvoSOP** 框架，使智能体能够从执行轨迹中抽取 SOP，并通过"构建、合并、评估、剪枝"的系统化生命周期迭代优化工具集。大量实验表明，相比基线，EvoSOP 显著提升任务成功率，同时大幅减少交互轮数。分析还揭示，迭代式工具优化能够培养出可靠且高效的工具使用模式，为自进化智能体的发展提供了一条可扩展的路径。

**核心要点：**
- 问题：静态原子动作工具集导致"重复造轮子"、上下文膨胀、级联错误。
- 主张：把常见的原子动作组合"压缩"为可复用的高阶工具 SOP。
- 方法：EvoSOP = 四个协作模块（Constructor / Merger / Evaluator / Reviewer）构成的迭代工具优化生命周期。
- 特性：模型无关、无需参数更新（non-parametric），可即插即用于黑盒模型。
- 结果：成功率显著提升（ACEBench 最高 +13.4%），推理轮数明显下降。

## 研究背景与动机

**核心痛点**：当前大多数 LLM 智能体框架依赖由细粒度原子动作（如文件 I/O、单轮搜索、API 调用）构成的**静态工具集**。这带来三个问题：

1. **重复造底层逻辑**：每个反复出现的工作流都要智能体从零编排低层动作序列，偏离了人类"分层高效"的问题求解方式。人类往往用 SOP 把多步逻辑封装成一个高层次的常规操作，从而绕过冗长的逐步深思（对应"快思考"）。
2. **推理开销与级联错误**：细粒度动作序列中，中间输出不断累积进历史 $\mathcal{H}_t$，加重后续推理负担，尤其在长程任务上放大出错概率。
3. **工具集膨胀**：已有能"动态创建工具"的工作（如 CRAFT、ASI、Voyager）普遍把工具创建视为**一次性事件**，缺乏长期管理机制，导致冗余/劣质工具堆积，形成噪声，干扰智能体决策。

作者由此指出：**真正的自进化智能体不仅要能生成工具，更需要一套系统化、迭代式的工具集优化流程**（合并冗余、剪枝失效），才能保证进化出的 SOP 始终精简可靠。

**与已有工作的差异**（相关工作）：
- 参数化路线（Kimi-K2、DFSDT、DeepAgent 等）：靠 SFT/RL 提升工具掌握度，需改模型权重。
- 非参数路线-文档优化（DRAFT、EasyTool）：通过试错反馈改写工具文档/检索策略，但不改工具本身。
- 非参数路线-工具创建（Voyager、CRAFT、Alita、ASI）：合成新工具/技能，但多为一次性、无生命周期管理。
- **EvoSOP**：既从轨迹构建 SOP，又叠加合并、自驱评估、质量控制的完整闭环，属于"以智能体学习方式实现自进化"，这是既有研究尚未探索的组合。

## 研究问题

论文回答的核心问题可提炼为：

1. **能否设计一种机制，通过组合原子动作来减少不必要的推理轮数？**（工具合成 / 推理压缩）
2. **能否给智能体足够的自由度，让它像机器学习一样从自身轨迹中迭代学习、自我进化？**（迭代生命周期 / 非参数"训练"）
3. **在不更新任何模型参数、不改动智能体架构的前提下，如何保证进化出的工具集精简、可靠、有效？**（合并 + 剪枝作为"正则化"）

## 方法概述

### 预备定义

- 智能体与环境 $\mathcal{E}$ 交互，策略由 LLM 实例化：$a_t \sim \pi_{\text{LLM}}(\cdot \mid C_t)$，遵循 ReAct 范式，动作 $a_t$ 含推理痕迹 $l_t$ 与工具调用 $f_t$。
- 上下文形式化为五元组：$C_t = \langle \mathcal{P}, \mathcal{G}, \mathcal{H}_t, \mathcal{M}_t, \mathcal{F} \rangle$，分别是人设、任务目标、交互历史、外部记忆、工具集。
- **原子动作**：工具集 $\mathcal{F} = \{f_1, \dots, f_n\}$ 初始由单一用途的细粒度函数组成，每个工具由 $schema = \langle \text{name}, \text{desc}, \text{params}, \text{returns}\rangle$ 定义。
- **执行轨迹**：任务 $q$ 终止后得到 $\xi_q = ((\hat{a}_1, r_1, o_1), \dots, (\hat{a}_k, r_k, o_k))$，是 EvoSOP 的"训练数据"。

### 核心思想：原子动作 → SOP 高阶工具

EvoSOP 的关键洞察是：轨迹中许多**连续的工具调用并非偶然，而是解决某类子问题所需的逻辑/因果依赖**。将这些反复共现、逻辑耦合的动作段"压缩"成一个可调用的高阶工具（SOP），封装多步逻辑，就能让智能体一步调用、绕过冗余的中间推理。SOP 不是简单的线性宏，而是**穿插了轻量处理逻辑（条件判断、错误处理）** 的可执行代码，以适应不同环境状态。

### EvoSOP 四模块生命周期

下图展示 EvoSOP 的整体架构与四个协作模块：

![[initialization_overview_page1.png|600]]

**① Constructor（构建器）：从轨迹到功能抽象**
- 分析历史轨迹 $\xi$，识别逻辑耦合的动作段，并功能化为可调用代码。
- 两阶段变换：$\xi'_i = f_{\text{extract}}(\xi_i)$（抽取逻辑耦合的动作段），$\mathcal{S}_i = f_{\text{rewrite}}(\xi'_i, \mathcal{F}_{\text{atomic}})$（改写为 SOP 源码，复用原子工具接口）。
- 图例：把 `turn_on_wifi` + `log_in` 这样的连续成功调用重写为一个 SOP。**这是唯一新增 SOP 的阶段**，确保工具增长严格基于观察到的执行经验。

**② Merger（合并器）：结构优化**
- 分析当前 batch 内的候选 SOP 集，基于共享目标/高相似逻辑识别功能重叠，合并成更具泛化性的高阶 SOP，防止上下文 $C_t$ 膨胀。
- 形式化：$\mathcal{S}_b = \bigcup_{i\in b}\mathcal{S}_i$，$\mathcal{S}' = f_{\text{merge}}(\mathcal{S}_b)$。
- 采用**非破坏式合并**：合并出复合 SOP 后，原构成 SOP 不立即删除。原因：(a) 名义功能相同的 SOP 在鲁棒性/代码风格/docstring 清晰度上仍可能有差异；(b) 更大的复合 SOP 不一定优于其组件，可能引入隐性缺陷。把删除推迟到验证阶段，让最终工具集由**实证性能**而非静态启发式决定。

**③ Evaluator（评估器）：基于执行的验证**
- 将所有候选 SOP（$\mathcal{S}_b \cup \mathcal{S}'$）载入执行环境，抽取其 schema 更新工具集：$\mathcal{F}' = \mathcal{F}_{\text{atomic}} \cup \{f_{\text{schema}}(s) \mid s \in \mathcal{S}_b \cup \mathcal{S}'\}$。
- 扩展后的 $\mathcal{F}'$ 给智能体**分层选择**：既可继续用原子动作，也可调用新 SOP 绕过多步推理。
- 在真实环境中**重跑全部训练任务**，监控任务结果并捕获新轨迹 $\hat{\xi}$，为最终质量控制提供实证依据。

**④ Reviewer（审查器）：质量控制与精简**
- 作为"批评者"分析验证轨迹 $\hat{\xi}$，把每次 SOP 调用归为五类状态：
  - *Optimal Execution*（完美执行）：完成 docstring 定义功能，无技术异常。
  - *Partial Utility*（部分有效）：无技术错误但仅部分达成目标。
  - *Neutrality*（无效中性）：成功返回但环境状态无显著变化。
  - *Negative Interference*（负向干扰）：损害任务进度或环境状态，不可接受。
  - *Implementation Defect*（实现缺陷）：抛出技术异常/traceback，内部实现有错。
- 这些状态**互不排斥**，每个判定附自然语言理由，保证剪枝可解释、可追溯。
- 聚合统计后做全局过滤：$\mathcal{R} = \bigoplus_{i\in I_{\text{train}}} f_{\text{review}}(\hat{\xi}_i)$，$\mathcal{S}_{\text{solid}} = \{s \mid f_{\text{check}}(s, \mathcal{R}_s) \neq \text{remove}\}$。
- 采用"**以评估做选择（selection-through-evaluation）**"策略，不去逐个 debug 劣质 SOP，直接靠竞争性执行淘汰。

### 🔬 源码级核实：Constructor 到底怎么「切」（2026-07-30 补充）

> 本节内容直接来自 **arXiv 源码包**（`sections/Appendix.tex`, `app:prompts`）中 Constructor 的**真实 prompt 原文**，不是从正文推断。这是回答「子目标/动作段由谁定义」最硬的证据。

Constructor 分两个 LLM 调用：**① log analysis（找该打包的段）→ ② SOP functionalization（改写成函数）**。

#### ① 找段：prompt 里给了 5 条「归纳范式」

原文 `### Operating Paradigm` 明确列出五种可判定的 SOP 线索：

| #   | 范式（原文）                                                       | 含义                                                        |
| --- | ------------------------------------------------------------ | --------------------------------------------------------- |
| 1   | **Consecutive `tool_call`**                                  | 连续执行的调用                                                   |
| 2   | **Separated `tool_call` Message Number**                     | **虽不连续但强关联**。原文例子：A 写了个 python 文件，紧邻的 B 报错，而 C 更通用、能成功跑 A |
| 3   | **Similar `tool_call` Results and Following Input Argument** | **数据依赖**——前一个的返回值直接成为后一个的输入                               |
| 4   | **Meaningful Combination**                                   | 有现实含义的组合，原文例子：`search` + `write_file` = 搜到东西直接写进指定文件      |
| 5   | **Frequently Usage**                                         | 高频共现的组合，暗示可模块化                                            |

#### ② 硬约束（原文 `### Important Constraints and Hints`）

这几条是**明确的数值/结构约束**，不是软提示：

- **至少 2 个** `tool_call`（"containing **at least** 2 `tool_call` actions"）——太简单的不要
- **最多 5 个** `tool_call`（"containing **no more than** 5 `tool_call` actions"）——保证通用可迁移
- **跨度不能太大**："Do not induce `tool_call`s too far, making the span too big"
- **必须检查关联性**：要通过检查参数与返回值确认调用之间的强关联，原文全大写强调 **"DO NOT INTEGRATE IRRELEVANT TOOL COMBINATIONS TO COMPLICATE THE RESULT"**
- 连续文件操作被认为**更可能**该合并
- 只看 workflow，`text` 字段过长时不必细究

#### ③ 输出格式

输出是**序列化的 python list**，元素是各 SOP 对应的 `message_number` 列表；**认为没有价值就输出空列表**。原文也说明「可能有多个 SOP、一个、或没有」。

#### 💡 关键结论（对「谁定义子目标」的最终回答）

**判断权在 LLM，但不是无约束的自由判断。**

- ✅ **有**：5 条归纳范式 + 长度上下界（2–5）+ 跨度限制 + 关联性检查要求
- ❌ **没有**：可执行的边界检测算法。这些范式与约束**全部写在 prompt 里，由 LLM 自行遵守**
- ⚠️ **特别注意范式 5「Frequently Usage」**：它只是 prompt 里的一句提示，**系统并没有真的统计跨轨迹频次**——`f_extract` 的形式化是 $\xi'_i = f_{\text{extract}}(\xi_i)$，**下标 $i$ 表明一次只处理一条轨迹**。真正的跨轨迹合并发生在 **Merger**。

> 📌 **所以准确的表述是**：EvoSOP 的分割是「**LLM 在 prompt 给定的范式与数值约束下，对单条轨迹做判断**」——比"完全没有规则"严，但比"算法检测"松。

---

### 训练工作流：非参数"学习"

作者把 EvoSOP 与机器学习流水线做了概念对齐（**agentic learning**）：

| 机器学习阶段 | EvoSOP 对应 |
|---|---|
| 数据采集 | 智能体与训练任务交互，收集执行轨迹 $\xi$ |
| 前向传播 | 用当前工具集 $\mathcal{F}$ 执行任务，产出轨迹 |
| 反向传播 | 分析轨迹中的推理低效/执行失败，抽取合成 SOP（"符号式反向传播"，不更新权重） |
| 正则化 | Merger 合并 + Reviewer 剪枝，防止对狭窄上下文"过拟合" |
| 学习率衰减 | 迭代后期工具集趋于稳定，更新越来越小 |

- **Mini-batching**：初始轨迹切分为 mini-batch，仅 Constructor 阶段新增 SOP；每次迭代先 Merger 合并，再 Evaluator 重跑，最后 Reviewer 评估剪枝。
- **Checkpointing**：为对抗 LLM 随机性导致的误剪，每轮末归档完整评估日志与 SOP 工具集；任务反馈直接来自环境（自监督），无需独立验证集；**选训练成功率最高的一轮作为最终 epoch**，输出最优工具集 $\mathcal{S}^*$。

## 实验结果

**数据集与设置**：
- **ACEBench**：agent 子集，含 20 个 multi-step 与 30 个 multi-turn 智能体任务。
- **Tau2Bench**：Telecom 子集的 solo 模式（智能体独立完成电信问题处理）。
- 评估智能体骨干统一固定为 **GPT-4o**（保证公平）；工具构建阶段分别用 GPT-4o、Gemini-3-Flash-Preview、Qwen-Max 检验跨模型鲁棒性。
- 每个数据集随机采样 25 条基线智能体轨迹用于 SOP 构建与评估反馈。
- **基线**：ReAct / DFSDT（原子动作）、ASI（一次性诱导 SOP/技能）、DRAFT（改写工具描述与使用指引）。

**主结果：平均成功率 ± 标准误（%）**

| 配置 | Gemini-3-FP | GPT-4o | Qwen-Max |
|---|---|---|---|
| **ACEBench Multi-Step** | | | |
| ReAct | / | 80.8 ± 3.4 | / |
| + ASI | 45.8 ± 14.8 | 60.0 ± 12.9 | 53.3 ± 9.4 |
| **+ EvoSOP** | **83.3 ± 2.4** | **84.2 ± 1.9** | **84.2 ± 1.9** |
| DFSDT | / | 78.3 ± 6.8 | / |
| + DRAFT | **84.2 ± 1.9** | 75.0 ± 5.8 | 74.2 ± 5.4 |
| **+ EvoSOP** | 82.5 ± 2.6 | **85.0 ± 0.0** | **85.8 ± 1.9** |
| **ACEBench Multi-Turn** | | | |
| ReAct | / | 72.2 ± 3.7 | / |
| + ASI | 46.7 ± 11.1 | 57.2 ± 8.0 | 65.6 ± 8.8 |
| **+ EvoSOP** | **79.4 ± 4.5** | **79.4 ± 3.0** | **84.4 ± 3.1** |
| DFSDT | / | 69.4 ± 4.5 | / |
| + DRAFT | 71.1 ± 6.0 | 66.1 ± 3.0 | **78.3 ± 2.6** |
| **+ EvoSOP** | **83.3 ± 3.3** | **74.4 ± 3.1** | 77.9 ± 4.1 |
| **Tau2Bench Telecom Solo** | | | |
| ReAct | / | 37.1 ± 2.8 | / |
| + ASI | 35.4 ± 1.1 | 37.7 ± 1.4 | 39.5 ± 4.0 |
| **+ EvoSOP** | **43.3 ± 0.8** | **40.9 ± 0.4** | **40.2 ± 2.2** |

**关键观察：**
1. **全面领先**：EvoSOP 在两个基准上普遍优于基座智能体及其它工具类基线，ACEBench 上相对基座提升 **2.5%~13.4%**（视骨干而定）。
2. **一次性诱导的反例**：ASI 因一次性、无管理，往往**低于基座**（如 ACEBench Multi-Step GPT-4o 从 80.8% 掉到 60.0%），且方差极大（±12~15），说明"只创建不管理"会因劣质工具反噬性能。
3. **难任务仍有效**：Tau2Bench-Telecom 工具空间大、状态转移复杂，提升幅度更收敛，但 EvoSOP 仍保持稳定领先（GPT-4o 37.1%→40.9%，Gemini 骨干 →43.3%）。
4. **可靠性优势**：在"删除最早消息"类需精确时序追踪的场景，原子动作智能体常犹豫、误删或退还用户；ASI 一次性诱导易产生"误删最新消息"的脆弱逻辑造成级联错误；EvoSOP 靠 Reviewer + Merger 识别这类细微逻辑缺陷、合并冗余、剪枝高错误率工具。

**推理压缩（Figure: rounds_std）**：随迭代推进，早期含实验性/不稳定 SOP 会有冗余试错，但 EvoSOP 逐步过滤低效工具、合并重叠流程，最终数轮内平均交互轮数**稳定在显著低于基线的水平**，降低 API 延迟/成本，也减少长程轨迹中"跑偏"的风险。

**消融实验（Figure 3: abres）**：

为量化各模块的独立贡献，论文在 ACEBench 上系统性地移除 **Reviewer（剪枝模块）** 和 **Merger（合并模块）**，观察性能变化（Figure 3）。

- **移除 Reviewer 影响最大**：剪枝机制关闭后，两个数据集（ACEBench Multi-Step 与 Multi-Turn）的成功率均显著下降。原因在于，**Constructor 虽然能生成有益的 SOP，但也不可避免地会产出低质量或上下文敏感的脆弱工具**——这些工具若不经 Reviewer 过滤，会在工具集中堆积，形成干扰智能体决策的"噪声"。这解释了 EvoSOP 与一次性 ASI 的差距：**主动工具管理与工具创建同等关键**，Reviewer 提供的性能反馈反向传播（"backward propagation"）是防止工具集膨胀的核心防线。

- **移除 Merger 也导致性能退化**：Merger 执行语义与功能上的合并，将窄范围、任务专用的动作序列泛化为适用范围更广的高阶 SOP。通过合并重叠流程，工具集保持紧凑，每个 SOP 的应用范围更广、可靠性更高。合并后的 SOP 在多样化场景中被更频繁调用，**从而降低了被 Reviewer 误剪的风险**。因此 Merger 起到"**正则化器（regularizer）**"的作用，促进稳健的高阶工具使用模式涌现，保障系统长期稳定。

- **结论**：EvoSOP 的优势不来自单一模块，而来自各模块**协同**（完整的工具生命周期管理）。Constructor 负责"正向"生成，Reviewer 负责"反向传播"过滤，Merger 负责"正则化"合并——三者构成闭环，缺一不可。

**案例研究：SOP 生命周期（Figure: SOPlifetime）**
- *Fundamental SOP*：`fetch_message` 调用频率高、近零错误，早期被识别并保留为核心组件。
- *Transient SOP*：`manage_and_send_message` 在 Epoch 1 合成后因关键失败率立即被 Reviewer 淘汰；`retrieve_flight_details` 因边际效用低、很少调用、徒增开销，数轮后被剪枝。
- *Merged SOP*：`order_food_online` 与 `order_food_from_merchant` 被 Merger 识别功能重叠，合成通用的 `enhanced_manage_food_order`，原专用工具随后被剪枝以保持精简。
- 整体：SOP 集规模始终保持在较低水平（很少超过 10 个），同时把任务性能维持在约 80%。

## 深度分析

### 创新点
1. **概念创新——"agentic learning / 非参数自进化"**：把智能体工具集优化系统性地对齐到 ML 流水线（数据采集/前向/反向/正则化/学习率衰减），并提出"符号式反向传播"——用抽取合成 SOP 代替梯度更新。这一类比清晰、可解释，为无参数自进化提供了统一叙事框架。
2. **从"创建工具"到"工具生命周期管理"**：核心贡献不在于"能造工具"（已有 ASI/CRAFT），而在于完整闭环——**Construction → Merging → Evaluation → Pruning**。消融证明剪枝（Reviewer）贡献最大，抓住了既有一次性方法的真正短板。
3. **非破坏式合并 + 以评估做选择**：不预设"合并后更好"，把工具去留交给实证竞争，避免了对生成代码质量的乐观假设，工程上务实。
4. **模型无关、即插即用**：不改模型参数与智能体架构，适配黑盒模型，且跨 GPT-4o / Gemini / Qwen 骨干均有效，落地门槛低。

### 局限性

> ⚠️ **来源说明（2026-07-30 源码核实）**：本文在 arXiv 源码里 **`\section*{Limitations}` 与 `\input{sections/Limitations}` 均被注释掉**，即**正式版没有 Limitations 章节**。下列各条是**本笔记基于实验设置与正文的分析**，不是作者自述。引用时请勿写成"作者承认"。
> 另：`\subsection{Online Growth}` 同样被注释，佐证第 4 条。

1. **评估规模有限**：仅 ACEBench（agent 子集，共 50 任务）与 Tau2Bench-Telecom 一个子集，每次仅采样 25 条轨迹，任务多样性和统计充分性不足；部分数值方差仍偏大（如 ASI ±12~15）。
2. **难任务收益有限**：Tau2Bench-Telecom 上提升仅约 3 个百分点，说明在大工具空间、复杂状态转移的高熵场景中，SOP 合成的边际价值受限。
3. **依赖强 LLM 做评审**：Constructor/Merger/Reviewer 全部由 LLM 承担，评审质量、状态标注可靠性受骨干模型能力约束；"selection-through-evaluation"需要多轮重跑训练任务，**评估成本（多次 rollout）** 不小，论文未量化优化阶段的总开销。
4. **缺乏在线增长机制**：当前为离线批式"训练"，源码中"Online Growth"仍是留白，尚未验证部署时持续在线自进化的效果。
5. **无独立验证集/理论保证**：直接用训练成功率选 epoch，可能存在对训练任务的过拟合风险；checkpointing 缓解随机剪枝但无收敛性保证。

### 未来方向
- **在线持续进化**：把离线批式生命周期扩展为部署时的在线增长与遗忘。
- **跨任务/跨域 SOP 迁移**：验证在一个基准上进化出的 SOP 库能否迁移到新领域，真正实现"技能积累"的复利效应。
- **成本感知优化**：将 rollout/评审开销纳入优化目标，或用更轻量的验证机制替代全量重跑。
- **与参数化学习结合**：SOP 库可作为课程或蒸馏信号，反哺骨干模型的工具掌握度。

## 评估

**质量评分：8.2 / 10**

**理由：**
- **问题定位准（+）**：精准指出"只创建不管理"是当前工具自进化方法的核心缺陷，用 ASI 常低于基座的实验强力佐证，动机扎实。
- **方法完整且可解释（+）**：四模块生命周期设计闭环清晰，非参数 ML 类比新颖，消融和 SOP 生命周期案例研究把"为什么有效"讲透，证据链完整。
- **实用性强（+）**：模型无关、无需微调、跨骨干有效，工程落地友好。
- **实验规模偏小（−）**：基准与任务量有限，部分方差大，难任务收益有限，外部效度打折。
- **成本与在线能力未充分论证（−）**：优化阶段的重跑/评审开销、以及真正"持续在线自进化"尚缺量化与验证。
综合看，这是一篇**问题清晰、方法自洽、叙事优雅、证据到位**但**评估广度和成本分析略欠**的高质量工程性论文。

**与"自进化智能体—技能积累"的相关性：极高（核心命中）**
- 本文正是"技能积累（skill accumulation）"主题的典型代表：SOP 即"可复用技能"，Constructor 负责技能获取，Merger/Reviewer 负责技能库的**长期维护与去冗**——恰好补齐了多数技能积累工作只做"积累"不做"管理"的空白。
- 与 [[记忆索引|已有笔记]] 中"关键词进化""按轨迹反向迭代"的思路高度呼应：EvoSOP 的"从轨迹反向传播出 SOP"本质上就是**从执行经验反向进化能力库**。
- 对本领域读者的启发：技能积累的瓶颈往往不在"能否生成技能"，而在"能否维持技能库的精简与可靠"——剪枝/合并（正则化视角）值得作为后续自进化框架的一等公民设计。
