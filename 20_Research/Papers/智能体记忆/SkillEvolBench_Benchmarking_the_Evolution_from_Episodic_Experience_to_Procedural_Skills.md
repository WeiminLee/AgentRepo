---
date: "2026-08-07"
paper_id: "arXiv:2605.24117"
title: "SkillEvolBench: Benchmarking the Evolution from Episodic Experience to Procedural Skills"
authors: "Yingtie Lei, Zhongwei Wan, Jiankun Zhang, Samiul Alam 等"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - memory-to-skill
  - skill-evolution
  - benchmark
  - 经验到技能
quality_score: "8.0/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# SkillEvolBench: Benchmarking the Evolution from Episodic Experience to Procedural Skills

## 基础信息
- **论文ID**：arXiv:2605.24117
- **作者**：Yingtie Lei, Zhongwei Wan, Jiankun Zhang, Samiul Alam 等
- **机构**：--
- **发布时间**：2026-05-22
- **会议/期刊**：arXiv (cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2605.24117) | [PDF](https://arxiv.org/pdf/2605.24117)

## 摘要

### 英文摘要
Large language model (LLM) agents accumulate rich episodic trajectories while solving real-world tasks, but it remains unclear whether such experience can be distilled into reusable procedural skills. We introduce SkillEvolBench, a diagnostic benchmark for evaluating this step from experience reuse to skill formation. It contains 180 tasks across six real-world agent environments, organized into role-conditioned task families. Each task family is evaluated as an independent lifelong episode: agents acquire skills from episodic evidence and verifier feedback, then those skills are frozen and deployed on held-out tasks requiring invocation, robustness, and composition. Across ten model configurations from three agent harnesses, current agents exhibit local procedural adaptation but not reliable reusable skill formation. Skill-based conditions only inconsistently improve deployment metrics, and agents often use episodic traces more effectively than the distilled skills derived from them — a lossy abstraction bottleneck.

### 中文翻译
LLM 智能体在解决真实任务时会积累丰富的 episodic 轨迹，但"这种经验能否被蒸馏成可复用的程序性技能"仍然不清。本文提出 **SkillEvolBench**——一个针对"从经验复用到技能形成"这一缺失环节的诊断基准。它包含覆盖六个真实智能体环境的 180 个任务，按角色条件组织成任务族。每个任务族被当作独立的长生命周期 episode：智能体从 episodic 证据和验证器反馈中获取技能，然后技能被冻结并部署到需要调用、鲁棒性和组合性的留出任务上。跨越三个智能体 harness、十个模型配置，当前智能体表现出**局部程序性适应，但不可靠的可复用技能形成**。基于技能的条件只在部署指标上获得不一致的改进，且智能体往往能比从它们蒸馏出的技能更有效地使用 episodic 轨迹——这是**有损抽象瓶颈**。

## 1. 解决什么问题？

### 背景
LLM 智能体在真实任务中展开多步轨迹，每次尝试都留下一条 episodic 轨迹（记录尝试如何展开）。已有工作证明这种经验可以被存储并在后续任务中复用（reflexion、expel 等）。但"复用一次 episode"和"提取一条 procedure"是两回事：一条轨迹记录的是"某一次发生了什么"，混杂了可迁移决策与偶然细节、失败假设、错误；未来的任务很少和原 episode 一模一样。

### 问题是什么
库里有两类证据互相矛盾：**curated skill 有用**（SkillsBench 证明精心制作的技能提升性能），**轨迹里含解题证据**（experience-reuse 方法证明）。但中间缺一步：**智能体能把自己的一次性噪杂经验蒸馏成紧凑技能，让未来智能体加载、遵循、迁移应用，而不是只重放轨迹吗？**现有 benchmark 只测 skill 使用（冷启动，agent 在尝试任务前或观察验证器反馈前写技能），不测 skill 形成。SkillEvolBench 就是要诊断这道"经验→技能"的缺失环节。

## 2. 用了什么方法？

### 核心思想
把每个任务族当作一个**独立的长生命周期 episode**：agent 先做 acquisition 任务（获取经验），把执行痕迹压缩并配验证器反馈作为技能更新的证据，经 Skill Author 决定写新技能/修订旧技能/保持不变；然后**冻结技能库**部署到留出任务，测调用(R)、鲁棒性(RR)、组合(Comp)等部署能力。核心判据：只有当产生的技能库不仅提升原 acquisition/重放任务，还能提升"需要调用、鲁棒性、组合的冻结部署任务"时，才算"episodic experience 真正变成了可复用技能"。

### 方法架构
![[protocol.pdf|800]]

> 图1：SkillEvolBench 协议。environment-scoped 技能库 → acquisition 任务（执行痕迹+验证器反馈→Skill Author 更新技能）→ 冻结 → 部署评测（LSR/RSR/ESR 等）。

![[teaser.pdf|600]]

> 图2：核心研究问题——把每次学习尝试变成一次抽象步骤：episodic 轨迹 + 结构化验证器反馈 → Skill Author 决定写/修/留 → 冻结库用于未来任务。

![[skill_taxonomy_pastel.pdf|600]]

> 图3：任务分类。六个环境覆盖常见 agent 工作形式：代码修改、API 编排、数据处理、文档转换、研究综述、通信操作；任务族是"可复现的程序性能力"而非主题标签。

三大实验变体（技能初始化方式）：
- **experience-based self-generated（经验自生成）**：族内起始无技能，尝试规范任务后仅凭执行证据+验证器反馈归纳技能。
- **zero-shot generated**：执行前生成 metadata-only 技能并固定。
- **curated（策展）**：从"暴露缺口"的 curated 技能起步，后续可在开启修订时被 acquisition 任务暴露的缺失子能力改进。

### 关键创新
1. **把 "experience→skill" 单拎出来做诊断基准** — 不是测 skill 使用，而是测 skill 形成这一缺失环节。
2. **"局部取得 ≠ 可复用技能形成"的严格判据** — 只有当技能在冻结部署任务（调用/鲁棒/组合）上也有提升，才算真形成，避免被 acquisition 的局部成功误导。
3. **Raw-Trajectory 对照** — 把"用原始轨迹"和"用蒸馏出的技能"对比，揭示**有损抽象瓶颈**（agent 用原始轨迹往往比用蒸馏技能更有效）。
4. **跨三 harness 十模型配置** — Claude Code / Codex CLI / Gemini CLI，结论有跨平台普适性。

### 数学公式
每个环境(e)、族(f)、条件(c)的起始技能集：
$$S_c(e,f) = \begin{cases} \varnothing, & c=\text{exp-self} \\ s^{0}_{e,f}, & c=\text{zero-shot} \\ s^{\text{gap}}_{e,f}, & c=\text{curated} \end{cases}$$

## 3. 实验怎么设计的？

### 数据集
- **SkillEvolBench**：180 个任务，6 个真实 agent 环境，按角色条件组织成任务族。
- 每个任务族是独立 lifelong episode，环境切换时激活全新技能库（前一环境技能仅留档审计，不挂载）。

### 基线 / 变体
8 个主变体：No-Skill（无持久记忆）、Raw-Trajectory（重取压缩的同类 acquisition 轨迹，不归纳技能）、Curated-Static / Curated-Revision / Curated-Revision-Always、SelfGen-Zero-Shot / SelfGen-Revision / SelfGen-Always。

### 评估指标
- **LSR**：acquisition 任务上的成功（局部获取成功）。
- **RSR**：用最终冻结库重放原 acquisition 任务的成功。
- **ESR**：冻结部署任务上的成功。
- **CSSR / ARSR / CompSR**：部署在不同轴上的指标（context-shift、鲁棒性、组合）。

### 主要结果
![[rawtraj_vs_skills_delta_heatmap.pdf|800]]

> 图4：技能条件 vs Raw-Trajectory 的部署轴增量热力图。多数格为负/平——技能蒸馏常不如直接用原始轨迹。

**核心结论（跨十模型配置）**：
- 当前智能体表现**局部程序性适应，但不可靠的可复用技能形成**。
- 技能条件只能提升 LSR 或 RSR，且特定 model-condition 对在个别部署轴有强增益，但**无法一致迁移到 ESR/CSSR/ARSR/CompSR**。
- **有损抽象瓶颈**：Raw-Trajectory 对照显示，agent 用原始 episodic 轨迹往往比用蒸馏技能更有效。
- 具体例：Self-Generated 下 Claude Opus 4.6 提升 LSR 5.5pp、RSR 10.0pp，但 ESR/CSSR/CompSR 下降；Claude Sonnet 4.6 提升 LSR/RSR/CSSR/CompSR 但 ARSR 降 10.0pp。

## 4. 消融实验与结论

### 消融设计
- **容量诊断**：把技能库从单技能扩到更大库，测 ESR——看"更大技能库是否提升冻结评测"。
- **environment-level success patterns**：看成功率在哪些环境/轴上有模式。
- **cost–success 分析**：剥离子技能进化带来的成本 vs 收益。

### 关键结论
- **局部成功不迁移到部署**：Curated-Start 和 Self-Generated 里都有"技能提升 LSR/RSR 但部署指标失败"的案例。
- **有损抽象是核心瓶颈**：技能蒸馏常是"有损压缩"，丢了轨迹里对部署有用的信息；原始轨迹反而更有效。
- **ESR 随更难的部署角色变平或下降**：curated 技能在特定设置下也未必扩容。

## 5. 借鉴价值

### 对该领域的贡献
给"memory→skill"提供**第一个单点诊断基准**：把"经验复用"和"技能形成"分开测，并给出严格判据（须在冻结部署上提升才算形成）。对 skill 自进化是必要的**反证/冷静剂**——提醒 skill 蒸馏未必净收益。

### 横向对比
- 相比 **MemSkill / MSCE**（做 memory→skill 的方法）：SkillEvolBench 是**基准**，且用"冻结部署"判据给出更严苛的结论。
- 相比 **SkillsBench**（只测 curated/冷启动 skill 使用）：SkillEvolBench 专门覆盖"形成"环节并纳入自生成轨迹。

### 局限性
- 推理链结论是"当前 agent 还不能可靠形成技能"，但**没有给出改进方法**（纯诊断）。
- 180 任务规模有限，且依赖 verification 反馈的质量。
- "技能蒸馏有损"的结论可能受 Skill Author 提示词/压缩实现质量影响（作者在 appendix 承认作者提示词是影响因素之一）。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]] — 学习并进化 memory skills
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]] — memory↔skill 协同演化
- [[Skill_Self-Play|Skill Self-Play]] — 技能自博弈推动 LLM 能力
- [[EvoArena_动态环境中追踪记忆进化的鲁棒智能体基准|EvoArena]] — 记忆进化基准

