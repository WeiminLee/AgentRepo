---
date: "2026-08-11"
paper_id: "2608.09629"
title: "Rethinking Self-Evolving Agents: Do We Still Need Prescribed Optimization Pipelines?"
aliases: [OEO, Open-Ended Optimization]
authors: "Hui Xue, Fan Yang"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - self-evolving-agent
  - open-ended-optimization
  - OEO
  - optimization-contract
  - meta-policy
  - hallucination-analysis
  - capability-adaptive
  - SkillOpt
  - GEPA
quality_score: "8.8/10"
created: "2026-08-11"
updated: "2026-08-11"
status: analyzed
---

# Rethinking Self-Evolving Agents: Do We Still Need Prescribed Optimization Pipelines?

## 基础信息

- **论文ID**：arXiv:2608.09629 (cs.AI)
- **作者**：Hui Xue, Fan Yang
- **机构**：Microsoft Research
- **发布时间**：2026-08-10
- **链接**：[arXiv](https://arxiv.org/abs/2608.09629) | [PDF](https://arxiv.org/pdf/2608.09629)
- **代码**：未公开
- **研究领域**：自进化智能体 / 开放端优化 / 中间件设计
- **一句话概括**：当 frontier model 足够强时，**框架不需要预设优化管线**——让 optimizer 在线编排改进过程（OEO）即可达到甚至超越手动设计的管线，但这一结论有**能力边界**：弱 optimizer 无法通过 OEO 接口运行，中等 optimizer 下预设管线反而更优。

## 摘要

### 英文原文

> Self-evolving agents are usually built around prescribed optimization pipelines: the framework decides how to gather evidence, revise a persistent artifact, select candidates, and stop. We ask whether this task-specific procedure remains necessary when a frontier model acts as the optimizer. We introduce Open-Ended Optimization (OEO), which keeps the objective, permitted interactions, resource budget, data boundary, and evaluation fixed while allowing the optimizer to compose the improvement process online. We compare OEO with two complementary prescribed approaches: SkillOpt, a staged pipeline with bounded edits, and GEPA, a reflective evolutionary search. Across 14 head-to-head comparisons over 8 benchmark-target-model settings, GPT-5.5-driven OEO records 12 wins, 1 tie, and 1 narrow loss of 0.21 percentage points. It uses a median 34.3 percent of SkillOpt's configured target-interaction token budget. A one-shot, zero-interaction control shows that the gains are not explained by a single prior-driven rewrite. However, delegation has a capability boundary: SkillOpt outperforms OEO with a medium optimizer, and a weak optimizer cannot operate through the unchanged OEO interface. In the fully instrumented OEO-SkillOpt pair, trajectory analysis further shows that prescription changes how optimization proceeds more consistently than it changes final behavior. Together, these findings recast prescribed pipelines as capability-dependent scaffolding: essential constraints remain external, but a sufficiently capable optimizer can compose the route from measurable feedback to persistent improvement.

### 中文翻译

自进化智能体通常围绕**预设优化管线**构建：框架决定如何收集证据、修订持久工件、选择候选、何时停止。本文问：当 frontier model 充当 optimizer 时，这种任务特定的流程是否仍然必要？我们提出**开放端优化（OEO）**，它固定目标、允许交互、资源预算、数据边界和评估，但允许 optimizer 在线编排改进过程。与 SkillOpt（分阶段管线 + 有界编辑）和 GEPA（反思式进化搜索）对比，在 8 个基准-目标模型设定下的 14 场 head-to-head 比较中，GPT-5.5 驱动的 OEO 取得 12 胜、1 平、1 负（仅差 0.21 个百分点）。它使用 SkillOpt 配置的目标交互 token 预算的中位 34.3%。零交互的一次性控制表明，增益不能用单次先验驱动重写来解释。但**委派存在能力边界**：中等 optimizer 下 SkillOpt 优于 OEO，弱 optimizer 无法通过 OEO 接口操作。在全量仪表化的 OEO—SkillOpt 对比中，轨迹分析进一步表明：**预设改变优化路径的程度比改变最终行为更一致**。这些发现将预设管线重新定位为**能力依赖的脚手架**：必要约束仍然外部持有，但能力足够的 optimizer 可以从可测量反馈中自己编排改进路线。

## 1. 解决什么问题？

### 核心问题

自进化智能体领域有一个潜藏的前提假设：**框架必须规定"如何"改进**——收集什么证据、如何诊断、提出什么修订、保留哪些候选、何时停止。几乎所有现有系统都遵循这个假设，但从来没有人问过：**当 optimizer 是 frontier model 时，是否仍然需要这个预设？**

### 两个关键概念区分

论文提出了一个极具洞察力的概念框架：

- **优化合约（Optimization Contract）**：框架必须固定的东西——目标、权限、资源预算、数据边界、评估。这些始终是**框架的职责**。
- **优化元策略（Optimization Meta-Policy）**：任务特定的改进流程——收集什么证据、如何修订、如何选择、何时停止。这是**可以被委派**的部分。

关键在于：**合约是"优化什么"的治理，元策略是"如何优化"的路线**。现有文献把两者打包在一起，本文首次将它们拆开，并问：当 optimizer 足够强时，元策略是否可以由 optimizer 在线编排？

### 为什么重要

- 如果预设管线是必要的，那么框架设计者必须为每个新任务/新场景精心设计流程
- 如果不必要，那么框架可以更轻量，只保留合约约束，让 optimizer 自己决定路线
- 结论直接影响整套自进化中间件的设计哲学

## 2. 用了什么方法？

### 2.1 OEO：开放端优化

OEO 是一个**合约强制的 agent 循环**（Algorithm 1）：

```
Contract C = {s₀, budget B, sealed split D_final}
状态 z_t = (skill s_t, history H_t, checkpoints K_t, remaining resources b_t)

每轮:
  a_t = M_opt(z_t; C)       -- optimizer 选择动作
  validate a_t               -- 合约验证
  case Revise(s'): s ← s', commit
  case Select(j): selected ← K[j]
  case Stop: break
  case Inspect/RunTarget: execute, append observation
```

**关键设计选择**：
- 不预设反思模板、编辑语言、候选调度、停止规则
- 只暴露 4 类操作：Revise（编辑技能）、Select（选择checkpoint）、Stop（停止）、Inspect/RunTarget（收集证据）
- 每轮优先执行，立即生效
- optimizer 可以随时切换回任意 checkpoint

### 2.2 两个对比预设管线

| 维度 | SkillOpt | GEPA | OEO |
|------|----------|------|-----|
| 证据调度 | 固定 rollout 和 reflection batch | 父代和小批量选择 | optimizer 自定 |
| 诊断 | 成功/失败分解 | 轨迹条件反思 | optimizer 自定 |
| 修订空间 | 有界 patch 算子 | 自由文本变异 | 自选编辑或重写 |
| 候选保留 | 严格改进门控 + 拒绝编辑记忆 | Pareto 感知池更新 | optimizer 自选 checkpoint |
| 调度/停止 | 固定阶段和 epoch | 预算内进化循环 | 预算内自适应 |
| 返回技能 | 验证集最佳 | 验证集候选 | optimizer 自选 checkpoint |

SkillOpt = **管线中心**的预设（框架决定证据路由、编辑形式、接受策略、更新节奏）
GEPA = **搜索中心**的预设（框架控制父代选择、评估节奏、群体保留、终止条件）

两者不共享编辑语言或搜索拓扑，但共享"框架预设优化流程"这一属性。

### 2.3 实验设定

**基准**：SearchQA (n=1400)、SpreadsheetBench (n=280)、OfficeQA (n=172)、LiveMathematicianBench (n=124)

**目标模型**：Qwen3.5-4B、GPT-5.5

**Optimizer**：GPT-5.5（所有方法都用同一个 optimizer 模型）

**关键对齐**：所有方法从同一初始技能开始，在同一优化合约下运行，使用同一 frozen evaluator

## 3. 实验怎么设计的？

### 3.1 主实验设计

**8 个 SkillOpt 对比设定**（4 基准 × 2 目标模型）+ **6 个 GEPA 确认性对比**（SearchQA/OfficeQA/LiveMath × 2 目标模型，SpreadsheetBench 的 GEPA 为事后分析，不计入确认性计数）

总共 14 场 head-to-head 比较。

### 3.2 核心结果

| 基准 | 目标模型 | Initial | SkillOpt | GEPA | OEO |
|------|---------|---------|----------|------|-----|
| SearchQA | Qwen3.5-4B | 0.6693 | 0.7221 | 0.7507 | **0.7514** |
| SearchQA | GPT-5.5 | 0.7857 | 0.8657 | **0.8736** | 0.8714 |
| SpreadsheetBench | Qwen3.5-4B | 0.2107 | 0.1964 | 0.2214† | **0.2464** |
| SpreadsheetBench | GPT-5.5 | 0.3964 | **0.7607** | 0.4964† | **0.7607** |
| OfficeQA | Qwen3.5-4B | 0.2616 | 0.2849 | 0.2500 | **0.3081** |
| OfficeQA | GPT-5.5 | 0.5872 | 0.7035 | 0.6977 | **0.7267** |
| LiveMath | Qwen3.5-4B | 0.3065 | 0.6129 | 0.6210 | **0.6532** |
| LiveMath | GPT-5.5 | 0.3871 | 0.5000 | 0.4032 | **0.6855** |

**总计**：12 胜、1 平、1 负（仅差 0.21 个百分点）

### 3.3 Token 效率

OEO 使用 SkillOpt 配置目标交互 token 预算的**中位 34.3%**，在所有设定中均未超过预算。在 GPT-5.5 目标的 SpreadsheetBench 上，仅用 6.1% 的预算就追平了 SkillOpt 的最高分 0.7607。

这种效率是**选择性目标交互**，而非全面缩减：在 3 个设定中 OEO 的 optimizer token 略超 SkillOpt 预算。

### 3.4 一次性控制实验

让 GPT-5.5 仅基于初始技能和静态信息（没有交互、没有 rollout、没有观察轨迹）做一次重写，测试 OEO 的增益是否来自 frontier model 的先验知识：

| 基准 | 目标 | Initial | 一次性重写 | OEO |
|------|------|---------|-----------|-----|
| SearchQA | Qwen3.5-4B | 0.6693 | 0.6900 | **0.7514** |
| SearchQA | GPT-5.5 | 0.7857 | 0.8357 | **0.8714** |
| LiveMath | Qwen3.5-4B | 0.3065 | 0.2742 | **0.6532** |
| LiveMath | GPT-5.5 | 0.3871 | 0.3468 | **0.6855** |

**结论**：先验知识有帮助（SearchQA 提升 2-5 个百分点），但差 OEO 6-35 个百分点。交互式循环提供了**一次性重写不可复现的增益**。

### 3.5 能力边界实验

在协议冻结下，变化 optimizer 能力（Qwen3.5-4B 弱 / Qwen3.5-27B 中 / GPT-5.5 前沿）：

| 基准 | 方法 | 弱 | 中 | 前沿 |
|------|------|----|----|------|
| LiveMath | OEO | blocked | 0.4919 | **0.6532** |
| LiveMath | SkillOpt | 0.5565 | **0.5887** | 0.6129 |
| SearchQA | OEO | blocked | 0.6807 | **0.7514** |
| SearchQA | SkillOpt | 0.6579 | **0.7157** | 0.7221 |

**关键发现**：
- 弱 optimizer（Qwen3.5-4B）无法通过 OEO 接口产生有效操作 → blocked
- 中等 optimizer 下 SkillOpt 反超 OEO（LiveMath +9.68pp，SearchQA +3.50pp）
- OEO 对 optimizer 能力更敏感（从 中→前沿 提升 16.13pp / 7.07pp，SkillOpt 仅 2.42pp / 0.64pp）
- **委派不是 optimizer 无关的包装器**

## 4. 消融实验与结论

### 4.1 路径分析（Path Analysis）

论文没有传统的消融实验，而是对 OEO 和 SkillOpt 的完整轨迹进行了**过程级诊断**：

**3 个路径指标**（全部 8 个设定中 OEO 都更高）：
1. **最大标准化编辑**：OEO 的单次最大编辑量更大
2. **最大 Markdown 节覆盖**：OEO 的编辑触及更广的 skill 结构
3. **修订流失率（Revision Churn）**：OEO 的早期修改被后续修改覆盖的比例更高

### 4.2 行为重叠分析

尽管路径不同，**最终选择的技能在 item 级行为上高度重叠**：

| 基准 | 目标 | Agreement | J_C | J_G |
|------|------|-----------|-----|-----|
| SearchQA | Qwen3.5-4B | 0.8793 | 0.8486 | 0.5567 |
| SearchQA | GPT-5.5 | 0.9629 | 0.9581 | 0.7500 |
| SpreadsheetBench | GPT-5.5 | 0.9000 | 0.8767 | 0.8136 |
| LiveMath | GPT-5.5 | 0.7016 | 0.5978 | 0.3617 |

- 7/8 设定中 pass/fail agreement > 0.78
- 5/8 设定中 correct-set Jaccard > 0.70
- 有趣的是：**文本距离和行为距离的 Spearman 相关系数只有 0.3095**，说明文本差异和最终行为差异需要分开评估

### 4.3 核心结论

1. **预设管线不是必要的**：当 optimizer 足够强时，OEO 在 14 场对比中 12 胜 1 平 1 负
2. **但委派有边界**：中等能力下预设管线反而更好，弱 optimizer 无法通过 OEO 接口运行
3. **预设改变路径多于改变行为**：路径差异大，但最终行为往往高度重叠
4. **优化合约应该留在框架中**，元策略可以根据 optimizer 能力自适应委派

## 5. 借鉴价值

### 5.1 核心贡献

1. **概念贡献**：第一次将"优化合约"和"优化元策略"明确分离，为自进化中间件设计提供了理论坐标系
2. **实证贡献**：系统性地证明了 frontier model 可以在没有预设管线的情况下组织技能改进，且效率更高
3. **边界发现**：精确定位了委派的能力边界——中等 optimizer 下预设管线反超，弱 optimizer 完全无法通过 OEO 接口
4. **路径分析**：揭示了"文本路径 ≠ 行为路径 ≠ 最终行为"三个层次的独立性

### 5.2 横向对比

| 对比维度 | SkillOpt (基线) | SkillOpt-Lite | OEO (本文) |
|---------|----------------|---------------|------------|
| 设计哲学 | 管线中心 | 减法重构 | 委派主义 |
| 优化流程 | 分阶段、有界编辑、验证门控 | 极简 3 原则 + 代码调试循环 | optimizer 自由编排 |
| 对 optimizer 要求 | 低 | 中 | 高 |
| 效率 | 基准 | 大幅提升 | 中位 34.3% 预算 |
| 性能 | 基准 | 全面超越 SkillOpt | 12/14 胜出 |
| 泛化性 | 技能优化 | 技能 + Harness | 通用合约框架 |

**与 SkillOpt-Lite 的关系**：
- SkillOpt-Lite 走的是"减法"路线：保留管线结构但剪枝冗余组件
- OEO 走的是"委派"路线：让 optimizer 自己决定流程
- 两者在终点上有趣地收敛：都认为 SkillOpt 的管线过于复杂，但给出了不同的简化路径
- OEO 的概念更激进，但 SkillOpt-Lite 对弱 optimizer 更友好

**与 GEPA 的关系**：
- GEPA 是搜索中心的预设，OEO 是零预设
- GEPA 在 SearchQA GPT-5.5 上以 0.21pp 优势获胜，是 OEO 唯一输掉的对比
- 说明在某些设定下，搜索中心的预设仍然有独特价值

**与 SkillProx 的关系**：
- SkillProx 走的是"更精细的元策略"路线（前向-后向 + 效用审计）
- OEO 则是"放弃元策略"路线
- 两者是不同方向的极端：SkillProx 认为元策略可以更复杂，OEO 认为元策略可以不存在

### 5.3 局限性

1. **仅限 skill 优化**：实验设定在自然语言 skill 优化上，能否推广到 memory、tool-use policy 等 artifact 类型未验证
2. **仅限单一 optimizer 系列**：GPT-5.5 是唯一的 frontier optimizer，其他 frontier model（Claude 4、Gemini 3）未测试
3. **OEO 接口不是零设计**：虽然不预设流程，但 4 类操作接口本身也是一种设计选择
4. **SpreadsheetBench 的 GEPA 对比是事后分析**：2 个单元格不计入确认性计数
5. **代码未公开**：无法复现
6. **路径分析仅限 OEO-SkillOpt 对**：GEPA 的 checkpoint 记录不全，无法做同样的路径分析

## 6. 与已有笔记的对比分析

### 6.1 与 [[SkillOpt-Lite_Better_and_Faster_Agent_Self-evolution|SkillOpt-Lite]] 的对比

| 维度 | SkillOpt-Lite | OEO (本文) |
|------|--------------|-----------|
| 对 SkillOpt 的态度 | 减法重构（保留管线结构，剪枝冗余） | 委派主义（放弃预设流程） |
| 理论框架 | ZO 形式化 + PAC 学习 | 合约 vs 元策略概念分离 |
| 对 optimizer 的要求 | 中等（Claude Code 层面的 coding agent） | 高（仅 GPT-5.5 级别有效） |
| 能力边界 | 未明确讨论 | 明确实证（中等 + 弱 optimizer 对比） |
| 效率提升 | 大幅加速收敛 | 中位 34.3% 预算 |
| 泛化性 | 自然推广到 HarnessOpt | 通用合约框架，理论上可泛化 |

**关键差异**：SkillOpt-Lite 从"理论"角度论证什么是必要的，OEO 从"实证"角度论证什么是可委派的。两者都指向管线简化，但简化路径完全不同。

### 6.2 与 [[SkillProx_Self-Evolving_Agent_Skills_via_Proximal_Textual_Gradient_Descent|SkillProx]] 的对比

| 维度 | SkillProx | OEO (本文) |
|------|----------|-----------|
| 设计哲学 | 更精细的元策略（前向-后向 + 效用审计） | 放弃元策略，自由编排 |
| 流程复杂度 | 高（闭环诊断 + 近端精炼 + 知识单元分解） | 极低（仅 4 类操作） |
| 对 optimizer 的要求 | 中 | 高 |
| 娱乐排除 | 专门做删除/降级机制 | 由 optimizer 自定 |
| 融合方向 | 元策略可以作为"合约"继续存在 | 元策略被委派给 optimizer |

**核心分歧**：SkillProx 认为"元策略可以更精细"，OEO 认为"元策略可以不存在"。SkillProx 关注的是元策略的**质量**，OEO 关注的是元策略的**必要性**。

### 6.3 与 [[Rethinking_Self-Evolving_Agent_Skills_Feedback_Dynamics|Feedback Dynamics]] 的对比

**有趣的一致性**：两者都做了"控制实验"来揭示自进化过程中被忽视的真相：Feedback Dynamics 揭示反馈构成的影响，OEO 揭示流程预设的影响。两者都采用了"只变化一个变量"的严格方法论。

**互补性**：
- Feedback Dynamics 的结论（进化是稀疏的、验证过滤的搜索，依赖模型和基准）为 OEO 的"委派"提供了底层观察——如果进化本质上是稀疏搜索，那么预设的复杂流程可能确实不必要
- OEO 的结论反过来为 Feedback Dynamics 的"稀疏性"提供了解释：如果 optimizer 自己可以编排流程，那么预设的"固定轮次"可能造成了不必要的 token 浪费

## 我的评价

### 方法论评分：9/10

- **概念清晰度**：论文的核心贡献是对"合约 vs 元策略"的区分，这个区分简洁有力，为整个领域提供了一个新的理论坐标系
- **实验设计**：14 场 head-to-head 对比覆盖了 2 个不同风格的预设管线（SkillOpt 和 GEPA），避免了"只对比一个基线"的常见陷阱
- **控制实验**：一次性控制 + 能力边界 + 路径分析，层层递进，回答了一个完整的"为什么"链条
- **唯一不足**：SpreadsheetBench 的 GEPA 对比是事后分析，不是完整预算下的对比

### 实验质量评分：9/10

- 8 个基准 × 2 目标模型 × 3 方法，系统性地覆盖了不同难度和任务类型
- 使用 GPT-5.5 作为统一 optimizer，避免了 optimizer 差异带来的混淆
- 所有方法从同一初始技能、同一合约开始，对齐严格
- 路径分析的方法论创新（最大编辑/节覆盖/流失率 + 行为重叠分析）提供了超越分数比较的深度

### 创新性评分：8.5/10

- 概念创新（合约 vs 元策略）是领域内第一个系统性的概念框架
- 实证创新（委派的能力边界）是此前没有人系统测试过的
- 方法创新（OEO 协议）本身设计简洁，但步骤-1 贡献是概念框架
- 路径分析的行为-文本分离方法有方法论价值

### 局限性评分：7/10

- 仅限单一 optimizer 系列（GPT-5.5），缺乏跨模型验证
- 仅限 skill 优化，未扩展到 memory、tool-use policy
- 代码未公开
- GEPA 对比不完全（SpreadsheetBench 事后分析）
- OEO 接口本身也是一种设计选择

### 综合评分：8.8/10

这是一篇**高概念、高实证、高方法论**的论文。它用最简洁的实验设计回答了领域内最根本的问题之一。虽然没有开源代码限制了复现性，但论文的完整性和透明性（包括完整的路径分析定义和失败的详细报告）弥补了这一不足。

## 相关论文

- [[SkillOpt-Lite_Better_and_Faster_Agent_Self-evolution|SkillOpt-Lite]] — 减法重构，ZO 形式化；OEO 的"委派"和 SkillOpt-Lite 的"减法"指向不同的简化路径
- [[SkillProx_Self-Evolving_Agent_Skills_via_Proximal_Textual_Gradient_Descent|SkillProx]] — 更精细的元策略，前向-后向 + 效用审计；OEO 的"放弃元策略"和 SkillProx 的"精细元策略"是正交方向
- [[Rethinking_Self-Evolving_Agent_Skills_Feedback_Dynamics|Feedback Dynamics]] — 反馈构成控制实验；发现进化是稀疏的验证过滤搜索，与 OEO 的委派结论互补
- [[SkillOpt-Lite_Better_and_Faster_Agent_Self-evolution]] 中引用的 SkillOpt 原始论文 — OEO 的主要对比基线
- GEPA (Reflective Prompt Evolution Can Outperform Reinforcement Learning, ICLR 2026) — OEO 的第二个对比基线，搜索中心预设
- ADAS (Automated Design of Agentic Systems) — 元 agent 编程 agent 设计，OEO 的"委派"理念在 agent 设计层面的对应
- AFlow (Automating Agentic Workflow Generation) — 搜索代码表示的 workflow，与 OEO 的"不预设流程"理念交叉
- Library Drift (Diagnosing and Fixing a Silent Failure Mode in Self-Evolving LLM Skill Libraries) — skill 漂移诊断，与 OEO 的"路径分析"方法论互补

## 外部资源

- [arXiv](https://arxiv.org/abs/2608.09629)
- [PDF](https://arxiv.org/pdf/2608.09629)
- [GitHub Copilot Responses API](https://github.com/features/copilot) — 所有 GPT-5.5 调用使用的 API
- [SkillOpt 仓库](https://github.com/microsoft/SkillOpt)
- [OfficeQA 仓库](https://github.com/databricks/officeqa)

## 关键图示

### 优化合约 vs 元策略

![[2608.09629_figure1_optimization_contract_v12.png|800]]
> 两种设计共享相同的外部优化合约。预设管线在框架中固定任务特定的改进流程；OEO 让 frontier optimizer 在线编排该流程。

### 前沿比较结果

![[2608.09629_headline_results.png|800]]
> 左：OEO 与 SkillOpt 和 GEPA 的 sealed-score 差异；右：OEO 和 GEPA 的目标交互 token 使用量（占 SkillOpt 参考预算的百分比）。

### 路径分歧 vs 行为重叠

![[2608.09629_obs3_path_function.png|800]]
> OEO 减 SkillOpt 的所有路径差异均为正，但 pass/fail 一致性和 correct-set Jaccard 因设定而异。