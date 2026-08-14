---
date: "2026-08-08"
paper_id: "arXiv:2607.28048"
title: "SKILL-KD: Contrastive Skill Distillation for LLM Agents"
authors: "Qiming Shi, Yibo Dou, Jiawen Zhu, Yulong Tao, Linbo Jin, Zhaolu Kang, Yunfan Zhou, Di Weng"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - Skill-Distillation
  - Knowledge-Distillation
  - Contrastive-Learning
  - Teacher-Student
  - Drift-Aware
  - Skill-Consolidation
  - Adaptive-Search
quality_score: "8.0/10"
created: "2026-08-08"
updated: "2026-08-08"
status: analyzed
---

# SKILL-KD: Contrastive Skill Distillation for LLM Agents

## 基础信息
- **论文ID**：arXiv:2607.28048
- **作者**：Qiming Shi, Yibo Dou, Jiawen Zhu, Yulong Tao, Linbo Jin, Zhaolu Kang, Yunfan Zhou, Di Weng
- **机构**：浙江大学（CAD&CG 国家重点实验室、软件学院）、北京大学、阿里巴巴
- **发布时间**：2026-07-30
- **会议/期刊**：AAAI 2027 投稿
- **链接**：[arXiv](https://arxiv.org/abs/2607.28048) | [PDF](https://arxiv.org/pdf/2607.28048)

## 摘要

### 英文摘要
Skill-based prompting has become a practical mechanism for improving LLM agents, yet existing skill acquisition methods often treat skills as experience summaries, memory entries, or direct summaries of successful demonstrations. This creates a mismatch for weaker student agents: when a student fails because it lacks task knowledge or operational strategy, its failed trajectory may not contain enough evidence to infer the missing behavior, while the teacher trajectory may be too implicit to be internalized as reusable guidance. We propose SKILL-KD, a contrastive skill distillation framework that treats skills as an explicit distillation medium between agents of different capabilities. Given a student failure and the teacher trajectory on the same task, SKILL-KD distills their actionable discrepancy into a textual skill patch, evaluates the patch by re-running the student, and iteratively refines the patch when the student still fails. To prevent repeated local updates from causing skill drift, SKILL-KD further maintains trace-linked edit histories and performs Drift-Aware Skill Consolidation, deciding whether each patch should add a new rule, delete or modify an existing rule, or be skipped. Across five agent benchmarks and two student settings, SKILL-KD consistently improves frozen student agents over fixed-model adaptation baselines.

### 中文翻译
基于技能的提示已成为提升 LLM 智能体的实用机制，但现有技能获取方法常把技能当作经验摘要、记忆条目或成功示范的直接总结。这对较弱的「学生」智能体造成了错配：当学生因缺乏任务知识或操作策略而失败时，其失败轨迹可能没有足够证据来推断缺失的行为，而教师轨迹又过于隐式，难以被内化为可复用指导。SKILL-KD 提出一种**对比式技能蒸馏**框架，把技能视为不同能力智能体之间的显式蒸馏媒介。给定学生在同一任务上的失败和教师轨迹，SKILL-KD 把两者的可操作差异蒸馏为文本技能补丁，通过重跑学生来评估补丁，并在学生仍失败时迭代精炼。为了防止反复的局部更新导致技能漂移，SKILL-KD 还维护追踪轨迹的编辑历史，并执行漂移感知的技能整合（Drift-Aware Skill Consolidation），决定每个补丁是新增规则、删除/修改现有规则，还是跳过。在 5 个 agent 基准、2 种学生设定下，SKILL-KD 一致地提升了冻结学生智能体，优于固定模型适应基线。

## 1. 解决什么问题？

### 背景
LLM 智能体越来越多地通过多步推理、工具调用、环境反馈解决任务。成功不仅依赖参数知识，还依赖如何探索环境、调用工具、分解任务、验证中间结果的**程序性模式**。这些模式可跨相关任务复用，因此涌现出把成功轨迹、执行反馈、反思蒸馏成显式技能、之后检索复用的「基于技能」的智能体系统。

### 问题是什么
技能获取的核心困难不是「获得行为证据」，而是**把证据转化为目标智能体真正能用的程序性指导**：
1. **失败轨迹不够**：失败轨迹可能显示智能体做了错误动作，但不揭示「缺什么知识/策略本来能导向正确结果」。
2. **成功轨迹太隐式**：成功轨迹虽包含所需行为，但直接总结可能过于抽象、过于局部、或与目标智能体的实际策略错位，无法改变其未来行为。
3. **反复局部更新导致技能漂移**：技能本应是可跨任务复用的程序性产物，但更新信号来自情景证据（轨迹、反思、反馈），这种错配会让补丁过拟合窄场景、加冗余规则、覆盖旧技能编码的知识。

**核心洞见**：技能不应被视为经验摘要或记忆条目，而应被看作**不同能力智能体之间的蒸馏媒介**。关键是找出「学生该从行为证据里学什么」——与其从失败轨迹推导、或直接搬教师轨迹，不如**对比两条轨迹**找出行为差距，再把这个差距翻译成冻结学生能遵循的文本技能补丁。

## 2. 用了什么方法？

### 核心思想
把技能蒸馏定义为「教师-学生能力差距」的显式压缩。方法分两步：**对比式技能蒸馏**（用学生失败 + 教师轨迹的对比，迭代提炼并验证技能补丁）+ **漂移感知技能整合**（维护追踪轨迹的编辑历史，决定补丁增/删/改/跳过，保持技能库紧凑稳定）。

### 方法架构
![[Method.png|800]]

> 图1：SKILL-KD 概览。给定任务实例，学生与教师生成对比轨迹；整合智能体把教师-学生能力差距蒸馏成候选技能补丁；自适应重跑验证并精炼补丁；漂移感知整合更新追踪轨迹的技能库。

### 关键创新
1. **教师-学生行为对比作为学习信号** — 与现有「从智能体自身反馈」或「直接搬更强模型示范」不同，SKILL-KD 用**同任务教师-学生轨迹对比**作为主学习信号，把「可操作的差距」显式提取出来。
2. **自适应技能蒸馏（迭代文本空间搜索）** — 把蒸馏从一次性摘要变成迭代搜索：每个候选补丁用「重跑学生看行为变化」来验证，失败则基于「为什么上次抽象没弥合差距」精炼。它压缩的是「教师-学生差异」而非对任一轨迹的事后总结。
3. **漂移感知技能整合** — 维护完整编辑日志（op: add/modify/delete/skip + title/content/why/trace），通过 trace-link 工具检索历史轨迹，让整合智能体跨多轮调查相关编辑、识别跨实例模式、检测冲突，决定补丁归属，防止局部更新累积成漂移。
4. **对冻结学生零权重更新** — 蒸馏载体是追加到提示的技能工件而非参数更新，跨模型族通用（homogeneous 与 heterogeneous 都有效）。

### 数学公式（Markdown LaTeX）

**技能内部表示**（title/content 对智能体可见；why/trace 仅整合智能体可见）：
$$p = (\mathrm{title}, \mathrm{content}, \mathrm{why}, \mathrm{trace})$$

**学生对当前技能库的尝试**：
$$\tau_S^0 = S(x;\mathcal{K})$$

**教师同任务轨迹**：
$$\tau_T = T(x;\mathcal{K})$$

**初始补丁提议**（整合智能体 $C$ 结合库、历史、对比轨迹）：
$$p^1 = C\bigl(\mathcal{K},\,\mathcal{H},\,(\tau_S^0, r_S^0),\,(\tau_T, r_T)\bigr)$$

**自适应重跑**（应用补丁后重跑学生）：
$$\tau_S^1 = S\bigl(x;\,\mathrm{Apply}(p^1, \mathcal{K})\bigr)$$

**迭代精炼**（累积证据后提议修订补丁）：
$$p^{i+1} = C\bigl(\mathcal{K},\,\mathcal{H},\,(\tau_S^0, r_S^0),\,(\tau_T, r_T),\,\mathcal{E}^i\bigr)$$

**编辑历史条目**：
$$h_j = (\mathrm{op}_j,\, p_j), \quad \mathrm{op}_j \in \{\textit{add}, \textit{modify}, \textit{delete}, \textit{skip}\}$$

## 3. 实验怎么设计的？

### 数据集
- **5 个 agent 基准**：SearchQA（检索QA）、SpreadsheetBench（表格操作）、DocVQA（多模态文档QA）、LiveMath（数学推理）、ALFWorld（具身环境交互）
- **两种教师-学生设定**：
  - Group 1（**同族 homogeneous**）：学生 Qwen3.5-4B，教师 Qwen3.7-plus
  - Group 2（**跨族 heterogeneous**）：学生 Qwen3.6-35B-A3B，教师 ChatGPT-5.5
- 整合智能体用各组的教师模型；训练集构建技能库，验证集保留给需要验证/选择的基线，测试集按原生 hard-success 或 exact-match 评估

### 基线方法
同冻结学生、同 harness、同分割、同评分器：**No Skill**（无外部技能）、**EvoSkill**（迭代失败分析 + 结构化技能文件夹）、**Trace2Skill**（归纳式统一技能目录）、**SkillGen**（成功+失败轨迹归纳 + 干预式验证）、**SkillOpt**（把技能文档当可优化状态，基于评分回滚的有界编辑 + 验证改进接量）。

### 评估指标
各基准原生 hard-success 或 exact-match（%），Avg 为 5 基准宏平均。

### 主要结果

| 方法 | SearchQA | Spreadsheet | DocVQA | LiveMath | ALFWorld | Avg |
|------|----|----|----|----|----|----|
| **Group 1: 学生 Qwen3.5-4B, 教师 Qwen3.7-plus** |||||||
| No Skill | 68.1 | 9.3 | 86.9 | 22.4 | 30.6 | 43.5 |
| SkillOpt（最强基线） | 71.2 | 23.9 | 89.0 | 52.0 | 81.3 | 63.5 |
| **SKILL-KD** | **79.2** | **24.3** | **89.3** | **54.8** | **86.6** | **66.8** |
| **Group 2: 学生 Qwen3.6-35B-A3B, 教师 ChatGPT-5.5** |||||||
| No Skill | 72.7 | 38.2 | 87.6 | 31.2 | 59.7 | 57.9 |
| SkillOpt（最强基线） | 80.3 | 47.5 | 91.4 | 41.6 | 82.1 | 68.6 |
| **SKILL-KD** | **80.6** | **49.3** | **92.2** | **54.8** | **96.3** | **74.6** |

**关键发现**：
- **一致提升**：SKILL-KD 在两个学生模型上、5 个任务族全部超越最强基线 SkillOpt（Group1 +3.3、Group2 +6.0 avg）。
- **同族/跨族都有效**：蒸馏载体是自然语言技能工件而非 logits/隐藏表示，所以跨模型族（不同 tokenizer、预训练数据、行为特征）依然有效。
- **ALFWorld 泛化最强**：测试分割是未见环境（不用于技能构建），SKILL-KD 把 Qwen3.5-4B 从 30.6 提到 86.6（+56.0）、Qwen3.6-35B-A3B 从 59.7 到 96.3（+36.6）——说明技能库捕获的是可复用交互策略而非记忆训练轨迹。

## 4. 消融实验与结论

### 消融设计
**技能获取变体对比**（Group 1，验证自适应蒸馏的价值）：

| 变体 | Avg | Gain | 规则数 | 词数 |
|------|----|----|----|----|
| No Skill | 43.5 | +0.0 | 0 | 0 |
| Student-only | 60.1 | +16.6 | 96 | 6,821 |
| Teacher-only | 58.3 | +14.8 | 80 | 5,683 |
| Batch | 59.4 | +15.9 | 46 | 3,849 |
| Pairwise | 59.0 | +15.5 | 85 | 6,966 |
| **SKILL-KD** | **66.8** | **+23.4** | **38** | **3,010** |

**漂移感知整合消融**（w/o Consol 移除编辑历史与 trace-link）：

| 变体 | SearchQA | Spreadsheet | DocVQA | LiveMath | ALFWorld |
|------|----|----|----|----|----|
| No Skill | 68.1 | 9.3 | 86.9 | 22.4 | 30.6 |
| w/o Consol. | 79.2 | 14.6 | 87.4 | 27.4 | 85.1 |
| **w/ Consol.** | **79.2** | **24.3** | **89.3** | **54.8** | **86.6** |

### 关键结论
- **自适应验证是关键**：Teacher-only 最弱（+14.8）——访问更强轨迹本身不保证产生学生对齐的指导，缺了学生失败轨迹，规则可能描述「强大智能体做什么」却漏掉造成学生失败的偏见/操作习惯。Student-only 靠膨胀（96 规则/6821 词）达到 +16.6。SKILL-KD 用一半还少的规则（38）达到 +23.4——**自适应精炼测试「技能是否真的改变学生行为」，把对比转成策略对齐的指导，而非任一轨迹的事后总结**。
- **漂移感知整合不可缺**：去掉编辑历史/trace-link 后，SpreadsheetBench 从 24.3 掉到 14.6、LiveMath 从 54.8 掉到 27.4——**局部验证的补丁常与前期任务积累的知识重叠**，没有历史证据的直接编辑不稳定。
- **rich behavioral evidence 本身不够**：Pairwise/Batch 暴露更多证据，但都不解决「局部有效 vs 全局可复用」的张力。

## 5. 借鉴价值

### 对该领域的贡献
把「技能作为蒸馏媒介」这一新范式引入 LLM agent：用**教师-学生行为对比**替代「自身反馈」或「直接搬示范」作为学习信号，用**自适应重跑验证**保证补丁真正改变学生行为，用**追踪轨迹的编辑历史**做漂移感知整合。为冻结学生提供了一条无需权重更新、无需微调、无需推理时全轨迹重放的跨能力蒸馏路径。

### 横向对比
- 与 **Trace2Skill / SkillOpt**：它们从智能体自身轨迹/验证反馈演化技能；SKILL-KD 用教师-学生对比，且用自适应搜索而非一次性总结或固定步编辑。
- 与 **SkillRevise**：SkillRevise 用失败定位缺陷修订；SKILL-KD 更进一步，用「教师-学生对比」精确定位差距，并用编辑历史做全局整合。
- 与 **SSO**：SSO 用无监督 LLM judge 做比较，SKILL-KD 用教师轨迹做对比；两者都强调「反馈内容」但 SSO 无 GT、SKILL-KD 依赖教师轨迹（教师即变相监督）。
- 与 **VaG**：VaG 管「准入治理」，SKILL-KD 管「蒸馏生成 + 整合维护」，可组合——SKILL-KD 的整合可充当 VaG 门内的维护机制。

### 局限性
1. **依赖教师轨迹**：需要访问同任务的强教师轨迹，非零数据场景；教师也非完美时需靠对比仍能提取证据。
2. **整合智能体 = 教师模型**：整合/验证用教师做，成本较高且有教师偏置风险。
3. **自适应性成本**：每实例迭代重跑学生多次，清算成本高于一次性蒸馏。
4. **未做跨骨干的冻结池迁移**：与 VaG 不同，本文只在两个学生设定内测，没测技能库迁移到别的骨干（虽然 ALFWorld 的 unseen env 提供了部分泛化证据）。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]]（AgentSkill）— 从 agent 轨迹蒸馏可复用程序技能
- [[Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills|Trace2Skill]]（AgentSkill）— 轨迹局部经验蒸馏为可迁移技能
- [[SkillRevise_Improving_LLM-Authored_Agent_Skills_via_Trace-Conditioned_Skill_Revision|SkillRevise]]（智能体记忆）— 失败定位并修订技能
- [[When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination|When Self-Evolution Backfires (VaG)]]（自进化智能体）— 准入治理

