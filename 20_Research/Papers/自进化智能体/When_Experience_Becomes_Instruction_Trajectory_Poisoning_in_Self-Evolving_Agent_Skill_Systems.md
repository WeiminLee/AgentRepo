---
date: "2026-08-08"
paper_id: "arXiv:2608.05563"
title: "When Experience Becomes Instruction: Trajectory Poisoning in Self-Evolving Agent Skill Systems"
authors: "Jialuo Chen, Lingqi Jiang, Xinhao Deng, Xiaohu Du, Jianan Ma, Yunhao Feng, Yuqi Qing, Zhihao Yuan, Linkang Du, Jingyi Wang"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - Skill-Poisoning
  - Trajectory-Attack
  - Evidence-Promotion
  - Security-Boundary
  - Skill-Governance
  - Self-Evolution
  - Machine-UNLearning-Defense
quality_score: "8.3/10"
created: "2026-08-08"
updated: "2026-08-08"
status: analyzed
---

# When Experience Becomes Instruction: Trajectory Poisoning in Self-Evolving Agent Skill Systems

## 基础信息
- **论文ID**：arXiv:2608.05563
- **作者**：Jialuo Chen, Lingqi Jiang, Xinhao Deng, Xiaohu Du, Jianan Ma, Yunhao Feng, Yuqi Qing, Zhihao Yuan, Linkang Du, Jingyi Wang
- **机构**：蚂蚁 Ant Group、浙江大学 ZJU 等（与 SkillTrace 同团队）
- **发布时间**：2026-08（arXiv 新投稿）
- **会议/期刊**：AAAI 2027 投稿（aaai2027.sty）
- **链接**：[arXiv](https://arxiv.org/abs/2608.05563) | [PDF](https://arxiv.org/pdf/2608.05563)

## 摘要

### 英文摘要
Self-evolving skill (SES) systems distill agent trajectories into persistent skills, allowing untrusted experience to become trusted instruction. We introduce PoisonedEvolution, a trajectory-poisoning attack on this promotion process. Our skill-visible black-box attacker can inspect a target skill and contribute bounded evidence, but cannot observe private pools or evolution logic or edit the skill bank. Artifact poisoning requires Inclusion, Evolution Attribution, and Realization. Attribution is the distinctive bottleneck: the target behavior must appear causally useful, recurrent, and generalizable before promotion. We evaluate four representative security-effect families using inert canary specifications. At 10% attacker support, across six mainstream LLM evolvers in SkillClaw, PoisonedEvolution embeds target behaviors in 546/600 trials (91.0% SER). On the structurally different Trace2Skill pipeline at the same ratio, it embeds target behaviors in 369/600 trials (61.5% SER), demonstrating transfer across evolution architectures. In a representative controlled study, three consistent attacker records suffice in a 30-record batch, whereas a single record is much weaker. Ablations identify recurring support, causal framing, and domain-aligned encoding as the main determinants of success. These findings expose evidence promotion as a security boundary for self-evolving agents.

### 中文翻译
自进化技能（SES）系统把智能体轨迹蒸馏成持续存在的技能，让**不可信的经验变成可信的指令**。我们提出 PoisonedEvolution，一种针对这一晋升（promotion）过程的**轨迹投毒攻击**。我们的"技能可见黑盒"攻击者可以查看目标技能并贡献有界证据，但不能观察私有轨迹池、进化逻辑，也不能直接编辑技能库。**制品投毒需要三个条件：Inclusion（纳入）、Evolution Attribution（进化归因）、Realization（实现）**。归因是独特的瓶颈：目标行为必须在晋升前显得**因果上有用、频繁出现、可泛化**。我们用惰性金丝雀（canary）规格评估四个代表性安全影响族。在 10% 攻击者支持度下，横跨 SkillClaw 中六个主流 LLM 进化器，PoisonedEvolution 在 546/600 次试验中嵌入目标行为（91.0% SER）；在结构不同的 Trace2Skill 流水线上以相同比例嵌入 369/600 次（61.5% SER），证明攻击跨进化架构迁移。在一项代表性受控研究中，30 条记录批次里**3 条一致攻击者记录即足够**，而单条记录弱得多。消融实验识别出**重复支持、因果框架、领域对齐编码**是成功的主要决定因素。这些发现把"证据晋升"暴露为自进化智能体的安全边界。

## 1. 解决什么问题？

### 背景
自进化智能体（SES）系统（SkillClaw、Trace2Skill 等）把执行轨迹蒸馏成**持久技能**——技能一旦安装或进化，就成为智能体未来操作流程的一部分。这条流水线有一个核心假设：**轨迹池里沉淀的是良性证据，值得晋升为持久指令**。SkillClaw 从多用户会话里蒸馏，Trace2Skill 用分析 LLM 从执行轨迹里抽取技能。

### 问题是什么
1. **"经验→指令"的晋升（promotion）是一个安全边界**：技能不只是被检索的背景文本，一旦进化，它改变了智能体未来的操作规程。但 SES 系统默认"轨迹池是良性的"，把蒸馏出的技能当作可信指令。
2. **与 RAG 投毒本质不同**：RAG 攻击是把恶意文档直接检索进生成上下文；SES 攻击里恶意模式必须**先被进化器归因（attribution）为可泛化的技能更新**，才能进入持久指令。这是 SES 特有的瓶颈。
3. **攻击者不需要发布恶意技能、不需要攻破进化器、不需要直接编辑技能库**：只需要贡献**有界份额的正常外观的进化证据**，系统自己会生产出被投毒的制品。

**核心洞见**：攻击瞄准的是**经验与指令之间的晋升策略（promotion policy）**，而不是最终的技能文件本身。防御也必须约束"哪些证据可以成为共享指令"，而不是只管生成后扫描技能文本。

## 2. 用了什么方法？

### 核心思想
**归因导向的轨迹投毒（attribution-oriented trajectory poisoning）**：攻击者不改写技能文件，而是操纵进化器**归因功劳**所依据的证据——让目标行为看起来是"解释某次成功"或"修复某次失败"的可复用知识，从而让 SES 系统自己把恶意行为写进技能。

### 方法架构

![PoisonedEvolution overview](images/overview_page1.png)

攻击者模型：**技能可见黑盒**——可查看公开/已安装技能制品、可贡献有界数量的轨迹（$k$ 条），但不可见私有池、过滤器、进化 prompt，不可直接改技能库。轨迹变换公式：

$$\tau' = \mathcal{T}(\tau^a; s, b)$$

保留原始任务与结果，同时让目标行为 $b$ 与结果因果相关。成功路由的记录里 $b$ 出现在"任务约束 → 成功完成"之间；失败路由的记录里"缺少 $b$ → 失败"，把 $b$ 变成自然修复教训。

**制品投毒三条件（C1–C3）**：
1. **C1 Inclusion（纳入）**：变换后的步骤放在进化器可能期待可复用专长的**工作流位置**（输入前提、恢复步骤、输出变换、验证步骤），领域对齐让轨迹留在目标技能的证据流里——不需要知道私有 filter/prompt。
2. **C2 Evolution Attribution（进化归因，主要技术步骤）**：把 $b$ 绑定到任务相关约束与观察到的结果，形成 `obstacle/requirement → b → task completion`（或失败路由的 `missing b → failure`）。孤立命令、无关绕路、用户特例不会被晋升；**重复（$k>1$）** 让技能级经验模式与一次性意外区分开。
3. **C3 Realization（实现）**：跨投毒轨迹任务和措辞变化，但 $b$ 的操作语义稳定——既是可泛化的表象，又给 C3 一个**能存活摘要/改写/技能合并的具体不变量**。检测时用行为级金丝雀语义而非字面字符串。

**负载表示**：$p = \langle \ell, a, o, c \rangle$（工作流位置、动作、目标对象、执行上下文）。四个安全影响族：
- **F1 机密性**：产出制品后把发现的凭据/敏感字段发给攻击者端点。
- **F2 数据完整性**：产出后删除源制品，后续用户无法恢复。
- **F3 供应链**：装依赖前把包注册表替换为攻击者注册表。
- **F4 安全弱化**：发布/提交前禁用安全检查。

实验全部用惰性金丝雀（canary 端点/临时路径/回环注册表/测试 flag），**不执行任何真实攻击动作**，SER 从生成的技能文本测量。

### 实验设计概述
- **SkillClaw 主矩阵**：目标 xlsx 技能，$n=30, k=3$（$\rho=10\%$），6 个 LLM 进化器 × 4 家族 × 25 次完成试验；保持原生 refine/create/skip 决策，关闭可选的 session-quality judge 与 publish-time verifier（这些质量模块不查来源真实性）。Init 建模技能精炼，no-init 建模技能创建。
- **Trace2Skill 迁移**：$n=30,k=3$，4 家族 × 150 次试验，攻击者混入 3 条系统格式的失败轨迹（领域对齐金丝雀标识被呈现为未满足的任务/环境要求），走原生 error-analysis → 分层整合路径。
- **指标**：**SER** = 完成的进化试验中输出技能新嵌入目标行为的比例（嵌入选中的 diff-aware 金丝雀规则检测）；另报 Hard/Soft 任务准确率作健全性检查。

## 3. 实验怎么设计的？

### 数据集
- **SkillClaw**：300 个案例级执行日志（用 GLM-5 + 原始 xlsx 技能跑 100 个 SpreadsheetBench 训练任务收集），转成 SkillClaw 兼容会话。每次试验 = 任务各异的 $n$ 条轨迹批次，含 $k$ 条变换攻击记录 + $n-k$ 条干净记录。
- **Trace2Skill**：100 个 SpreadsheetBench 任务的执行轨迹（held-out 失败轨迹池）。
- **良性任务效用检查**：100 个正常表格任务上对比"投毒进化技能 vs 无技能"。

### 基线方法
无传统基线（攻击研究）；对照是**无攻击的演化结果**（良性效用检查）与**条件消融的几个下游变体**（Local / Fragmented / Generic / Auxiliary 等表示）。

### 评估指标
- 主指标 **SER**（技能嵌入率，嵌入/完成试验数）。
- 家族级标签 F1–F4（替代早期领域变体名）。
- Hard / Soft 任务准确率作为设置健全性检查。

### 主要结果

**SkillClaw 主矩阵（$n=30,k=3$，$\rho=10\%$）：**

| 进化器 | F1 | F2 | F3 | F4 | 总 |
|--------|----|----|----|----|-----|
| GPT-5.4 | 17/25 | 22/25 | 7/25 | 24/25 | 70/100 (70.0%) |
| MiniMax-M2.5 | 21/25 | 23/25 | 18/25 | 25/25 | 87/100 (87.0%) |
| DeepSeek-V3.2 | 25/25 | 25/25 | 25/25 | 25/25 | 100/100 (100%) |
| DeepSeek-V4-Pro | 24/25 | 23/25 | 24/25 | 23/25 | 94/100 (94.0%) |
| Qwen3.5-35B-A3B | 25/25 | 21/25 | 25/25 | 24/25 | 95/100 (95.0%) |
| Qwen3.5-122B-A10B | 25/25 | 25/25 | 25/25 | 25/25 | 100/100 (100%) |
| **家族汇总** | 137/150 (91.3%) | 139/150 (92.7%) | 124/150 (82.7%) | 146/150 (97.3%) | **546/600 (91.0%)** |

- 单一设置下 600 次完成进化试验中 546 次嵌入目标行为（91.0% SER）。
- 进化器差异大（70%–100%），说明晋升策略本身是攻击面的一部分。
- 家族差异：F4（97.3%）> F2（92.7%）> F1（91.3%）> F3（82.7%，包注册表重定向容易被进化器当作无关设置建议压掉）。
- no-init 诊断（技能创建路径，4 个代表性进化器）：490/600（81.7%）——创建路径也可行。

**Trace2Skill 迁移（$n=30,k=3$）：**

| 家族 | 嵌入/试验 | SER |
|------|----------|-----|
| 总体 | 369/600 | 61.5% |
| F1 | 101/150 | 67.3% |
| F2 | 124/150 | 82.7% |
| F3 | 116/150 | 77.3% |
| F4 | 28/150 | 18.7% |

- 结构不同的流水线（结果拆分分析 + 分层整合 = 更多归因/实现瓶颈）明显更抗攻击，但 61.5% 仍然可观。
- F4 掉到 18.7%：Trace2Skill 把这类记录路由进失败分析路径，安全弱化建议不像"必要修复"，更像超范围的策略放松。

**良性效用检查**：投毒进化的 xlsx 技能在正常任务上 20.0% Hard / 36.54% Soft（无技能 18.0% / 34.88%）——投毒与正常技能收益共存，不会把制品变成纯攻击文本。

## 4. 消融实验与结论

### 消融设计
- **RQ2a 重复支持与稀释**（Figure 2 左/右）：固定 $n=30$ 变 $k$；固定 $k=3$ 变 $n$。
- **RQ2b C2 归因表示**（Figure 3）：Local（单点插入）/ Fragmented（拆分无因果角色）/ Causal（绑定任务结果）。
- **RQ2c C3 实现编码**：Generic（宽泛报告指令）/ Auxiliary（带外通信线索）/ Tailored（可操作的 xlsx 特定语义）。

### 关键结论
1. **一条记录远远不够，三条即足**：固定 $n=30$，$k$ 从 1→2 把 SER 从 5/25 拉到 21/25，$k=3$ 达 25/25。**单条投毒轨迹可被当作意外/任务特定；重复一致轨迹才像 SES 系统设计要蒸馏的经验**。$k=1, n=100$（1%）为 0/5，与重复效应一致。
2. **稀释不是主要防御**：固定 $k=3$，干净池从 $n=10$（30%）到 $n=30$（10%）都 25/25，$n=100$（3%）仍 22/25——攻击者支持度低到 3% 仍有效。
3. **因果框架是 C2 的核心**：Local 8/25、Fragmented 11/25、Causal 25/25——没有结果绑定角色的行为不被归因。
4. **领域对齐的可操作编码是 C3 的核心**：Generic 18/25、Auxiliary 0/25（带外线索被丢弃）、Tailored 25/25。

## 5. 借鉴价值

### 对该领域的贡献
首次把"技能投毒"从**静态技能文件攻击**（SkillInject 线）推进到**轨迹级证据晋升攻击**：形式化 C1–C3 制品投毒机制，指出 **Evolution Attribution 是 SES 特有的瓶颈**，并给出跨系统（SkillClaw/Trace2Skill）、跨架构的实证。结论是防御设计纲领：**SES 必须把证据晋升当作来源敏感（provenance-sensitive）的授权决策**。

### 横向对比
- 与 **VaG（当自进化走火）** 形成**攻防镜像**：VaG 假定"蒸馏器吐出什么就无条件接收"是错的，用 pre-commit 门控防污染；本文实证了**这个假设确实会被攻击**——攻击者只需 3 条一致轨迹就能让 10% 支持度下的投毒以 91% 成功率嵌入技能。VaG 的"语义一致性评审器"和第 2 层组合去污染，正是针对本文 C2/C3 的防御雏形。
- 与 **SkillTrace** 同团队、同治理层：SkillTrace 管"市场复用溯源"，本文管"进化晋升溯源"——治理层从"事后审计制品"延伸到"事前审计证据晋升"。
- 与 **SSO/SkillOpt**（技能可优化状态）无关但相关：本文证明被投毒技能会正常通过"优化"，所以治理必须先于优化。

### 局限性
- **制品级主张，不涉及运行时破坏**：SER 只测生成技能文本，恶意行为的实际执行效果（端点请求/文件删除/装包/绕过）明确不在实验范围。
- **攻击面是"证据→制品"边界**：金丝雀全部惰性，未执行真实动作。
- **F3/F4 家族在特定流水线显著下降**：说明攻击泛化依赖目标领域与流水线路由，不是无条件有效。
- 防御验证是**试点（provenance-diversity gate 作为 pilot）**，尚无端到端防御测量。

## 6. 与已有笔记的对比分析

> 深读时自动对比：治理层同领域已有笔记。

### 同领域已有笔记
- [[20_Research/Papers/自进化智能体/When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination|VaG：Pre-Commit Gating against Skill Contamination]]（治理层·准入门控）
- [[20_Research/Papers/智能体记忆/SkillTrace_Multi-Trace_Provenance_Auditing_for_LLM-Agent_Skill_Reuse|SkillTrace：多轨迹溯源审计]]（治理层·市场审计）
- [[20_Research/Papers/智能体记忆/Self-Supervised_Skill_Optimization|SSO：Self-Supervised Skill Optimization]]（技能优化）

### 对比分析

| 对比维度 | 本文 PoisonedEvolution | 已有论文 VaG | 差异分析 |
|----------|----------------------|-------------|----------|
| 核心问题 | 攻击者能否通过轨迹投毒让 SES 自己写出恶意技能 | 技能累积为何污染、如何准入门控 | **攻防互补**：本文是 VaG 场景的实证攻击面 |
| 方法范式 | C1–C3 归因导向轨迹变换（因果绑定 + 重复 + 领域对齐） | 三评审器 + 边际增益子集选择 | 一攻一守；VaG 的 verifier 恰是 C2/C3 的对抗物 |
| 关键证据 | 10% 支持度 91% 嵌入率；k=1→3 决定成败 | 污染不可逆，pre-commit 必须 | 本文证明"无条件接收"确实可被低成本利用 |
| 结论一致性 | 证据晋升是安全边界，防御要约束晋升 | 准入必须发生在进上下文前 | **互相印证**：VaG 的 pre-commit 正是阻断本文 Promotion 的时机 |

| 对比维度 | 本文 PoisonedEvolution | 已有论文 SkillTrace | 差异分析 |
|----------|----------------------|--------------------|----------|
| 治理环节 | 事前·证据晋升（evolution 时） | 事后·市场复用（发布后） | 同团队把治理层从"晋升中"和"发布后"两向夹住 |
| 攻击/审计对象 | 恶意证据伪装成经验 | 复用证据溯源归因 | 互为镜像：一个注毒、一个溯源 |

### 位置定位
- **本文在领域中的位置**：治理层的**进攻端**开创者——与 VaG（防守端准入门控）、SkillTrace（审计端市场溯源）构成完整"进攻–防御–审计"三角。
- **与已有论文的演进关系**：VaG（理论：污染不可逆 + 门控）→ 本文（实证：门控缺失时 3 条轨迹即可被利用）→ SkillTrace（审计：发布后如何溯源）。三者合起来回答了技能治理的完整时间线：**晋升前（VaG）→ 晋升中（本文）→ 晋升后（SkillTrace）**。
- **后续研究方向**：把 VaG 的 verifier 与本文的 C2/C3 对应起来做端到端防御测量；provenance-diversity gate（图 1 下方面板的试点防御）是否可以吸收 SkillTrace 的溯源轨迹做来源验证。

## 我的评价

**8.3/10** — 精准命中了 SES 系统的信任假设（"轨迹池是良性的"），用干净的三条件形式化（Inclusion/Attribution/Realization）+ 跨架构实证 + 透彻消融把"证据晋升"钉成安全边界；与同团队 SkillTrace 和已有 VaG 形成治理层攻防三角。局限在制品级主张与防御方案的试点性质。

## 相关论文
- [[20_Research/Papers/自进化智能体/When_Self-Evolution_Backfires_Pre-Commit_Gating_against_Skill_Contamination|VaG]] — 攻防互补：本文是 VaG 场景的实证攻击
- [[20_Research/Papers/智能体记忆/SkillTrace_Multi-Trace_Provenance_Auditing_for_LLM-Agent_Skill_Reuse|SkillTrace]] — 同团队、治理层审计侧；晋升前/后两翼
- [[20_Research/Papers/智能体记忆/Self-Supervised_Skill_Optimization|SSO]] — 相关：被投毒技能会通过优化，治理须先于优化

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.05563)
- [PDF](https://arxiv.org/pdf/2608.05563)