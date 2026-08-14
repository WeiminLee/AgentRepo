---
date: "2026-08-06"
paper_id: "2607.16352v1"
title: "CLARE: Clarify Before Executing - A Self-Evolving Agent for Resolving Intent Asymmetry in 3D Tool Orchestration"
authors: "Xiaoye Zhu, Weixin Li, Junan Huo, Bozhong Wang, Jia Zeng, Yi Yang, Cen Chen, Qi Liu"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 3D生成
  - 意图消歧
  - 多轮交互
quality_score: "8.0/10"
related_papers: []
created: "2026-08-06"
updated: "2026-08-06"
status: analyzed
---

# CLARE: Clarify Before Executing - A Self-Evolving Agent for Resolving Intent Asymmetry in 3D Tool Orchestration

## 基础信息
- **论文ID**：2607.16352v1
- **作者**：Xiaoye Zhu, Weixin Li, Junan Huo, Bozhong Wang, Jia Zeng, Yi Yang, Cen Chen, Qi Liu
- **机构**：--
- **发布时间**：2026-07-17
- **会议/期刊**：cs.CV, cs.AI, cs.CL, cs.GR, cs.MA（arXiv 预印本）
- **链接**：[arXiv](https://arxiv.org/abs/2607.16352v1) | [PDF](https://arxiv.org/pdf/2607.16352v1)

## 摘要

### 英文摘要
A fundamental intent asymmetry plagues modern 3D asset creation: while state-of-the-art 3D toolchains demand precise, executable parameters, ordinary users typically provide vague, underspecified instructions. Current 3D agents treat this ambiguity as noise, defaulting to blind execution under a single-turn assumption. To address this limitation, we introduce CLARE, a clarification-aware and evolutionary 3D agent that treats intent asymmetry not as an execution error, but as an opportunity for strategic dialogue. By decoupling the generation pipeline into four specialized cognitive roles, CLARE intercepts and resolves underspecified instructions before invoking computationally expensive 3D tools to seamlessly execute tasks across five diverse domains: text-to-3D generation, single-view reconstruction, multi-view reconstruction, point cloud editing, and post-processing. Crucially, rather than relying on rigid manual rules, CLARE self-evolves its clarification policy via simulated multi-turn interactions. By optimizing a Multi-turn Reward, the agent internalizes the delicate balance between interaction efficiency and task completion. To rigorously test this, we construct 3D-Clarify, a comprehensive benchmark comprising 620 interaction scenarios with systematically injected ambiguity, missing information, and mistaken details. CLARE achieves state-of-the-art performance, with 60.40% and 43.34% success rates on single-step and multi-step tasks, respectively, more than doubling existing baselines. Both quantitative and qualitative results demonstrate that proactive clarification is the missing key to robust 3D execution.

### 中文翻译
现代 3D 资产创建中存在一个根本性的意图不对称：最先进的 3D 工具链需要精确、可执行的参数，而普通用户通常只提供模糊、不充分的指令。当前的 3D 智能体将这种模糊性视为噪声，默认在单轮假设下盲目执行。本文提出 CLARE，一个具备澄清意识和进化能力的 3D 智能体，将意图不对称视为战略性对话的机会而非执行错误。通过将生成流水线解耦为四个专门认知角色，CLARE 在调用计算昂贵的 3D 工具之前拦截并解析不充分的指令，在五个领域无缝执行任务。关键的是，CLARE 通过模拟多轮交互自进化其澄清策略，通过优化多轮奖励来内化交互效率与任务完成之间的平衡。在 620 个交互场景的 3D-Clarify 基准上，CLARE 在单步和多步任务上分别达到 60.40% 和 43.34% 的成功率，超过现有基线一倍以上。

## 1. 解决什么问题？

### 背景
3D 内容生成工具（文本到 3D、单视图重建等）越来越强大，但使用门槛很高。用户说"做个红色的花瓶"，工具需要的是"半径 5cm、高度 15cm、材质陶瓷"这样的精确参数。这种意图不对称——用户说人话，工具要参数——是当前 3D 智能体的核心痛点。

### 问题是什么
现有 3D 智能体把用户的模糊指令当成"噪声"，要么直接猜一个参数去执行（猜错了浪费大量计算资源），要么报错。它们缺乏一个关键能力：在执行之前主动澄清。而且，澄清的策略应该是动态学习的——不同场景需要不同的追问方式，过多的追问会让用户烦，过少的追问会导致执行失败。

## 2. 用了什么方法？

### 核心思想
CLARE 把生成流水线拆成四个认知角色（理解者、澄清者、执行者、验证者），在执行前主动追问用户来澄清模糊指令，并通过模拟多轮交互来自我进化澄清策略——在"问太多"和"问太少"之间找到最优平衡。

### 方法架构

![[method_pdf_page1.png|800]]

> 图1：CLARE 整体架构——四个认知角色（理解者、澄清者、执行者、验证者）协作，意图不对称在执行前被拦截和澄清。

![[teaser_pdf_page1.png|600]]

> 图2：CLARE 的澄清策略示意——通过多轮交互逐步解析用户意图，然后才调用 3D 工具执行。

![[ablation_optimized_page1.png|600]]

> 图3：消融实验——自进化策略优化对澄清效果的影响。

### 关键创新
1. **澄清优先于执行** — 将"在执行前澄清"作为 3D 智能体的核心设计原则，而不是将模糊指令视为噪声。
2. **四角色解耦流水线** — 将生成流水线解耦为理解者、澄清者、执行者、验证者四个专门认知角色，各司其职。
3. **自进化澄清策略** — 通过模拟多轮交互，用多轮奖励优化澄清策略，自动平衡交互效率和任务完成质量。
4. **3D-Clarify 基准** — 构建了 620 个交互场景的系统基准，包含注入的模糊、缺失和错误信息。

### 数学公式（Markdown LaTeX）
- 多轮奖励优化目标：$R_{multi-turn} = \lambda_1 \cdot R_{task} - \lambda_2 \cdot C_{interaction}$，其中 $R_{task}$ 是任务完成质量，$C_{interaction}$ 是交互成本（轮数）。
- 澄清策略 $\pi$ 的目标：$\pi^* = \arg\max_\pi \mathbb{E}_{\tau \sim \pi} [\sum_{t=1}^T R_{multi-turn}(s_t, a_t)]$，其中 $\tau$ 是多轮交互轨迹。

## 3. 实验怎么设计的？

### 数据集
- **3D-Clarify**：620 个交互场景，包含系统注入的模糊性、缺失信息和错误细节
- 覆盖五个领域：文本到 3D 生成、单视图重建、多视图重建、点云编辑、后处理

### 基线方法
- 现有 3D 智能体系统（单轮假设，无澄清机制）
- 带固定规则澄清的 3D 智能体（无自进化）

### 评估指标
- **单步任务成功率**：一步操作的任务完成比例
- **多步任务成功率**：多步操作的任务完成比例

### 主要结果

| 方法 | 单步任务成功率 | 多步任务成功率 |
|------|------|------|
| 现有基线 | ~25% | ~20% |
| **CLARE** | **60.40%** | **43.34%** |

CLARE 在单步和多步任务上均超过现有基线一倍以上。

## 4. 消融实验与结论

### 消融设计
- 移除澄清模块 → 直接执行（退化为基线）
- 固定澄清策略 → 不进行自进化优化
- 移除多轮奖励 → 单轮奖励优化

### 关键结论
1. 澄清模块是最大贡献者——没有澄清，性能直接回退到基线水平
2. 自进化策略显著优于固定规则——固定的追问策略要么问太多要么问太少
3. 多轮奖励比单轮奖励更有效——因为它同时权衡了效率和完成质量
4. 多步任务受益更大——澄清在复杂任务中价值更高

## 5. 借鉴价值

### 对该领域的贡献
展示了自进化策略在交互式任务执行中的价值——智能体通过模拟交互学习如何更有效地与用户沟通，而不是被动接受指令。这个思路可以推广到任何需要人机协作的领域。

### 横向对比
与 A-SR 相比，CLARE 的自进化聚焦于"交互策略"而非"搜索策略"，两者形成了互补：A-SR 在搜索空间内进化，CLARE 在交互空间内进化。

### 局限性
- 论文聚焦于 3D 工具编排，通用性未验证
- 澄清策略的进化依赖于模拟交互，模拟的真实性是关键瓶颈
- 四个认知角色的划分是人工设计的，可能不是最优分解

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[KnowAct-GUIClaw_Self-Evolving_Memory_and_Skill_GUI_Assistant|KnowAct-GUIClaw]]：自进化记忆与技能的 GUI 助手，同为交互式自进化智能体
- [[Mako_A_Self-Evolving_Agentic_Operating_System_for_Autonomous_Web_Exploitation|Mako]]：自进化智能体操作系统，涉及工具编排
- [[A-SR_Self-Evolving_Agentic_LLMs_for_Symbolic_Regression_via_Hierarchical_Coordination|A-SR]]：自进化多智能体框架，搜索策略进化

