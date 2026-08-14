---
date: "2026-08-07"
paper_id: "arXiv:2606.08671"
title: "SkillHone: A Harness for Continual Agent Skill Evolution Through Persistent Decision History"
authors: "Zhiwei Li, Yong Hu"
institution: "腾讯微信 AI（WeChat AI, Tencent Inc.）"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-evolution
  - skill-maintenance
  - decision-history
  - harness
  - role-separated
  - deep-research
  - 技能自进化
  - 技能维护
quality_score: "8.0/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# SkillHone: A Harness for Continual Agent Skill Evolution Through Persistent Decision History

## 基础信息
- **论文ID**：arXiv:2606.08671
- **作者**：Zhiwei Li, Yong Hu
- **机构**：腾讯微信 AI（WeChat AI, Tencent Inc.）
- **发布时间**：2026-06-08
- **会议/期刊**：arXiv (cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2606.08671)

## 摘要

### 英文摘要
Agent skills extend language-model agents with task-specific procedures, scripts, and references, but the tasks and environments they target continually change. Existing methods improve skills in bounded runs and retain only the final artifact, discarding the decision history that later agents need to interpret prior revisions, evaluations, and rejected alternatives. We introduce SkillHone, a harness for continual agent skill evolution grounded in persistent decision history. SkillHone pairs skill revisions with evaluation-side evidence that supplies practice feedback, recording structured histories of diagnoses, revisions, evidence, and outcomes. Role-separated subagents run candidate skills on practice probes with redacted reporting and propose revisions informed by prior decisions, enabling cross-session refinement without rediscovering past rationale. We evaluate SkillHone on deep-research benchmarks in a raw open-web setting, where agents are not given an integrated search stack and must organize retrieval through portable skills. We compare against a deep-research agent backed by commercial retrieval services. With Qwen3.6-35B-A3B as the evaluation-time backbone, the resulting skills outperform the deep-research agent by 15.8 points on GAIA and 3.2 points on WebWalkerQA-EN, while also exceeding prior skill-evolution methods.

### 中文翻译
Agent skills 用任务特定程序/脚本/引用扩展语言模型 agent，但它们针对的任务与环境**持续变化**。现有方法在**有界运行**里改进技能、只保留最终工件，丢弃了后续 agent 理解先前修订/评估/被拒备选方案所需的**决策历史**。作者提出 **SkillHone**，一个基于**持久决策历史**的持续 agent 技能进化 harness。SkillHone 把技能修订与提供练习反馈的评估侧证据配对，记录诊断/修订/证据/结果的**结构化历史**。**角色分离的子 agent** 在带脱敏报告的练习探针上跑候选技能、并据先前决策提出修订，实现跨会话精化而不重新发现过去的理由。作者在 **raw open-web 设置**的深度研究基准上评估 SkillHone——agent 没有集成检索栈、必须通过可移植技能组织检索。他们与用商业检索服务的深度研究 agent 对比。以 Qwen3.6-35B-A3B 为评估时骨干，产生的技能在 GAIA 上超深度研究 agent 15.8 点、WebWalkerQA-EN 超 3.2 点，同时也超此前技能进化方法。

## 1. 解决什么问题？

### 背景
技能已成为扩展 LLM agent 的核心机制：技能是命名、可加载的任务特定程序/脚本/引用/输出约定包，agent 可为某类工作调用。在 Claude Code、Codex、Hermes 等部署系统里，技能是主要特化单元。但**有用技能不是静态工件**：API 会变、任务分布会漂移、新失败模式出现，所以技能本身与诊断其失败所用证据都必须可维护。核心方法论问题：**后续 agent 如何跨许多开发会话持续改进一个技能、而不丢失早期改动背后的理由？**

### 问题是什么
现有技能改进方法分两条代表路线，但都把改进当**有界运行**、主输出是更好的工件：
1. **合成式构造**（Skill-Creator）：把任务描述/示例/文档转成可加载技能，把产物交给后续会话。
2. **GEPA 式反思优化**（Hermes-SE）：跑迭代变异/评估/选择。

这种**工件中心**视角丢失了持续维护所需的**决策上下文**。后续 agent 可能继承最新技能，但没有结构化历史说明：哪个诊断促使了某次修订、哪些备选被拒、看到了什么评估证据、为何接受某结果。对支持改进的评估证据同样如此：当后续 agent 依赖探针/验证器/轨迹/脱敏报告时，也需知道证据反映哪个失败模式、如何塑造先前决策。只看最新技能快照的优化可能**重复旧修复、撤销有用改动、或继续优化一个理由已丢失的反馈**。

