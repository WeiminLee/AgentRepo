---
date: "2026-08-13"
paper_id: "arXiv:2606.01139"
title: "SkillRevise: Improving LLM-Authored Agent Skills via Trace-Conditioned Skill Revision"
authors: "Yuxuan Liu, Zhaochen Su, Lingyun Xie, Yuhao Zhang, Qing Zong, Jiahe Guo, Zhongwei Xie, Yiyan Ji, Yauwai Yim, Hongyu Luo, Xiyu Ren, Ruan Chenyu, Haoran Li, Yangqiu Song"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - trace-to-skill
  - cold-start
  - skill-revision
  - execution-grounded
  - principle-memory
  - verifier-first
pdf_path: "2606.01139.pdf"
quality_score: "8.5/10"
created: "2026-08-13"
updated: "2026-08-13"
status: analyzed
---

# SkillRevise: Improving LLM-Authored Agent Skills via Trace-Conditioned Skill Revision

## 基础信息
- **论文ID**：arXiv:2606.01139
- **作者**：Yuxuan Liu, Zhaochen Su, Lingyun Xie, Yuhao Zhang, Qing Zong, Jiahe Guo, Zhongwei Xie, Yiyan Ji, Yauwai Yim, Hongyu Luo, Xiyu Ren, Ruan Chenyu, Haoran Li (corresponding), Yangqiu Song
- **机构**：HKUST, HIT, HIT Shenzhen, Nanjing University, HKU
- **发布时间**：2026-05-31
- **会议/期刊**：arXiv (cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2606.01139) | [PDF](https://arxiv.org/pdf/2606.01139) | [本地PDF](2606.01139.pdf) | [Code](https://github.com/HKUST-KnowComp/skillrevise)

## 摘要

### 英文摘要
Agent skills are procedural artifacts that enable LLM agents to execute workflows, verify constraints, and recover from failures. Existing self-evolving methods refine skills using accumulated trajectories. However, they struggle in cold-start settings, where only an initial, imperfect skill is available. Consequently, skill construction defaults to expert authoring or one-shot LLM generation. Expert-authored skills are costly and may not align with how LLM agents actually execute tasks, while one-shot generated skills can be syntactically well formed yet behaviorally weak. To bridge this gap, we propose SkillRevise, an execution-grounded framework designed to iteratively refine these initial skills. SkillRevise diagnoses skill defects from execution evidence, retrieves relevant repair principles from a general memory, and applies execution-anchored edits. By re-executing candidates, it retains the first verifier-passing skill within the revision budget and falls back to empirical utility only when no candidate succeeds. Evaluated across three benchmarks and five LLMs, SkillRevise substantially outperforms one-shot baselines, improving the base agent's success rate on SkillsBench from 36.05% to 61.63%. Furthermore, the revised skills transfer across both executors and task environments, suggesting that SkillRevise captures reusable procedural knowledge beyond any single executor.

### 中文翻译
Agent skill 是让 LLM 智能体执行工作流、验证约束、从失败恢复的程序性制品。现有自进化方法用累积轨迹精炼技能，但在**冷启动**环境中——只有一个初始的不完美技能可用——会失效。因此技能构造退化为专家编写或一次性 LLM 生成：专家编写的贵且未必符合 LLM 实际执行方式；一次性生成的也许语法正确但行为薄弱。为弥合此缺口，本文提出 **SkillRevise**——基于执行的框架，迭代精炼初始技能：从执行证据**诊断技能缺陷**，从通用记忆**检索相关修复原则**，应用**执行锚定的编辑**。对候选重新执行，在修订预算内保留**第一个通过验证器**的技能，仅当无候选成功时回退到经验效用。在三个基准、五个 LLM 上，SkillRevise 大幅优于一次性基线，把基础 agent 在 SkillsBench 上的成功率从 36.05% 提升到 61.63%。修订后的技能还能跨执行器和任务环境迁移，说明其捕获了超越任何单一执行器的可迁移程序性知识。

## 1. 解决什么问题？

### 背景
Skill 是让 LLM agent 在复杂环境中执行多步工作流、验证约束、从失败中恢复的"程序性知识"。它不像原子工具那样只是单个 API 调用，而是告诉 agent **什么时候该做什么、怎么验证结果、出错了怎么处理**。

但 skill 有个尴尬的现实：**低质量或匹配不当的 skill 不仅帮不上忙，甚至可能让 agent 表现更差**。SkillsBench 的研究发现，自生成的 skill 不可靠；SWE-Skills-Bench 和 SkillReducer 也报告了 skill 可能降低性能的情况。

现有获取 skill 的三条路都有硬伤：
1. **检索复用**（从已有 skill 库匹配）——选到的 skill 未必匹配目标任务，导致执行中断
2. **自进化**（从累积轨迹中蒸馏 skill）——需要大量经验，在新场景下遭遇冷启动
3. **直接生成**（专家手写或 LLM 一次性生成）——专家手写贵且不贴合 LLM 实际执行方式；一次性生成"语法正确但行为薄弱"

### 问题是什么
**冷启动场景下，怎么把一个"语法漂亮但跑不通"的初始 skill，迭代修订成"真能跑通"的可用 skill？**

核心痛点拆解：
1. **没有累积轨迹**：自进化方法（Trace2Skill、SkillDisCo）依赖大量轨迹来蒸馏 skill，冷启动时无从下手
2. **一次性生成不可靠**：LLM 一次性写的 skill 看起来像模像样，但实际执行时会因为缺少关键验证步骤、过度具体化、或抽象层级错误而失败
3. **专家手写不现实**：成本高、不可规模化，且专家写的 skill 可能不符合 LLM agent 实际执行方式
4. **Skill 设计的核心张力**（图 1）：过于"实例特定"的 skill 会编码脆弱的捷径，过于"通用"的 skill 又无法指导具体执行——好的 skill 应该从执行轨迹中抽象出可执行的、验证器对齐的原则

![[2606.01139_intro.png|600]]

> 图 1：Skill 设计的核心张力——避免实例特定捷径和模糊建议，trace-conditioned 原则提供可执行的、验证器对齐的指导。

## 2. 用了什么方法？

### 核心思想
**把 skill 修订定义为"执行锚定 + 原则记忆 + 验证器优先"的有限预算迭代搜索**：执行当前 skill → 从执行证据诊断缺陷 → 从通用原则记忆检索修复模式 → 生成执行锚定的编辑 → 重新执行候选 → 保留第一个通过验证器的版本，全失败时回退到经验效用最优。

### 方法架构

![[pipeline.pdf|800]]

> 图 2：SkillRevise 完整 pipeline。实线箭头表示一个有限预算的执行锚定修订 episode：执行当前 skill → 诊断证据 → 检索并绑定活跃原则 → 生成锚定候选 → 重新执行 → 保留第一个通过验证器的 skill，无候选成功时回退到效用最优。虚线箭头表示可选的部署后记忆吸收。

### 关键创新

1. **任务特定/通用知识的分解（Diagnosis + Principle Memory）** — 把修订拆为两部分：Diagnosis 是任务特定的（当前这次执行哪里失败了、该保留什么），Principle Memory 是跨任务通用的（这类缺陷怎么修）。这种分解让修复知识可以在任务间迁移，同时诊断保持对当前任务的精确性。

2. **执行锚定编辑（Execution Anchors）** — 每个文本编辑必须附带一个"执行锚点"：指定编辑应该产生什么行为变化、检查什么证据、放置在 skill 的哪个位置。例如，一个 JSON 修复的锚点要求 executor 重新加载并解析生成的文件、检查必需键、运行本地验证。这解决了"语法正确但行为薄弱"的根本问题。

3. **验证器优先 + 效用回退的选择策略（Success-Prioritized Selection）** — 在修订预算内，**保留第一个通过验证器的候选 skill**，而不是"最新生成的"或"效用最高的"。只有当所有候选都失败时，才回退到效用最优。这避免了过度优化，也防止了"越改越差"。

4. **通用原则记忆（Principle Memory）** — 存储的不是"任务答案"，而是 7 条可复用的修复原则（工作流检查点、输入模式验证、环境输出锚定、验证器契约对齐、工具失败后回退、迁移保留修复、触发非干扰）。通过混合检索（稀疏 + 密集，RRF 融合）+ 绑定过滤，只向当前修订注入"证据满足且迁移约束不违反"的原则。

### 数学公式（Markdown LaTeX）

**诊断表示**：对第 $i$ 次修订尝试，诊断 $D_i$ 包含三个部分：

$$D_i = (V_i, A_i, \mathcal{K}_i)$$

其中 $V_i$ 是验证规格（可观测的通过/失败断言），$A_i$ 是失败归因（失败检查、观测行为、可能原因、缺陷标签），$\mathcal{K}_i$ 是保留约束（已通过的检查及其成功原因）。

**修订算子**：给定当前 skill $S_i$、诊断 $D_i$、绑定原则 $P_i$：

$$(\hat S_{i+1}, z_i) = \mathcal{R}_\phi(S_i, D_i, P_i)$$

其中 $z_i$ 是修订轨迹，记录每个编辑的证据到编辑映射。

**执行证据**：每轮执行产生：

$$e_i = (\tau_i, v_i, r_i, c_i) = \Phi(T, S_i, \pi_\theta)$$

其中 $\tau_i$ 是轨迹，$v_i$ 是验证器反馈，$r_i$ 是结果分数，$c_i$ 是成本。

**混合检索 RRF 融合**：

$$\operatorname{score}(p) = \frac{w_s}{\kappa + \operatorname{rank}_s(p)} + \frac{w_d}{\kappa + \operatorname{rank}_d(p)}$$

其中 $w_s = w_d = 0.5$，$\kappa = 60$。

**验证器优先选择**：设 $\mathcal{P}_{\leq B} = \{S \in \mathcal{H}_{\leq B} : \operatorname{succ}(S, T) = 1\}$，则：

$$S^*_{\leq B} = \begin{cases} \operatorname*{arg\,min}_{S \in \mathcal{P}_{\leq B}} \operatorname{idx}(S), & \mathcal{P}_{\leq B} \neq \emptyset \\ \operatorname*{arg\,max}_{S \in \mathcal{H}_{\leq B}} U(S, T), & \mathcal{P}_{\leq B} = \emptyset \end{cases}$$

**效用函数**（仅用于回退情况）：

$$U(S,T) = \alpha \Delta_{\mathrm{succ}} + \beta g_{\mathrm{succ}} \Delta_{\mathrm{eff}} + \gamma \Delta_{\mathrm{trans}} - \lambda C_{\mathrm{intf}}$$

其中 $g_{\mathrm{succ}}(S,T) = \mathbf{1}[\operatorname{succ}(S,T)=1]$ 确保只有在成功执行后才奖励效率。

## 3. 实验怎么设计的？

### 数据集
| 数据集 | 任务数 | 特点 |
|--------|--------|------|
| **SkillsBench** | 86 个任务 | 11 个领域（能源、办公、数学、机器人、软件、科学、媒体、金融、网络安全、医疗、制造），verifier 驱动的专业任务 |
| **SkillLearnBench-Random** | 50 个任务 | 随机子集，覆盖多个任务族，从 continual learning benchmark 改编 |
| **SWE-Skills-Bench-Hard** | 70 个任务 | 软件工程仓库任务，hard 子集（直接 LLM 完成和自生成 skill 都弱），覆盖 7 个 SWE skill 族 |
| **ALFWorld** | 100 个任务（评估）+ 25 个校准任务 | 交互式具身环境，文本指令，验证原则吸收 |

### 基线方法
| 条件 | 说明 |
|------|------|
| **No skill** | 无 skill 执行，纯 agent 能力 |
| **Skill-Creator** | 一次性 LLM 生成 skill，无执行锚定修订 |
| **Skill $v_0$** | SkillRevise 的初始生成 skill（在观测任何执行反馈之前） |
| **Revision $v_1$** | 1 轮修订后的选择结果 |
| **Revision $v_3$** | 3 轮修订后的选择结果（标准设置） |

### 评估指标
- **任务成功率**（主要指标）：通过 verifier 的任务比例
- **$\Delta$pp**：相对 no-skill 的成功率变化百分点
- **Overall**：三个基准合计成功数
- **效用、token、工具调用、步数、延迟**（辅助分析）

### 执行器模型
GPT-5.5、Opus-4.7、Kimi-2.6、Qwen-3.6-Plus、DeepSeek-V4-Pro

### 主要结果

**表 1：三个基准 × 五个 LLM 的完整结果**

| 模型 | 方法 | SkillsBench | $\Delta$pp | SkillLearn-R | $\Delta$pp | SWE-Skills-H | $\Delta$pp | Overall |
|------|------|-------------|-----------|-------------|-----------|-------------|-----------|---------|
| **GPT-5.5** | No skill | 31/86 | -- | 20/50 | -- | 28/70 | -- | 79/206 |
| | Skill-Creator | 34/86 | +3.49 | 17/50 | -6.00 | 27/70 | -1.43 | 78/206 |
| | Skill $v_0$ | 35/86 | +4.65 | 23/50 | +6.00 | 29/70 | +1.43 | 87/206 |
| | Rev. $v_1$ | 47/86 | +18.60 | 29/50 | +18.00 | 30/70 | +2.86 | 106/206 |
| | **Rev. $v_3$** | **53/86** | **+25.58** | **29/50** | **+18.00** | **33/70** | **+7.14** | **115/206** |
| **Opus-4.7** | No skill | 16/86 | -- | 7/50 | -- | 32/70 | -- | 55/206 |
| | Skill-Creator | 28/86 | +13.95 | 7/50 | 0.00 | 25/70 | -10.00 | 60/206 |
| | Skill $v_0$ | 17/86 | +1.16 | 7/50 | 0.00 | 23/70 | -12.86 | 47/206 |
| | Rev. $v_1$ | 32/86 | +18.60 | 20/50 | +26.00 | 29/70 | -4.29 | 81/206 |
| | **Rev. $v_3$** | **44/86** | **+32.56** | **25/50** | **+36.00** | 31/70 | -1.43 | **100/206** |
| **Kimi-2.6** | No skill | 16/86 | -- | 6/50 | -- | 25/70 | -- | 47/206 |
| | Skill-Creator | 17/86 | +1.16 | 10/50 | +8.00 | 20/70 | -7.14 | 47/206 |
| | Skill $v_0$ | 19/86 | +3.49 | 11/50 | +10.00 | 23/70 | -2.86 | 53/206 |
| | Rev. $v_1$ | 28/86 | +13.95 | 15/50 | +18.00 | 25/70 | 0.00 | 68/206 |
| | **Rev. $v_3$** | **37/86** | **+24.42** | **22/50** | **+32.00** | **27/70** | **+2.86** | **86/206** |
| **Qwen-3.6-Plus** | No skill | 6/86 | -- | 5/50 | -- | 22/70 | -- | 33/206 |
| | Skill-Creator | 8/86 | +2.33 | 8/50 | +6.00 | 24/70 | +2.86 | 40/206 |
| | Skill $v_0$ | 9/86 | +3.49 | 7/50 | +4.00 | 26/70 | +5.71 | 42/206 |
| | Rev. $v_1$ | 24/86 | +20.93 | 12/50 | +14.00 | 34/70 | +17.14 | 70/206 |
| | **Rev. $v_3$** | **27/86** | **+24.42** | **15/50** | **+20.00** | **35/70** | **+18.57** | **77/206** |
| **DeepSeek-V4-Pro** | No skill | 14/86 | -- | 12/50 | -- | 23/70 | -- | 49/206 |
| | Skill-Creator | 21/86 | +8.14 | 16/50 | +8.00 | 25/70 | +2.86 | 62/206 |
| | Skill $v_0$ | 23/86 | +10.47 | 14/50 | +4.00 | 28/70 | +7.14 | 65/206 |
| | Rev. $v_1$ | 34/86 | +23.26 | 23/50 | +22.00 | 29/70 | +8.57 | 86/206 |
| | **Rev. $v_3$** | **41/86** | **+31.40** | **24/50** | **+24.00** | **30/70** | **+10.00** | **95/206** |

**关键发现**：

1. **SkillRevise 在所有执行器上一致优于 no-skill 和一次性生成**：GPT-5.5 从 79→115，Opus-4.7 从 55→100，Qwen-3.6-Plus 从 33→77

2. **一次性 skill 生成不可靠**：Skill-Creator 在 GPT-5.5 上总体略低于 no-skill（78 vs 79），在多个 benchmark 格上出现负收益

3. **大部分恢复出现在早期轮次**：$v_1$ 已经大幅超过 $v_0$，后续轮次扩大候选池。SWE-Skills-Bench-Hard 上增益较小，说明仓库特定的长程失败更难通过通用 skill 修订修复

4. **修订后的 skill 可跨执行器迁移**：用 GPT-5.5 生成的 skill 直接给其他执行器用，四个目标执行器全部优于 no-skill，但不如各自特定修订的版本

**表 2：GPT-5.5 SkillsBench 成本分析**

| 成本视角 | 成功数 | 修订轮次 | Token | 工具调用 | 延迟(s) |
|---------|--------|---------|-------|---------|---------|
| 直接 no-skill 执行 | 31/86 | 0.00 | 36.6k | 21.0 | 492.4 |
| Skill Creator | 34/86 | 0.00 | 37.9k | 20.9 | 329.7 |
| 最终选定 skill 执行 | 53/86 | 0.00 | 36.6k | 21.7 | 335.0 |
| 完整 maxrev3 选择 | 53/86 | 1.42 | 56.9k | 33.6 | 484.5 |

## 4. 消融实验与结论

### 消融设计

**表 3：SkillsBench 消融结果（GPT-5.5）**

| 方法 | 成功数 | 影响 |
|------|--------|------|
| 无消融（完整 SkillRevise） | 53/86 | 0.00% |
| w/o Diagnosis | 28/86 | ↓ 29.07% |
| w/o Preserve Ledger | 42/86 | ↓ 12.79% |
| w/o Execution Anchors | 44/86 | ↓ 10.47% |
| w/o Principles | 45/86 | ↓ 9.30% |
| Free-form Revision | 52/86 | ↓ 1.16% |

每次消融拿掉一个组件，保持相同的 $S_0$、执行器、验证器和 maxrev3 预算。

### 关键结论

1. **Diagnosis 是主导组件**：移除后成功率从 53/86 暴跌到 28/86。这说明修订需要一个显式的"从验证器证据到 skill 缺陷"的桥梁，不能直接让 LLM 看着执行日志自己改。

2. **Preserve Ledger 很重要**：移除后降 12.79%。说明"知道哪些检查已经通过了，不要改坏它们"是修订中的关键约束——防止回归。

3. **Execution Anchors 和 Principle Memory 各自贡献显著但更小**：分别降 10.47% 和 9.30%。它们让修订更可归因、可检查，但不是纯靠它们撑起性能。

4. **Free-form Revision 接近完整版**：降幅仅 1.16%。这说明结构化输出格式（JSON trace）的作用主要是**让修订可归因、可检查、可审计**，而不是纯粹为了"能改对"。换句话说，LLM 本身有能力做自由格式的修订，但结构化格式提供了可控性和可解释性。

5. **修订预算的边际收益递减**：maxrev1→maxrev5 从 47→56，但 v4 和 v5 只贡献了极少量任务。选择器始终保留大量早期版本：即使 maxrev5 下，$v_0$ 保留 37 任务，$v_1$ 保留 20 任务，$v_4$ 和 $v_5$ 各只有 4 和 3 个任务。

## 5. 借鉴价值

### 对该领域的贡献

1. **补上 trace→skill 的冷启动盲区**：现有自进化方法（Trace2Skill、SkillDisCo、SkillX、SkillRL）都需要累积轨迹，SkillRevise 用"执行锚定修订 + 原则记忆"在无轨迹情况下也能迭代改进初始 skill。

2. **提出"验证器优先选择"范式**：不同于"生成最新版本"或"选择效用最高"，SkillRevise 的选择策略是"第一个通过验证器的优先"，这更符合工程实践——能用就行，不追求过度优化。

3. **证明修订后的 skill 可跨执行器迁移**：GPT-5.5 生成的 skill 给 Opus-4.7、DeepSeek-V4-Pro 等用仍然有效，说明修订捕获的是可迁移的程序性知识，而非针对特定执行器的 prompt 约定。

4. **7 条通用修复原则**（Seed Principle Memory）：
   - **Workflow checkpointing**：把模糊建议重写为有序检查点
   - **Input schema validation**：重新加载产物并验证键、类型、范围
   - **Environment-output grounding**：检查任务指定的输出路径
   - **Verifier-contract alignment**：在最终化前重述 sentinel、格式、容差
   - **Fallback after tool failure**：添加一个有限回退分支
   - **Transfer-preserving repair**：替换实例特定内容为触发条件 + 可复用决策规则
   - **Trigger noninterference**：缩小"何时使用"条件，避免 skill 在不必要时触发

### 横向对比

| 维度 | SkillRevise | Trace2Skill / SkillDisCo | W2S | SkillX / SkillRL |
|------|-------------|--------------------------|-----|------------------|
| 数据需求 | 仅初始 skill + 执行器 | 大量累积轨迹 | 异构轨迹 | 轨迹 + skill 库 |
| 适用阶段 | 冷启动 | 有轨迹后 | 有轨迹后 | 有轨迹后 |
| 核心机制 | 执行锚定 + 原则记忆 | 轨迹蒸馏 | RWSA 结构化 | 层级 skill 知识库 |
| 跨执行器迁移 | ✅ 证明有效 | 未重点验证 | 未重点验证 | 未重点验证 |
| 管道位置 | 前置（先造出可用 skill） | 后置（有轨迹后蒸馏） | 后置（结构化表示） | 后置（层级进化） |

### 局限性

1. **依赖验证器可用**：修订质量取决于验证器反馈的信息量。稀疏测试、不透明评分脚本可能导致诊断"修可见的断言而非底层行为"
2. **修订成本**：maxrev3 在 GPT-5.5 上每个任务平均 1.42 轮额外修订，增加约 56% 的 token 消耗
3. **不退回 no-skill**：当 skill 反而伤害了本来 no-skill 就能成功的任务时（如 video-filler-word-remover），maxrev3 不会自动回退到 no-skill 执行
4. **固定预算不够灵活**：简单任务不需要修订，难任务可能需要超过 3 轮的修复
5. **范围局限于 verifier 驱动任务**：未覆盖长程部署、安全关键场景、对抗性任务

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills|Trace2Skill]] — 从轨迹蒸馏可迁移技能，与 SkillRevise 互补
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — 从 trace 蒸馏技能，有轨迹场景
- [[Workflow-to-Skill_Skill_Creation_via_Routing-Workflow-Semantics-Attachments_Decomposition|W2S]] — RWSA 结构化 trace→skill
- [[SkillX_Building_Agent_Skill_Knowledge_Base_from_Trajectories|SkillX]] — 从轨迹构建层级 skill 知识库，自进化路线
- [[SkillEvolBench_Evaluating_Skill_Evolution_in_AI_Agents|SkillEvolBench]] — skill 进化评估基准，可为 SkillRevise 提供评判标准

