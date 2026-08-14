---
date: "2026-08-07"
paper_id: "arXiv:2604.27660"
title: "Ctx2Skill: From Context to Skills — Can Language Models Learn from Context Skillfully?"
authors: "Shuzheng Si, Haozhe Zhao, Yu Lei, Qingyi Wang, Dingwei Chen, Zhitong Wang, Zhenhailong Wang, Kangyang Luo, Zheng Wang, Gang Chen, Fanchao Qi, Minjia Zhang, Maosong Sun"
institution: "清华大学（THU）、DeepLang AI、UIUC、复旦大学、香港中文大学"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - context-learning
  - skill-acquisition
  - self-play
  - multi-agent
  - self-evolving
  - adversarial-collapse
  - cross-time-replay
  - context-to-skill
  - 上下文学习
  - 技能获取
  - 自进化
quality_score: "8.0/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# Ctx2Skill: From Context to Skills

## 基础信息
- **论文ID**：arXiv:2604.27660
- **作者**：Shuzheng Si, Haozhe Zhao, Yu Lei, Qingyi Wang, Dingwei Chen, Zhitong Wang, Zhenhailong Wang, Kangyang Luo, Zheng Wang, Gang Chen, Fanchao Qi, Minjia Zhang, Maosong Sun
- **机构**：清华大学（THU）、DeepLang AI、UIUC、复旦大学、香港中文大学
- **发布时间**：2026-04-27
- **会议/期刊**：arXiv (cs.CL, cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2604.27660) | [GitHub](https://github.com/S1s-Z/Ctx2Skill)

## 摘要

### 英文摘要
Many real-world tasks require language models (LMs) to reason over complex contexts that exceed their parametric knowledge. This calls for context learning, where LMs directly learn relevant knowledge from the given context. An intuitive solution is inference-time skill augmentation: extracting the corresponding rules and procedures from context into explicit, natural-language skills. However, constructing such skills for context learning scenarios faces two fundamental challenges: the prohibitive cost of manual skill annotation for long, technically dense contexts, and the lack of external feedback for automated skill construction. In this paper, we propose Ctx2Skill, a self-evolving framework that autonomously discovers, refines, and selects context-specific skills without human supervision or external feedback. At its core, a multi-agent self-play loop has a Challenger that generates probing tasks and rubrics, a Reasoner that attempts to solve them guided by an evolving skill set, and a neutral Judge that provides binary feedback. Both the Challenger and the Reasoner evolve through accumulated natural-language skills: dedicated Proposer and Generator agents analyze failure cases and synthesize them into targeted skill updates for both sides. To prevent adversarial collapse caused by increasingly extreme task generation and over-specialized skill accumulation, we introduce a Cross-time Replay mechanism. Evaluated on four context learning tasks from CL-bench, Ctx2Skill consistently improves solving rates across backbone models, e.g., lifting GPT-4.1 from 11.1% to 16.5%, GPT-5.1 from 21.2% to 25.8%.

### 中文翻译
许多真实任务要求语言模型（LM）在超出其参数化知识的复杂上下文上推理，这需要**上下文学习**（context learning）——LM 直接从给定上下文学习相关知识。一个直观方案是**推理时技能增强**（inference-time skill augmentation）：把上下文中的规则与流程提取成显式、自然语言形式的技能。但为上下文学习场景构造技能面临两大根本挑战：①**手工标注成本过高**（长且技术密集的上下文，人工打磨技能在经济上不可行）；②**缺乏自动构造技能的外部反馈**（上下文学习没有代码/数学那样可执行验证或真值比较的信号）。作者提出 **Ctx2Skill**，一个无需人工监督或外部反馈、自主发现/精炼/选择上下文特定技能的自进化框架。核心是**多智能体 self-play 循环**：Challenger 生成探测任务与 rubric、Reasoner 在进化技能集引导下求解、中立的 Judge 提供二值反馈。Challenger 与 Reasoner 都通过累积的自然语言技能进化：专门的 Proposer 与 Generator 智能体分析失败案例并合成为双方的定向技能更新。为防"对抗崩溃"（越极端任务生成 + 过特化技能累积），提出 **Cross-time Replay** 机制。在 CL-bench 四个上下文学习任务上，Ctx2Skill 跨骨干模型一致提升求解率，如把 GPT-4.1 从 11.1% 提到 16.5%、GPT-5.1 从 21.2% 提到 25.8%。

## 1. 解决什么问题？

### 背景
当前 LM 在预训练阶段见过的知识上表现很好（竞赛数学、竞编程），但大量真实任务要求 LM 学习并利用**超出参数知识**的新知识——读产品文档生成操作流程、查新临床指南调治疗方案、从实验数据归纳假设。这种能力叫**上下文学习**。一个行之有效的范式是**推理时技能增强**：把长上下文中隐含的规则/流程显式提取成可复用的自然语言"技能"，推理时注入帮助模型应用。这在编码 agent、网页导航等任务上已被验证有效。

### 问题是什么
但在**上下文学习场景**，把"从上下文提取技能"落地遇到两个绕不开的障碍：
1. **手工标注成本不可承受**：现有技能库多靠人工标注。但上下文学习场景里上下文长、技术密度高、高度领域特定，要标出高质量技能要求标注者完整内化复杂多章节文档，认知负担与经济成本都不可行。
2. **没有外部反馈信号**：不同于代码/数学（可执行反馈或真值比较），上下文学习任务**没有自动信号**判断一个技能是否忠实、完整地捕获了上下文知识。没有反馈，现有的自动技能构造管线（靠执行反馈/真值/任务完成奖励）全部失效。

核心问题：**如何不靠人工标注、也不靠外部反馈，从一个未知复杂上下文里自主发现、精炼、选择上下文特定技能？**

## 2. 用了什么方法？

### 核心思想
Ctx2Skill 用**技能优化的 self-play** 自治出技能：让一个 Challenger 智能体基于上下文不断出难题探测、一个 Reasoner 智能体在技能集引导下解题，失败的案例驱动 Reasoner 侧技能更新、成功的案例驱动 Challenger 侧出题策略更新——两边都不动模型参数，只靠累积自然语言技能共进化。一句话：**"技能是不是好技能"由对抗式自博弈说了算，而不是靠人工标注或外部奖励。**

### 方法架构
论文框架图（Figure 1, Figure 2）：

![[2604.27660_x1.png|800]]

> 图1：Ctx2Skill 总览——从上下文提取规则/流程为自然语言技能，无需人工标注与外部反馈。

![[2604.27660_x2.png|800]]

> 图2：Ctx2Skill 框架。(a) self-play 循环：Challenger 生成任务+rubrics，Reasoner 求解，Judge 路由结果去更新双方技能；(b) Cross-time Replay 在代表性任务上重估历史技能候选，选出最均衡的技能集用于下游未见任务。

![[2604.27660_x4.png|800]]

> 图4：消融/variant/迭代选择/可迁移性分析概览。

求解指示公式：

`$$y_j(\pi;C)=\prod_k \mathbb{I}[r_{j,k}(a_j)=\mathrm{pass}],\qquad a_j\sim\pi(\cdot\mid C,t_j)$$`

技能集作为 markdown 前置到系统提示词，推理时 `$a_j\sim\pi(\cdot\mid \mathcal{S},C,t_j)$`——技能只在推理时用，不更新参数，可插到任意 LM。

### 关键创新
1. **技能优化 self-play（核心洞见）** — 五个冻结-LM 智能体角色：Challenger（出任务+rubrics）、Reasoner（解题）、中立 Judge（每 rubric 二值判定）、每侧一个 Proposer-Generator 对。失败案例路由到 Reasoner 侧（Proposer 诊断缺哪块上下文知识、Generator 更新技能集），成功案例路由到 Challenger 侧（收紧出题策略保持对抗压力）。**技能的进化靠失败驱动的文本编辑，而非参数更新**——这是"技能进化"从 RL/参数蒸馏到"纯外部技能文本自进化"的代表。
2. **对抗崩溃 + Cross-time Replay（核心洞见）** — 自博弈的一个固有风险：Challenger 越出越极端的任务、Reasoner 技能过特化到病理案例，导致冗余技能累积、泛化退化，且循环内不可察觉（每轮 Judge 只评新任务）。Cross-time Replay 用自博弈中增量收集的**代表性探针**（每轮最难的失败任务进 hard 探针集、最简单成功任务进 easy 探针集），在候选技能集里选**均衡**最好（hard 与 easy 求解率乘积最大、Laplace 平滑）的那个部署——**乘法形式**关键：只解决晚发特化失败而回归简单任务会被罚，反之亦然。
3. **Challenger 侧技能也进化（关键消融黑马）** — 去掉 Challenger 技能进化掉分最多（GPT-4.1 16.5→13.8，GPT-5.1 25.8→22.5），说明"保持对抗压力"不是锦上添花而是核心增益来源。
4. **技能可插拔、可迁移、可读** — 最终技能集 `<img>` 一次产出、同上下文所有未见任务复用，成本摊薄；技能可插到任意 LM（包括比构造者更弱/更强的模型），且是结构化的可读 markdown，便于检查编辑复用。

## 3. 实验怎么设计的？

### 数据集
- **CL-bench**：500 个复杂上下文、1,899 任务、31,607 验证 rubrics，均由领域专家制作。四类：Domain Knowledge Reasoning、Rule System Application、Procedural Task Execution、Empirical Discovery & Simulation。评分严格全有或全无（所有 rubric 通过才算解出）。

### 基线方法
- 前沿 LM 无技能下限：GPT-4.1/GPT-5.1/GPT-5.2/Claude Opus 4.5/Gemini 3 Pro/Kimi K2.5/DeepSeek V3.2。
- **Prompting**：单程让 LM 读上下文直接生成技能集。
- **AutoSkill4Doc**：AutoSkill 的文档级变体（分窗识别独立技能再跨窗重组）。

### 评估指标
四类 + 总体求解率；另用 GPT-4.1 当 judge 评价生成技能五维内在质量（简洁/忠实/清晰/有效/可复用）。

### 主要结果
**主结果（Table 1）**：
| 模型 | Overall | 领域知识 | 规则应用 | 流程执行 | 经验发现 |
|------|------|------|------|------|------|
| GPT-4.1 (无技能) | 11.1 | 10.6 | 14.8 | 10.4 | 4.6 |
| Prompting | 12.3 | -- | -2.5 | -- | -- |
| AutoSkill4Doc | 13.2 | -- | -1.7 | -- | -- |
| **Ctx2Skill (GPT-4.1)** | **16.5** (+5.4) | 16.8 | 17.6 | 17.6 | 9.7 |
| GPT-5.1 (无技能) | 21.1 | 22.4 | 21.0 | 22.8 | 13.6 |
| **Ctx2Skill (GPT-5.1)** | **25.8** (+4.7) | 27.9 | 24.9 | 26.9 | 19.1 |
| GPT-5.2 (无技能) | 18.2 | 19.5 | 18.0 | 19.1 | 12.1 |
| **Ctx2Skill (GPT-5.2)** | **21.4** (+3.2) | 22.2 | 20.4 | 25.4 | 12.6 |

- **跨三骨干一致提升**：GPT-4.1 +5.4 / GPT-5.1 +4.7 / GPT-5.2 +3.2，四类全部优于两个基线。**流程执行与经验发现**增益最大（需更深程序性/归纳推理）。
- **技能可弥合能力差距**：Ctx2Skill(GPT-4.1)=16.5 反超无技能的 Gemini 3 Pro(15.8)。
- **技能内在质量领先**：五维平均超 AutoSkill4Doc +3.6/+2.1/+2.3，忠实度与清晰度提升最明显。

## 4. 消融实验与结论

### 消融设计
Table 3（GPT-4.1 与 GPT-5.1 两套）：去四机制 + 变体设计 + 迭代选择 + 可迁移性。

### 关键结论
1. **Cross-time Replay 必要**：去掉后 GPT-4.1 16.5→14.7、GPT-5.1 25.8→23.0，是最大退化之一——"防过特化、选均衡技能集"是泛化的关键。
2. **Challenger 技能进化最核心**：去掉后 GPT-4.1 16.5→13.8、GPT-5.1 25.8→22.5，掉分最多——保持对抗压力是增益主导来源。
3. **Proposer/Generator 解耦有用**：去掉降幅较小（16.5→15.9）但清晰。
4. **探针集双向都必要**：去 easy 集 16.5→15.7、去 hard 集 16.5→15.2，Laplace 平滑去 16.5→15.5——均衡信号来自难易两端的共同约束。
5. **早期迭代技能通常最好（黑马）**：Iter-1 15.9 最好、Iter-5 14.7 最差——Cross-time Replay 选出的均衡集常来自前几轮，印证自博弈后期过特化风险。
6. **可迁移但同骨干最优**：GPT-4.1 用 GPT-5.1 技能 16.1（略低于自产 16.5），GPT-5.1 用 GPT-4.1 技能 23.1（低于自产 25.8）——技能可跨骨干迁移，但同骨干构造效果最好。

## 5. 借鉴价值

### 对该领域的贡献
把**上下文学习**接入技能进化：用**技能优化 self-play**（无人工标注、无外部反馈、无参数更新）从复杂上下文自治出可读可迁移的自然语言技能，并显式诊断与解决自博弈的**对抗崩溃**问题。对用户研究的 skill 生命周期，这是**技能形成侧的"上下文/文档→技能"分支**的强代表——直接回答了"对一个没有外部奖励信号的未知复杂上下文，怎么自治出高泛化技能"。

### 横向对比
- 相比 **AutoSkill**（2603.01145，同批深读）：AutoSkill 从对话/交互轨迹提取技能（经验→技能），Ctx2Skill 从单一复杂上下文文档提取（文档→技能）；AutoSkill 靠用户查询信号 + 检索式 add/merge/discard 维护，Ctx2Skill 靠零外部反馈的对抗 self-play。Ctx2Skill 把 AutoSkill 当基线（AutoSkill4Doc）并大幅超越。
- 相比 **Anything2Skill**（2606.09316，外部知识→技能）：Anything2Skill 用 taxonomy 编译 + 持久 SkillBank + RAG 协同；Ctx2Skill 用自博弈 + 跨时间重放，且**不依赖**外部知识结构，纯从上下文文档出发。
- 相比 **SkillHone**（决策历史持续进化）：SkillHone 记"为什么改"的决策历史，Ctx2Skill 用对抗双方共同进化 + 重放选均衡——都强调"进化过程本身要防退化"，但机制不同（历史回滚 vs 跨时间均衡选择）。
- 相比 **Seed/Siri/UCOB**（技能进参数/蒸馏）：Ctx2Skill 完全**不更新参数**，技能是纯外部文本工件，可插任意闭源 LM——牺牲一定内化效率换可插拔性/可解释性。

### 局限性
- 评价限于 CL-bench 四类上下文学习任务，agent 交互/工具场景未覆盖。
- 依赖 LLM 当 Judge（GPT-5.1）与各角色同骨干，构造成本与 judge 质量相关。
- 未做大 N/M（N=5、M=5），更大自博弈规模的效果未知。
- 每上下文需完整 self-play 循环，成本随上下文数量线性增长（虽对固定上下文摊薄）。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[AutoSkill_Experience-Driven_Lifelong_Learning_via_Skill_Self-Evolution|AutoSkill]] — 经验→技能自进化（同批深读，被当基线）
- [[Anything2Skill_Taxonomy-guided_Skill_Learning_and_Composition|Anything2Skill]] — 外部知识→技能库
- [[SkillHone_A_Harness_for_Continual_Agent_Skill_Evolution_Through_Persistent_Decision_History|SkillHone]] — 决策历史持续技能进化
- [[RESOURCE2SKILL_Learning_Skills_from_Multimodal_Resources|RESOURCE2SKILL]] — 多模态资源→技能