### 对比分析

| 对比维度 | 本文 (SKILL-KD) | SkillDisCo / Trace2Skill | 差异分析 |
|----------|-----------|----------------|----------|
| 核心问题 | 教师-学生差距蒸馏 | 从 agent 自身轨迹蒸馏 | **发散**：本文引入教师-学生对比，解决「自身经验不足」的错配 |
| 方法范式 | 对比 + 自适应重跑 + 漂移感知整合 | 轨迹归纳/蒸馏 | **递进**：本文在蒸馏基础上加自适应验证与编辑历史 |
| 学习信号 | 教师-学生行为对比 | 自身轨迹/成功示范 | **不同信号源**：本文是显式跨能力蒸馏 |

| 对比维度 | 本文 (SKILL-KD) | SkillRevise | 差异分析 |
|----------|-----------|-------------|----------|
| 核心问题 | 蒸馏差距 + 防漂移整合 | 失败定位缺陷 + 修订 | **扩展**：本文用教师-学生对比定位差距，比单纯失败更精确 |
| 方法范式 | 对比 + 编辑历史 trace-link | trace-conditioned 修订 | **递进**：本文的整合机制可视为 SkillRevise 的全局化版本 |

| 对比维度 | 本文 (SKILL-KD) | When Self-Evolution Backfires (VaG) | 差异分析 |
|----------|-----------|----------------|----------|
| 核心问题 | 如何生成/维护技能 | 如何治理技能准入 | **互补**：一个管生成+整合，一个管准入门控 |
| 方法范式 | 蒸馏 + 集成 | 三评审器 + 边际增益选择 | **可组合**：SKILL-KD 的整合可置于 VaG 门内 |

