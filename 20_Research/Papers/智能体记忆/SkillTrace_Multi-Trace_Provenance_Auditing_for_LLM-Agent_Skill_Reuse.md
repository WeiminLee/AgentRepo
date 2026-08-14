---
date: "2026-08-08"
paper_id: "arXiv:2608.05204"
title: "SkillTrace: Multi-Trace Provenance Auditing for LLM-Agent Skill Reuse"
authors: "Jialuo Chen, Minghe Wang, Lingqi Jiang, Jianan Ma, Xinhao Deng, Xiaohu Du, Ruixiao Lin, Yunhao Feng, Linkang Du, Jingyi Wang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - Skill-Governance
  - Skill-Auditing
  - Provenance
  - Skill-Reuse-Detection
  - Skill-Operational-Graph
  - Trace-Attribution
  - Marketplace-Governance
quality_score: "8.4/10"
created: "2026-08-08"
updated: "2026-08-08"
status: analyzed
---

# SkillTrace: Multi-Trace Provenance Auditing for LLM-Agent Skill Reuse

## 基础信息
- **论文ID**：arXiv:2608.05204
- **作者**：Jialuo Chen, Minghe Wang, Lingqi Jiang, Jianan Ma, Xinhao Deng, Xiaohu Du, Ruixiao Lin, Yunhao Feng, Linkang Du, Jingyi Wang
- **机构**：Ant Group（蚂蚁）、浙江大学 Zhejiang University 等
- **发布时间**：2026-08（arXiv 新投稿）
- **会议/期刊**：arXiv 投稿（IEEE 双栏模板）
- **链接**：[arXiv](https://arxiv.org/abs/2608.05204) | [PDF](https://arxiv.org/pdf/2608.05204)

## 摘要

### 英文摘要
LLM-agent ecosystems are rapidly growing around reusable skills: mixed-modality packages of metadata, natural-language instructions, code, tools, references, and operational workflows. As skills become marketplace artifacts, auditing their reuse is no longer the same problem as ordinary code clone detection. Existing detectors target single-modality source code or whole-package similarity, yet skill reuse evidence is distributed across authored text, implementation fragments, and operational structure. As a result, they can miss reuse that preserves only one part of a skill. We present SkillTrace, a multi-trace provenance auditing framework for LLM-agent skill reuse. SkillTrace extracts three provenance traces: Expression, Implementation, and Operational. It represents the Operational Trace as a Skill Operational Graph (SOG) that captures activation, procedure, and resource-flow structure. An LLM assists only the Operational-trace extraction, once at ingestion; at audit time SkillTrace compares cached traces deterministically, calibrates each trace against same-function strict negatives, and reports which trace supports a reuse decision. On SkillReuseBench, with 820 transformed reuse positives over 100 marketplace anchors and 751 negative controls, SkillTrace achieves AUROC 0.938 and F1 0.898. A 36,446-skill wild audit further shows that trace-attributed evidence surfaces actionable reuse review queues beyond repository-level baselines.

### 中文翻译
LLM 智能体生态正围绕可复用技能（skill）快速生长：这些是混合模态的包，包含元数据、自然语言指令、代码、工具、参考文件和操作工作流。当技能成为**市场制品（marketplace artifact）**后，审计其复用不再是普通代码克隆检测能解决的问题。现有检测器只针对单模态源码或全包相似度，但技能复用证据分散在**作者文本、实现片段、操作结构**三处，因此它们会漏掉只保留技能某一部分的复用。我们提出 SkillTrace，一个面向 LLM 智能体技能复用的**多轨迹溯源审计框架**。SkillTrace 抽取三条溯源轨迹：表达轨迹（Expression）、实现轨迹（Implementation）、操作轨迹（Operational）。它把操作轨迹表示为**技能操作图（SOG）**，捕获激活（activation）、流程（procedure）与资源流（resource-flow）结构。LLM 只在摄入时辅助一次操作轨迹抽取；审计时 SkillTrace 用**确定性**方式比较缓存轨迹，对每条轨迹用同功能严格负样本校准，并报告**是哪条轨迹支撑了复用判定**。在 SkillReuseBench 上（100 个市场锚点上的 820 个变换复用正样本 + 751 个负对照），SkillTrace 达到 AUROC 0.938、F1 0.898。一次 36,446 技能的野外审计进一步表明：轨迹归因证据能浮现出**超越仓库级基线的可操作复用审查队列**。

## 1. 解决什么问题？

### 背景
当技能（skill）变成市场里可上架、可转卖、可跨平台搬运的制品时，出现了一个传统软件从未充分应对的场景：**怎么判断一个技能是从另一个技能"偷"来的**？技能不是一段代码，也不是一份文档，而是元数据 + 指令 + 代码 + 工具 + 参考文件 + 工作流的**混合模态包**。作者在技能市场里投入研发，竞争者却可以通过"改个名字重新上架""换种宿主格式移植""把最贵的实现片段抠出来塞进新技能""用 LLM 对着原文整体重写"等方式低成本抄袭。

### 问题是什么
1. **复用证据是分布式的**：一个衍生技能可能只保留了原技能的**措辞**（文档/示例）、**可执行实现**（代码/API/脚本）、或**操作设计**（怎么被激活、按什么流程跑、流经哪些工具）中的一部分。只保留其中一块，传统"整包相似度"检测就抓不到。
2. **现有检测器是"整包"或"单模态"的**：代码克隆检测只看代码，全仓 flatten 相似度（RepoClone）只算一个分数，两者都会漏掉"只保留一种证据"的局部复用；而把相似度抽象到"任务意图"级别又会误伤大量同功能独立实现。
3. **审计场景需要"可解释"而非"一个分数"**：市场审查员需要知道**哪里**有证据、**哪条轨迹**存活了，而不是一个说不清的黑盒相似度。

**核心洞见**：技能复用检测应该回归**溯源（provenance）**本质——不是算一个相似度，而是问"候选技能保留了参考技能的哪条可观察轨迹"，并**逐条轨迹归因**地给出证据。

## 2. 用了什么方法？

### 核心思想
把技能复用审计建模为 **"轨迹保留"问题**：不把技能对折叠成一个整包相似度，而是抽取三条正交的溯源轨迹——**表达（怎么写的）、实现（怎么实现的）、操作（怎么被宿主运行的）**——分别比较、分别校准阈值，只要**任何一条**轨迹的归一化分数超过判定界就把这对技能送进人工审查队列，并报告是哪条轨迹触发的。

### 方法架构
整体分两阶段（见架构图）：

![SkillTrace overview](images/overview_page1.png)

**① 轨迹抽取（摄入时一次性）**：解析技能包，抽取三条轨迹并缓存：
- **Expression Trace**：作者文本选择（元数据、描述、when-to-use、指令、示例等自然语言底物），确定性 token 化 + 去停用词/模板块。
- **Implementation Trace**：可执行实现（内联代码、支持脚本、shell 命令、API 调用、配置 schema、CLI），采用语言无关的 token 表示（参考 CCFinder/SourcererCC），因为技能常混 Python/JS/shell/JSON/命令配方。
- **Operational Trace**：用 **Skill Operational Graph (SOG)** 表示"技能被宿主激活/装配/执行"的操作设计。**只有这条轨迹在摄入时用一次 LLM 抽取**（约束走闭词表 schema，禁止复制源包独特短语），之后缓存、贴版本号。

**② 复用检测（审计时确定性的）**：比较缓存的轨迹，逐条算相似度，用同功能严格负样本（N1）校准每条轨迹的阈值（取 95 分位 → 每条 5% 假阳性率），最终判定分取**归一化分数的最大值（MaxFusion）**：

$$\mathrm{SkillTrace}(R,C) = \max_{i \in \mathcal{A}(R,C)} \frac{s_i(R,C)}{\tau_i}$$

当 $\ge \beta$（默认 1.0）即进入审查队列。输出报告含触发轨迹、raw/校准分数、以及**逐轨迹证据指针**（匹配的文本特征 / 代码特征 / SOG 子图）。

**关键子结构：Skill Operational Graph (SOG)** — 技能级操作指纹（birthmark）：

$$G_O(S) = (B_S, A_S, P_S, R_S)$$

- $B_S$：归一化的**操作块**集合（一个操作块 = $\text{action}, \text{object\_role}, \text{tool\_role}, \text{inputs}, \text{outputs}$ 五元组，具体文件名/函数名/库名被归一化掉，因为容易改写；操作角色难以去掉）。
- $A_S$：**激活签名**（怎么被宿主进入）。
- $P_S$：**流程结构**（块间的顺序、依赖、分支、回退）。
- $R_S$：**资源流结构**（块与工具/资源/制品的依赖）。

三个视图是同一套块的投影，不是独立检测器。操作相似度是四个内部项的加权组合（权重固定 $(0.30, 0.10, 0.40, 0.20)$，流程权重最大、激活最小）：

$$s_O(R,C) = \lambda_B \mathrm{BlockSim} + \lambda_A \mathrm{ActSim} + \lambda_P \mathrm{ProcSim} + \lambda_R \mathrm{ResSim}$$

![SkillTrace SOG example](images/example_page1.png)

### 关键创新
1. **三条解耦的溯源轨迹 + 逐轨迹归因** — 不只是输出"相似/不相似"，而是报告**哪条轨迹**存活了（表达/实现/操作），审查员能直接看证据。这是与整包相似度（RepoClone）的本质区别。
2. **SOG（技能操作图）作为技能级操作指纹** — 把代码 bornmark 思路（控制流/数据依赖图）升级到 agent 技能行为层：即使措辞、文件布局、代码标识符全被改写，操作流程/工具角色/资源流仍可能保留、可被检测。
3. **MaxFusion 判定规则（校准后的 max 而非加权平均）** — 强证据只需集中在**一条**轨迹即可送审，不被其它被改写的轨迹稀释；阈值只用 N1 严格负样本校准，无正样本、无可调跨轨迹权重，判定透明。
4. **摄入时摊销 LLM、审计时零 token** — LLM 只在操作轨迹抽取时用一次（约 26 秒 / $0.01 每个技能），之后所有审计都是确定性缓存比较，可扩展到市场级规模。

## 3. 实验怎么设计的？

### 数据集
- **SkillReuseBench（受控基准）**：100 个高活跃市场锚点技能；820 个正样本覆盖三类复用动机 + 751 个负对照（N1 同功能严格负例 + N2 干净房）。
- **正样本三族**：R 重新打包（R1 元数据改写 / R2 结构重排）、P 移植改写（P1 跨模态移植 / P2 注册表分叉 / P3 完整 LLM 重写）、L 局部搬运（L1 实现搬运 / L2 代码重构 / L3 文档复用）。
- **野外语料**：36,446 个真实技能（SkillHub + ClawHub），无完整真值，做部署研究。

### 基线方法
- **RepoClone-Jaccard / RepoClone-ssdeep（仓库级整包相似度）**：把技能 flatten 成一个包，算 token Jaccard 或模糊哈希，来自工具克隆研究方向。
- **SkillTrace 单轨迹变体**：Expression only / Implementation only / Operational only。
- **线性融合**（等权平均三条归一化轨迹）。

### 评估指标
受控基准：AUROC、precision、recall、F1、分族检测率（阈值只在 N1 上校准）。野外：不报 AUROC，报生态发现、RepoClone 与 SkillTrace 的分歧、抽样人工校验。

### 主要结果

| 变体 | AUROC | Precision | Recall | F1 |
|------|-------|-----------|--------|-----|
| RepoClone-Max（基线） | 0.841 | 0.924 | 0.679 | 0.783 |
| Expression only | 0.866 | 0.939 | 0.750 | 0.834 |
| Implementation only | 0.744 | 0.935 | 0.647 | 0.765 |
| Operational only | 0.878 | 0.934 | 0.756 | 0.836 |
| 线性融合 | 0.909 | **0.973** | 0.744 | 0.843 |
| **SkillTrace-MaxFusion** | **0.938** | 0.914 | **0.883** | **0.898** |

**分族观察**：
- **R 类饱和**：近似逐字重打包对所有方法都容易（健全性检查）。
- **P 类（改写/移植）是仓库级相似度的失效区**：P3 完整 LLM 重写下 RepoClone-Jaccard 掉到 0.156、检测率仅 0.32，而 Operational 仍保持 0.681、检测率 0.73；MaxFusion 把 P3 检测率提到 0.78。这正是技能特有信号：即使措辞和代码被改写，功能改写在往保留技能工作所需的操作流程。
- **L 类（局部搬运）触发轨迹随保留选择旋转**：L1 实现搬运下 Expression 塌到 0.160，但 Implementation 升到 0.835、Operational 到 0.936；L3 文档复用时 Expression 成主导。L1–L3 上 MaxFusion 检测率 ≥ 0.96。

### RQ2 轨迹互补性
相关系数在部分搬运族内显著下降（E–I 在 L 族掉到 0.15；E–O、I–O 在 P 族掉到 0.28/0.36），说明轨迹不是同一个信号的冗余投影。判定层面：约 100 个 Expression-only、约 70 个 Operational-only 正例只靠单条轨迹触发（Operational-only 多为跨模态移植和完整 LLM 重写，正是仓库/措辞/代码都失效的场景）。

### RQ3 野外生态发现
- 50 个热门锚点中 49 个有至少一个 RepoClone 与 SkillTrace 共同标记的复用候选，共 357 个；复用高度集中（7 个锚点 >10 个，self-improvement 单独 41 个）。
- 全局审计精确打分 204,386 个去重候选对；共同标记 43,581 对（21.3%）；**SkillTrace 独有 3,030 对（1.5%）**（1,529 Expression-only、1,338 Implementation-only、163 双静态轨迹）——这些是保留可检查源码级证据、但整包重叠不足以主导仓库级队列的局部复用，正是本工作对生态的增量。
- 人工盲审 200 对（100 标记 + 100 低优先对照）：标记对确实含与触发轨迹一致的可检查复用证据；低优先对照多为独立或不清晰。

### RQ4 成本
摄入时 36,446 技能注册约 $360 + 263 单worker小时（50 并行 5.3 小时）；审计时每对 105ms、零 token，204,386 对约 6 单worker小时（16 并行 22 分钟）。

## 4. 消融实验与结论

### 消融设计
- **判定规则消融**：MaxFusion vs 单轨迹 vs 线性融合（表 3）。验证"max"设计是否优于加权平均。
- **轨迹互补性消融**：分族计算轨迹间 Pearson 相关 + 阈值后触发模式（哪些正例只靠单条轨迹 fire）。

### 关键结论
1. **线性融合偏保守**：precision 最高（0.973）但 recall 低（0.744），因为强轨迹被弱/被改写轨迹平均稀释。**MaxFusion 在 AUROC/recall/F1 上最优**（0.938/0.883/0.898），precision 仍高（0.914）——支持"局部溯源证据应足以送审"的取证设计。
2. **轨迹是互补取证路径而非冗余别名**：部分搬运与移植改写场景下轨迹相关性显著下降，说明它们各自捕捉不同的复用方式；MaxFusion 保留了线性平均会稀释的局部证据。
3. **校准是关键**：阈值只在 N1（同功能严格负样本）上取 95 分位校准，N1 在雷达图上贴近圆心，证明检测的不是"同功能相似"而是"超出独立重写的溯源保留"。

## 5. 借鉴价值

### 对该领域的贡献
把"代码克隆检测/仓库相似度"推进到 **agent 技能市场制品** 的**多轨迹溯源审计**：首次提出技能级操作指纹 SOG，用"哪条轨迹存活"替代"一个相似度分数"，并证明在受控基准与 36k 野外语料上都能比仓库级基线更好地浮现实操复用队列。

### 横向对比
- 与 **VaG（当自进化走火）** 的位置完全互补：VaG 守的是**技能准入**（skill admission，进技能池之前），SkillTrace 守的是**技能市场复用**（技能发布后的溯源/版权审计）。两者构成治理层"准入门控 + 溯源审计"的攻防完整谱系。
- 与 **SSO / SkillOpt**（技能可优化状态）无关但可串联：一旦溯源审计 + 准入门控保证技能质量，技能的优化/复用才有可信基础。
- 与 **SkillDisCo**（轨迹→程序技能蒸馏，抽取层）是不同层：SkillDisCo 是"从轨迹造技能"，SkillTrace 是"从技能反查溯源"。

### 局限性
- **干净房（cell N）本质不可检测**：如果攻方把参考技能所有可观察属性都改写，产物与独立重实现不可区分——作者明确把这一界划在范围外（这是取证审计的结构上限）。
- **操作轨迹抽取依赖一次 LLM**：摄入时的 LLM 抽取是流水线中唯一非确定性环节，尽管 schema 冻结并禁止复制独特短语。
- **阈值自动选择留作未来工作**：当前 $\tau$ 取 N1 95 分位，部署时需人工按审查预算松紧。
- Open-review：非法律侵权判定，只浮出证据供人类审查。

## 6. 与已有笔记的对比分析

> 深读时自动对比：治理层同领域已有笔记。

### 同领域已有笔记
- [[20_Research/Papers/自进化智能体/When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination|VaG：Pre-Commit Gating against Skill Contamination]]（治理层·准入门控）
- [[20_Research/Papers/智能体记忆/Self-Supervised_Skill_Optimization|SSO：Self-Supervised Skill Optimization]]（技能可优化状态）
- [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo：Distilling Agent Traces into Procedural Skills]]（抽取层）

