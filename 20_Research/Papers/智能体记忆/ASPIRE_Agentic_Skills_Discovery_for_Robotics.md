---
date: "2026-08-07"
paper_id: "arXiv:2607.00272"
title: "ASPIRE: Agentic Skills Discovery for Robotics"
authors: "Runyu Lu, Yubo Wu, Ethan Kou, Letian Fu, Wenli Xiao, Ajay Mandlekar, Yinzhen Xu, Guanya Shi, Ken Goldberg, Ang Chen, Mosharaf Chowdhury, Yuke Zhu, Linxi Jim Fan, Guanzhi Wang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-library
  - skill-acquisition
  - skill-transfer
  - code-as-policy
  - robotics
  - continual-learning
  - 技能库
  - 技能获取
quality_score: "8.2/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# ASPIRE: Agentic Skills Discovery for Robotics

## 基础信息
- **论文ID**：arXiv:2607.00272
- **作者**：Runyu Lu, Yubo Wu, Ethan Kou, Letian Fu, Wenli Xiao, Ajay Mandlekar, Yinzhen Xu, Guanya Shi, Ken Goldberg, Ang Chen, Mosharaf Chowdhury, Yuke Zhu, Linxi "Jim" Fan, Guanzhi Wang
- **机构**：NVIDIA、UMich、UIUC、UC Berkeley、CMU
- **发布时间**：2026-06-30
- **会议/期刊**：arXiv (cs.RO, cs.AI, cs.MA)
- **链接**：[arXiv](https://arxiv.org/abs/2607.00272) | [PDF](https://arxiv.org/pdf/2607.00272) | [项目页](https://research.nvidia.com/labs/gear/aspire/)

## 摘要

### 英文摘要
Traditional robot programming is challenging: it requires orchestrating multimodal perception, managing physical contact dynamics, and handling diverse configurations and execution failures. We introduce ASPIRE (Agentic Skill Programming through Iterative Robot Exploration), a continual learning system that autonomously writes and refines robot control programs in a code-as-policy paradigm while compounding experience into a reusable skill library. ASPIRE discovers skills that persist across tasks, simulation and real-world settings, and embodiments. It operates in an open-ended loop with three components: (1) a closed-loop robot execution engine that exposes fine-grained multimodal traces, enabling autonomous failure diagnosis, repair synthesis, and validation; (2) a continually expanding skill library that distills validated fixes into reusable, transferable knowledge; and (3) evolutionary search that generates diverse task sequences and control programs to explore beyond single-trajectory refinement. ASPIRE surpasses prior methods by up to 77% on LIBERO-Pro manipulation under perturbation, 72% on Robosuite bimanual handover, and 32% on BEHAVIOR-1K long-horizon household tasks. Its accumulated library also enables zero-shot generalization to unseen long-horizon tasks: on LIBERO-Pro Long, ASPIRE achieves 31% success versus 4% for prior methods despite their use of test-time reasoning and retries. Finally, simulation-discovered skills provide initial evidence of sim-to-real transfer, substantially reducing real-robot programming effort across different embodiments and robot APIs.

### 中文翻译
传统机器人编程极具挑战：需要编排多模态感知、管理物理接触动力学、处理多样的环境配置与执行失败。作者提出 **ASPIRE**（Agentic Skill Programming through Iterative Robot Exploration），一个**持续学习系统**，在 code-as-policy 范式下自主编写并精炼机器人控制程序，同时把经验沉淀进**可复用技能库**。ASPIRE 发现的技能能跨任务、跨仿真/真实环境、跨具身（embodiment）持续。它运行在一个开放闭环里，含三个组件：(1) **闭环机器人执行引擎**——暴露细粒度多模态轨迹，使 agent 能自主做失败诊断、修复合成与验证；(2) **持续扩张的技能库**——把验证过的修复蒸馏成可复用、可迁移的知识；(3) **进化搜索**——生成多样任务序列与控制程序，探索超越"单轨迹精修"。在扰动下的 LIBERO-Pro 上比此前方法高最多 77%，Robosuite 双手交接高 72%，BEHAVIOR-1K 长程家务高 32%。其累积技能库还能对未见长程任务做零样本泛化：LIBERO-Pro Long 上 ASPIRE 达 31% 成功率，而此前方法仅 4%（即使用了测试时推理与重试）。最后，仿真发现的技能给出了 sim-to-real 迁移的初步证据，跨不同具身与机器人 API 显著降低真实机器人编程成本。

## 1. 解决什么问题？

### 背景
软件工程 agent 已经证明 LLM 能通过"检查执行轨迹 → 定位失败 → 修订实现 → 与环境反复交互"来持续改进代码。机器人学借鉴这一范式，出现了 **code-as-policy** 系统：把感知模块、规划 API、控制原语组合成可执行的机器人程序。因为机器人行为被显式表示为程序，理论上可以被检查、编辑、调试、通过交互反馈精修。

### 问题是什么
现有机器人编码 agent 有两个根本缺陷：
1. **反馈太粗**：执行环境只给"任务级"的粗粒度反馈。一个失败的 rollout 只告诉你任务没成功，却不告诉你根因是感知错、抓取不稳、规划错、还是下游恢复失败。机器人程序失败往往来自多个相互作用的组件（多模态感知、运动规划、抓取生成、接触动力学、长程协调），没有细粒度诊断轨迹，agent 就不知道该检查什么证据、怎么定位失败、用哪种修复策略。
2. **不跨任务累积经验**：任务一旦完成，发现的修复和恢复策略就被丢弃，而不是沉淀成可复用技能。于是"解第一百个任务的 agent"和"解第一个任务的 agent"经验上毫无差别。

人类机器人工程师完全不同：程序失败时，他们重放执行、检查感知输出与运动轨迹、定位失败子系统、修订实现、内化可复用的恢复策略。这种调试经验随时间沉淀成可迁移知识（抓取恢复启发式、导航策略、提示配方、程序性修复），正是人类工程师越干越强的原因。

## 2. 用了什么方法？

### 核心思想
ASPIRE 把"机器人编码 agent"升级成"**开放闭环的自改进系统**"：用闭环执行引擎暴露**细粒度多模态轨迹**取代粗粒度任务反馈，让 agent 自主检查、诊断、修复、验证；把验证过的修复**蒸馏成可复用技能**写进共享技能库，让经验跨任务累积；再用**进化搜索**超越单轨迹精修，探索多样的程序与任务序列。一句话：**不让失败经验白白丢掉，而是像人类工程师一样把调试知识沉淀成跨任务、跨具身复用的技能。**

### 方法架构
论文框架图（Figure 1）：

![[2607.00272_x1.png|800]]

> 图1：ASPIRE 系统总览。协调器（coordinator）为每个任务 spawn 一个角色 agent（coding agent），实现跨任务并行学习。每个 actor 通过与机器人执行引擎的迭代调试来精修并验证机器人程序；执行引擎暴露逐原语（per-primitive）多模态轨迹用于失败归因与修复。进化搜索采样多样候选程序 π₀…πk，各送进引擎，并让下一代 π'₀…π'k 以存活程序与残差失败轨迹为条件。验证过的修复被写进共享技能库，未来 actor 作为 in-context 指导检索；仿真里发现的技能还能被改造成跨具身指导用于真实机器人编程。

闭环流程：

```mermaid
graph LR
    A[协调器 coordinator] -->|spawn actor| B[角色 agent 写程序]
    B --> C[机器人执行引擎<br/>逐原语多模态轨迹]
    C -->|失败归因| D[诊断 + 修复合成]
    D -->|执行验证| C
    D -->|验证通过| E[共享技能库<br/>蒸馏修复为技能]
    E -->|in-context 检索| B
    C -->|进化搜索多样程序| F[下一代候选]
    F --> C
```

### 关键创新
1. **闭环机器人执行引擎（核心洞见）** — 把固定的人工反馈通道变成开放调试环境：为每个感知/规划/控制原语调用记录轨迹（API、输入输出、返回状态、RGB 关键帧、overlay、抓取候选、目标位姿、运动规划结果）。不给 agent 完整视频帧，只保留每个原语调用前后的帧与 overlay，让 agent 聚焦于失败牵涉的因果链证据。案例：多次 navigate_to_pose 返回 PLANNING_ERROR，轨迹日志定位到"导航目标落在桌沿约 20cm 碰撞缓冲区内"，于是写多角度接近例程修复——**不是感知/抓取错，是目标位姿在碰撞约束下不可行**。
2. **持续扩张的技能库（trace→skill 蒸馏）** — 技能不是预先规定 taxonomy，而是**从验证过的修复中归纳**：agent 从执行轨迹诊断失败、补丁程序、在调试配置上验证修复，协调器只把可复用模式吸收进共享库。每条技能存为紧凑 in-context 指导：失败签名（failure signature）+ 何时应用条件（when-to-apply guard）+ 修复策略 + 代表性代码草图。技能跨异构类别（定位消歧、导航恢复、运动原语、目标级抓取、场景理解、调试工作流）。
3. **进化搜索（超越单轨迹）** — 轨迹引导调试容易坍缩成局部修复循环（反复补同一个失败策略）。ASPIRE 每轮基于技能库、以历史最优程序与残差失败轨迹为条件，提议 K 个候选程序种群，全部执行后让下一代以最优者+残差模式为条件，探索不同策略而非死磕同一方案。
4. **跨具身 sim-to-real 技能迁移** — 技能不是特定仿真器的代码记忆，而是可迁移的失败-修复模式。仿真里发现的技能（易拉罐拿起、碗上放盘、抽屉推拉）作为 in-context 指导传给真实机器人的编码 agent，显著降低真实调试 token 成本。

## 3. 实验怎么设计的？

### 数据集
三类机器人基准：
- **LIBERO-Pro**：短程鲁棒性，物体/目标/空间三种扰动。
- **Robosuite**：接触丰富的单臂/双臂操作（7 个任务）。
- **BEHAVIOR-1K**：长程家务移动操作（navigate-and-pick-up-soda-can / radio）。
- 零样本迁移：LIBERO-90 累积技能 → LIBERO-Pro Long（未见长程任务，position/task 扰动轴）。

### 基线方法
- **CaP-Agent0**（主要编码 agent 基线）：依赖视觉差分、预定义技能库、逐 episode 测试时重试。
- **端到端 VLA 策略**：OpenVLA、π0、π0.5。
- **Human**：人类专家写的程序。

### 评估指标
- 宏平均成功率（每任务 50 个留出环境 seed）。
- 消融：基础系统 / +执行引擎 / +进化搜索 的逐级成功率。
- 真实机器人：输出 token、总 token、成功率（w/o vs w/ 技能检索）。

### 主要结果
**LIBERO-Pro（Table 2，宏平均）**：
| 方法 | libero-object | libero-goal | libero-spatial | Overall |
|------|------|------|------|------|
| π0.5 | 0.17/0.01 | 0.38/0.00 | 0.20/0.01 | 0.13 |
| CaP-Agent0 | 0.22/0.18 | 0.26/0.17 | 0.12/0.14 | 0.18 |
| **Aspire** | **0.98/0.95** | **0.81/0.45** | **0.51/0.60** | **0.72** |

- 平均 Position+Task 轴，比最强基线高 77%（Object）、41.5%（Goal）、42.5%（Spatial）。
- **Robosuite**：双手交接 two_arm_handover 从 20%→92%，均值 0.68→0.81。
- **BEHAVIOR-1K**：radio 拾取任务成功率 56%→88%，导航和任务成功率均超 Human。
- **零样本迁移**：LIBERO-Pro Long 上 Position 23% / Task 38%，远超 CaP-Agent0（3.8%）；技能库越大（N=0/25/50/90）成功率单调上升，证明短程任务的验证修复为长程组合提供了可复用知识。
- **真实机器人跨具身**（三个仿真技能）：易拉罐拿起 13/20→19/20 且 token 降近一个数量级；抽屉推拉 0/20→11/20（无技能基线烧光预算仍失败）。

## 4. 消融实验与结论

### 消融设计
1. 逐个去掉执行引擎、进化搜索，看对 LIBERO-Pro 成功率的贡献。
2. 进化搜索预算（迭代轮数）对低分任务的影响。

### 关键结论
1. **执行引擎是最大胜负手**：基础系统 14% → 加执行引擎 62%（+48 点）。细粒度轨迹是"失败归因 + 验证修复"的前提——没有它 agent 只能靠粗任务反馈蒙。
2. **进化搜索补足难任务**：加进化搜索后 62%→72%（+10 点），主要提升剩余难任务，说明多样候选程序能找回单次调试漏掉的替代方案。
3. **进化迭代边际递减**：前几轮成功率快速上升，之后渐缓——采多样修复假设能快速恢复，但额外轮次对残差难例帮助递减。
4. **技能库增长单调提升零样本迁移**：N=0→90 成功率 4.7%→30.5%，验证"经验累积→跨任务泛化"的核心假设。

## 5. 借鉴价值

### 对该领域的贡献
把"机器人编码 agent"从"有任务反馈就修、修完就忘"推进到"**开放闭环持续学习 + 技能库经验累积 + 跨具身迁移**"。对用户研究的 skill 生命周期，这是**技能获取/形成侧**在具身领域的强代表：直接演示了 **trace→skill 蒸馏**（从失败轨迹归纳可复用修复技能）如何在机器人领域落地，且比 Voyager 式的"成功记忆"更精致——只存经过**归因的失败**提取的**验证修复**，而非成功轨迹。

### 横向对比
- 相比 **Voyager / 技能进化系**（成功记忆/文本反思）：ASPIRE 存的是"归因失败→验证修复"的技能，而非成功轨迹或奖励函数；技能**内容与准入都开放**（从自身调试经验涌现，跨异构类别）。
- 相比 **SkillRevise / SkillDisCo**（文本 agent 的 trace→skill）：ASPIRE 是多模态具身版本，技能带"何时应用 guard + 失败签名"，更强调跨具身迁移。
- 相比 **GSE / SkillZip**（技能库演化/压缩）：ASPIRE 是**技能库的构建与增长侧**，作者也在 Limitation 里承认技能库"长期记忆管理"未解（陈旧/冗余/误导条目导致迁移非单调），正好指向 GSE 的演化维护与 SkillZip 的压缩。

### 局限性
- 不是完全自主的真实世界终身学习：真实部署仍需成功检测、安全重置、监控、标定维护。
- 依赖 frozen frontier LLM（Claude Opus 4.6 + 1M 上下文），未验证小模型能否维持调试循环。
- 用预定义 API 原语，API 之外的行为无法表达（要么低效近似，要么靠人扩展）。
- 技能库长期记忆管理未完全解决：条目可能陈旧、过度特化、冗余、具误导性，导致零样本迁移非单调。
- 调试+进化搜索计算密集，大任务套件需更便宜的推理或更强复用。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — trace→技能形成（文本 agent）
- [[Learning_Globally_Reusable_Skills_for_Coding_Agents|GSE]] — 技能库全局演化/维护
- [[SkillRevise_Orchestrating_Cold-Start_Skill_Refinement_for_Self-Improving_AI_Agents|SkillRevise]] — 技能修订
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]] — 技能库压缩/执行上下文