### 对比分析

| 对比维度 | 本文 (SkillRevise) | Trace2Skill | SkillDisCo | W2S |
|----------|-------------------|-------------|------------|-----|
| 核心问题 | 冷启动初始 skill 修订 | 有轨迹时蒸馏 skill | 从 trace 蒸馏可复用 skill | 结构化重建可执行规格 |
| 方法范式 | 执行锚定 + 验证器优先 + 原则记忆 | 轨迹蒸馏 | 轨迹蒸馏 + 维护 | RWSA 中间表示 |
| 数据依赖 | 只需初始 skill + 执行器 | 需大量轨迹 | 需大量轨迹 | 需异构轨迹 |
| 跨执行器迁移 | 系统验证（4 个目标执行器） | 未重点验证 | 未重点验证 | 未重点验证 |
| 选择策略 | 验证器优先 + 效用回退 | 轨迹级 | 轨迹级 | 轨迹级 |

### 位置定位
- **本文在领域中的位置**：trace→skill 管线的**冷启动补充者**，与有轨迹蒸馏方法形成完整闭环
- **演进关系**：SkillRevise（冷启动修订）→ Trace2Skill/SkillDisCo（有轨迹后蒸馏）→ W2S（结构化表示）→ SkillEvolBench（部署验证），一条从"造出可用 skill"到"规模化蒸馏+部署验证"的完整管线
- **后续研究方向**：
  1. 与 W2S 的 WSA 表示结合，让修订更结构化
  2. 与 SkillEvolBench 判据结合，验证修订后 skill 的部署价值
  3. 动态路由：当 skill 伤害任务时自动回退到 no-skill
  4. 自适应修订预算：简单任务跳过修订，难任务允许更多轮次
  5. 原则记忆的在线吸收和跨任务泛化