核心问题：**技能改进能否从"产物中心的有界运行"推进到"基于持久决策历史的持续维护"——让后续 agent 跨会话继承的不仅是当前技能，还有塑造它的决策记录？**

## 2. 用了什么方法？

### 核心思想
SkillHone 把技能视为**随决策历史持续进化的包**而非一次性工件：每次开发形成决策记录 `h_t=(q_t,r_t,e_t,o_t)`（诊断/候选修订/脱敏证据/结果），跨会话累积成持久历史 `H_t`。用**角色分离、按需派发的子 agent**（优化侧提修订、评估侧跑候选并只回脱敏证据）生成这些记录，防止练习反馈变成直接记忆目标。一句话：**技能该继承的不只是"现在长什么样"，还有"为什么长成这样"。**

### 方法架构
论文框架图（Figure 1, Figure 2）：

![[2606.08671_x1.png|800]]

> 图1：SkillHone 动机示例。没有持久决策历史，后续技能优化会重复旧修复或在环境变化时回归。SkillHone 把诊断、修订、评估证据、结果连成持续进化环。

![[2606.08671_x2.png|800]]

> 图2：SkillHone 架构。每个开发步，agent 运行时按需动态派发带角色边界的优化/评估子 agent。优化派发维护技能仓库、提出诊断引导的修订；评估派发在练习探针上跑候选技能、导出脱敏问题报告，不暴露探针目标/验证器/轨迹。路由的证据、仓库操作、记录的结果形成持久决策历史，供后续 agent 持续进化复用。

算法流程（Algorithm 1）：

```mermaid
graph LR
    A[初始技能 S0 + 技能仓库 + 评估仓库] --> B[Eval 派发<br/>在评估仓库跑 A(·;St) 导出脱敏报告 Ẽt]
    B --> C[Opt 派发<br/>检索历史 Ht 提出诊断 qt 与修订 rt]
    C --> D[Eval 派发<br/>对 rt 返回脱敏证据 et]
    D --> E[Decide ot ∈ accept/revise/reject/defer]
    E -->|接受则 Apply| F[St+1]
    E --> G[Ht+1 = Ht ∪ (qt,rt,et,ot)]
    G -->|下一轮| B
```

### 关键创新
1. **持久决策历史（核心洞见）** — 每个开发步记 `h_t=(q_t,r_t,e_t,o_t)`，跨会话累积成 `H_t`。**决策记录比版本 diff 更丰富**：diff 只显示文件怎么变，决策记录把改动连到它要解决的问题、评估用的证据、最终决定。环境变化时，后续子 agent 查 `H_t` 判断"失败是否新、类似修复是否试过、为何拒某备选"——避免重复诊断。这是"为进化过程本身做持久记忆"。
2. **角色分离的按需派发（核心洞见）** — 用**权限有界、按需创建**的子 agent 而非固定多 agent 系统：优化侧（Proposer/Explorer/Developer/Reviewer/Decider）可写技能仓库但不能访问未脱敏的探针目标/验证器/轨迹；评估侧（Executor/Diagnoser/Reporter/Auditor）可看探针/轨迹但**不能写技能仓库**。运行时派发器只路由消息、不直接编辑仓库。让"优化/评估分离"是**结构性**而非 prompt 强加的，且可移植到 Claude Code/Codex/Hermes 等技能运行时。
3. **脱敏练习反馈** — 评估侧只向优化侧回脱敏报告 `Ẽ_t=Redact({x_k,y_k,φ_k,π_k,m_k})`（总结失败模式/聚合结果/诊断假设，不暴露目标/验证器/轨迹）。**防止练习反馈成为直接记忆目标**——优化侧无法靠记住答案作弊。
4. **跨会话持续进化** — 历史中的诊断可被重访、被拒的补丁可在新证据下修订、已失败的冗余编辑可避免。Figure 3 对比：SkillHone 从 30%→70% 且能通过**定向后续编辑**从两次回归的修订中恢复（保留有用改动、只改出错部分），Hermes-SE 只能整候选接受/拒绝。

## 3. 实验怎么设计的？

### 数据集
两个开放域深度研究基准：
- **GAIA**：多步信息检索 + 异构来源事实 grounding（L1/L2/L3 三级难度）。
- **WebWalkerQA-EN**：英文，网页导航 + 信息抽取。
- 两种评估设置：**curated search**（深度研究 agent 用商业检索服务）vs **raw open-web**（无预集成搜索工具，只有通用 agent 运行时 + 公共网页 + 可移植技能包，须处理限流/失效端点/页面格式变化）。

