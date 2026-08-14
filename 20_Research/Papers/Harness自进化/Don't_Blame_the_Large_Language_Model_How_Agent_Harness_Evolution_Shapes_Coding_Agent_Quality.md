---
date: "2026-08-04"
paper_id: "arXiv:2607.03691"
title: "Don't Blame the Large Language Model: How Agent Harness Evolution Shapes Coding Agent Quality"
authors: "Oussama Ben Sghaier, Hao Li, Bram Adams, Ahmed E. Hassan"
domain: "Harness自进化"
tags:
  - 论文笔记
  - Harness自进化
  - Agent-Harness
  - Coding-Agent
  - SWE-bench
  - 软件演化
  - 经验研究
quality_score: "8.5/10"
related_papers: []
created: "2026-08-04"
updated: "2026-08-04"
status: analyzed
---

# Don't Blame the Large Language Model: How Agent Harness Evolution Shapes Coding Agent Quality

## 基础信息
- **论文ID**：arXiv:2607.03691
- **作者**：Oussama Ben Sghaier, Hao Li, Bram Adams, Ahmed E. Hassan
- **机构**：Queen's University, Canada
- **发布时间**：2026-07-04（v1），2026-07-20（v2）
- **会议/期刊**：cs.SE（Software Engineering）
- **链接**：[arXiv](https://arxiv.org/abs/2607.03691) | [PDF](https://arxiv.org/pdf/2607.03691)

## 摘要

### 英文摘要

> Coding agents, autonomous systems that use large language models (LLMs) to resolve software engineering tasks, rely on *agent harness*: a middleware layer in between a developer and a large language model that orchestrates system prompts, tool execution, context management, and iterative reasoning loops. While these agent harnesses evolve at extreme velocities, no study has examined how this evolution affects agent quality (i.e., effectiveness and efficiency) over time. Practitioners regularly report quality regressions after agent harness updates, yet consistently attribute them to the underlying model rather than the harness itself.
>
> In this paper, we address this gap by conducting the first controlled longitudinal study that isolates the agent harness contribution. Unlike prior work that fixes the agent harness and varies the model, we fix the model and vary only the agent harness, evaluating 35 sequential releases to measure their impact on agent effectiveness and efficiency. We first empirically study the development and release evolution of five major open-source agent harnesses (i.e., Codex, Qwen Code, Gemini, OpenCode, and OpenHands), revealing extreme release velocities exceeding two releases per day and thousands of issues within months. We then perform a controlled deep dive into 35 sequential releases of the Qwen Code CLI, evaluating each against 50 stratified SWE-bench Verified tasks while holding the underlying LLM constant. We trace the resulting quality fluctuations to specific development patterns and architectural components, and illustrate our findings with concrete qualitative evidence linking individual pull requests to measured quality shifts.
>
> Our findings reveal that despite continuous development activity and growing codebase complexity of the agent harnesses, there is no statistically significant improvement in SWE-bench benchmark score (i.e., resolve rates of bugs) across releases for a given fixed LLM version. Worse, later agent harness versions consume nearly double the computational tokens and tool calls without corresponding quality gains. We explain this paradox from two angles: at the *project level*, we identify the development patterns (e.g., feature additions, fix-heavy releases, scattered small changes) correlating with quality fluctuations, while at the *architecture level*, we localize regressions to specific high-risk architectural components. Our findings call for a new practice of quality assurance in the development of agent harnesses.

### 中文翻译

编码智能体（Coding Agent）是使用大语言模型（LLM）自主解决软件工程任务的系统，它们依赖于一个关键的中间层——**Agent Harness（智能体框架/中间件）**。这个中间件位于开发者和 LLM 之间，负责编排系统提示词、工具执行、上下文管理和迭代推理循环。虽然这些 Agent Harness 以极快的速度演化，但没有任何研究考察过这种演化如何影响智能体的质量（即有效性和效率）。从业者经常在 Agent Harness 更新后报告质量回退，但总是将其归因于底层模型而非 Harness 本身。

本文通过首次进行**控制变量纵向研究**来弥补这一空白，将 Agent Harness 的贡献独立出来。与以往固定 Harness 变化模型的做法不同，本文固定模型版本，仅变化 Agent Harness，评估了 35 个连续发布版本对智能体有效性和效率的影响。本文首先经验性地研究了五个主流开源 Agent Harness（Codex、Qwen Code、Gemini、OpenCode、OpenHands）的开发和发布演化，发现其发布速度惊人——超过每天两次发布，数月内积累数千个 issue。随后，本文对 Qwen Code CLI 的 35 个连续版本进行了受控的深度评估，在保持底层 LLM 不变的情况下，针对 50 个分层采样的 SWE-bench Verified 任务逐一测试，将质量波动追溯到特定的开发模式和架构组件。

研究发现：尽管 Agent Harness 代码库的复杂度和开发活动持续增长，但**在固定 LLM 版本的前提下，SWE-bench 基准得分（即 bug 修复率）在各版本间没有统计显著的改善**。更糟糕的是，较新的 Harness 版本消耗的计算 token 和工具调用次数几乎翻倍，却没有带来相应的质量提升。本文从两个层面解释了这一悖论：**项目层面**识别出与质量波动相关的开发模式（如功能添加、修复密集型发布、分散的小改动）；**架构层面**则将回退定位到特定的高风险架构组件。这些发现呼吁在 Agent Harness 开发中建立新的质量保证实践。

## 1. 解决什么问题？

### 背景

AI 辅助编程已经走过了好几个阶段。最开始是代码补全（比如 GitHub Copilot 帮你补全下一行），然后是代码生成（写一段注释让 AI 生成整个函数），现在到了**编码智能体（Coding Agent）**阶段——也就是能自主导航代码库、制定多步修改计划、运行编译器、执行测试、提交 PR 的 AI 系统。像 Claude Code、Codex CLI、Gemini CLI、Qwen Code 这样的工具，已经不只是"建议代码"，而是直接参与真实的软件开发流程。有研究显示，短短六个月内，五个主流编码智能体就提交了超过 45.6 万个 PR，覆盖 6.1 万个仓库。

每个编码智能体背后都有一个关键但常被忽视的软件层——**Agent Harness（智能体框架/中间件）**。它不是 LLM 本身，而是介于开发者和 LLM 之间的那层"胶水"代码：它负责写系统提示词、定义可用的工具、管理上下文窗口、处理推理循环。打个比方：LLM 是大脑，Agent Harness 就是身体——它决定大脑能做什么、怎么做、什么时候做。

### 问题是什么

核心问题是：**当 Agent Harness 不断更新迭代时，智能体的质量到底是变好了还是变差了？**

你可能会想："当然会变好啊，每次更新不是都加了新功能吗？" 但实际上，很多用户发现升级后智能体反而变"笨"了——代码修不好、token 消耗变多、推理变慢。但奇怪的是，大家通常把这些问题归咎于 LLM 模型本身，认为是"模型变差了"。

现有研究有一个根本性的混淆：大家都在一个固定的 Harness 上换不同的模型来测试，从来没有人反过来——**固定模型，只变化 Harness**。这导致我们不知道质量变化到底是模型升级带来的，还是 Harness 改动带来的。更严重的是，Harness 的发布速度极快（有些项目一天发布 2-3 次），代码量急剧膨胀，但没有人系统性研究过这种高速演化对智能体质量的真实影响。

## 2. 用了什么方法？

### 核心思想

**固定 LLM 模型不变，只变化 Agent Harness 版本，然后看智能体的质量和效率怎么变。** 就像做药物实验时，为了搞清楚"给药方式"对药效的影响，你让所有病人吃同一种药，但分别用口服、注射、贴片等不同方式给药，看效果差异。

### 方法架构

论文的整体方法分为两个阶段：

![[methodology_page1.png|800]]

> 图1：研究方法的整体概览。左侧是全景分析（RQ0），挖掘五个编码智能体 Harness 和两个基线项目，建立开发活跃度和维护负担的概览。右侧是纵向分析（RQ1-RQ3），选择 Qwen Code 进行受控纵向评估，35 个连续版本使用固定 LLM 评估 50 个 SWE-bench 任务，产出质量演化（RQ1）、质量偏移分析（RQ2）和架构敏感度分析（RQ3）。

**Agent Harness 的典型控制流架构：**

![[scaffolding_control_flow_page1.png|800]]

> 图2：Agent Harness 的典型控制流。Harness 编排 LLM 和执行环境之间的迭代循环：系统提示词 → LLM 推理 → 决策（工具调用还是最终回答）→ 工具执行 → 结果反馈 → 上下文更新 → 下一轮推理。

**参考架构（十组件架构）：**

![[reference_architecture_page1.png|800]]

> 图3：编码智能体 Agent Harness 的参考架构。通信主干（顶部）连接所有组件。核心组件（中部）实现智能体的主要功能。横切组件（两侧）提供基础设施服务。

### 关键创新

1. **首次隔离 Agent Harness 的纵向控制实验** — 以往研究都是在固定 Harness 上换模型，本文反其道而行之：固定 LLM（Qwen3-Next-80B-A3B-Instruct），只变化 35 个 Qwen Code CLI 的版本，真正隔离了 Harness 对质量的影响。

2. **提出"Hyper-churn"（超高频变更）概念** — 系统性地量化了 Agent Harness 的开发活跃度远超传统开源软件：每天 2-3 次发布、13-34 个 commit/天、PR 审查中位数不到 4 小时。这为理解 Harness 质量的剧烈波动提供了背景。

3. **双层面解释质量波动** — 项目层面（22 个开发因子，如代码变更量、commit 类型、贡献者活跃度）和架构层面（10 组件参考架构的组件级敏感度分析），提供了从宏观到微观的完整解释链。

4. **提出"非功能性智能体质量保证"（Non-functional Agentic Quality Assurance）** — 指出当前 Harness 的 CI/CD 流程缺少对智能体功能外质量（token 消耗、工具调用次数、推理效率）的回归测试，导致大量质量回退在发布前未被发现。

## 3. 实验怎么设计的？

### 数据集

- **SWE-bench Verified**：500 个经过人工验证的真实 GitHub issue 修复任务，覆盖 Django、scikit-learn、Sphinx、SymPy 和 Astropy 等 Python 仓库
- **分层采样**：按难度比例抽取 50 个任务（10% 子集），Easy（20 个，40%）、Medium（25 个，50%）、Hard（5 个，10%），Very Hard（0 个，仅占 0.6%）
- **排除标准**：排除 8 个 gold patch 验证环境也无法通过的任务
- **每个任务运行 2 次**，取平均值以减少 LLM 生成随机性

### 研究对象

**全景分析（RQ0）**：
- 5 个 Agent Harness：Gemini CLI（Google）、Codex（OpenAI）、OpenCode（Anomaly）、OpenHands CLI、Qwen Code（Alibaba）
- 2 个基线项目：VS Code、GitHub CLI（作为传统开源软件的对照）

**纵向分析（RQ1-RQ3）**：
- 单一 Agent Harness：Qwen Code CLI（35 个连续版本：v0.0.10 到 v0.10.3）
- 固定 LLM：Qwen3-Next-80B-A3B-Instruct（自托管在 vLLM 上，确保模型版本完全一致）

### 评估指标

| 指标 | 维度 | 含义 |
|------|------|------|
| **Resolve Rate（修复率）** | 有效性 | 生成的 patch 通过所有测试的百分比 |
| **Token Consumption（Token 消耗）** | 效率 | 每个任务平均消耗的 LLM token 数 |
| **Tool Call Frequency（工具调用频率）** | 效率 | 每个任务平均工具调用次数 |

### 主要结果

**RQ0：Agent Harness 的开发规模和演化特征**

| 统计项 | 结果 |
|--------|------|
| 发布频率 | 1.5-18 次/周，比传统项目高 13-28 倍 |
| 代码提交 | 13-34 commits/天，远超传统 CLI 项目 |
| PR 审查时间 | 中位数 < 4 小时 |
| Issue 积累 | 数千个 issue，关闭率仅 54%（OpenCode）到 81.8%（Gemini CLI） |
| Bug 修复 | 约 30% 的 commit 是 bug 修复，反映"边开发边灭火"的模式 |

**RQ1：Agent 质量随版本演化的趋势**

![[rq1_combined_metrics_page1.png|800]]

> 图4：35 个版本的综合质量指标演化。上：修复率（Resolve Rate）波动无显著趋势；中：Token 消耗显著上升趋势；下：工具调用次数显著上升趋势。

**RQ1 核心发现：**

1. **修复率无显著改善** — Spearman 相关系数 $\rho = 0.208, p = 0.231$，无统计显著的单调趋势。早期版本有时反而优于后期版本。
2. **Token 消耗翻倍** — 后期版本 token 消耗显著增加（$\rho = 0.751, p < 0.001$，趋势 +2.0%/版本）。
3. **工具调用次数增加** — 虽然无显著单调趋势，但后期版本的工具调用次数明显高于早期版本。
4. **失败任务消耗更多资源** — 未解决的任务平均消耗 697.7K token 和 12.95 次工具调用，而成功任务仅需 258.7K token 和 7.2 次工具调用（分别为 2.7 倍和 1.8 倍）。

**RQ2：版本级开发模式与质量偏移的关联**

![[rq2_simplified_heatmap_page1.png|800]]

> 图5：Cliff's delta 效应量比较 Good vs Bad 版本的 22 个开发因子。仅统计显著因子着色。

**RQ2 核心发现：**

| 发现 | 核心结论 |
|------|----------|
| 功能密集型发布 | 与更高修复率显著相关（$\rho = 0.438$），但以增加 token 消耗和工具调用为代价 |
| 修复密集型发布 | 增加 token 消耗但不改善修复率 |
| 大型 PR | 与更低的 token 消耗相关（$\rho = -0.441$），合并变更有助于减少开销 |
| 代码清理 | 与更低的 token 消耗相关 |
| 重构 | 与修复率负相关（$\rho = -0.372$），无质量收益 |

**RQ3：架构组件级敏感度分析**

![[rq3_extended_heatmap.png|800]]

> 图6：组件级敏感度分析热图。红色 = 高风险组件（修改频繁关联质量回退），绿色 = 低风险组件。

**RQ3 核心发现：**

| 组件 | 风险级别 | 说明 |
|------|----------|------|
| **LLM Provider** | **高风险** | 修改与质量回退高度关联，但新增适配器长期有益 |
| **Context Management** | **高风险** | 扩展上下文管理反而降低 token 效率 |
| **Extensibility** | **低风险** | 扩展层修改与更好的 token 效率相关 |
| **Security** | **低风险** | 安全修复始终带来安全或中性的质量结果 |
| **Persistence** | **中等** | 重构与效率提升相关 |

## 4. 消融实验与结论

### 消融设计

本文的"消融"主要体现在两个分析策略上：

1. **绝对分析（Absolute Analysis）** — 将所有 35 个版本的累计指标直接做 Spearman 相关分析，考察长期趋势
2. **增量分析（Delta Analysis）** — 计算相邻版本间的差值，去除长期累积效应，只分析单次版本变更的即时影响

此外，在 RQ3 中使用了**偏 Spearman 相关（Partial Spearman Correlation）**：控制整体代码变更量这一混淆变量，以隔离单个组件变更的真实影响。

### 关键结论

1. **Agent Harness 不是"越更新越好"**：在固定 LLM 的前提下，35 个版本的 Qwen Code CLI 的修复率没有任何统计显著的改善趋势。这说明我们看到的智能体能力提升，很大程度来自 LLM 升级，而不是 Harness 本身的改进。

2. **"越做越贵"但"不会更好"**：后期版本消耗近 2 倍的 token 和工具调用，但没有带来相应的修复率提升。这是一个"效率-有效性"背离。

3. **功能添加是修复率的唯一催化剂**：只有功能密集型发布与更高的修复率正相关，但它们是以牺牲效率为代价的。

4. **架构组件的"脆弱性"不均衡**：LLM Provider 和 Context Management 是最脆弱的组件，而 Extensibility 和 Security 是最安全的。

5. **根本原因：缺少非功能性智能体质量保证**：所有质量回退的案例都通过了现有的 CI/CD 测试。这说明当前测试体系无法检测智能体级别的质量退化——因为传统测试只检查功能正确性（代码是否能跑），不检查智能体行为质量（修 bug 效率、token 消耗等）。

## 5. 借鉴价值

### 对该领域的贡献

1. **开辟了 Agent Harness 演化研究的新方向**：首次系统性地研究了 Agent Harness 的演化如何影响编码智能体质量，挑战了"LLM 升级是智能体质量提升的主因"这一默认假设。

2. **提供了方法论基准**：固定 LLM + 变化 Harness 的纵向控制实验设计，为后续研究提供了可复现的方法论模板。

3. **量化了"Hyper-churn"现象**：为理解 AI 软件开发项目的独特演化模式提供了数据基础。

4. **提出了"非功能性智能体质量保证"概念**：为 AI 智能体开发中的质量保障实践提供了新的研究方向和实践指导。

### 横向对比

与同类研究的区别：

| 对比维度 | 本文 | 以往研究 |
|----------|------|----------|
| 变量控制 | 固定 LLM，变化 Harness | 固定 Harness，变化 LLM |
| 时间跨度 | 纵向（35 个版本） | 快照式（单一版本） |
| 评估维度 | 有效性 + 效率 | 通常仅有效性 |
| 解释层次 | 项目级 + 架构级 | 仅结果报告 |
| 研究对象 | Harness 本身 | 模型本身 |

独特之处在于，本文不是提出新的智能体技术，而是**对现有智能体开发实践进行了一次"体检"**，揭示了行业默认假设中存在的问题。

### 局限性

1. **单一模型**：仅使用 Qwen3-Next-80B-A3B-Instruct 一个模型，不同模型可能与 Harness 交互方式不同
2. **单一 Harness 的纵向分析**：Qwen Code CLI 的结果不一定能直接推广到其他 Harness
3. **任务样本量**：50 个 SWE-bench Verified 任务可能无法覆盖所有罕见任务类型
4. **时间限制**：600 秒超时可能影响复杂任务的完成率
5. **GitHub 数据可靠性**：部分开发活动可能发生在私有分支或内部仓库
6. **SWE-bench 局限性**：仅测试 Python 仓库的 bug 修复能力，不涵盖其他编程语言或任务类型

## 我的评价

**8.5/10** — 这是一篇非常扎实的经验研究论文。它不追求"提出新方法"，而是通过精心设计的控制实验，揭示了当前编码智能体开发中一个被忽视但至关重要的问题：Agent Harness 的快速演化并没有带来预期的质量提升，反而导致了效率下降。实验设计严谨（固定 LLM、纵向 35 版本、分层采样）、分析全面（项目级 + 架构级 + 定性案例）、结论深刻（"非功能性智能体质量保证"）。对 AI 智能体开发者和研究者都有很强的实践指导意义。扣分点在于：仅覆盖一个 Harness 和一个模型，泛化性有待验证；同时缺少对"应该如何做"的具体建议（如如何设计智能体质量回归测试流水线）。

## 相关论文
- [[SWE-bench_Language_Models_Can_Resolve_GitHub_Issues]] — 本文使用的评估基准
- [[Agentic_Software_Engineering_Foundational_Pillars_and_a_Research_Roadmap]] — 同一团队（Hassan 等）的智能体软件工程路线图，本文是该路线的具体实践
- [[Inside_the_Scaffold_A_Source-Code_Taxonomy_of_Coding_Agent_Architectures]] — 另一篇关于 Agent Harness 架构分类的研究，与本文的参考架构互补
- [[Model_Context_Protocol_MCP_Tool_Descriptions_are_Smelly]] — 同一团队关于 Agent Harness 中工具描述质量的研究

## 外部资源
- [arXiv 论文页](https://arxiv.org/abs/2607.03691)
- [PDF 下载](https://arxiv.org/pdf/2607.03691)
- [HTML 版本](https://arxiv.org/html/2607.03691v2)
- [Replication Package](https://github.com/oussamabsghaier/agent-harness-evolution)（将在论文被接收后公开）