## 我的评价

**8.5/10** — 用执行锚定 + 验证器优先 + 原则记忆优雅地补上了 trace→skill 的冷启动盲区。SkillsBench 36.05%→61.63% 的增益、5 个 LLM 的全面验证、跨执行器迁移的证明、以及 7 条精心设计的修复原则，使这篇文章成为 skill 获取管线中"承上启下"的关键一环。消融实验清晰揭示了 Diagnosis 的核心地位和结构化格式的"可归因性"价值。主要局限在于依赖验证器可用、不退回 no-skill、以及修订成本的 trade-off，但这些正是后续研究可以攻克的明确方向。

**逐项评分**：
- 创新性：8/10 — 冷启动修订 + 原则记忆的组合是新颖的
- 技术质量：9/10 — 方法严谨，消融全面，算法清晰
- 实验充分性：9/10 — 3 基准 × 5 LLM + 跨执行器迁移 + ALFWorld + 多维度消融
- 写作质量：9/10 — 结构清晰，案例研究生动，附录详实
- 实用性：8/10 — 可直接集成到现有 skill 管线，但依赖验证器

## 相关论文
- [[Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills|Trace2Skill]] — 有轨迹蒸馏，互补（SkillRevise 前置 → Trace2Skill 后置）
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — 有轨迹蒸馏，互补
- [[Workflow-to-Skill_Skill_Creation_via_Routing-Workflow-Semantics-Attachments_Decomposition|W2S]] — 结构化表示，可结合
- [[SkillX_Building_Agent_Skill_Knowledge_Base_from_Trajectories|SkillX]] — 层级 skill 知识库，自进化路线对比
- [[SkillEvolBench_Evaluating_Skill_Evolution_in_AI_Agents|SkillEvolBench]] — skill 进化评估，可结合验证
- [[SkillReducer_When_Agent_Skills_Hurt_Performance|SkillReducer]] — skill 可能伤害性能，与本文动机一致
- [[WildSkills_Realistic_Retrieval_Settings_for_Agent_Skills|WildSkills]] — skill 检索设置，与本文互补

## 外部资源
- [论文链接](https://arxiv.org/abs/2606.01139)
- [代码仓库](https://github.com/HKUST-KnowComp/skillrevise)
- [本地 PDF](2606.01139.pdf)