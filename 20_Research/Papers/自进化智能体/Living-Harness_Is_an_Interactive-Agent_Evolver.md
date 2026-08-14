---
date: "2026-07-31"
paper_id: "2607.26598"
title: "Living-Harness Is an Interactive-Agent Evolver"
authors: "Yuetian Du, Yucheng Wang, He Xu, Jiexu Xu, Shanwen Tan, Bing Zhao, Boyu Yang, Zhijie Xu, Ming Kong, Hu Wei, Jie Liu, Qiang Zhu"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - Self-Evolving
  - Harness
  - Episodic-Memory
  - State-Graph
  - Procedural-Repair
quality_score: "8.5/10"
related_papers: []
created: "2026-07-31"
updated: "2026-07-31"
status: analyzed
---

# Living-Harness Is an Interactive-Agent Evolver

## 基础信息
- **论文ID**：2607.26598
- **作者**：Yuetian Du, Yucheng Wang, He Xu, Jiexu Xu, Shanwen Tan, Bing Zhao, Boyu Yang, Zhijie Xu, Ming Kong, Hu Wei, Jie Liu, Qiang Zhu
- **机构**：--（arXiv 源码未提供 affiliation）
- **发布时间**：2026-07-29
- **会议/期刊**：--
- **链接**：[arXiv](https://arxiv.org/abs/2607.26598) | [PDF](https://arxiv.org/pdf/2607.26598)

## 摘要

### 英文摘要
LLM agents may recover from a failure within an episode or after a retry, yet the same execution failure can recur in later tasks because post-episode feedback rarely revises the persistent harness that guides future interactions. Static harnesses improve reliability through fixed tools, context, memory, and workflow structures, but remain unchanged after deployment. We propose Living-Harness, a self-evolving agent harness that converts each completed trajectory and its evaluator signals into posterior evidence for bounded harness updates. Guided by a domain-level Evolution-SOP, Living-Harness extracts an episode abstraction and structured update evidence, and writes two complementary forms of procedural knowledge: episodic memory that records trigger conditions, failure patterns, and recovery actions, and a state graph that records state nodes, repair edges, and transition rules. On eight interactive environments from τ²-Bench and MultiWOZ-2.4, Living-Harness improves average Pass@1 over the strongest interactive baseline by 10.07 and 9.91 percentage points, and supports retrieval-only reuse of the evolved harness state across model backbones.

### 中文翻译
LLM agent 虽能在单次任务内从失败中恢复，但同样的失败会在后续任务中反复出现——因为反馈从未被写回指导 agent 行为的"骨架"（harness）。静态 harness 部署后不再改变，而 Living-Harness 是一个**自进化的 agent harness**，它把每次完整的交互轨迹和评估信号转化为有边界的 harness 更新。在领域级 Evolution-SOP 指导下，Living-Harness 提取 episode 抽象并写入两种互补的程序性知识：记录触发条件、失败模式和恢复动作的**情景记忆**，以及记录状态节点、修复边和转移规则的**状态图**。在 8 个交互环境上，Living-Harness 的 Pass@1 分别比最强交互基线高 10.07 和 9.91 个百分点，且进化后的 harness 状态可跨模型骨架复用。

## 1. 解决什么问题？

### 背景
现在的 LLM agent 系统通常用一个"harness"（骨架/外壳）来组织 prompt、工具、上下文、记忆和工作流。这个 harness 是 agent 行为的基础设施。但问题是：**几乎所有 harness 都是写死的**——部署前设计好，部署后就不再改变。

### 问题是什么
Agent 在单次任务中可能从失败中恢复（比如重试几次后成功了），但**同样的失败模式会在以后的任务中再次出现**。因为那次"修复"只存在于当前 episode 的上下文里，episode 结束后就消失了。举个具体例子：一个客服 agent 意识到应该把用户转接给人工，但在后续类似场景中仍然忘了调用 `transfer_to_human_agents()`。

**现有方法搞不定，因为**：
- **Harness 设计方法**（预定义 prompt/SOP/工具约束）：部署前就定死了，不能从新经验中学习
- **反思/经验记忆方法**（Reflexion、ReasoningBank）：确实能从失败中总结教训，但一个文本教训如"把用户转给人工"并**不包含**触发条件、所需工具动作、工作流转移规则——下次还是不知道怎么修

核心差距：**单次纠错 ≠ 持久化程序修复**。需要一种机制，把"评估器认证过的失败证据"转化为"下次遇到类似情况时能自动触发的可复用修复"。

## 2. 用了什么方法？

### 核心思想
**把 harness 分成"不变的部分"和"可进化的部分"**：工具和基础上下文保持冻结，而**情景记忆**和**状态图**在每次交互后根据评估结果持续更新。30 秒版本：让 agent 的"操作手册"能从失败中自己长出来，而不是永远靠人手写。

### 方法架构

![[figure1_page0.png|800]]

> 图1：静态 vs 活 harness。Living-Harness 用 Evolution-SOP 指导对 episodic memory 和 state graph 的有界更新，而工具和基础上下文保持不变。

**Rollout → Evaluate → Update 循环**：

1. **Rollout（执行）**：agent 从当前 harness 状态中检索相关记忆和状态图条目，结合固定工具和上下文与环境交互
2. **Evaluate（评估）**：evaluator 对完整交互轨迹打分
3. **Update（更新）**：Evolution-SOP 将轨迹 + 评估信号转化为 episode 抽象 → 提取候选修复证据 → 通过门控检查后写入 `episodic memory`（记录触发条件、失败模式、恢复动作）和 `state graph`（记录状态节点、修复边、转移规则）

**两种互补的记忆结构**：
- **Episodic Memory**：记录"为什么失败、在什么条件下失败、怎么修复"——经验性知识
- **State Graph**：记录"在哪个状态需要插入/修改哪个动作/转移"——工作流知识

### 关键创新
1. **持久化程序修复（Persistent Procedural Repair）** — 把 evaluator 认证的失败证据转化为能跨 episode 复用的 harness 更新，而不只是当前 episode 内的文本反思
2. **Evolution-SOP 作为有界更新协议** — 不是让 agent 自由修改自己的 harness（那会失控），而是通过领域级 SOP 约束哪些可以改、怎么改，工具和基础上下文保持冻结
3. **情景记忆 + 状态图的双通道知识** — 记忆回答"为什么修"，状态图回答"在哪修"，两者互补
4. **跨模型 harness 迁移** — 用 GPT-5.2 进化出的 harness 状态可以直接给 Gemini/GLM/Qwen 等其他模型用，且依然有效

### 数学公式（Markdown LaTeX）
Harness 状态表示：
$$H_{d}^{(n)} = (C_{d}^{\mathrm{act}}, \psi_{d}, S_{d}^{(n)}), \quad S_{d}^{(n)} = (\mathcal{R}_{d}^{(n)}, G_{d}^{(n)})$$

Evolution-SOP 的 Posterior → Extract → Commit 流程：
$$e_n = \operatorname{Post}_{M,\psi_{d}}(x_n, \tau_n, y_n, C_{d}^{\mathrm{act}})$$
$$u_n = (u_n^{\mathcal{R}}, u_n^{G}) = \operatorname{Extract}_{\psi_{d}}(e_n)$$
$$S^{(n+1)} = \operatorname{Update}_{\psi_{d}}(S^{(n)}, u_n; C_{d}^{\mathrm{act}})$$

## 3. 实验怎么设计的？

### 数据集
- **τ²-Bench**：3 个领域（Retail、Airline、Telecom），多轮交互、策略约束、可执行工具调用
- **MultiWOZ-2.4**：5 个领域（Restaurant、Hotel、Train、Attraction、Taxi），多领域任务导向对话

### 基线方法
- **旗舰模型**（无 harness 进化）：Gemini 3 Pro、GLM-5、Qwen3-max、GPT-5.2、Kimi-k2
- **交互式基线**（有自改进机制）：ReAct、Reflexion、Agent Workflow Memory (AWM)、ReasoningBank、EvoTest

### 评估指标
- **Pass@1**：任务成功率

### 主要结果

| 方法 | τ²-Bench 平均 | MultiWOZ-2.4 平均 |
|------|-------------|-----------------|
| Gemini 3 Pro（旗舰最强） | 82.92 | 55.80 |
| GPT-5.2（基座） | 57.39 | 35.90 |
| Reflexion（交互基线最强） | 73.02 | 53.10 |
| **Living-Harness (GPT-5.2)** | **83.09** | **65.50** |

**关键发现**：
- Living-Harness 用 GPT-5.2 中型推理就超过了最强旗舰模型 Gemini 3 Pro（82.92 vs 83.09）
- 相比同基座的 Reflexion，τ²-Bench 提升 10.07 个点，MultiWOZ 提升 12.40 个点
- **多领域场景收益更大**：在 MultiWOZ 的 2-领域和 3-领域组中，Living-Harness 远超所有基线，说明程序修复能跨领域迁移

## 4. 消融实验与结论

### 消融设计
三个消融变体（在 τ²-Bench 上）：
- **w/o Evolution-SOP**：保留记忆和图容器，但用通用提取器替代领域更新协议，禁用领域特定的提交门控
- **w/o Memory**：禁用 episodic memory 的检索和更新
- **w/o State Graph**：禁用 state graph 的检索和更新

![[figure3__3__page0.png|700]]

> 图3：组件消融——去掉 Evolution-SOP 损失最大，记忆和图各自独立贡献

### 关键结论
1. **Evolution-SOP 是最关键的组件**：去掉后平均分从 83.09 降到 73.38，说明收益不是来自"多了个记忆模块"，而是来自**结构化的后验解释和有界状态进化**
2. **记忆和图贡献互补**：单独去掉记忆（77.34）或图（79.50）都有下降，但不如去掉 SOP 严重
3. **前几个进化周期收益最大**：Cycle 0→1 提升最大（如 Retail 57→74.56），后续周期做小幅度精调

**跨模型迁移实验**（特别亮点）：
- 用 GPT-5.2 进化出的 harness 冻结后给 Gemini 3 Pro / GLM-5 / Qwen3-max / Kimi-k2 用
- **所有模型在所有领域都有提升**，尤其在基座模型本来完全做不了的领域（如 Taxi 从 0.00 提到 43-45）
- 说明 harness 进化出的不是"特定模型的提示技巧"，而是真正可复用的**程序性知识**

## 5. 借鉴价值

### 对该领域的贡献
- **从"反思"到"程序修复"的范式升级**：现有工作（Reflexion、ReasoningBank）停留在"文本教训"层面，Living-Harness 把反思落地为**可执行的状态-动作修复**，这是自进化 agent 的关键一步
- **有界进化的工程方案**：不让 agent 随意改自己的 harness（会失控），而是通过 Evolution-SOP 约束更新范围，工具和基础上下文冻结——这是"安全自进化"的实际可行方案
- **双通道记忆设计**：episodic memory + state graph 的组合提供了一种"why + where"的完整程序知识表示

### 横向对比
- 相比 **Reflexion**：Reflexion 只产出文本反思，不写入持久化 harness；Living-Harness 把反思转化为可检索复用的程序修复
- 相比 **AWM (Agent Workflow Memory)**：AWM 记录工作流轨迹，但不做结构化修复；Living-Harness 的 state graph 明确编码了修复边和转移规则
- 相比 **EvoTest**：EvoTest 侧重测试时自改进，Living-Harness 侧重跨 episode 持久化进化

### 局限性
- 只在对话/工具调用类任务上验证，未涉及更开放域的 agent 任务
- Evolution-SOP 需要领域专家预先设计，目前不是自动生成的
- 评估只用了 Pass@1，没有报告多次采样下的 Pass@k 或成本分析

## 我的评价

**8.5/10** — 自进化 agent 领域的扎实工程贡献。"持久化程序修复"这个概念本身很有价值，双通道记忆 + Evolution-SOP 的设计也合理。跨模型 harness 迁移的实验结果尤其令人印象深刻。主要扣分点是 Evolution-SOP 需要人工设计，离"完全自动进化"还有距离。

## 相关论文
- [[20_Research/Papers/智能体记忆/Supra_Cognitive_Modes_Routed_Architecture_for_Agent_Memory/Supra_Cognitive_Modes_Routed_Architecture_for_Agent_Memory|Supra Cognitive Modes]] — 同为 harness 架构设计，但 SCM 是静态路由，Living-Harness 是进化式

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.26598)
- [PDF](https://arxiv.org/pdf/2607.26598)