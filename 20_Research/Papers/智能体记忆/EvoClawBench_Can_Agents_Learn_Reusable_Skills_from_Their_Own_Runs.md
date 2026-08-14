---
date: "2026-08-07"
paper_id: "arXiv:2607.09711"
title: "EvoClawBench: Can Agents Learn Reusable Skills from Their Own Runs?"
authors: "Zhiyuan Peng, Xin Yin, Chenhao Ying, Zhe Cui 等"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - memory-to-skill
  - skill-evolution
  - benchmark
  - 自进化反证
quality_score: "7.6/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# EvoClawBench: Can Agents Learn Reusable Skills from Their Own Runs?

## 基础信息
- **论文ID**：arXiv:2607.09711
- **作者**：Zhiyuan Peng, Xin Yin, Chenhao Ying, Zhe Cui 等
- **机构**：--
- **发布时间**：2026-06-23
- **会议/期刊**：arXiv (cs.LG)
- **链接**：[arXiv](https://arxiv.org/abs/2607.09711) | [PDF](https://arxiv.org/pdf/2607.09711)

## 摘要

### 英文摘要
Existing agent benchmarks primarily test task completion, tool use, or skill utility, but do not isolate whether a runtime can convert evidence from its own runs into reusable skills that improve fresh executions after authoring overhead. We introduce EvoClawBench, a benchmark for this closed-loop skill-learning question on repeated, fixture-backed tasks. EvoClawBench compares direct execution without skills, PreSkill authoring before execution, and PostSkill summarization from first-run evidence followed by a fresh second execution. The suite contains 100 tasks and 502 sub-problems across coding, data, office, security, operations, and domain-document workflows, with support for multiple agent runtimes. Experiments with OpenClaw and nanobot under local execution show that direct baseline performance is strongly runtime-dependent: OpenClaw remains below 20% across models, while nanobot ranges from 56.45% to 96.13%. Self-authored skills have mixed effects. nanobot GPT-5.4 stays above 96% in all modes and MiniMax-M2.7 improves from 90.97% to 94.50% under PostSkill, but nanobot DeepSeek-V4-Pro drops from 77.77% to 4.80% with PreSkill and 0.99% with PostSkill. OpenClaw shows similarly non-monotonic behavior, with some skill runs near baseline and others collapsing.

### 中文翻译
现有 agent 基准主要测任务完成、工具使用或技能效用，但都没隔离这个核心问题：**运行时能否把自己运行的证据转成可复用技能，并在考虑 authoring 开销后仍改善新执行？** 本文提出 **EvoClawBench**，专门测重复、fixture-backed 任务上的闭环技能学习。它对比三种模式：无技能直接执行、执行前 PreSkill 编写、执行后 PostSkill 从首轮证据总结再新鲜二轮执行。套件含 6 类工作流（编码/数据/办公/安全/运维/领域文档）100 任务 502 子问题，支持多种 agent 运行时。用 OpenClaw 和 nanobot 本地执行实验显示：直接基线强烈依赖运行时——OpenClaw 各模型均低于 20%，nanobot 在 56.45%–96.13% 之间。自编技能效果不一：nanobot GPT-5.4 各模式都 >96%，MiniMax-M2.7 在 PostSkill 下从 90.97% 升到 94.50%；但 nanobot DeepSeek-V4-Pro 从 77.77% 掉到 PreSkill 的 4.80%、PostSkill 的 0.99%。OpenClaw 也表现非单调，一些技能运行接近基线、另一些崩溃。

## 1. 解决什么问题？

### 背景
skill 自进化（尤其 memory→skill）的普遍叙事是"agent 从自己的运行中积累可复用技能，越跑越强"。但现有基准只测任务完成、工具使用或技能"效用"，**没有隔离"agent 能否从自身运行证据转成可复用技能并改善后续新执行"**这一步，也没算清 authoring 开销是否值得。

### 问题是什么
核心是**闭环技能学习的净收益问题**：加一层技能 authoring 进 agent 循环，到底是不是稳赚？
1. 无技能直接跑 vs 先写技能再跑 vs 跑完总结技能再新鲜跑——哪个更好？
2. 自编技能是否真的带来**跨运行的可迁移收益**，还是只是"作者开销"换"看似进步"？
3. 结论是否强依赖运行时（OpenClaw vs nanobot）和模型？

## 2. 用了什么方法？

### 核心思想
构造一个**隔离闭环技能学习**的基准，用三种模式对照回答"自编技能值不值"：direct（无技能）、PreSkill（执行前 author）、PostSkill（首轮跑完总结技能→新鲜二轮跑）。在重复、fixture-backed 任务上测"技能是否改善新执行（扣掉 authoring 开销后）"。

### 方法架构
无源码图（e-print 下载被网络截断）。三种对照模式：

```mermaid
graph LR
    A[直接执行<br/>无技能] --- B[PreSkill<br/>执行前编写技能]
    A --- C[PostSkill<br/>首轮跑→总结技能→新鲜二轮]
```

> 图1：EvoClawBench 三种模式对比：direct（无技能基线）、PreSkill（先写技能再执行）、PostSkill（从首轮证据总结技能后进行新鲜二轮执行）。

### 关键创新
1. **隔离"闭环技能学习"** — 不混入任务完成/工具效用，单测"运行证据→可复用技能→改善新执行"。
2. **Transitive 对照** — direct / PreSkill / PostSkill 三模式，把"authoring 开销"和"技能收益"分开算。
3. **多运行时支持** — 同一套任务跑 OpenClaw 和 nanobot，暴露运行时依赖。
4. **反证价值** — 揭示"自编技能"可能是**选择性且成本敏感**的，而非自动收益。

## 3. 实验怎么设计的？

### 数据集
- **EvoClawBench**：6 类工作流（编码、数据、办公、安全、运维、领域文档），**100 任务 / 502 子问题**，重复、fixture-backed。
- 多 agent 运行时：OpenClaw、nanobot。

### 基线 / 模式
- direct（无技能）、PreSkill（执行前 author）、PostSkill（首轮→总结→二轮）。

### 评估指标
- 任务/子问题成功率。
- 各模型×各模式的对比。

### 主要结果
| 模型 | 直接基线 | PreSkill | PostSkill |
|---|---|---|---|
| nanobot GPT-5.4 | >96% | >96% | >96% |
| nanobot MiniMax-M2.7 | 90.97% | -- | **94.50%** ↑ |
| nanobot DeepSeek-V4-Pro | 77.77% | **4.80%** ↓↓ | **0.99%** ↓↓↓ |
| OpenClaw (各模型) | <20% | 非单调 | 非单调 |

- **直接基线强依赖运行时**：OpenClaw 全模型 <20%，nanobot 56.45%–96.13%。
- **自编技能效果不一**：GPT-5.4 本就强、MiniMax 微升，但 DeepSeek-V4-Pro 从 77.77% 崩到 PreSkill 4.80% / PostSkill 0.99%。
- OpenClaw 同现非单调：部分接近基线、部分崩溃。

## 4. 消融实验与结论

### 消融设计
跨模型×模式×运行时做交叉；对比"技能收益"与"authoring 开销"。

### 关键结论
**从自身运行学可复用技能是"选择性 + 成本敏感"的**，不是"加技能 authoring 就自动变强"。对 skill 自进化的乐观假设是重要**反证**。

## 5. 借鉴价值

### 对该领域的贡献
给 skill 自进化提供**严格净收益视角**：必须扣掉 authoring 开销、并跨运行时/模型验证，否则"自编技能进步"可能是假象甚至倒退。与 SkillEvolBench 的"冻结部署判据"互为补充。

### 横向对比
- 相比 **SkillEvolBench**（用冻结部署判据）：EvoClawBench 更聚焦"成本-收益"与"运行时依赖"，且用 PostSkill 二轮新鲜执行测可迁移。
- 相比 **Skill Self-Play**（乐观推进技能能力）：EvoClawBench 是冷静反证。

### 局限性
- 主要用 OpenClaw/nanobot 两个运行时，覆盖面有限。
- PostSkill 的"authoring 开销"量化较粗。
- 未给出"何时该用技能、何时别用"的可操作判据。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Skill_Self-Play|Skill Self-Play]] — 技能自博弈推动 LLM 能力
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — experience→skill 诊断基准
- [[EvoArena_动态环境中追踪记忆进化的鲁棒智能体基准|EvoArena]] — 记忆进化基准

