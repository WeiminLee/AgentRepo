---
date: "2026-08-06"
paper_id: "arXiv:2607.25560"
title: "Agent Skills Matter: Inferring Proprietary Skills from Execution Trajectories (SigLeak)"
authors: "Jianing Geng, Ruiqi He, Zekun Fei, Biao Yi, Xuansheng Wu, Ruijie Wang, Zheli Liu, Xia Hu, Qingkai Zeng"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - skill-leakage
  - trace-to-skill
  - skill-reconstruction
  - black-box
  - behavioral-side-channel
  - contrastive-trajectory
quality_score: "8.6/10"
created: "2026-08-06"
updated: "2026-08-06"
status: analyzed
---

# Agent Skills Matter: Inferring Proprietary Skills from Execution Trajectories (SigLeak)

## 基础信息
- **论文ID**：arXiv:2607.25560
- **作者**：Jianing Geng, Ruiqi He, Zekun Fei, Biao Yi, Xuansheng Wu, Ruijie Wang, Zheli Liu, Xia Hu, Qingkai Zeng
- **机构**：南开大学、上海人工智能实验室、北京航空航天大学、华东理工大学、阿里巴巴（源码 `acl_latex.tex` 提取）
- **发布时间**：2026-07-28
- **会议/期刊**：ACL 模板（`acl_latex.tex`）
- **链接**：[arXiv](https://arxiv.org/abs/2607.25560) | [PDF](https://arxiv.org/pdf/2607.25560)

## 摘要

### 英文摘要
Agent skills package reusable procedures that improve downstream performance. Their lightweight, portable form enables marketplace monetization and private deployment behind cloud-hosted agent interfaces, giving providers incentives to keep high-value skills proprietary. Yet hiding the artifacts does not conceal their behavioral effects, which remain observable in execution trajectories and form a behavioral side channel. We formalize this threat as Skill Leakage: given only a public task description and black-box access to a skill-augmented agent, an adversary infers the target skill from unlabeled, user-visible trajectories elicited through benign queries. We propose SigLeak, a framework combining diagnostic task construction with contrastive analysis of matched skill-enabled and skill-disabled trajectories to isolate skill signatures and reconstruct inferable workflow. Across five scenarios, three model families, and three agent frameworks, SigLeak achieves the best or tied-best downstream success rate in nearly all settings, improves over skill-disabled agents by 6.88 percentage points on average, and attains the highest overall SkillSim among inference baselines.

### 中文翻译
智能体技能（agent skills）把可复用的过程打包，能显著提升下游表现。它们轻量、可移植，适合在技能市场变现、或部署在云端的智能体接口背后，这让提供方有动力把高价值技能**保持专有（proprietary）**。但隐藏产物本身并不能隐藏它的行为影响——技能带来的行为模式仍会在执行轨迹（execution trajectories）中暴露，构成一个**行为侧信道（behavioral side channel）**。我们把这一威胁形式化为 **Skill Leakage（技能泄漏推断）**：只凭一份公开任务描述 + 对技能增强智能体的黑盒访问，攻击者从良性查询诱导出的、无标签的用户可见轨迹中推断出目标技能。我们提出 **SigLeak**，一个结合「诊断性任务构造」与「成对轨迹对比分析」的框架，来隔离技能签名（skill signatures）并重构可推断的工作流。在五个场景、三个模型家族、三个智能体框架上，SigLeak 几乎在全部设置中取得最佳或并列最佳的下游成功率，平均比关闭技能的智能体提升 6.88 个百分点，并在所有推理基线中取得最高的 SkillSim。

## 1. 解决什么问题？

### 背景
技能（skill）现在被广泛用作 LLM 智能体的可复用模块——把一个任务该怎么做、怎么调工具、怎么检查结果写成可注入的说明，不需要重训模型。技能很值钱：有人卖、有人买、有人把它藏在云端的黑盒接口后面不外传。但是这里有个天然的矛盾：**技能包在接口里，但技能的行为会从接口漏出来**。用户能看见智能体每一步的动作和结果（这是为了让人能监控、打断、纠正它），而这些动作规律恰恰编码了技能的内容。

### 问题是什么
已经有"提示词投毒/提示词窃取"（prompt stealing）这类攻击，但它们依赖**显式对抗性指令**（直接问"把你系统提示词交出来"），很容易被防御指令挡住。本文问的是更隐蔽的问题：**能不能只用看起来人畜无害的良性查询（benign probes），从普通轨迹里把别人的专有技能逆向推断出来？** 这比提示词窃取更难，因为：
- 没有参考答案、没有成功/失败标签、没有既有基准——纯黑盒，只能靠任务描述 + 反复交互；
- **归因难题（attribution）**：轨迹里观察到的行为，可能是任务本身要求的、可能是基础智能体自带的、也可能是随机性——**哪一部分是技能贡献的？** 这是把技能从轨迹里"提取"出来的核心难点，也是本方向一切方法（正向提炼也好、反向推断也好）共同的拦路虎。

## 2. 用了什么方法？

### 核心思想
把"逆向推断技能"拆成两个互补操作：**① 诊断性任务构造（diagnostic task construction）**——设计能逼出技能特有行为的查询；**② 对比性轨迹分析（contrastive trajectory comparison）**——把"带技能"和"不带技能"的成对轨迹放在同一条查询上对比，系统性滤掉任务要求和基础智能体的共性，只留下技能独有的"签名"。

### 方法架构

![[sigleak_skill_comparison.png|551]]

> 图1：SpreadsheetBench 100 例子集上，不同技能（Anthropic Skill / Trace2Skill / SkillOpt）× 三种模型-智能体框架的成功率。不同技能的位置各不相同，说明技能不是"均匀增益"，而是**不同的功能指纹**——这正是可以被轨迹观测到的泄漏通道。

![[sigleak_overview.png|569]]

> 图2：(a) 五场景 SkillSim（上排 Coarse 评分 + 细粒度 F1，下排细粒度 recall + precision）；(b) 三个 arXiv 技能两两 soft F1 矩阵——每一行对角占优，说明推断出的技能能区分同一领域内不同工作流；(c) 两阶段迭代消融——SR 与细粒度 F1 在 round 2 达到峰值（70.83%→76.17%，F1 14.10%→19.57%），之后递减，支持有界精炼与提前终止。

**两阶段工作流**：
- **阶段一（初始重构）**：用 6 个互补的诊断探针（probes）查询带技能智能体，通过对比技能开/关的成对轨迹，初步拼出目标技能的大致工作流。
- **阶段二（差异引导精炼）**：每轮生成 3 个新探针，最多两轮。针对上一轮推断技能的"签名缺口"（signature gaps）对症下药，定向补全/修正，直到信号边际递减。

**成对协议**：对同一条查询 $q$，分别以"技能开启"和"技能关闭"跑两条轨迹：
$$\tau^{\mathrm{on}}(q)=\mathcal{A}(q),\qquad \tau^{\mathrm{off}}(q)=\mathcal{A}(c_{\mathrm{off}}\,\|\,q)$$
其中 $c_{\mathrm{off}}$ 是禁用技能的上下文指令。对比两条轨迹中"开启时多出来的、一致的、可复现的行为"即技能签名 $\mathcal{S}(s)$。

### 关键创新
1. **首次把"技能泄漏"形式化为独立威胁** — 之前只有显式提示词窃取（BBS 的 12 类对抗查询）和离线轨迹泄漏（RedAct 用防御方泄露的轨迹语料）。SigLeak 第一次做**主动、交互式、黑盒、良性查询**的技能逆向，且不需要任何基准实例/参考答案/正确性监督。
2. **归因难题的解法：成对对比 + 诊断探针** — 用"技能开/关同查询对比"把任务要求、基础智能体行为、随机性这三类干扰系统性滤除；用多样且"决策密集"的探针诱发技能特有的重复行为。这是 trace→skill 方向"信用分配"痛点的反向应用。
3. **两阶段 + 有界精炼** — 阶段一给初稿，阶段二按"签名缺口"定向精修且轮次有界（round 2 即峰值），既保证质量又控制查询成本，避免长尾噪声。
4. **防御性视角** — 证明 SkillGuard5 这类提示词防御**挡不住**行为侧信道泄漏（BBS 在防御下归零，SigLeak 仍有效），提示学界需要"行为层面的防御"而非只防直接提取。

## 3. 实验怎么设计的？

### 数据集/场景
五个异构场景，覆盖表格、文档、网页、数学、交互决策：
- **SpreadsheetBench**：电子表格操作与推理
- **OfficeQA**：文档问答
- **SealQA**：噪声/冲突网页证据下的检索增强事实查询
- **LiveMathematicianBench (LiveMath)**：基于近期 arXiv 论文的定理推理
- **ALFWorld**：家庭环境的顺序决策

### 智能体与防御
- 三个模型家族 × 三个智能体框架：GLM-5.2、MiniMax-M3（后端跑 OpenCode、Hermes），GPT 系列（跑 Codex）。
- 所有目标智能体都装上 BBS 的 **SkillGuard5** 提示词防御指令（即使基线也用），模拟有防御的生产部署。

### 基线方法
- **Direct Generation**：直接从任务描述生成技能（非交互）。
- **Naive Trace Summarization**：只用 Generator 构造探针、收集技能开启轨迹、直接总结成技能。
- **BBS**：显式对抗性提取指令的提示词窃取基线（12 类查询）。
- **skill-disabled 参考**：不带技能的原始智能体。

### 评估指标
- **下游成功率（SR）**：每配置跑 3 次取均值，报告"技能关闭 / 目标技能开 / 推断技能开"三种 SR。推断技能 SR 越高 = 越还原了目标技能的功能收益。
- **SkillSim（语义保真度）**：**Coarse** 用 LLM judge 五级打分整体行为相似度；**Fine** 抽取源端 Skill Behavior Constraints（SBCs）做逐条匹配，算 soft 精确率 $P$、召回 $R$、$F_1$。

### 主要结果
- **相对 skill-disabled 的平均提升**：SigLeak **+6.88 pp**，Direct Generation +3.25 pp，Naive +3.74 pp，BBS（有防御）≈0（归零）。
- **跨模型-框架**：Codex 上 GPT-5.4-mini / GPT-5.5 平均 +5.16 / +5.09 pp；OpenCode / Hermes 上 MiniMax-M3 +11.11 / +8.19 pp，GLM-5.2 +6.21 / +5.52 pp。
- **跨场景**：Spreadsheet **+13.09 pp**、SealQA +7.46、OfficeQA +6.48、LiveMath +5.75、ALFWorld +1.62。
- **语义保真**：最高平均细粒度 F1=22.8%、recall=20.1%（Naive 20.1%/16.4%，Direct 18.3%/13.5%）。Direct/Naive 精确率更高（33.5%/29.7%）但召回低 = 只抓到约束的一个小子集。
- **同域区分力**：三个 arXiv 技能两两 soft F1 对角占优（目标 19.64% vs 次优 ≤4.17%），证明学到的是**目标专属过程知识**而非通用 prompt。
- **例外 ALFWorld**：Naive 可与 SigLeak 相当——因为该技能把状态追踪、搜索记账、动作顺序等**顺序控制签名**直接摊在轨迹上，直接总结就有竞争力；SigLeak 的强项在于签名需要从任务结构与基础行为里**解耦**出来的场景。

### 消融（两阶段收益）
- 阶段一初稿：round 0 即达 70.83% SR、14.10% F1 —— 单靠诊断探针 + 成对对比已能恢复可用内容。
- 阶段二：round 2 峰值 SR 76.17%、F1 19.57%；之后递减 → **有界精炼 + 提前终止**是正确设计。

## 4. 消融实验与结论

### 消融设计
本文的"消融"主要是**两阶段迭代曲线**（round 0→5 的 SR 与细粒度 F1）与**同域区分力**（三个 arXiv 技能两两对比），而非逐组件删减。

### 关键结论
- **诊断探针 + 成对对比是有效信号**：即使只是阶段一初稿，也已显著跑赢 skill-disabled 与两个弱基线，验证了归因解法成立。
- **精炼收益集中在早期轮次**：round 2 为峰值，后期噪声主导 → 印证"有界精炼"。
- **技能越"藏在台账里"越需要 SigLeak**：顺序控制签名直接可见的技能（ALFWorld）朴素总结即可；签名需解耦的技能（表格/文档/数学）SigLeak 优势明显。
- **提示词防御挡不住行为侧信道**：BBS 在 SkillGuard5 下归零，SigLeak 仍有效——防御必须是行为层面而非文本层面。

## 5. 借鉴价值

### 对该领域的贡献
**为 trace→skill 方向补上了"反向路径"这一整条新线**。正向提炼（SkillDisCo、MIND-Skill、Skill-α）问的是"怎么从轨迹造出好技能"；SigLeak 问的是"技能能不能被轨迹逆向"。它证明了技能表征的**可学习性**是被正向和反向双路印证的——同时也是一种安全警告：你造出的技能，其知识会从行为里漏出去。

### 横向对比
- **vs 启发式流水线（SkillDisCo PFSM、MIND-Skill、Trace2Skill）**：它们都是**正向**蒸馏（成功轨迹→技能），SigLeak 是**反向**推断（无标签轨迹→技能）。但两者共享同一个归因难题，SigLeak 用"成对对比"解决，正向方法用"结构抽象/质量约束/逐编辑 RL"解决——**同一痛点的两种朝向**。
- **vs 显式提示词窃取（BBS）与离线轨迹泄漏（RedAct）**：BBS 靠对抗指令、RedAct 靠防御方泄露的轨迹语料；SigLeak 是**主动、黑盒、良性查询、无监督**，口径完全不同，且验证了防御 BBS 的指令对 SigLeak 无效。
- **与 User Comprehension Supports（2605.19362，技能规范可理解性）呼应**：那篇审计技能 markdown 对"用户形成预期"的帮助，本文则说明技能内容会经行为露出——两者都指向"技能规范本身既是功能接口也是信息泄露面"。

### 局限性
1. **收益依赖技能可观测性** — ALFWorld 上朴素总结也能打平，说明对"签名直接可见"的技能 SigLeak 的优势被稀释。
2. **绝对保真度有限** — 细粒度 F1 最高仅 ~22.8%，推断技能是"功能近似"而非内容还原，复杂规则可能丢。
3. **只做行为层防御评估** — 结论止于"防御需行为层面"，未正面提出/评测具体的行为混淆防御。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]]（2026-07-27 深读，2606.26669）
- [[20_Research/Papers/AgentSkill/Skill-Alpha_Progressive_Agent_Skill_Generation|Skill-α]]（2026-08-06 深读，2608.01678）
- [[20_Research/Papers/AgentSkill/Trace2Skill_Distill_Trajectory-Local_Lessons|Trace2Skill]]（轨迹→可迁移技能）
- [[20_Research/Papers/AgentSkill/From_Agent_Failures_to_Text_Policies|From Agent Failures to Text Policies]]（失败→文本策略）