### 基线方法
raw open-web 从共享 existing-skills 池出发（从 ClawHub/SkillHub 选社区搜索技能）：
- **Existing-Skills**：直接加载技能包，不优化。
- **Skill-Creator**：内置迭代技能优化。
- **Hermes-SE**：GEPA 式反思技能优化。
- **SkillHone**：完整 harness。
- **deep-research agent**（curated，商业检索）：对照。
- 分工：Claude Opus 4.6 做开发时控制器（诊断/修订），Qwen3.6-35B-A3B 做执行与评估骨干（开发时跑技能 + 产最终分数）。

### 评估指标
GAIA L1/L2/L3 + Avg 准确率；WebWalkerQA-EN Easy/Med/Hard + Avg。

### 主要结果
**主结果（Table 1）**：
| 系统 | GAIA L1 | L2 | L3 | Avg | WebW Easy | Med | Hard | Avg |
|------|------|------|------|------|------|------|------|------|
| deep-research agent (curated) | 61.9 | 47.0 | 26.3 | 48.8 | 58.5 | 62.3 | 67.1 | 63.2 |
| Existing-Skills | 64.3 | 33.3 | 21.1 | 41.7 | 51.2 | 48.5 | 52.6 | 50.2 |
| Skill-Creator | 64.3 | 37.9 | 21.1 | 44.1 | 36.6 | 36.9 | 40.8 | 38.1 |
| Hermes-SE | 73.8 | 40.9 | 31.6 | 50.4 | 53.7 | 51.5 | 55.3 | 53.0 |
| **SkillHone** | **76.2** | **66.7** | **31.6** | **64.6** | **53.7** | **69.2** | **68.4** | **66.4** |

- **无需预集成搜索工具仍反超商业检索**：GAIA 64.6% vs deep-research agent 48.8%（**+15.8 点**）、WebWalkerQA-EN 66.4 vs 63.2（**+3.2 点**）。增益在 harder splits 最明显——agent 更需决定怎么搜/提取证据/验证中间结论/从失败恢复，说明进化技能改进的是**问题求解过程**而非仅检索例程。
- **vs 技能开发基线**：vs Skill-Creator GAIA +20.5、WebW +28.3；vs Hermes-SE +14.2、+13.4。
- **直接暴露相关技能不够**：Existing-Skills 远低于 SkillHone——主增益来自"优化现有组件如何被组织使用"而非组件本身（何时广搜、何时跟源、何时验证、何时从失败路径恢复）。

## 4. 消融实验与结论

### 消融设计
SkillHone 用**优化轨迹对比**（Figure 3）：同一探针 split 上 SkillHone vs Hermes-SE 六次优化迭代，同种子技能出发。

### 关键结论
1. **持久决策历史支持定向回滚**：SkillHone 从 30%→70%，能从两次回归的修订中通过**定向后续编辑**恢复——下一迭代只改出错部分、保留有用编辑。Hermes-SE 只能整候选接受/拒绝（标量信号下）。
2. **结构分离防作弊**：优化侧只能看脱敏报告，无法访问未脱敏目标/验证器/轨迹，练习反馈不会变成直接记忆目标。
3. **跨会话继承的是"决策"而非"工件"**：后续 agent 查历史判断失败是否新、修复是否试过、为何拒备选，避免重新发现过去的理由。
4. **局限**：仅英文基准；当前**单技能孤立进化**，多技能互依共进化未解决。

## 5. 借鉴价值

### 对该领域的贡献
把技能改进从"产物中心的有界运行"推进到"**基于持久决策历史的持续维护**"：用 `(q,r,e,o)` 决策记录 + 角色分离的脱敏子 agent 派发 + 跨会话历史复用，让后续 agent 不丢理由地持续精化技能。对用户研究的 skill 生命周期，这是**技能演化/维护侧在"harness 层"的强代表**——直接回答了"技能改完之后，后面的人/agent 怎么知道为什么这么改、怎么接着改"，与 GSE/CODESKILL 共同构成"技能库怎么维护演化"的完整图景。