### 对比分析
| 对比维度 | 本文 (Ctx2Skill) | AutoSkill | Anything2Skill | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 无反馈复杂上下文→技能 | 交互经验→技能 | 外部知识→技能 | **Ctx2Skill 面对"零外部反馈"最严苛输入** |
| 方法范式 | 对抗 self-play + 跨时间重放 | 查询信号提取 + add/merge/discard | taxonomy 编译 + RAG 协同 | 自博弈 vs 检索维护 vs 知识编译 |
| 反馈来源 | 无，Judge 自给 | 用户查询（user-side 信号） | 外部知识结构 | Ctx2Skill 是唯一纯无外部反馈 |
| 防退化 | Cross-time Replay 均衡选择 | judge 丢弃门 + 版本合并 | 库内去重 | 重放均衡 vs 门控丢弃 |
| 参数 | 不更新（纯外部技能） | 不更新（training-free） | 不更新 | 三者都走外部技能路线 |

### 位置定位
- **本文在领域中的位置**：技能**形成侧"上下文/文档→技能"分支**在与"对抗 self-play 无反馈"结合的代表。
- **演进关系**：技能形成（trace→skill W2S / 经验→skill AutoSkill / **上下文→skill Ctx2Skill** / 外部知识→skill Anything2Skill）→ 建库检索 → 压缩执行 → 演化维护。Ctx2Skill 补上"无外部反馈的文档上下文怎么自治技能"这一环，与 AutoSkill（有用户信号）形成反馈有无的对照。
- **后续研究方向**：① 把 Ctx2Skill 的自博弈与 Trace2Skill/RWSA 的轨迹表示结合，让 self-play 也作用于交互轨迹；② 把 Cross-time Replay 的均衡选择思想与 SkillHone 的决策历史结合，构建"防过特化的进化记忆"；③ 把生成的技能注入策略（如 D2Skill/UCOB 的因果效用评估）测其真实因果增益。