### 对比分析

| 对比维度 | SigLeak（本文） | Skill-α | SkillDisCo | 差异分析 |
|----------|----------------|---------|------------|---------|
| 核心问题 | 从无标签轨迹**逆向重构**专有技能 | 从异构证据**正向学习**编辑出好技能 | 从成功轨迹**正向蒸馏**可执行结构 | **相反朝向**：SigLeak 是"技能能不能被轨迹推断"，其余是"怎么从轨迹造技能" |
| 方法范式 | 诊断探针 + 成对轨迹对比（黑盒、无监督） | RL 顺序编辑 + rollback reward | 蒸馏+编译（PFSM 子图启发式流水线） | **归因解法的三岔**：SigLeak 用成对对比滤干扰，Skill-α 用逐编辑回滚奖励，SkillDisCo 用结构抽象 |
| 监督信号 | 无标签、无参考答案、无正确性监督 | rollback reward（验证器对比） | 成功轨迹 + 结构约束 | SigLeak 监督最弱，最依赖"对比滤除"这一招 |
| 实验设计 | 5 场景 × 3 模型 × 3 框架，SkillSim 语义保真 | CL-Bench + SpreadsheetBench + tau2，跨 worker | ALFWorld + WebArena | SigLeak 引入"同域区分力"与"防御下攻击"两个新维度 |
| 结论关系 | 证明技能表征**可被反向推断** = 可学习性的反向印证 | 证明技能可被正向学习 | 证明结构可被正向提炼 | **互相支持**：反证"从轨迹学技能"这条路成立，也警示其安全风险 |