### 横向对比
- 相比 **Hermes-SE / GEPA**（反思式技能优化）：Hermes-SE 整候选接受/拒绝、只留最终工件；SkillHone 记录决策历史、支持定向回滚与跨会话复用。
- 相比 **SkillRL / Skill-R1**（RL 技能进化）：SkillHone 聚焦"开发会话间持续维护"而非 RL 训练内优化，用持久决策历史而非奖励信号。
- 相比 **WML**（技能修复类型化定位）：WML 归因"改哪个节点/机制"，SkillHone 记"为什么改、怎么被评估、结果如何"——一个定位编辑目标、一个记录进化上下文。
- 相比 **ComfyClaw / CODESKILL**（技能库进化循环）：SkillHone 特有"决策历史持久化 + 优化/评估角色结构分离"，且面向**深度研究/信息检索**这一新领域。

### 局限性
- 仅英文基准评估。
- **单技能孤立进化**，未处理多技能互依共进化。
- 依赖开发时控制器（Claude Opus）做诊断/修订，评估未覆盖更弱控制器。
- 深度研究场景（open-web 检索组织），更宽 agent 场景未验证。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[WML_Workflow-Localized_Mechanism_Learning_Attribution-Guided_Repair_and_Knowledge_Reuse|WML]] — 技能修复类型化定位
- [[CODESKILL_Learning_Self-Evolving_Skills_for_Coding_Agents|CODESKILL]] — 技能库可学习维护
- [[ComfyClaw_Self-Evolving_Skill_Harnesses_for_Image_Generation_Workflows|ComfyClaw]] — 技能自进化 harness（图像工作流）
- [[Learning_Globally_Reusable_Skills_for_Coding_Agents|GSE]] — 技能库全局演化

### 对比分析
| 对比维度 | 本文 (SkillHone) | WML | CODESKILL | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 持续维护的决策历史 | 技能修复类型化定位 | 技能管理可学习化 | **SkillHone 记"为什么改"而非"改哪/怎么管"** |
| 方法范式 | 决策记录+角色分离子agent+脱敏反馈 | Node-Mechanism 归因+WGSO | 管理策略+GRPO+混合奖励 | harness 历史 vs 归因路由 vs RL 管理 |
| 编辑目标 | 跨会话技能包 | L2/L3 类型化地址 | 库 add/merge/drop | SkillHone 是"会话级"而非"编辑级" |
| 信号 | 脱敏练习反馈+决策历史 | 归因证据+同批门控 | rubric+执行+对齐 | 脱敏反馈 vs 归因 vs 可验证执行 |
| 领域 | 深度研究（open-web） | 电子表格 | 编码 agent | 信息检索 vs 表格 vs 编码 |

### 位置定位
- **本文在领域中的位置**：技能**演化/维护侧**的"harness 层持续进化"代表（记录决策历史而非只留工件）。
- **演进关系**：技能形成（trace→skill）→ 优化修复（SkillOpt/SkillGrad/WML）→ 建库检索（SkillCenter/SkillTrace）→ **演化维护（GSE 全局一致 / CODESKILL 可学习管理 / SkillHone 决策历史）**。SkillHone 补上"技能改完之后，后续 agent 怎么在没有理由的情况下继续改"这一持久化环节。
- **后续研究方向**：① 把 SkillHone 的持久决策历史与 CODESKILL 的可学习维护策略结合，让"何时该改/改什么"也进化；② 与 WML 的 L2/L3 类型化定位结合，历史记录里带上精确编辑地址；③ 把单技能扩展到多技能互依共进化（作者自指局限）。

## 我的评价

**8.0/10** — 以"持久决策历史 + 角色分离脱敏子 agent + 跨会话复用"把技能改进从"产物中心的有界运行"推进到"持续维护"，raw open-web 下不用预集成搜索工具反超商业检索深度研究 agent（GAIA +15.8），且通过定向回滚从回归中恢复（vs Hermes-SE 整候选接受）。局限是仅英文、单技能孤立进化。

## 相关论文
- [[WML_Workflow-Localized_Mechanism_Learning_Attribution-Guided_Repair_and_Knowledge_Reuse|WML]] — 技能修复，编辑定位机制对照
- [[CODESKILL_Learning_Self-Evolving_Skills_for_Coding_Agents|CODESKILL]] — 技能库可学习维护，维护侧互补
- [[ComfyClaw_Self-Evolving_Skill_Harnesses_for_Image_Generation_Workflows|ComfyClaw]] — 技能自进化 harness，harness 层对照
- [[Learning_Globally_Reusable_Skills_for_Coding_Agents|GSE]] — 技能库全局演化，演化侧互补

## 外部资源
- [论文链接](https://arxiv.org/abs/2606.08671)