### 对比分析
| 对比维度 | 本文 (SkillEvolBench) | MemSkill | MSCE | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 经验能否变成可复用技能（诊断） | 如何学习/进化 memory skill（方法） | memory↔skill 如何协同演化 | **诊断 vs 方法**，本文不造方法 |
| 方法范式 | 冻结部署评测 + 严格形成判据 | 记忆技能学习框架 | 协同演化治理 | 本文是"标尺"，后两者是"引擎" |
| 实验设计 | 180 任务/6 环境/10 模型配置 | 下游任务 | 长程任务 | 本文更系统、跨平台 |
| 结论一致性 | 局部适应，不可靠形成 | 声称能提升 | 声称能提升 | **本文对自进化乐观结论提出反证** |

### 位置定位
- **本文在领域中的位置**：对比验证者 / 基准提供者——给 memory→skill 演进线提供独立诊断标尺。
- **演进关系**：MemSkill/MSCE 等方法是"乐观引擎"，SkillEvolBench 是"冷静裁判"，判定这些方法是否真的完成了 experience→skill 形成。
- **后续研究方向**：用于评测 [[SPyCE]]、[[W2S(2606.06893)|W2S]] 等方法是否真正形成可部署技能；也可作为 skill 库建设的关键指标。

## 我的评价

**8.0/10** — 用"冻结部署"严格判据戳破了"skill 蒸馏=净收益"的乐观假设，揭示了有损抽象瓶颈；作为诊断基准价值高、覆盖广。缺点是不给解法，且结论受 Skill Author 实现质量影响。

## 相关论文
- [[MemSkill_Learning_and_Evolving_Memory_Skills_for_Self-Evolving_Agents|MemSkill]] — 被评测对象，对比关系
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]] — 被评测对象，对比关系
- [[Skill_Self-Play|Skill Self-Play]] — 相关，被诊断范式
- [[EvoArena_动态环境中追踪记忆进化的鲁棒智能体基准|EvoArena]] — 同为基准，对比关系

## 外部资源
- [论文链接](https://arxiv.org/abs/2605.24117)