## 我的评价

**8.0/10** — 以"技能优化 self-play + Cross-time Replay 防对抗崩溃"在**零人工标注、零外部反馈**下从复杂上下文自治出高泛化技能，跨三骨干在 CL-bench 一致提升（+3.2~5.4 点）且反超更强无技能模型；消融揭示"Challenger 技能进化最核心、早期迭代最好"两个反直觉黑马。局限是仅 CL-bench、依赖 LLM judge、自博弈规模小。评分较 AutoSkill(7.5) 高，因有完整定量实验与强消融。

## 相关论文
- [[AutoSkill_Experience-Driven_Lifelong_Learning_via_Skill_Self-Evolution|AutoSkill]] — 经验→技能自进化，被当基线（AutoSkill4Doc）
- [[Anything2Skill_Taxonomy-guided_Skill_Learning_and_Composition|Anything2Skill]] — 外部知识→技能，形成侧互补
- [[SkillHone_A_Harness_for_Continual_Agent_Skill_Evolution_Through_Persistent_Decision_History|SkillHone]] — 决策历史进化，防退化对照
- [[Trace-to-Skill_Learning_Generalizable_Skills_from_Agent_Traces|W2S]] — trace→技能，形成侧对照

## 外部资源
- [论文链接](https://arxiv.org/abs/2604.27660)
- [GitHub](https://github.com/S1s-Z/Ctx2Skill)