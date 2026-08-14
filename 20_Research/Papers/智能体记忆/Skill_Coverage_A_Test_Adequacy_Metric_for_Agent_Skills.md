---
date: "2026-08-07"
paper_id: "arXiv:2606.20659"
title: "Skill Coverage: A Test Adequacy Metric for Agent Skills"
authors: "Boyin Tan, Xiaowei Huang, Youcheng Sun"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-evaluation
  - skill-testing
  - test-adequacy
  - skill-coverage
  - benchmark
  - 技能评估
  - 技能测试
quality_score: "8.0/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# Skill Coverage: A Test Adequacy Metric for Agent Skills

## 基础信息
- **论文ID**：arXiv:2606.20659
- **作者**：Boyin Tan, Xiaowei Huang, Youcheng Sun
- **机构**：MBZUAI（穆罕默德·本·扎耶德人工智能大学）、University of Liverpool
- **发布时间**：2026-06-20
- **会议/期刊**：arXiv (cs.AI, cs.SE)
- **链接**：[arXiv](https://arxiv.org/abs/2606.20659) | [项目页](https://shuaijiumei.github.io/skillcoverage/)

## 摘要

### 英文摘要
Agent skills encode reusable procedural knowledge that guides large language model (LLM) agents across tasks and execution contexts. Existing evaluations primarily assess skills through task-level outcomes, yet task success alone does not reveal which parts of a skill have been exercised or which remain untested. We introduce skill coverage, a test adequacy metric that treats the skill artifact as the object under test. Our approach extracts observable skill behavior constraints from skill documents and measures whether an agent trajectory provides sufficient evidence to exercise and evaluate each constraint. Skill coverage uses a binary cover/not-cover judgment: it reports whether a documented behavior has been exercised with sufficient observable evidence, without assigning an additional outcome label to the behavior. Applying skill coverage to SkillsBench reveals that existing benchmark executions cover only 39.90–43.98% of skill behavior constraints, suggesting that current benchmark tasks leave large portions of documented skill guidance untested. These findings show that successful task completion does not imply adequate testing of the skill artifact, highlighting skill coverage as a measure of how thoroughly agent skills are tested.

### 中文翻译
Agent 技能将可复用的程序性知识编码起来，指导 LLM agent 跨任务与执行场景行事。现有评估主要通过**任务级结果**来评估技能，但单靠任务成功并不能揭示技能里哪些部分被实际执行、哪些仍未测试。作者提出 **skill coverage（技能覆盖率）**，一个**测试充分性（test adequacy）度量**，把技能工件本身当作被测对象。方法从技能文档提取可观察的**技能行为约束（SBC）**，衡量 agent 轨迹是否提供了足够证据来执行并评估每个约束。它用**二元 cover/not-cover 判定**：报告某文档化行为是否被足够可观察的证据执行过，而不给该行为再贴一个结果标签。应用到 SkillsBench 揭示：现有基准执行只覆盖了 **39.90–43.98%** 的技能行为约束，说明当前基准任务让大量文档化的技能指导未经测试。结论是"任务成功完成 ≠ 技能工件被充分测试"，突出 skill coverage 是衡量技能被测试得多彻底的一种手段。

## 1. 解决什么问题？

### 背景
Agent 技能把程序性知识打包成结构化工件，推理时注入 LLM agent。随着技能生态出现、技能被跨 agent/任务共享复用，技能作为可复用工件的重要性上升。现有基准（如 SkillsBench）证明技能能提升下游任务效用——但它们给的是**任务级信号**：某个技能是否帮 agent 完成了某个特定任务。

### 问题是什么
任务成功**不揭示**技能里哪些指令、期望、动作模式在执行中真正被用到。技能本是**跨任务、跨模型、跨执行场景复用**的，要判断一个技能是否被充分测试，需要知道"技能里哪些部分被执行过、哪些期望行为在某个模型-任务设定下仍未被观察到"。这个证据能支撑用户决策：是否把这个技能复用到新任务、如何适配、哪里该改进。

关键要害：**现有基准只测"任务成败"，没有"技能工件的测试充分性"这一分母**。一个 agent 可能完成任务却只执行了技能文档化行为的一小部分——任务成功与技能充分测试是两码事。

## 2. 用了什么方法？

### 核心思想
把技能评估接上软件测试的两个经典概念：**需求规范化（EARS 受控自然语言）** + **oracle 感知覆盖**。先把自然语言技能文档规范化成有限、可审计的**技能行为约束（SBC）**集合当分母；再定义"约束被轨迹覆盖"需要**可观察证据**能判定该行为——不是技能被加载进上下文就算覆盖。一句话：**用"行为约束的覆盖率"回答"技能被测得多彻底"，而不是只看任务成败。**

### 方法架构
论文框架图（Figure 1）：

![[2606.20659_x1.png|800]]

> 图1：SBC 覆盖率与任务成功率随 agent-模型配置的分布。每行按平均任务成功率排序，上条是平均任务成功率、下条是平均二元覆盖率，须线显示三条轨迹的范围。

方法分两阶段：

```mermaid
graph LR
    A[技能文档] -->|LLM 候选提取<br/>EARS 规范化| B[候选 SBC 集<br/>over-inclusive]
    B -->|人类审计/修复<br/>来源接地/可观察/原子| C[审计 SBC 分母 Cs]
    C --> D[约束-轨迹对 (c,τ)]
    D -->|applicable 检查| E[场景实例化?]
    D -->|evidence 检查| F[可判定证据?]
    E --> G[二元 cov = applicable × evidence]
    F --> G
    G --> H[Suite 级 SBC 覆盖率]
```

### 关键创新
1. **技能行为约束（SBC）作为测试分母（核心洞见）** — 把自然语言技能文档投影成"可测试的"有限约束集，每个约束是 EARS 风格条件-动作规则：`When <applicability condition>, the agent shall <observable behavior/artifact property>`。保留条件：(1) 来源接地（有具体 source span）、(2) 约束承载（施加义务/禁令/用法/流程/交付属性）、(3) 可观察（能从工具调用/生成代码/命令/日志/产物状态/文件 diff 判定）、(4) 原子（一个可独立判定的义务）。背景散文、元数据、动机被排除——不是把整篇技能当分母。
2. **oracle 感知的二元覆盖判定** — `cov(c,τ) = applicable(c,τ) · evidence(c,τ)`。applicable 检查轨迹是否实例化约束适用条件；evidence 检查轨迹是否有可判定证据（文件 diff、命令输出、生成产物、引用的最终答案）。**技能被加载进 context 不算覆盖**；只有"实例化条件 + 暴露可判定证据"才算。覆盖不要求 agent 满足约束——覆盖只报告"是否创造了可判定该行为的机会"。
3. **LLM-as-judge 的"先验证再规模化"协议** — 用 DeepSeek V4 Flash 当覆盖判官，但先对 350 个抽样约束-轨迹对与人类标注比对齐（93.71% 一致，Cohen's κ=0.874），冻结提示/证据格式/二元标签空间后才全语料应用。不是拿未校准的 LLM 观点当评分来源。
4. **任务 результат 条件化的覆盖分析** — 区分成功任务执行的覆盖 vs 失败任务执行的覆盖，揭示"成功≠充分测试"的量化证据。

## 3. 实验怎么设计的？

### 数据集
- **SkillsBench**：78 个 source task，技能给类任务提供可复用程序性指导（最适合测"任务成功与技能充分性可分"）。
- 7 个 agent-模型配置：Gemini CLI(Gemini 3 Flash/3 Pro)、Codex(GPT-5.2)、Claude Code(Opus 4.6/4.5/Sonnet 4.5/Haiku 4.5)，各跑 78 源任务 × 3 轨迹。

### 基线方法
无传统基线（本论文是度量/诊断性质）。对比对象是"任务成功率 vs SBC 覆盖率"两条信号本身。

### 评估指标
- 判官验证：精确一致率、Cohen's κ、cover/not-cover 一致率。
- 基准覆盖：78 源任务关联技能 SBC 分母中被判"覆盖"的比例。
- 覆盖判官：DeepSeek V4 Flash（先验证后规模化）。

### 主要结果
**判官验证**：350 抽样对，与人类标注 93.71% 一致，Cohen's κ=0.874。

**SkillsBench 覆盖率（Figure 1）**：
| 配置 | 平均任务成功率 | 平均 SBC 覆盖率 |
|------|------|------|
| Gemini CLI + Gemini 3 Flash | 55.98%（最高） | 43.98%（最高） |
| Codex + GPT-5.2 / Claude + Opus 4.5/4.6 / Gemini 3 Pro | 47.01–49.57% | 39.90–43.70% |
| Claude Code + Haiku 4.5 | 29.49%（最低） | 41.51% |

- **全部 7 配置平均覆盖率都 < 44%**：56.02–60.10% 的文档化技能行为分母未被测试或不可判定。
- 技能级：162 技能里只有 8–22 个达到 90–100% 覆盖桶，41–52 个困在 0–30% 桶。
- **任务成功条件化**：成功执行覆盖更多（52.86–61.04%），但失败执行仍覆盖 44.82–50.62%，差距 2.25–13.50 点（均值 8.96）。**成功≠充分测试**。

## 4. 消融实验与结论

### 消融设计
无传统消融。核心是"测量验证"（judge vs 人类）与"任务成功条件化"两大诊断拆解。

### 关键结论
1. **任务结果是有用的任务级信号，但不是技能充分性的替代**：成功执行覆盖更多（差距均值 8.96 点），但成功执行仍只覆盖 52.86–61.04% 分母——验证器结果与技能行为执行相关，却无法识别哪些行为被用到、哪些未测。
2. **未覆盖 ≠ 违反**：未覆盖的约束不一定是 agent 做错，而是基准执行没实例化场景、或没暴露可判定证据。skill coverage 是"充分性信号"不是"任务结果替代"。
3. **未覆盖分母可行动**：未覆盖的 SBC 指明"基准缺什么任务实例化该场景 / 缺什么 trace 捕获与 oracle 断言"。基准设计者可针对未覆盖约束补新任务、更强 trace、oracle 断言。
4. **LLM 判官需先验证再规模化**：93.71% 一致 + κ=0.874 才冻结协议，否则未校准的 LLM 观点不可信。

## 5. 借鉴价值

### 对该领域的贡献
把技能评估引入**软件测试的"测试充分性"视角**：首次把技能工件本身当被测对象，用"行为约束覆盖率"补足任务级基准的盲区。对用户研究的 skill 生命周期，这是**技能评估侧**的强代表——回答了"技能建起来后，怎么知道它被测试得够不够"，与 skill 形成/检索/演化构成"建、用、测"闭环。

### 横向对比
- 相比 **CapTraceBench / SkillEvolBench**（trace→skill 诊断/反证）：Skill Coverage 是**技能工件本身的测试充分性**，不是 agent 行为诊断。
- 相比 **SkillCenter / Anything2Skill**（建库/质量门控）：SkillCenter 的 SkillGate 在**生成前**判来源质量，Skill Coverage 在**执行后**判技能被测试得多彻底——一前一后互补。
- 相比 **SkillsBench**（技能任务效用基准）：Skill Coverage 是对 SkillsBench 本身的**补充诊断**——任务分高不代表技能被充分测试。

### 局限性
- EARS 规范化依赖 LLM 候选提取 + 人类审计，审计成本高、可扩展性存疑。
- 覆盖判官用单一 LLM（DeepSeek V4 Flash），虽验证过但仍是自动判断。
- 覆盖二元判定不区分"满足"与"违反"（都算覆盖），信息粒度有限。
- SkillsBench 初步诊断，非对基准/agent 的完整可靠性声明。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — experience→skill 诊断基准
- [[RedAct_Selective_Redaction_Defends_Agent_Skills_Against_Knowledge_Stealing|RedAct]] — 含 CapTraceBench（trace 基准）
- [[SkillCenter_A_Large-Scale_Source-Grounded_Skill_Library_for_Autonomous_AI_Agents|SkillCenter]] — 大规模技能库质量门控
- [[Learning_Globally_Reusable_Skills_for_Coding_Agents|GSE]] — 技能库演化/维护

### 对比分析
| 对比维度 | 本文 (Skill Coverage) | SkillEvolBench | RedAct-CapTraceBench | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 技能工件的测试充分性 | experience→skill 有损抽象瓶颈 | 技能泄露/行为水印 | **Skill Coverage 是"技能被测得多彻底"** |
| 方法范式 | SBC 分母 + 二元覆盖 | 冻结部署严格判据 | 脱敏+水印 | 测试充分性 vs 诊断 vs 安全 |
| 信号 | 覆盖率（若干约束） | 原始轨迹 vs 蒸馏技能 | 泄露率 | 补足任务级信号盲区 |
| 结论一致性 | 任务成功≠充分测试 | 有损抽象瓶颈 | 脱敏压下泄露 | **三者互补：质量/瓶颈/安全/充分性** |

### 位置定位
- **本文在领域中的位置**：技能**评估侧**的度量/诊断贡献（测试充分性路线）。
- **演进关系**：技能形成（W2S/SkillDisCo）→ 建库（SkillCenter）→ 检索组合（SkillTrace）→ 演化（GSE）→ **评估充分性（Skill Coverage）**，构成"建、用、演化、测"的完整闭环。
- **后续研究方向**：① 把 SBC 分母与 GSE 的重放验证结合——用覆盖率指导"哪些技能该重放"；② 与 SkillZip 结合，用覆盖率判断压缩后哪些约束仍可判定；③ 把 SBC 作为技能库质量分（SkillCenter 的 SkillGate）的补充信号。

## 我的评价

**8.0/10** — 把软件测试的"充分性"概念首次搬进技能评估，给出"行为约束分母 + 二元覆盖"的可审计框架，且用"先验证再规模化"的 LLM 判官协议保证了可信度。SkillsBench 上"全部配置覆盖 <44%"的诊断很有冲击力——任务分高≠技能被测够。局限是依赖人类审计提取 SBC、单判官、二元不区分满足/违反。

## 相关论文
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — experience→skill 诊断，同属"技能评估侧"
- [[SkillCenter_A_Large-Scale_Source-Grounded_Skill_Library_for_Autonomous_AI_Agents|SkillCenter]] — 质量门控，与覆盖率互补
- [[RedAct_Selective_Redaction_Defends_Agent_Skills_Against_Knowledge_Stealing|RedAct]] — 含 CapTraceBench，技能评估另一维度
- [[Learning_Globally_Reusable_Skills_for_Coding_Agents|GSE]] — 技能演化/重放验证，与覆盖率可结合

## 外部资源
- [论文链接](https://arxiv.org/abs/2606.20659)
- [PDF](https://arxiv.org/pdf/2606.20659)
- [项目页](https://shuaijiumei.github.io/skillcoverage/)