### 对比分析
| 对比维度 | 本文 (EvoClawBench) | SkillEvolBench | Skill Self-Play | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 自编技能是否净收益（扣开销） | 经验能否形成可部署技能 | 如何用技能自博弈进化 | 本文强调成本-收益 |
| 方法范式 | 多运行时×三模式对照 | 冻结部署判据 | 技能自博弈 | 多运行时视角独有 |
| 实验设计 | 100 任务/502 子问题 | 180 任务/6 环境 | 能力推进 | 本文暴露运行时依赖 |
| 结论一致性 | 选择性+成本敏感（反证） | 有损抽象瓶颈（反证） | 乐观推进 | **两篇基准共同唱反调** |

### 位置定位
- **本文在领域中的位置**：对比验证者 / 反证提供者。
- **演进关系**：Skill Self-Play（乐观）→ SkillEvolBench（诊断）→ **EvoClawBench**（成本-收益判定），对 skill 自进化的评估逐步严格。
- **后续研究方向**：与 SkillEvolBench 结合，给出"何时该启用技能 authoring、何时该关掉"的可操作策略。

## 我的评价

**7.6/10** — 用直接/PreSkill/PostSkill 三模式 + 多运行时，戳破了"自编技能=自动变强"的假设，揭示选择性 + 成本敏感 + 运行时依赖。反证价值高，但可操作判据缺失。

## 相关论文
- [[Skill_Self-Play|Skill Self-Play]] — 被反证的乐观路线
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — 同为基准，对比关系
- [[EvoArena_动态环境中追踪记忆进化的鲁棒智能体基准|EvoArena]] — 同为基准，相关关系

## 外部资源
- [论文链接](https://arxiv.org/abs/2607.09711)