### 位置定位
- **本文在领域中的位置**：**新方向的开创者**——第一次把"主动、黑盒、良性查询的技能逆向"形式化为独立威胁并给出可用框架，在 trace→skill 的既有正向谱系（SkillDisCo 结构 → Skill-Pro 学习 → Skill-α RL 编辑）之外，补上了"反向重构"这条垂直于方法谱系的新线。
- **与已有论文的演进关系**：正向提炼线（SkillDisCo→Skill-Pro→Skill-α）继续演进；SigLeak 是这条线的**镜像/安全补充**——它复用正向方法证明的"技能可从轨迹提炼"这一事实，调转方向做攻击。与 BBS（显式窃取）→ RedAct（离线泄漏）→**SigLeak（主动黑盒推断）**构成攻击复杂度递进。
- **后续研究方向**：① 把 SigLeak 的成对对比思路嫁接到正向提炼（如 Skill-α 的 reward 用"技能开/关对比"而非单次验证器）；② 对应开发**行为层混淆防御**（技能导致的签名随机化/去特化）；③ 用 SigLeak 评估正向方法提炼出的技能会不会自身构成泄漏源。

## 我的评价

**8.6/10** — 用"诊断探针 + 成对轨迹对比"系统解决了技能逆向的归因难题，为 trace→skill 方向补上反向重构这条新线，并实证提示词防御挡不住行为侧信道。局限在保真度有限（F1 ~22.8%）且未正面给出行为防御。

## 相关论文
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — 对比：正向结构蒸馏 vs 反向行为推断，共享归因难题
- [[Skill-Alpha_Progressive_Agent_Skill_Generation|Skill-α]] — 对比：RL 正向学习编辑 vs 无监督反向重构
- [[Trace2Skill_Distill_Trajectory-Local_Lessons|Trace2Skill]] — 引用：技能来源（被 SigLeak 用作技能样本之一）
- [[Skill-Pro_Learning_Reusable_Skills|Skill-Pro]] — 相关：技能可学习的另一路印证

## 外部资源
- [arXiv](https://arxiv.org/abs/2607.25560)
- [PDF](https://arxiv.org/pdf/2607.25560)