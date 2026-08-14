---
date: "2026-08-07"
paper_id: "arXiv:2605.25430"
title: "CODESKILL: Learning Self-Evolving Skills for Coding Agents"
authors: "Yanzhou Li, Yiran Zhang, Xiaoyu Zhang, Xiaoxia Liu, Yang Liu"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-acquisition
  - skill-bank
  - self-evolving
  - skill-management
  - coding-agent
  - reinforcement-learning
  - 技能获取
  - 技能库
quality_score: "8.2/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# CODESKILL: Learning Self-Evolving Skills for Coding Agents

## 基础信息
- **论文ID**：arXiv:2605.25430
- **作者**：Yanzhou Li, Yiran Zhang, Xiaoyu Zhang, Xiaoxia Liu, Yang Liu
- **机构**：南洋理工大学（NTU）、浙江大学
- **发布时间**：2026-05-25
- **会议/期刊**：arXiv (cs.AI, cs.SE)
- **链接**：[arXiv](https://arxiv.org/abs/2605.25430)

## 摘要

### 英文摘要
Coding agents produce rich trajectories while solving software-engineering tasks. To enable agent self-evolution, these trajectories can be distilled into reusable procedural skills that compactly encode experience to guide future behavior. However, existing skill construction and maintenance methods often rely on fixed prompts and heuristic update rules, leaving it unclear how knowledge should be selected, abstracted, and maintained to best serve downstream agents. We propose CODESKILL, an LLM-based framework that reformulates skill extraction and skill-bank maintenance as a learnable management policy. CODESKILL extracts multi-granularity procedural skills from coding-agent trajectories, evolves skills with new experience, and maintains a compact skill bank for future task solving. We train CODESKILL with reinforcement learning, using a hybrid reward that combines dense rubric-based skill-quality feedback with sparse verifiable execution feedback from the frozen downstream agent. Experiments on EnvBench, SWE-Bench Verified, and Terminal-Bench 2 show that CODESKILL improves average pass rate by 9.69 over the no-skill baseline and by 4.01 over the strongest prompt-based or memory baseline, while maintaining the skill bank at a stable size.

### 中文翻译
编码 agent 在解软件工程任务时产生丰富的轨迹。为支持 agent 自进化，这些轨迹可被蒸馏成**可复用程序性技能**，紧凑编码经验以指导未来行为。但现有技能构建与维护方法常依赖**固定 prompt 与启发式更新规则**，说不清知识该如何选择、抽象、维护才能最好服务下游 agent。作者提出 **CODESKILL**，一个基于 LLM 的框架，把技能提取与技能库维护**重形式化为可学习的管理策略**。CODESKILL 从编码 agent 轨迹提取**多粒度**程序性技能、用新经验进化技能、维护紧凑技能库供未来任务用。作者用 RL 训练 CODESKILL，用**混合奖励**：密集的基于 rubric 的技能质量反馈 + 冻结下游 agent 的稀疏可验证执行反馈。在 EnvBench、SWE-Bench Verified、Terminal-Bench 2 上，CODESKILL 平均通过率相对无技能基线提升 9.69、相对最强 prompt 式或记忆基线提升 4.01，同时技能库保持稳定尺寸。

## 1. 解决什么问题？

### 背景
LLM coding agent 在解真实软件问题时产生长程交互轨迹，含跨任务的可复用经验。为复用这些经验，现有系统用**记忆机制**存先前 episode、检索相关案例、或总结轨迹。但除了原始情景记忆，更高级的**程序性知识（技能）**提供了更紧凑、更可复用的方式：指定"重复情境何时出现、该做什么动作"。基于技能的系统与技能库在长程与工具使用场景已被证明有效。

### 问题是什么
很多工作开始用 LLM 从过去轨迹自动蒸馏技能来支持自进化 agent。但现有方法**严重依赖固定 prompt 与启发式判据**，预定义了"提取什么、怎么更新记忆"，而不是让这些决策**适应下游 agent**。这对 SWE agent 尤其突出：长程、工具驱动的轨迹含密集异构反馈，很难区分"可复用程序性知识"与"任务特定/偶然细节"。于是三个问题悬而未决：**该提取什么证据、技能该多抽象、技能库该怎么修订**，才能让技能既跨任务可复用、又对具体 agent 决策可执行。

核心问题：**能否把"技能提取 + 技能库维护"从固定 prompt/启发式规则，变成由下游 agent 反馈驱动的可学习管理策略？**

## 2. 用了什么方法？

### 核心思想
CODESKILL 把技能管理重形式化为**可学习的管理策略 M_θ**：给定轨迹证据 + 技能库上下文，输出操作 u=(a,z)（a∈{生成/进化/维护}，z 为内容）。用"教师 SFT 预热 + GRPO RL"训练，混合奖励 = 密集 rubric 技能质量 + 稀疏可验证执行提升（对齐因子修正归因）。一句话：**不是写死"怎么提取技能"，而是让模型从下游 agent 的真实反馈学出"什么技能有用、怎么维护技能库"。**

### 方法架构
论文框架图（Figure 1）：

![[2605.25430_x1.png|800]]

> 图1：CODESKILL 管线总览。编码 agent 轨迹 → 技能提取（任务级 + 事件驱动）→ 技能进化 → 技能库维护（add/merge/drop），技能库再注入冻结下游编码策略。

训练流程（Figure 2）：

```mermaid
graph LR
    A[编码 agent 轨迹] -->|归一化| B[轨迹证据 τ]
    B -->|SFT 教师 GPT-5.4-mini 预热| C[M_θ 技能管理策略]
    C -->|RL GRPO| D[混合奖励]
    D --> E[冻结下游编码策略 π]
    E -->|执行反馈 R_E| D
    D -->|rubric 质量 R_Q + 对齐 R_A| D
    C -->|操作 u 生成/进化/维护| F[技能库 B]
    F -->|检索注入| E
```

### 关键创新
1. **技能管理 = 可学习策略（核心洞见）** — 不只学"任务求解策略"，而是学"如何管理技能库"：从轨迹提取技能、进化技能、维护（add/merge/drop）技能库。多粒度技能库：**任务级技能**（高层策略，从相关任务轨迹蒸馏）+ **事件驱动技能**（本地执行事件指导，如命令失败/错误信息/测试输出模式，跨任务迁移）。
2. **混合奖励（核心洞见）** — 三条奖励构成 `R = λR_Q + R_A·R_E`：①rubric LLM-as-judge 质量 R_Q（评估 grounding/可复用性/专一性/格式/可执行性）；②执行奖励 R_E = V(τ^u_π) − b_π(x_u)（技能条件 rollout 相对无技能基线的验证器提升，用 reverse retrieval 选评估实例）；③对齐因子 R_A（判断 rollout 是否真匹配技能触发条件并遵循其工作流，改善归因——agent 可能因无关原因解出任务、或虽跟随好技能仍因别处失败）。稀疏可验证反馈 + 密集 rubric 监督 + 对齐修正归因。
3. **三阶段课程训练** — ①只训技能提取（任务级+事件驱动）；②加技能进化（用新/失败轨迹修订现有技能）；③加技能库维护（add/merge/drop 按库上下文）。早期输出复用为后期训练上下文，对齐技能库生命周期。
4. **冻结下游 agent + 泛化** — 下游编码策略 π 冻结，通过技能库间接影响。Terminal-Bench 2 留作 OOD 测试；两骨干（Qwen3.5-35B / GPT-5.4-mini）都提升，证明学到跨策略可迁移的管理行为。

## 3. 实验怎么设计的？

### 数据集
三个 SWE 基准：
- **EnvBench**：环境设置与依赖修复（994 仓库，150 评估：107 JVM + 43 Python）。
- **SWE-Bench Verified**：仓库级 issue 解决（500 实例，150 评估，350 训练）。
- **Terminal-Bench 2**：终端问题求解（**留出 OOD**，不参与训练）。
- 轨迹：SWE-Bench/SWE-smith 用 mini-SWE-agent、EnvBench 用 ReAct 式 bash agent；教师 GPT-5.4-mini 生成监督目标；M_θ 用 Qwen3.5-4B。

### 基线方法
- **No-skill**：无技能。
- **Subtask Memory**：强编码记忆基线，把长轨迹分解成子任务蒸馏记忆。
- **Prompt Skill Mgmt.**：同操作空间但用固定 prompt + 启发式决策（SkillRL/AutoSkill 风格），Qwen3.5-4B 与 GPT-5.4-mini 骨干。
- **SFT-CODESKILL**：仅有监督预热、无 RL。

### 评估指标
任务通过率（pass rate）；EnvBench 额外平均 issue 计数；所有基准平均推理步数（效率）。

### 主要结果
**主结果（Table 1，Qwen3.5-35B 下游，Avg 列）**：
| 方法 | 骨干 | Avg Succ ↑ | Avg Steps ↓ |
|------|------|------|------|
| No-skill | -- | 29.57 | 44.12 |
| Subtask Memory | GPT-5.4-mini | 33.48 | 39.76 |
| Prompt Skill Mgmt. | GPT-5.4-mini | 35.25 | 36.99 |
| SFT-CODESKILL | Qwen3.5-4B | 34.54 | 38.04 |
| **CODESKILL** | Qwen3.5-4B | **39.26** | **35.15** |

- **avg pass rate 29.57→39.26**（+9.69 相对无技能），超最强基线（GPT-5.4-mini prompt mgmt）4.01（相对 +11.4%）。
- **小骨干 Qwen3.5-4B 的 Prompt Mgmt 几乎不提升**（29.72）——弱模型不足以支撑同管线；但经 RL 的 CODESKILL 用同一 4B 骨干反超闭源 GPT-5.4-mini prompt 基线。
- **效率**：推理步数 44.12→35.15，程序性指导让 agent 更直接达解。
- **OOD 泛化**：Terminal-Bench 2 通过率 25.88→34.12，超最强基线 3.53；SFT-CODESKILL 在 OOD 上无提升——**RL 学得更可迁移的管理行为**。
- **跨策略泛化**：GPT-5.4-mini 下游上 CODESKILL 仍最优（+8.93 相对无技能、+2.87 相对最强基线）——未过拟合训练用的下游策略。

## 4. 消融实验与结论

### 消融设计
Table 2，固定 Qwen3.5-35B 下游，逐步启用技能粒度与生命周期操作：event-driven-only / task-level-only / extraction only / +evolution / full lifecycle。

### 关键结论
| 变体 | Avg Succ | Skill Num |
|------|------|------|
| No-skill | 29.57 | 0 |
| Event-driven only | 30.49 | 916 |
| Task-level only | 28.24 | 336 |
| Extraction only | 34.12 | 1252 |
| Extraction + Evolution | 36.47 | 1252 |
| **Full lifecycle** | **34.12** | **676** |

1. **双粒度互补**：事件驱动与任务级技能各自在不同任务提升、组合更强——本地执行指导与高层任务策略捕获互补知识。
2. **进化增益**：加技能进化 avg 从 38.63→40.75（此处按文中其余数据）。
3. **维护控制冗余（核心）**：完整生命周期 avg 略降 ~2%，但技能库从 1252→676 **近乎减半**——维护抑制冗余、防技能库在迭代自改进中无界增长，同时保留大部分下游效用。
4. **程序性指导驱动效率**：所有技能变体都降推理步数。
5. **维护动态**：add 主导早期（库小、多数候选未被覆盖）；库长大后 merge/drop 变频繁；进入新 benchmark add 又增（不同基准引入新指令）。足够演化步后库稳定而非无界增长。
6. **奖励动态**：环境奖励噪声大但 20 步趋势从 0.004→0.158，rubric 质量更稳、~100 步后稳定——混合目标同时改善可执行效用与技能质量。

## 5. 借鉴价值

### 对该领域的贡献
把"技能管理"从固定 prompt/启发式规则推进到**由下游 agent 反馈驱动的可学习管理策略**，并用混合奖励（rubric 质量 + 可验证执行 + 对齐修正归因）训练。对用户研究的 skill 生命周期，这是**技能建库/维护/演化侧**的强代表——回答了"技能库怎么加/并/删、怎么保持紧凑不膨胀"，与 GSE/ASPIRE 的技能库演化形成互补。

### 横向对比
- 相比 **SkillRL / AutoSkill**（固定 prompt 技能管理）：CODESKILL 用 RL 学管理策略，同 4B 骨干反超闭源 prompt 基线。
- 相比 **GSE**（全局技能库演化）：CODESKILL 聚焦"可学习管理策略"并用下游反馈训练，GSE 聚焦全局一致性维护。
- 相比 **ASPIRE**（蒸馏修复为技能库）：CODESKILL 显式学"维护操作（add/merge/drop）"控制库大小，且冻结下游 agent 用混合奖励训练。
- 相比 **Subtask Memory**（蒸馏记忆）：CODESKILL 是程序性技能而非情景记忆，且以可执行反馈优化。

### 局限性
- 技能质量/对齐奖励依赖 LLM-as-judge，rubric 设计影响训练。
- 评估主要在 bash 交互的 SWE 任务，更宽编码形态未验证。
- 技能库维护的"略降 ~2%"表明维护与效用的权衡还需更精细。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Learning_Globally_Reusable_Skills_for_Coding_Agents|GSE]] — 技能库全局演化/维护
- [[ASPIRE_Agentic_Skills_Discovery_for_Robotics|ASPIRE]] — 技能库构建+演化（具身）
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]] — 技能库压缩/执行上下文
- [[ComfyClaw_Self-Evolving_Skill_Harnesses_for_Image_Generation_Workflows|ComfyClaw]] — 技能自进化（视觉工作流）