### 位置定位
- **本文在领域中的位置**：技能自进化「生成」端的范式创新——首次用教师-学生对比做技能蒸馏，并补上「防漂移整合」这一维护维度。
- **与已有论文的演进关系**：蒸馏线从「自身轨迹」（SkillDisCo/Trace2Skill）→「失败修订」（SkillRevise）→「教师-学生对比」（本文 SKILL-KD）。维护线从「漂移治理」（VaG 的准入）延伸出「编辑历史整合」（本文）。
- **后续研究方向**：① 把 SKILL-KD 整合与 VaG 门控结合成完整生命周期；② 让整合智能体不是教师模型，降低偏置；③ 测冻结技能库跨骨干迁移。

## 我的评价

**8.0/10** — 「技能作为蒸馏媒介」+「教师-学生对比信号」+「漂移感知整合」的组合有明确创新，5 基准一致超 SkillOpt 且代码不会记训练轨迹（ALFWorld 泛化强）。局限在依赖教师轨迹、整合成本高、未测跨骨干迁移，但作为技能蒸馏新范式价值扎实。

## 相关论文
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — 前序：轨迹蒸馏，本文加教师-学生对比
- [[Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills|Trace2Skill]] — 前序：轨迹蒸馏，本文做对比式升级
- [[SkillRevise_Improving_LLM-Authored_Agent_Skills_via_Trace-Conditioned_Skill_Revision|SkillRevise]] — 关联：失败修订，本文做全局化整合
- [[When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination|When Self-Evolution Backfires (VaG)]] — 互补：准入治理

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.28048)
- [PDF](https://arxiv.org/pdf/2607.28048)