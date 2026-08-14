---
date: "2026-08-07"
paper_id: "arXiv:2606.02355"
title: "Siri: Self-Internalizing Reinforcement Learning with Intrinsic Skills for LLM Agent Training"
authors: "Zhongyu He, Yuanfan Li, Fei Huang, Tianyu Chen, Siyuan Chen, Xingyang Li, Meng Hsuan Yu, Xiangrong Liu, Leyi Wei, Lu Pan, Ke Zeng, Xunliang Cai"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-acquisition
  - skill-internalization
  - reinforcement-learning
  - self-evolving
  - skill-mining
  - 技能内化
  - 技能挖掘
quality_score: "8.0/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# Siri: Self-Internalizing Reinforcement Learning with Intrinsic Skills for LLM Agent Training

## 基础信息
- **论文ID**：arXiv:2606.02355
- **作者**：Zhongyu He, Yuanfan Li, Fei Huang, Tianyu Chen, Siyuan Chen, Xingyang Li, Meng Hsuan Yu, Xiangrong Liu, Leyi Wei, Lu Pan, Ke Zeng, Xunliang Cai
- **机构**：厦门大学、美团（Meituan）、澳门理工大学
- **发布时间**：2026-06-02
- **会议/期刊**：arXiv (cs.AI, cs.LG)
- **链接**：[arXiv](https://arxiv.org/abs/2606.02355) | [GitHub](https://github.com/kirito618/SIRI)

## 摘要

### 英文摘要
Long-horizon LLM agents can benefit from reusable skills, yet existing skill-based methods often rely on external skill generators during training or persistent skill retrieval at inference, increasing engineering complexity, context length, and deployment latency. We propose Self-Internalizing Reinforcement learning with Intrinsic skills (Siri), a three-phase framework that enables agents to discover, validate, and internalize skills without external skill generators or inference-time skill banks. Siri first warms up the policy with GiGPO to acquire basic interaction ability and collect successful skill-free trajectories. It then performs self-skill mining, where the current policy summarizes compact skills from its own successful plain rollouts and validates them through paired skill-augmented and skill-free rollouts. Finally, Siri distills only beneficial skill-guided action tokens into the plain policy using trajectory-level utility and action-level advantage. At inference, the agent runs with the original prompt only. On ALFWorld and WebShop with Qwen2.5-7B-Instruct, Siri improves GiGPO from 0.908 to 0.930 on ALFWorld and from 0.728 to 0.813 on WebShop, outperforming prompt-based, RL-based, and memory-augmented baselines. Further analysis shows that our self-mining strategy can achieve performance comparable to distillation with closed-source large model.

### 中文翻译
长程 LLM agent 能从可复用技能受益，但现有基于技能的方法往往在训练时依赖**外部技能生成器**，或推理时依赖**持续技能检索**，增加了工程复杂度、上下文长度与部署延迟。作者提出 **Siri**（Self-Internalizing Reinforcement learning with Intrinsic skills，内在技能的自内化强化学习），一个**三阶段框架**，让 agent 无需外部技能生成器或推理时技能库就能发现、验证、内化技能。Siri 先用 **GiGPO** 预热策略以获得基本交互能力并收集成功的无技能轨迹；然后做**自技能挖掘**，当前策略从自己成功的普通 rollout 里归纳紧凑技能，并通过"技能增强 vs 无技能"的配对 rollout 验证；最后 Siri 用**轨迹级效用 + 动作级优势**只把有益的技能引导动作 token 蒸馏进普通策略。推理时 agent 只用原始 prompt 运行。在 ALFWorld 和 WebShop、Qwen2.5-7B-Instruct 上，Siri 把 GiGPO 从 0.908 提到 0.930（ALFWorld）、0.728 提到 0.813（WebShop），胜过 prompt 式、RL 式、记忆增强基线。进一步分析显示其自挖掘策略能达到与闭源大模型蒸馏相当的性能。

## 1. 解决什么问题？

### 背景
LLM agent 需要在长时间跨度里执行依赖环境的动作、从中间错误恢复、为延迟成功优化。长程 agent RL 有两大挑战：**稀疏终止奖励**对中间决策监督有限；**反复探索大动作空间**低效且不稳定。一个方向是给 agent 配**可复用技能**：把成功经验压缩成高层行为抽象，避免从零重学类似策略。例如家务 agent 学"目标可见且可达时应先抓起再继续探索"；购物 agent 学"先按硬约束过滤候选再比较软偏好"。

### 问题是什么
现有基于技能的方法有两大致命局限：
1. **依赖外部技能生成器**：轨迹→技能转换常外包给独立模块（轨迹蒸馏器、技能条件教师、分层技能管理器），增加工程复杂度、训练成本，让 agent 改进部分依赖辅助模块而非自身策略学习。
2. **把技能当持久运行时上下文**：许多技能记忆方法要求推理时从技能库检索并插入 prompt，增加上下文长度、检索延迟、部署复杂度——长程任务尤其严重。

核心问题：**agent 能否在 RL 训练中自己发现有用技能，并把技能吸收进自身参数，使推理时完全不需要技能库？**这需要解决两个耦合难题：技能发现（模型被训练成行动而非归纳，低质量轨迹会挖出噪声/虚假技能）与技能内化（即使检索技能改善条件 rollout，直接模仿所有技能增强响应会蒸馏无关语言模式而非有用动作）。

## 2. 用了什么方法？

### 核心思想
Siri 用三阶段课程框架，把技能从"外部运行时记忆"变成"临时的训练时信号"：先预热策略攒够可靠经验，再从自身成功轨迹自挖掘技能并用在线配对 rollout 验证，最后用优势加权把有益技能动作内化进参数。**推理时丢技能库，只用原始 prompt。**一句话：**技能不是查询的，是"用完就吸收进模型"的——训练时靠技能，推理时不靠技能。**

### 方法架构
论文框架图（Figure 2）：

![[2606.02355_x2.png|800]]

> 图2：Siri 总览。(a) Phase 0：agent 与环境交互收集初始轨迹做冷启动策略初始化。(b) Phase 1：候选技能提取进结构化 SkillBank，随后做有/无技能的并行 rollout 计算后验宏效用 Δg 做动态技能评估。(c) Phase 2：共享策略在非对称输入下用跨上下文自蒸馏参数化验证过的技能，用宏性能指示器 𝟙[Δg>0] 门控的优势加权损失优化。

三阶段流程：

```mermaid
graph LR
    A[Phase 0 GiGPO 预热<br/>收集成功无技能轨迹] --> B[Phase 1 自技能挖掘<br/>当前策略总结技能]
    B --> C[配对 rollout 验证<br/>Δg 治疗效应]
    C -->|Δg>0 提升为 active| D[SkillBank 动态库]
    D --> E[Phase 2 优势加权内化<br/>蒸馏有益技能动作进策略]
    E -->|推理| F[只用原始 prompt<br/>丢弃技能库]
```

### 关键创新
1. **自技能挖掘（不依赖外部生成器）** — 只用 `z_i=0`（无技能臂）且 `R(τi)≥ε_succ` 的成功轨迹做证据，冻结的当前策略快照把它们归纳成紧凑自然语言技能 `m_j=(c_j,s_j,u_j,n_j,state_j)`（何时适用/可复用策略/在线效用估计/检索次数/候选-active-退休状态）。新技能先进 SkillBank 当 candidate——**不默认信任**。
2. **配对技能验证（治疗效应）** — 对每任务组做有/无技能双臂 rollout，效用由治疗效应 `Δg = R̄_skill − R̄_base` 估计，EMA 更新 u_j；检索 ≥N_eval 次后 u_j>ε_u 才提升为 active，持续负效用退休。**让技能库扎根在线性能，防止自生成技能被默认信任**。
3. **优势加权技能内化（核心洞见）** — 策略既当教师又当学生（非对称上下文）：教师动作在技能增强上下文 x^(+) 生成，学生在无技能上下文 x^(−) 复现。复合效用门 `G = 1[z=1]·1[Δg>0]·1[is_action]` 只蒸馏"检索技能提升任务收益 + 在可执行动作 span 内"的 token；再用 GiGPO 的分层信用 `A = A^E + ωA^S` 加权（`κ = G·max(A,0)/Ā₊`），让强 RL 信用的技能动作优先。
4. **检索自由的推理** — 训练后丢弃 SkillBank，推理只用无技能上下文 x^(−)，无检索服务/外部记忆/技能 prompt。

## 3. 实验怎么设计的？

### 数据集
- **ALFWorld**：具身家务，6 子任务（Pick/Look/Clean/Heat/Cool/Pick2）。
- **WebShop**：Web 商品搜索购买（平均分 + 成功率）。
- 基座模型 Qwen2.5-7B-Instruct（另验证 1.5B）。

### 基线方法
- 闭源 LLM：Gemini-3-Flash、GLM-5.1。
- Prompt/记忆式：ReAct、Reflexion。
- 标准 RL：PPO、RLOO、GRPO、GiGPO。
- 记忆增强 RL：MemRL、EvolveR、Mem0+GRPO、SimpleMem+GRPO、SkillRL。

### 评估指标
- ALFWorld 各子任务成功率 + 总体平均；WebShop 平均分 + 成功率。

### 主要结果
**主结果（Table 1）**：
| 方法 | ALFWorld (All) | WebShop (Score/Succ) |
|------|------|------|
| GiGPO (RL best) | 0.908 | 0.844/0.728 |
| SkillRL (mem best) | 0.899 | 0.852/0.727 |
| **Siri** | **0.930** | **0.899/0.813** |

- Siri 在 ALFWorld 上从 GiGPO 0.908→0.930、SkillRL 0.899→0.930；WebShop 成功率 0.728→0.813、分 0.844→0.899。
- 比记忆增强 RL 更强且**无运行时技能库**：SkillRL 0.899/0.727 vs Siri 0.930/0.813。
- 训练曲线更强；1.5B 模型仍有效。

## 4. 消融实验与结论

### 消融设计
Table 2（WebShop）逐阶段去掉：w/o Phase 0（无预热）、w/o Phase 2(w/ Skill)（有技能无内化）、w/o Phase 2(w/o Skill)（无技能无内化即 Phase1 检查点）、w/o Phase 1&2（纯 GiGPO）。

### 关键结论
| 方法 | Score | Success |
|------|------|------|
| w/o Phase 0 | 0.850 | 0.711 |
| w/o Phase 2 (w/ Skill) | 0.898 | 0.805 |
| w/o Phase 2 (w/o Skill) | 0.852 | 0.719 |
| w/o Phase 1&2 (GiGPO) | 0.844 | 0.728 |
| **Siri** | **0.899** | **0.813** |

1. **Phase 0 预热必要**：去掉后成功率 -10.2%（0.813→0.711）——在幼稚策略上挖技能必然注入严重噪声。
2. **内化前的过度依赖**：Phase 1 检查点无技能评价时成功率骤降 0.719——agent 严重依赖显式特权信息。有技能但无内化时 0.805——验证了挖掘技能库的高质量。
3. **优势加权内化是增益核心**：完整 Siri 过滤无关 token 与次优轨迹，蒸馏出高度精炼的纯策略，0.813 峰值且**完全消除检索依赖**。
4. **自挖掘可达闭源蒸馏水平**：训练后期自挖掘技能质量随能力提升，最终与 Gemini-3-Flash 挖技能的外源变体性能可比。

## 5. 借鉴价值

### 对该领域的贡献
把"技能"从"训练时外部生成器 + 推理时检索库"推进到"**自挖掘 + 在线验证 + 内化进参数（推理免检索）**"。对用户研究的 skill 生命周期，这是**技能获取/自进化侧在 RL 训练场景**的强代表——回答了"技能怎么进模型参数、怎么在推理时去掉技能库依赖"，与 memory→skill / trace→skill 的自进化论形成对照。

### 横向对比
- 相比 **SkillRL / D2Skill / Skill-SD**（技能作为持久记忆/外部引导/运行时上下文）：Siri 把技能当**临时训练时信号**，推理时丢弃。
- 相比 **SEED / EvoClawBench**（RL 里的技能/自进化）：Siri 用 GiGPO 分层信用同时做"技能验证"与"内化加权"，且聚焦"技能内化进参数"。
- 相比 **SkillEvolBench**（memory→skill 反证）：Siri 是 RL 训练视角的正向例——技能经在线效用验证可被吸收，比"蒸馏技能常不如原始轨迹"的有损抽象担忧多一个"内化"出路。

### 局限性
- 挖高质量技能的能力随模型整体熟练度隐式scales，无显式训练信号优化自挖掘过程本身。
- 从成功无技能轨迹挖技能，可能受限于策略自身能力广度（相比外部/越界技能来源）。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — experience→skill 诊断基准
- [[EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs|EvoClawBench]] — skill 自进化反证
- [[SEED_Reinforcement_Learning_for_Seed_Generation|SEED]] — RL 种子生成（同簇）
- [[Search2Skill_Skill_Distillation_Beyond_Knowledge_Boundaries_Via_Rubric-Based_Reinforcement_Learning|Search2Skill]] — RL 优化技能的获取

### 对比分析
| 对比维度 | 本文 (Siri) | SkillEvolBench | EvoClawBench | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 技能自挖掘+内化进参数 | experience→skill 有损抽象 | 自编技能选择与成本 | **Siri 聚焦"技能内化→推理免检索"** |
| 方法范式 | 三阶段 RL + 优势加权蒸馏 | 冻结部署严格判据 | 三模式成本敏感 | 内化 vs 诊断 vs 反证 |
| 推理依赖 | **无技能库** | 原始轨迹 | 强运行时依赖 | Siri 独有"内化消依赖" |
| 结论一致性 | 技能可被吸收、免检索 | 有损抽象瓶颈 | 成本敏感 | **Siri 是 self-evolving 的正面补充** |

### 位置定位
- **本文在领域中的位置**：技能**获取/自进化 + 内化侧**（RL 训练视角）。
- **演进关系**：技能形成（W2S/SkillDisCo trace→skill）→ **RL 内化（Siri 技能进参数）** → 建库/检索（SkillCenter/SkillTrace）。Siri 代表"技能最终归宿是模型参数而非外部库"的一条路线。
- **后续研究方向**：① 把 Siri 的在线效用验证与 SkillEvolBench 的"原始轨迹 vs 蒸馏技能"判据结合，量化内化后是否规避有损抽象；② 与 Search2Skill 结合，用越界技能来源替代自挖掘的上限；③ 把"内化"机制推广到非 RL 的 skill 库建设。

## 我的评价

**8.0/10** — 以"自挖掘 + 配对验证 + 优势加权内化"把技能从"训练外部生成器 + 推理检索库"推进到"自生成 + 推理免检索"，正面回答"技能能否被吸收进模型参数"。消融清晰（Phase 0 预热 -10.2%、内化消依赖），且证明自挖掘后期可达闭源蒸馏水平。局限是自挖掘质量随模型能力隐式scales、无显式优化信号。

## 相关论文
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — experience→skill 诊断，对照关系
- [[EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs|EvoClawBench]] — skill 自进化反证，对照
- [[Search2Skill_Skill_Distillation_Beyond_Knowledge_Boundaries_Via_Rubric-Based_Reinforcement_Learning|Search2Skill]] — RL 技能获取，互补
- [[Evidence_Over_Plans_Online_Trajectory_Verification_for_Skill_Distillation|Evidence Over Plans (SPARK)]] — 轨迹验证/蒸馏，同簇

## 外部资源
- [论文链接](https://arxiv.org/abs/2606.02355)
- [PDF](https://arxiv.org/pdf/2606.02355)
- [GitHub](https://github.com/kirito618/SIRI)