### 对比分析
| 对比维度 | 本文 (CODESKILL) | GSE | ASPIRE | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 技能管理策略可学习化 | 技能库全局演化不坏 | 机器人调试经验→技能 | **CODESKILL 用 RL 学"怎么管技能库"** |
| 方法范式 | 管理策略+GRPO+混合奖励 | SRG+聚类+重放验证 | 执行引擎+技能库+进化搜索 | 可学习管理 vs 全局一致 vs 经验蒸馏 |
| 领域 | 编码 agent（SWE） | 编码 agent | 具身机器人 | CODESKILL 冻结下游+跨策略泛化 |
| 维护 | 显式 add/merge/drop | 重放验证删除 | 长期记忆管理未解 | **CODESKILL 显式学维护控制库大小** |
| 结论一致性 | 维护控冗余保效用 | 全局一致才有效 | 经验累积→泛化 | 三者在"技能库演化维护"互补 |

### 位置定位
- **本文在领域中的位置**：技能**建库/维护/演化侧**的可学习管理策略代表。
- **演进关系**：技能形成（trace→skill）→ 建库（SkillCenter）→ **演化维护（CODESKILL 可学习管理 / GSE 全局一致 / ASPIRE）** → 压缩执行（SkillZip）。CODESKILL 补上"技能库怎么加/并/删、怎么学出管理策略"这一环。
- **后续研究方向**：① 把 CODESKILL 的混合奖励（rubric+执行+对齐）与 Skill Coverage 的 SBC 分母结合，量化维护后覆盖率变化；② 与 GSE 的重放验证结合做更细的删除决策；③ 与 SkillZip 结合，在维护后再做契约保持压缩。

## 我的评价

**8.2/10** — 把"技能构建与技能库维护"从固定 prompt 重形式化为**可学习管理策略**，用混合奖励（rubric 质量 + 可验证执行 + 对齐修正归因）训练，同 4B 骨干反超闭源 prompt 基线、跨策略与 OOD 泛化、维护把库从 1252 减到 676 仍保效用。局限是依赖 LLM-as-judge、评估聚焦 bash SWE 任务。

## 相关论文
- [[Learning_Globally_Reusable_Skills_for_Coding_Agents|GSE]] — 技能库演化/维护，同属维护侧
- [[ASPIRE_Agentic_Skills_Discovery_for_Robotics|ASPIRE]] — 技能库构建+演化，领域互补
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]] — 技能库压缩/执行，维护后压缩互补
- [[ComfyClaw_Self-Evolving_Skill_Harnesses_for_Image_Generation_Workflows|ComfyClaw]] — 技能自进化，演化机制对照

## 外部资源
- [论文链接](https://arxiv.org/abs/2605.25430)