### 对比分析

| 对比维度 | 本文 SkillTrace | 已有论文 VaG | 差异分析 |
|----------|----------------|-------------|----------|
| 核心问题 | 技能**发布后**的复用/溯源审计：C 是否衍生自 R | 技能**准入前**的污染门控：该技能该不该进池 | **互补**：一个守市场复用，一个守池内准入 |
| 方法范式 | 多轨迹（文本/代码/操作图）溯源 + MaxFusion 判定 | 三个异构评审器（结构/危害/语义）+ 边际增益子集选择 | 不同路径：SkillTrace 查"证据在哪"，VaG 查"该不该收" |
| 治理环节 | 事后（post-hoc）溯源证据浮出，供人工审查 | 事前（pre-commit）逐技能 + 组合去污染 | 时间点不同：VaG 在进上下文前，SkillTrace 在已发布后 |
| 结论一致性 | 若技能质量不可信，复用审计才有意义 | 污染不可逆，准入必须 pre-commit | **互相支撑**：VaG 保证进池质量，SkillTrace 保证市场可信 |

| 对比维度 | 本文 SkillTrace | 已有论文 SkillDisCo | 差异分析 |
|----------|----------------|--------------------|----------|
| 三层位置 | 治理层（审计已造出的技能） | 抽取层（从轨迹造技能） | 完整 trace→skill 流水线的两端 |
| 产物 | 溯源证据报告（哪条轨迹存活） | 可复用程序化技能 | 一个反查、一个正造 |