### 对比分析
| 对比维度 | 本文 (ASPIRE) | SkillDisCo | GSE | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 机器人技能如何从调试经验累积 | 文本轨迹如何蒸馏成技能 | 技能库如何全局演化不坏 | **ASPIRE 是具身领域的 trace→skill 获取** |
| 方法范式 | 执行引擎+技能库+进化搜索 | 轨迹蒸馏中间表示 | SRG+聚类巩固+重放验证 | 获取/形成 vs 蒸馏 vs 演化 |
| 领域 | 机器人（多模态/具身） | 文本 agent | 编码 agent | ASPIRE 跨具身迁移 |
| 跨具身迁移 | 明确 sim-to-real | 无 | 无 | ASPIRE 独有 |
| 结论一致性 | 经验累积→泛化有效 | 轨迹可蒸馏 | 全局一致才有效 | **三环：形成(ASPIRE/SkillDisCo)→演化(GSE)** |

### 位置定位
- **本文在领域中的位置**：技能**形成/获取侧**在具身机器人领域的代表（trace→skill 的具身版）。
- **演进关系**：技能形成（SkillDisCo/W2S 文本 → **ASPIRE 具身**）→ 技能管理/演化（SkillCenter/GSE）→ 检索压缩（SkillTrace/SkillZip）。ASPIRE 补上了"技能从哪来"在机器人场景的闭环。
- **后续研究方向**：① 把 ASPIRE 的技能库长期记忆管理接到 GSE 的演化/重放验证上，解决其 Limitation 里"陈旧/冗余条目"问题；② 与 SkillZip 结合，对技能库做契约保持压缩降低 in-context 检索成本；③ 把 ASPIRE 的"失败签名+guard"技能表示与 SkillTrace 的查询-技能图检索统一。

## 我的评价

**8.2/10** — 以"闭环执行引擎暴露细粒度轨迹 + 蒸馏修复为技能库 + 进化搜索"的开放闭环，正面示范了 trace→skill 在具身领域的落地，且给到跨具身 sim-to-real 的初步证据。消融清晰（执行引擎 +48 点、进化搜索 +10 点），零样本迁移随技能库增长单调。局限是依赖 frontier LLM、预定义 API、技能库长期记忆管理未解（作者自陈，正好指向 GSE/SkillZip 的演化维护）。

## 相关论文
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — trace→技能形成的文本版，ASPIRE 是其具身版
- [[Learning_Globally_Reusable_Skills_for_Coding_Agents|GSE]] — 技能库演化/维护，补 ASPIRE 长期记忆管理之缺
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]] — 技能库压缩/执行，与 ASPIRE 建库互补
- [[SkillRevise_Orchestrating_Cold-Start_Skill_Refinement_for_Self-Improving_AI_Agents|SkillRevise]] — 技能修订，同属"技能形成/精修"环节

## 外部资源
- [论文链接](https://arxiv.org/abs/2607.00272)
- [PDF](https://arxiv.org/pdf/2607.00272)
- [项目页](https://research.nvidia.com/labs/gear/aspire/)