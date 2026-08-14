---
date: "2026-08-11"
paper_id: "2608.07885"
title: "Reason Wide, Not Deep: Amortizing the Reasoning Premium into Distilled Skills"
aliases: [Reason_Wide]
authors: "Agamdeep Singh, Srishti Gautam, Priyanshu Gupta, Nikita Mehrotra etc."
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-distillation
  - reasoning-amortization
  - trajectory-to-skill
  - passive-distillation
  - coding-agent
  - token-efficiency
  - 技能蒸馏
  - 推理摊销
quality_score: "8.2/10"
related_papers:
  - "SkillReducer_Optimizing_LLM_Agent_Skills_for_Token_Efficiency"
  - "Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills"
  - "Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents"
  - "Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation"
created: "2026-08-11"
updated: "2026-08-11"
status: analyzed
---

# Reason Wide, Not Deep: Amortizing the Reasoning Premium into Distilled Skills

## 基础信息
- **论文ID**：2608.07885
- **作者**：Agamdeep Singh, Srishti Gautam, Priyanshu Gupta, Nikita Mehrotra, Tanmay Bakshi, Sumit Gulwani
- **机构**：Microsoft
- **发布时间**：2026-08-08
- **会议/期刊**：COLM 2026 Efficient Reasoning Workshop
- **链接**：[arXiv](https://arxiv.org/abs/2608.07885) | [PDF](https://arxiv.org/pdf/2608.07885)

## 摘要

### 英文摘要
Reasoning modes of language models outperform their non-reasoning counterparts on multi-step agentic tasks, but pay a 3-6x premium in output tokens on every episode -- much of it spent re-deriving procedures that are shared across episodes of the same domain. We show this recurring cost can be amortized: a coding agent analyses a small corpus of existing trajectories from a training split and compiles a compact natural-language skill that is injected into the non-reasoning model's system prompt. Across four agentic benchmarks (ALFWorld, tau2-bench telecom and retail, and SpreadsheetBench-Verified), skills recover 55%-100%+ of the reasoning gap for GPT-5.4-mini on held-out tasks -- exceeding the reasoning mode outright on two of four -- while emitting 2.7-6x fewer output tokens and zero reasoning tokens. Notably, reasoning traces are not a prerequisite: skills distilled from non-reasoning trajectories alone remain competitive with skills distilled from paired reasoning/non-reasoning corpora, with domain-dependent differences between the two sources. We interpret these results through a search lens: test-time reasoning is deep search inside a single episode, re-paid at every deployment, while corpus distillation is wide search across episodes, paid once. The two recover overlapping procedural knowledge, and width over cheap trajectories is often the better buy -- with the residual gap on some domains (telecom, SpreadsheetBench) delineating where genuinely per-instance deep search remains necessary.

### 中文翻译
推理模式的语言模型在多步智能体任务上优于非推理模式，但每次交互都要支付 3-6 倍的输出 token 溢价——其中大部分被用于重新推导同一领域内跨交互共享的程序性知识。本文证明这种重复成本可以被摊销：一个编码 agent 分析训练集上少量现有轨迹，编译成一份紧凑的自然语言技能，注入非推理模型的系统提示中。在四个智能体基准（ALFWorld、tau2-bench 电信和零售、SpreadsheetBench-Verified）上，技能恢复了 GPT-5.4-mini 推理能力差距的 55%-100%+，在两个基准上甚至超过推理模式，同时输出 token 减少 2.7-6 倍且零推理 token。值得注意的是，推理轨迹并非前提：仅从非推理轨迹蒸馏的技能与从配对推理/非推理语料蒸馏的技能同样有竞争力，只是存在领域相关的差异。本文通过搜索视角解释这些结果：测试时推理是单次交互内的深度搜索，每次部署都要重新支付；而语料蒸馏是跨交互的广度搜索，只需支付一次。两者恢复的是重叠的程序性知识，利用廉价轨迹做广度搜索往往是更好的选择——而部分领域（电信、SpreadsheetBench）残留的差距正好划定了那些真正需要按实例深度搜索的边界。

## 1. 解决什么问题？

### 背景
大语言模型的推理模式（reasoning mode，如 OpenAI o1/o3、DeepSeek-R1）通过"先思考再行动"的链式推理在数学、编程和多步智能体任务上显著超越非推理模式。但这种提升的代价是巨大的：每次交互模型都要**从头生成推理 token**，即使在同一个领域内反复遇到相同类型的问题。例如在零售客服场景中，agent 每次交互都要重新"推导"出"在调用账户查询工具之前，必须先确认客户提供了邮箱地址"这一规则——在 22 次 rollout 中，这个错误出现了 13 次，占所有工具错误的 94%。

### 问题是什么
核心问题是：**推理模式每次交互都要重新支付高额推理 token 成本，但其中大部分推理花在了"重新推导领域内共享的程序性知识"上，而不是处理当前实例特有的情况。** 这种"推理溢价"（reasoning premium）每轮都产生，无法一次支付、多次摊销。现有方法要么在单次交互内压缩推理（如 Chain of Draft、token budget 控制），要么使用 prompt 优化器（如 OPRO、GEPA）通过大量 rollout 循环来优化提示——但它们要么依然在每轮支付推理成本，要么需要大量在线 rollout 才能优化。本文要问的是：**有多少推理溢价可以被一次性地、离线地摊销，而不是每轮都付？**

## 2. 用了什么方法？

### 核心思想
用**一个编码 agent 离线分析少量已有轨迹**，从中提取出领域内共享的程序性知识，编译成**一次编写、多次复用的自然语言技能**，注入到非推理模型的系统提示中，让非推理模型直接用技能替代推理——**把"深度搜索"（每轮推理）变成"广度搜索"（跨轨迹提取模式）**。

### 方法架构

**被动技能蒸馏（Passive Skill Distillation）三步走：**

```mermaid
graph LR
    A[Step 1: 收集训练轨迹] --> B[Step 2: 编码 agent 蒸馏技能]
    B --> C[Step 3: 注入系统提示部署]
    C --> D[非推理模型 + 技能]
    D --> E[零推理 token, 匹配或超越推理模式]
    E --> F[异步收集新轨迹]
    F -.-> A
```

> 图1：被动技能蒸馏的完整闭环。无需新 rollout 收集，只需分析已有轨迹。

**详细流程：**

**Step 1：收集训练语料。** 对每个领域，用训练集 rollout 模型：ALFWorld 50 任务、SSB-Verified 50 任务、tau2-telecom 50 任务、tau2-retail 35 任务。在配对条件（paired condition）中，语料包含同任务的 think 和 no-think 轨迹；在 no-think-only 条件中，只包含后者。这些就是普通的评估 rollout——实际生产中往往已经存在。

**Step 2：用编码 agent 蒸馏。** 一个编码 agent A（LLM + 文件系统和代码执行工具，这里用 Claude Code + Claude Sonnet 5）在包含语料库的目录中打开，接收固定的自然语言指令 P。agent 会：
- 比较失败与成功的轨迹（以及有配对数据时，对比 no-think 失败与 think 成功）
- 计算语料级统计量——失败模式频率、动作 n-gram、循环检测、胜负对比
- 在统计量指向的地方深入阅读单条轨迹
- **编写并运行自己的分析代码**（如错误类型频率统计、动作序列分析）
- 输出 40-130 行 markdown 的技能，规则具体且可追溯到轨迹证据

例如零售技能中的一条规则："在调用 find_user_id_by_email 之前，检查客户消息是否真的包含邮箱地址……这个 bug 出现在 22 次 rollout 中的 13 次，占了 18 个工具错误中的 17 个。"

**Step 3：部署。** 技能直接追加到非推理模型的系统提示中：$\pi_\sigma(\cdot) = M_{nr}(\cdot | \text{sys} \oplus \sigma)$。无需改动 harness、解码或工具。技能作为可缓存的提示前缀，边际部署成本可忽略。技能按模型和领域分别蒸馏。

### 关键创新
1. **被动蒸馏（Passive Distillation）** — 不需要新 rollout 来收集蒸馏数据，只分析**已存在的轨迹**。编码 agent 自己编写分析代码来提取统计模式，而不是依赖预定义的模板或启发式。这意味着蒸馏成本极低：$1-$3 的编码 agent 时间就能为每个领域生成一个技能。
2. **推理摊销（Reasoning Amortization）** — 把"推理溢价"从每轮支付（deep search）转为一次支付、多次复用（wide search）。核心洞察：推理模型花大量 token 重新推导的其实是可以跨交互共享的程序性知识——这些知识不需要每轮重新发现。技能恢复 55%-100%+ 的推理差距，同时输出 token 减少 2.7-6 倍。
3. **推理轨迹非必需（Reasoning Traces Not Required）** — 仅从非推理轨迹蒸馏的技能与从配对推理轨迹蒸馏的技能同样有竞争力。这有重要的实践意义：完整的摊销闭环（部署廉价 agent → 收集日志 → 蒸馏 → 重新部署）可以在完全不调用推理模型的情况下运行，进一步降低成本。
4. **搜索视角统一框架（Search Lens）** — 把推理重定义为"深度搜索"（单次交互内）、蒸馏重定义为"广度搜索"（跨交互）。两者恢复的是重叠的程序性知识，但成本结构截然不同。广度搜索在"程序性知识跨交互共享"的领域严格占优，而深度搜索在"实例特有"的推理（如长依赖链、特定电子表格逻辑）中不可替代——两者互补而非竞争。

### 数学公式（Markdown LaTeX）
- 蒸馏技能的部署：$\pi_\sigma(\cdot) = M_{nr}(\cdot | \text{sys} \oplus \sigma)$
- 每轮 token 节省：$\Delta = T_{\text{think}} - T_{\text{skill}}$，如电信领域 $2,143 - 597 = 1,546$ token/轮
- 推理成本结构 VS 蒸馏成本结构：
  - 推理（深度搜索）：每轮 $C_{\text{inference}} = T_{\text{think}} \times \text{token\_cost}$
  - 蒸馏（广度搜索）：$C_{\text{distill}} = \$1.28\text{-}\$2.44 \text{ (一次)}, \quad C_{\text{deploy}} = T_{\text{skill}} \times \text{token\_cost} \text{ (每轮)}$
  - 摊销回本点：累积节省超过一次性蒸馏成本后的每轮都是纯节省

## 3. 实验怎么设计的？

### 数据集
- **ALFWorld**（Shridhar et al., 2021）：基于文本的具身家务任务，ReAct 风格 agent，可允许命令集，最多 40 步。蒸馏用 50 训练任务，评估用不相交的 50 个 held-out 任务。指标：win rate。
- **SpreadsheetBench-Verified（SSB-Verified）**（Ma et al., 2024）：真实电子表格操作任务，agent 对实时工作簿编写和执行 openpyxl/pandas 代码。50 个 held-out 任务。指标：modification accuracy。
- **tau2-bench telecom 和 retail**（Barres et al., 2025; Yao et al., 2024）：对话式客户服务 agent，带工具使用和模拟用户的双控环境。电信 50 训练/40 测试，零售 35 训练/40 测试。指标：pass rate。

### 基线方法
- **think mode**（推理模式）：GPT-5.4-mini 的 reasoning_effort=medium，Qwen3.6-27B 的 enable_thinking=true
- **no-think**（非推理模式）：同一模型，关闭推理
- **GEPA**（Agrawal et al., 2026）：最先进的反射式 prompt 进化器，在 tau2 领域上对比（120 次 metric call 预算）

### 评估指标
- **成功率**（Success Rate / Win Rate / Pass Rate）：各基准的领域标准指标，3 个 seed 的均值
- **平均每轮输出 token**（Mean Output Tokens per Episode）：衡量 token 效率
- **Token Reduction**：相对于 think 模式的 token 减少倍数
- **生产代价**（Production Cost）：生成技能的美元成本

### 主要结果

**核心发现（Table 1）：技能打破准确率-token 前沿**

| 基准 | 模式 | GPT-5.4-mini 得分 | GPT-5.4-mini Token | Token 减少 | Qwen3.6-27B 得分 | Qwen3.6-27B Token | Token 减少 |
|------|------|---|---|---|---|---|---|
| ALFWorld | think | 0.713 | 3,723 | -- | 0.773 | 9,232 | -- |
| | no-think | 0.567 | 952 | 3.9x | 0.827 | 991 | 9.3x |
| | **no-think + skill** | **0.787** | **832** | **4.5x** | **0.980** | **619** | **14.9x** |
| SSB-Verified | think | 0.613 | 3,291 | -- | 0.560 | 2,826 | -- |
| | no-think | 0.447 | 960 | 3.4x | 0.640 | 2,432 | 1.2x |
| | **no-think + skill** | **0.560** | **831** | **4.0x** | **0.673** | **2,729** | **1.0x** |
| tau2-telecom | think | 0.450 | 2,143 | -- | 0.933 | 6,058 | -- |
| | no-think | 0.192 | 421 | 5.1x | 0.883 | 985 | 6.2x |
| | **no-think + skill** | **0.333** | **597** | **3.6x** | **0.933** | **1,026** | **5.9x** |
| tau2-retail | think | 0.350 | 1,615 | -- | 0.633 | 4,124 | -- |
| | no-think | 0.325 | 536 | 3.0x | 0.600 | 1,058 | 3.9x |
| | **no-think + skill** | **0.408** | **565** | **2.9x** | 0.558 | 1,180 | 3.5x |

这对 GPT-5.4-mini 意味着：
- ALFWorld：技能 **0.787 > think 0.713**，超推理模式！token 减少 4.5x
- 零售：技能 **0.408 > think 0.350**，超推理模式！token 减少 2.9x
- SSB-Verified：技能 0.560 恢复 55% 的推理差距（0.613-0.447=0.166，恢复 0.113）
- 电信：技能 0.333 恢复 55% 的推理差距（0.450-0.192=0.258，恢复 0.141）

对 Qwen3.6-27B 同样有效：ALFWorld 达到 0.980（近天花板），电信匹配 think 模式（0.933）且 token 减少 5.9x。

**图 1 直观展示了技能的 Pareto 前沿突破**：在所有基准上，技能点都落在灰色基线（think ↔ no-think 切换追踪的 Pareto 前沿）之上——即在不增加 token 的情况下获得更高准确率，或在不降低准确率的情况下使用更少 token。

**案例研究（ALFWorld "put a cool tomato in microwave"）：**
- 无技能：从不执行 cooling 步骤，把"cool"当成属性而非动作，反复 look 直到 40 步上限
- 有技能：规则明确说明形容词如 cool 必须用 `cool X with fridge 1` 显式执行，第 19 步发出 cool 命令，30 步完成
- 数值影响：missed-transform 失败从 35.9% 降到 11.5%，stall 循环从 28.7% 降到 5.3%

## 4. 消融实验与结论

### 消融设计

**消融 1：蒸馏来源（Table 2）** — 从非推理轨迹蒸馏 vs 从配对（推理+非推理）轨迹蒸馏。对比 GPT-5.4-mini 的 no-think-only 技能和 paired-corpus 技能。

| 基准 | 配对蒸馏得分 | 配对 Token | 非推理蒸馏得分 | 非推理 Token |
|------|------|-----|------|------|
| ALFWorld | 0.813 | 748 | 0.787 | 832 |
| SSB-Verified | 0.460 | 820 | **0.560** | 831 |
| tau2-telecom | 0.325 | 533 | 0.333 | 597 |
| tau2-retail | **0.458** | 599 | 0.408 | 565 |

**消融 2：与 prompt 优化器对比（Table 3）** — 在 tau2 领域上对比 GEPA（120 次 metric call 预算）。

| 领域 | no-skill | think | GEPA | Ours (skill) | GEPA 成本 | Ours 成本 |
|------|----------|-------|------|--------------|-----------|-----------|
| 零售 | 0.325 | 0.350 | 0.392 | **0.458** | $13.02 | **$1.28** |
| 电信 | 0.192 | 0.450 | 0.308 | **0.325** | $2.26 | **$2.44** |

### 关键结论

1. **技能恢复大部分推理差距**：在 4 个基准上，技能恢复 55%-100%+ 的推理差距，在 ALFWorld 和零售上甚至超越推理模式。技能不仅节省 token，还因聚合了 50 轮训练轨迹的经验而比"每轮重新推导"更可靠。

2. **推理轨迹非必需**：非推理轨迹蒸馏的技能在所有基准上都有竞争力（SSB 甚至反超 10 分）。这意味着完整的摊销闭环可以完全不调用推理模型运行——"部署廉价 agent → 收集日志 → 蒸馏 → 重新部署"。

3. **广度搜索 vs 深度搜索互补**：在程序性知识跨交互共享的领域（ALFWorld 的原子指令、零售的认证流程），广度搜索严格占优。在实例特有逻辑的领域（电信的长依赖链、SSB 的特定电子表格逻辑），深度搜索仍然不可替代——两者互补而非竞争。

4. **优于自动 prompt 优化**：技能在 tau2 两个领域都优于 GEPA，且生产成本低 4.1 倍（$3.72 vs $15.28）。GEPA 需要大量在线 rollout 来评估每个候选 prompt，而蒸馏只需要一次离线分析。

5. **Qwen3.6-27B 的异常**：零售领域技能倒退 4.2 分（0.600 → 0.558），因为 think/no-think 差距几乎为零且基座已足够胜任，额外规则可能过度约束。这提示"技能不是万能的"，需要基座模型本身有足够的性能支撑。

## 5. 借鉴价值

### 对该领域的贡献
1. **首次系统量化"推理溢价的可摊销部分"**：通过搜索视角（深度 vs 广度）形式化地解释了推理 token 的浪费来源，并给出"程序性知识可一次提取、多次复用"的实证——恢复 55%-100%+ 的推理差距，token 减少 2.7-6x。
2. **极简但有效的"被动蒸馏"管线**：不需要专门的蒸馏训练、不需要 RL 训练、不需要新 rollout——只需要一个已有的轨迹语料库 + 一个编码 agent 一次分析。成本低至 $1-3/领域，且与现有生产系统无缝集成（技能只是追加到系统提示的一段文本）。
3. **推理轨迹非必需的重要结论**：对实践者来说，这意味着不用为蒸馏而专门部署昂贵的推理模型——廉价的非推理模型 rollout 就已足够。

### 横向对比
- 相比 **SkillReducer**（技能 token 压缩）：SkillReducer 关注"已有的技能如何瘦身"，本文关注"如何从轨迹中蒸馏出技能来替代推理"。两者互补：SkillReducer 压缩的是已有的技能内容，本文首次创建了这个技能。
- 相比 **Trace2Skill**（从轨迹蒸馏技能）：Trace2Skill 用"patch 合并"方式从轨迹中提取可迁移技能，但未从"推理摊销"角度量化技能的价值。本文的独特贡献在于把技能定位为"推理模式的替代品"，用 think/no-think 差距恢复率作为核心指标，而非单纯的技能质量。
- 相比 **Anything2Skill**（从外部知识编译技能）：Anything2Skill 从**外部文档**（手册、日志等）编译技能，本文从**模型自身轨迹**蒸馏。前者依赖外部知识源，后者利用已有交互数据——两种技能来源正交可互补。
- 相比 **Evidence Over Plans（SPARK）**（轨迹级验证蒸馏）：SPARK 关注"验证蒸馏后的技能质量"，本文关注"蒸馏技能是否值得替代推理模式"。两者在评估维度上不同：SPARK 用验证器保真，本文用 token 效率和推理差距恢复率。

### 局限性
- **蒸馏方差未受控**：每个模型-领域对只蒸馏一次，没有测量蒸馏方差。Qwen 零售领域的倒退说明过程并非完全可靠。
- **覆盖范围有限**：仅覆盖 2 个模型和 4 个领域，技能是模型特定的，跨模型迁移未测试。
- **技能依赖外部编码 agent**：蒸馏依赖 Claude Code（Claude Sonnet 5），如果编码 agent 本身能力不足，技能质量可能下降。
- **被动蒸馏的"被动"也是双刃剑**：只能从已有轨迹中提取模式，无法主动探索未覆盖的失败模式。
- **技能是静态的**：一旦部署，技能不会自动随环境变化而更新，需要手动或异步更新循环。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillReducer_Optimizing_LLM_Agent_Skills_for_Token_Efficiency|SkillReducer]] — 技能 token 压缩/去膨胀
- [[Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills|Trace2Skill]] — 从轨迹蒸馏可迁移技能
- [[Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]] — 从外部知识编译技能
- [[Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation|SPARK (Evidence Over Plans)]] — 轨迹级验证蒸馏