### 位置定位
- **本文在领域中的位置**：治理层的**审计新方向**开创者——把"技能治理"从"准入（VaG）"扩展到"发布后溯源（SkillTrace）"，与 [[memharness-paper]] 的记忆重建观同属"不可靠信息链"主题在技能侧的表现。
- **与已有论文的演进关系**：VaG（准入）→ SkillTrace（溯源）是一条治理层连续线；SkillTrace 的 SOG 可与 SkillDisCo 的轨迹结构互为镜像。
- **后续研究方向**：SkillTrace 的溯源轨迹可否复用于**技能质量评估**与**溯源感知的技能检索**（作者已在结论点出）；把 SOG 与 trace→skill 抽取层（SkillDisCo/HiSkill）的图结构统一，形成"抽取用图 + 审计用图"的共用中间表示。

## 我的评价

**8.4/10** — 把"代码克隆检测"干净利落地搬进"agent 技能市场"并给出技能级操作指纹（SOG）与逐轨迹归因，方法严谨、实验充分（受控基准 + 36k 野外 + 人工盲审），与 VaG 形成治理层攻防互补。局限在干净房本质不可检测与操作轨迹的 LLM 依赖。

## 相关论文
- [[20_Research/Papers/自进化智能体/When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination|VaG]] — 互补：准入 vs 溯源，治理层两翼
- [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — 抽取层镜像：一个造技能、一个查溯源
- [[20_Research/Papers/智能体记忆/Self-Supervised_Skill_Optimization|SSO]] — 相关：技能质量可信前提

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.05204)
- [PDF](https://arxiv.org/pdf/2608.05204)