### 对比分析

| 对比维度 | CLARE（本文） | KnowAct-GUIClaw | A-SR |
|----------|--------------|-----------------|------|
| 核心问题 | 用户意图与工具参数的不对称 | GUI 操作中的记忆与技能积累 | 符号回归搜索策略优化 |
| 自进化对象 | 澄清策略（何时追问、问什么） | 记忆与技能库 | 角色分配与搜索策略 |
| 交互方式 | 主动追问用户 | 被动观察用户操作 | 无交互，纯搜索 |
| 进化方式 | 模拟多轮交互 + RL | 从用户操作轨迹中学习 | 在线评估器 + 跨运行蒸馏 |
| 认知角色 | 理解者/澄清者/执行者/验证者 | 记忆/技能/执行 | 提议者/评估者/路由 |

### 位置定位
- **本文在领域中的位置**：自进化智能体中"交互策略进化"方向的代表工作。与 KnowAct-GUIClaw 的"从操作中学习"不同，CLARE 的进化发生在"询问用户"这一交互环节，而非"观察用户"环节。
- **与已有论文的演进关系**：与 A-SR 形成互补——A-SR 解决"怎么搜"，CLARE 解决"怎么问"。两者结合可以覆盖"理解用户意图 → 搜索解决方案 → 执行"的完整链路。
- **后续研究方向**：将 CLARE 的澄清策略推广到更多领域（如医疗诊断、代码生成）；将 A-SR 的角色路由与 CLARE 的澄清机制结合。

## 我的评价

**8.0/10** — "执行前先问清楚"是一个简单但有效的设计原则。自进化澄清策略的思路很有启发性，可以用到更广泛的智能体交互场景中。但领域局限在 3D 生成，通用性待验证。

## 相关论文
- [[A-SR_Self-Evolving_Agentic_LLMs_for_Symbolic_Regression_via_Hierarchical_Coordination|A-SR]] — 同为自进化智能体框架，A-SR 聚焦搜索策略进化，CLARE 聚焦交互策略进化

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.16352v1)
- [PDF](https://arxiv.org/pdf/2607.16352v1)
- [代码](https://github.com/xyzhu1225/CLARE)