### 对比分析

| 对比维度 | 本文 (Reason Wide) | SkillReducer | Trace2Skill | Anything2Skill |
|----------|------|------|------|------|
| 核心问题 | 推理 token 溢价可以摊销吗？ | 技能 token 膨胀如何瘦身？ | 从轨迹中提取可迁移技能 | 从外部知识编译技能 |
| 方法范式 | 编码 agent 离线分析轨迹→自然语言技能 | 对抗 delta debugging + taxonomy 渐进披露 | 轨迹→patch→层级合并→SKILL.md | 分解→plan-and-expand→结构化技能契约 |
| 技能来源 | 模型自身轨迹 | 已有技能文件 | 模型自身轨迹 | 外部知识库（手册/日志/示例） |
| 技能载体 | 自然语言 markdown 规则（40-130行） | 分层架构（核心规则+按需加载） | SKILL.md 文档 | 结构化技能契约（调用条件/禁忌/动作/约束/证据） |
| 评估指标 | think/no-think 差距恢复率 + token 效率 | 压缩率 + 功能质量 retention | 技能质量 + 迁移性 | 成功率（与 RAG 对比） |
| 关键洞见 | 推理=深度搜索，蒸馏=广度搜索，两者互补 | less-is-more：移除非必要内容减注意力分散 | 不切轨迹，用 patch 级合并 | 技能 + RAG 联合优于纯 RAG |
| 独特价值 | 首次系统量化推理的可摊销部分 | 55k 技能实证揭示技能膨胀问题 | 层级式 patch 合并的可扩展性 | 异构知识源统一编译为技能 |
| 成本 | $1-3/领域（一次） | 一次性压缩代价 | 轨迹收集+patch 合并 | 知识库索引+编译 |
| 推理关系 | 技能替代推理，无需推理轨迹 | 技能瘦身，与推理无关 | 技能从轨迹来，可用于推理/非推理 | 技能从外部知识来，补 RAG 短板 |

### 位置定位
- **本文在领域中的位置**：技能蒸馏领域的一个新视角——不是"如何蒸馏更好的技能"，而是"技能可以替代推理模式来节省成本"。把技能的价值从"提升 agent 能力"重新定义为"降低推理 token 成本的同时保持能力"。
- **演进关系**：传统的 trace→skill 方法（Trace2Skill、SkillDisCo 等）关注"如何从轨迹提取更好技能"；本文关注"为什么技能值得提取"——从经济角度量化了技能的投资回报率。与 SkillReducer（技能压缩）、Anything2Skill（外部知识编译）形成完整的技能生态：**创建（本文/Trace2Skill/Anything2Skill）→ 优化（SkillReducer）→ 部署（替代推理模式，本文）**。
- **后续研究方向**：① 把本文的搜索视角与 SkillReducer 的压缩方法结合：蒸馏出技能后用 SkillReducer 进一步瘦身；② 把本文的"推理摊销"框架与 Trace2Skill 的层级合并结合，在更大规模轨迹上验证 amortization 效果；③ 探索技能自动更新机制，解决技能的静态性问题；④ 跨模型迁移：同一领域的技能是否可跨模型家族复用？

## 我的评价

**8.2/10** — 以一个极简但有效的"被动蒸馏"管线，系统量化了"推理溢价的可摊销部分"，给出了搜索视角（深度 vs 广度）的统一理论框架，实证了技能可替代推理模式（55%-100%+ 恢复，2.7-6x token 节省，甚至超越推理）。局限在于蒸馏方差未受控、覆盖范围有限、技能静态不更新。理论和实践价值都高，但规模化和自动化方面还可以更深入。

## 相关论文
- [[SkillReducer_Optimizing_LLM_Agent_Skills_for_Token_Efficiency|SkillReducer]] — 技能 token 压缩，互补（创建后压缩）
- [[Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills|Trace2Skill]] — 从轨迹蒸馏技能，同源方法
- [[Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]] — 从外部知识编译技能，技能来源互补
- [[Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation|SPARK (Evidence Over Plans)]] — 轨迹验证蒸馏，质量保证互补

## 外部资源
- [论文链接](https://arxiv.org/abs/2608.07885)
- [PDF](https://arxiv.org/pdf/2608.07885)