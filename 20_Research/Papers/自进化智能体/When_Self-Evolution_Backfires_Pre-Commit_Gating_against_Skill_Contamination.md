---
date: "2026-08-08"
paper_id: "arXiv:2608.05810"
title: "When Self-Evolution Backfires: Pre-Commit Gating against Skill Contamination in LLM Agents"
authors: "Linfang Shang, Ming Xu, Yiding Sun, Tianle Xia, Lingxiang Hu, Lan Xu, Ning Zheng"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - Skill-Contamination
  - Pre-Commit-Gating
  - Verifier-as-Gatekeeper
  - Skill-Admission
  - Skill-Governance
  - Self-Evolution
  - Submodular-Selection
  - Irreversibility
quality_score: "8.6/10"
created: "2026-08-08"
updated: "2026-08-08"
status: analyzed
---

# When Self-Evolution Backfires: Pre-Commit Gating against Skill Contamination in LLM Agents

## 基础信息
- **论文ID**：arXiv:2608.05810
- **作者**：Linfang Shang, Ming Xu, Yiding Sun, Tianle Xia, Lingxiang Hu, Lan Xu, Ning Zheng
- **机构**：Tencent（腾讯）
- **发布时间**：2026-08-06
- **会议/期刊**：AAAI 2027 投稿（aaai2027.sty）
- **链接**：[arXiv](https://arxiv.org/abs/2608.05810) | [PDF](https://arxiv.org/pdf/2608.05810)

## 摘要

### 英文摘要
Self-evolving agents accumulate capability by distilling reusable skills from their execution trajectories, but we find this process is not monotonic: past a critical pool size, newly added skills degrade performance instead of improving it. We formalize this capability–contamination phase transition and trace it to a structural cause—once a defective skill enters the decision context, it becomes reference material for distilling later skills, forming cross-round contamination chains. We further show the contamination is structurally irreversible: removing a source skill after the fact cannot erase the flawed reasoning its descendants have already inherited, so post-hoc rollback recovers only a small fraction of the lost performance. This makes skill admission a pre-commit necessity rather than a post-hoc fix, and motivates Verifier-as-Gatekeeper (VaG): a progressive trust hierarchy whose three heterogeneous critics—structural validity, behavioral harmlessness, and semantic consistency—filter each skill individually, coupled with a marginal-gain subset selection that removes combinatorial contamination at the top tier before skills reach the runtime context. On Terminal-Bench 2, unconditional accumulation rises to a peak and then degrades, giving back most of its gains as the pool keeps growing, and post-hoc removal of the culprit skills recovers only a small part of the drop—the empirical signature of irreversibility. In contrast, VaG improves every round, reaching 72% pass@1 with a pool roughly 5× smaller, and its frozen skill pool transfers positively to four other backbones and a second benchmark without re-evolution.

### 中文翻译
自进化智能体通过从执行轨迹中蒸馏可复用技能来积累能力，但我们发现这一过程**并不是单调的**：一旦超过某个临界技能池规模，新加入的技能反而会降低性能。我们形式化了这种"能力–污染相变"（capability–contamination phase transition），并把其结构性原因追溯到：一旦某个有缺陷的技能进入决策上下文，它就会成为后续技能蒸馏的参考材料，形成跨轮次的污染链。我们进一步证明这种污染**在结构上不可逆**：事后删除源头技能并不能抹去其后代技能已经继承的缺陷推理，因此事后回滚只能恢复一小部分性能损失。这使得技能准入（skill admission）成为**提交前（pre-commit）的必要动作**，而非事后修补，并催生了 Verifier-as-Gatekeeper（VaG）：一个渐进信任层级，用三个异构评审器（结构有效性、行为无害性、语义一致性）对每个技能单独把关，再配合边际增益子集选择，在技能进入运行时上下文之前于最高层剔除组合性污染。在 Terminal-Bench 2 上，无条件的技能累积先上升到达峰值再下降，随着技能池不断增长几乎吐回了全部收益；事后删除罪魁技能只恢复了一小部分下降——这是不可逆性的经验签名。相比之下，VaG 每一轮都提升，以约 5 倍更小的技能池达到 72% 的 pass@1，且其冻结的技能池无需重新进化即正向迁移到另外四个基座模型和第二个基准。

## 1. 解决什么问题？

### 背景
自进化智能体的核心循环是：每轮解决任务后，把轨迹蒸馏成短的技能文本，追加到一个**持续增长、一直注入上下文**的技能池里。所有人都默认这套循环是有益的——技能越多，智能体越强，能力不断复利，还不用动模型权重（Voyager、ExpeL、AHE、ACE 都是这个配方）。

但这里有一个**从未被审视的默认假设**：**蒸馏器吐出什么，就无条件接收什么**。除了去重，没有任何技能需要在进入技能池之前、在开始影响行为之前，「证明自己该留下」。准入看起来像记账，而记账看起来可回滚——坏条目删掉就行。作者发现这两点直觉都是错的。

### 问题是什么
1. **技能累积不是单调的**：跟踪一个智能体 5 轮进化，pass@1 在技能池小时上升，在临界规模 $k^*$ 处达到峰值，然后**跌回接近第一轮的水平**——尽管每个新技能都是从智能体自己完成的轨迹蒸馏出来的。作者称之为「**能力–污染临界点**」。
2. **事后删除坏技能≠撤销伤害**：技能是**条件于当时活跃的技能池**蒸馏出来的，所以第 $r$ 轮准入的缺陷技能，会进入第 $r$ 轮之后所有蒸馏的参考上下文。它的缺陷推理存活在从不提及它的「后代」技能里。现实中技能库不记录「写某技能时上下文里有谁」，所以**全谱系清理不可行**。事后策展存在一个「恢复缺口」，即使检测更好也补不上。

**核心洞见**：技能准入不是等技能池变乱后再做的优化，而是循环里**最后一次能阻止污染的点**。验证必须在技能进入运行时上下文**之前**（pre-commit）发生。

## 2. 用了什么方法？

### 核心思想
把「技能写入」重定义为「显式的晋升决策」而非「写入」。每个蒸馏出的技能先进入 **Cold**（记录但不可见）；要进入运行时上下文，必须连过两道越来越贵的门。**门 1** 问「单独无害吗」（三个异构评审器），**门 2** 问「合在一起无害吗」（基于实测联合性能的边际增益贪心选择）。「**验证者即守门人**（Verifier-as-Gatekeeper, VaG）」。

### 方法架构
![[figure_main_page1.png|800]]

> 图1：Verifier-as-Gatekeeper 流水线。(1) 从执行轨迹蒸馏的技能进入 Cold 层（对智能体不可见）。(2) 门1：技能必须通过三个异构评审器——结构有效性(确定性 schema 检查)、行为无害性(在保留任务上的单技能 A-B 回放)、语义一致性(一次 LLM 审查)——否则永不进入上下文。(3) 门2：对幸存者做基于实测联合保留性能的贪心选择，只有提升集合性能才晋升到 Hot，否则留在 Warm。(4) 运行时只注入 Hot 技能。被拒技能绝不越过 pre-commit 边界，因此不能再次进入下一轮的蒸馏上下文——即 $G$ 是缺陷传播前的最后过滤器，设 $G=\text{identity}$ 即退化为无条件进化。

### 关键创新
1. **能力–污染相变的三级分类法** — 把污染分解为三种机制：**个体污染**（单个技能单独注入就降低成功率）、**组合污染**（各自无害的技能合在一起反而冲突）、**系统污染**（前两者宏观上表现为非单调能力曲线）。这是首个把「技能池规模大了反而变差」这个现象严格形式化的工作。
2. **污染的不可逆性证明** — 形式化 $R(M_r \setminus \{s\}) < R(M_r \setminus (\{s\} \cup \text{desc}(s)))$：由于后继技能条件于源头技能蒸馏，源头单独删除严格弱于全谱系删除，而实践中谱系信息不可得。**从结构上推出「准入必须前置」**，而非仅仅经验建议。
3. **渐进信任层级 + 边际增益子集选择** — 门1用三个**异构且互补**的评审器（schema 确定性检查零 LLM、行为回放实测、语义审查一次推理），组合污染者要同时骗过三个才能溜进来；门2把晋升建模为子集选择问题，用边际增益贪心只保留「实测提升联合性能」的技能，直接针对单技能检查看不到的组合冲突。
4. **经验证据链完整** — 在主基准上复现临界点 + 测回滚恢复缺口 + 显示门控下单调提升 + 验证跨基座迁移，四个贡献闭环。

### 数学公式（Markdown LaTeX）

**进化方程**（无条件准入是 $G=\mathrm{identity}$ 的特例）：
$$M_r = M_{r-1} \cup G(S_r), \quad S_r \sim \pi(\cdot \mid M_{r-1})$$

**注入增益**：
$$g(A, \tau) = R(M \cup A, \tau) - R(M, \tau)$$

**组合污染**（$g(\{s_a\},\tau) \ge 0$ 且 $g(\{s_b\},\tau)\ge 0$，但合起来为负）：
$$g(\{s_a, s_b\}, \tau) < 0$$

**临界技能数**（能力–污染相变点）：
$$k^* = \arg\max_{k} \, P(k)$$

**不可逆性**（源头单独删除严格弱于全谱系删除）：
$$R(M_r \setminus \{s\}) < R\bigl(M_r \setminus (\{s\} \cup \text{desc}(s))\bigr)$$

**门晋升谓词**：
$$G_{\ell \to \ell'}(s) = \top$$

**门1 合取**（三个评审器必须全过）：
$$G_{C \to W}(s) = \nu_{\text{struct}} \land \nu_{\text{exec}} \land \nu_{\text{sem}}$$

**集合效用函数**（门2 优化目标）：
$$f(H) = \mathbb{E}_{\tau \sim \mathcal{D}_{\text{holdout}}}[\,R(\text{agent} \oplus H, \tau)\,]$$

## 3. 实验怎么设计的？

### 数据集
- **Terminal-Bench 2 (TB2)**：硬核、验证器检查的终端任务，智能体在沙箱容器里操作真实 shell，由确定性 checker 判分。按官方难度固定 seed 分成三个不相交子集：
  - **Event**（50 任务）：驱动技能蒸馏和滚动进化（其数据是乐观上界）
  - **Holdout**（14 任务）：只用于门内的 A-B 回放和边际增益估计
  - **Test**（25 任务）：最终评估，蒸馏和门控从不触碰（honest held-out）
- **InterCode NL2Bash**（200 任务）：自然语言→单条 bash 命令，与 TB2 共享 shell 生态但结构不同，测跨基准迁移。

### 基线方法
- **Seed**：注入 3 条手写通用技能（bash-essentials, file-ops, grep-find），无进化，静态下界。
- **Ungated**：无条件接收每个蒸馏技能，匹配 Voyager/AHE 的默认假设。
- **Post-hoc Rollback**：Ungated 在 R5 崩溃后，只删有害的「源头」技能但保留后代，测清理能否撤销不可逆性。
- **VaG (ours)**：完整 Cold→Warm→Hot 流水线。

### 评估指标
- **pass@1**（由 TB2 内置确定性验证器判分，无 LLM 判分器）
- **ΔSeed**（相对静态基线提升，pp）
- **Pool**（上下文中的技能数）、**Tok/Trial**（每次试验平均 token）

### 主要结果

**主基准（Event-50，5 轮进化）**：

| 配置 | 轮次 | Pass@1 | ΔSeed | Easy | Med | Hard | Pool | Tok/Trial (M) |
|------|----|----|----|----|----|----|----|----|
| Seed | -- | 46% | -- | 50% | 52% | 35% | 3 | 0.35 |
| Ungated | R3 | **62%** | +16 | 100% | 65% | 47% | 105 | 1.30 |
| Ungated | R5 | 50% | +4 | 100% | 55% | 35% | 179 | 1.19 |
| Ungated+Rollback | R5 | 52% | +6 | 100% | 58% | 35% | 171 | 1.15 |
| **VaG** | R5 | **72%** | +26 | 100% | 77% | 59% | 37 | 0.94 |

**关键发现**：
- **相变真实且尖锐**：Ungated 从 R1(48%)升到 R2(60%)、峰值 R3(62%)，然后跌回 R4(52%)、R5(50%)，从 35 个技能涨到 179 个技能，R5 只比自己的 R1 高 2pp。R3 峰值实现 $k^*$。
- **门控把倒 U 变成单调提升**：VaG 每轮都涨（52%→72%），始终高于 Seed，Hot 池 37 个技能，是 Ungated 的 1/5。R5 超过 Ungated **22pp**，超过其最佳轮次(R3, 62%) **10pp**——门控同时打败「不检查的累积」和「神谕提前停止」。
- **污染精确打击困难任务**：Ungated 的 Hard 档早早就峰值(53%@R2)然后侵蚀到 35%@R5；VaG 把 Hard 拉到 59%@R5，比 Ungated 高 **24pp**——准入控制保护的正是污染链最长的多步任务。
- **事后回滚无法撤销**：从崩溃的 R5 池删掉 8 个有害源头技能只恢复 2pp(50%→52%)，残留 10pp 差距被后代锁死。
- **门控便宜**：门1前两个检查零 LLM 调用，门2复用门1回放，每轮至多 +14 次联合回放。VaG token 成本低(0.77–0.94M)而 Ungated 因膨胀的池子更高(到 1.30M)还更差。

**跨模型迁移（Test-25，冻结池）**：

| Backbone | Seed | VaG Hot | Δ (pp) |
|----------|------|---------|--------|
| Hy3 | 32% | 44% | +12 |
| DeepSeek-V4-Pro | 32% | 40% | +8 |
| GPT-5.4 | 44% | **56%** | +12 |
| Claude Sonnet 4.5 | 48% | **56%** | +8 |
| Qwen3.6-35B-A3B | 36% | 52% | **+16** |

冻结的池在 5 个基座上全正提升(+8 到 +16pp)，GPT-5.4/Claude 达 56% 超过 Hy3 自己的 44%，说明门控过滤的技能编码的是**模型无关的工程知识**。

**跨基准迁移（InterCode NL2Bash，冻结池）**：VaG 的 37 技能达 69.0%，高于 Ungated 的 179 技能 65.5% 和 Seed 57.5%。注意 Ungated 在这里仍净正(+8pp)——短任务每试验调用技能少、污染链浅，新技能仍有帮助，与「污染在长多步任务上咬得最狠」一致。

## 4. 消融实验与结论

### 消融设计
每次禁用一个 VaG 组件，其余固定（Event-50, R5）：

| 配置 | Pass@1 | Pool | ΔVaG (pp) |
|------|----|----|----|
| VaG (full) | **72%** | 37 | -- |
| −Schema validation | 70% | 37 | −2 |
| −Holdout replay | 62% | 45 | **−10** |
| −Semantic check | 68% | 40 | −4 |
| −Marginal-gain gate | 64% | 58 | **−8** |

### 关键结论
- **行为回放最重（−10pp）**：它是唯一实测行为而非表面形式的检查，去掉它，一个「读起来没问题但悄悄降成功率」的技能就逃过门1，直接抬高池子污染率。
- **边际增益门是组合污染的直接证据（−8pp）**：让每个门1幸存者都进 Hot，池子从 37 膨胀到 58 但 pass@1 掉 8pp——**每个都过了单独检查的技能合起来仍会冲突**，这正是单技能判断看不到的交互。
- **三个评审器互补不可替代**：schema 拦畸形条目、回放拦悄悄有害、语义拦貌似合理实则捏造——各自在不同技能上失败，所以门1要三者齐上而非最强的一个。
- **回滚缺口分解**（从峰值 62.3% 到 R5 50.0% 的 12.3pp 下降）：源头删除只恢复 1.7pp（个体污染）、全谱系清理再恢复 5.0pp（组合污染）、剩 5.6pp **连神谕清理都不可恢复**。VaG(72%) 超过神谕 15.3pp——**预防准入远胜任何事后清理**。
- 具体案例：R3 蒸馏的一个 git-conflict 技能在 R4 衍生出 merge 和 rebase 两个技能；源头删除后两者仍在，继续挂掉 7 个 git 相关 Test-25 任务里的 4 个。

## 5. 借鉴价值

### 对该领域的贡献
首次把「技能池越大自进化越差」从现象上升为**形式化的相变理论**，并给出**不可逆性证明**——从而把「技能准入」从可选的优化升级为**结构上的必要动作**。提供了一个可复现的 pre-commit 门控范式（VAG），对自进化智能体的可靠性设计有直接指导意义。

### 横向对比
- 与 **Voyager**：Voyager 只验证技能能完成目标任务，从不检查它是否在**其他**任务上降性能——正是本文研究的失败模式。
- 与 **AHE/ACE**：AHE 在 harness 层做延迟评估，每轮只给聚合分数，无法归因到单个技能；ACE 继承了无条件准入假设。本文把验证粒度从 harness 降到单个技能，把验证时机从延迟后评估提到 pre-commit 门。
- 与 **MetaClaw**：双时间尺度元学习需要访问模型权重（封闭 API 不可行），且准入时无门。
- 与 **ConsistencyGate**（记忆领域的平行工作）：ConsistencyGate 也是「写入时准入门控」，但针对**记忆污染**（单轮写入的幻觉事实污染后续推理），用 self-consistency 软分数；本文针对**技能污染**（多轮累积的缺陷技能形成跨轮污染链），用三评审器 + 组合选择。两者都把「准入前置」作为核心，是记忆/技能两个层面的互补工作。

### 局限性
1. **规模小**：主实验 50 任务 Event + 14 Holdout + 25 Test，池子只到 179 技能，CI 带宽约 30pp（n=50, k=3），单轮点检验功效不足，靠轨迹方向差异而非单轮显著性说话。
2. **边际增益贪心是启发式**：效用曲面既不保证 submodular 也不保证 mono堂，无最坏情况最优性保证（作者也承认，只说在我们规模下便宜）。
3. **依赖 Holdout 回放**：需要保留任务集做 A-B 回放和联合估计，冷启动/无验证器的场景不适用；回放本身是成本。
4. **主骨干单一**：蒸馏和门控只由 Hy3 驱动，跨模型测试只验证了「冻结池迁移」，没验证「其他骨干上的门控行为」。
5. **与 SOTA 不可比**：ACE(68.9)/AHE(77.0) 在完整 TB2-89 上、用更强骨干和 10 轮，本文是刻意的小规模受控设置，非直接对照。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[ConsistencyGate_Preventing_Memory_Contamination_in_LLM_Agents_via_Self-Consistency_Admission_Control|ConsistencyGate]]（智能体记忆，2607.22962）— 记忆污染写入时准入门控
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]（智能体记忆）— 从情景经验到程序技能演化的基准
- [[Agent_Skill_Evaluation_and_Evolution_Frameworks_and_Benchmarks|Agent Skill Evaluation and Evolution]]（自进化智能体）— 技能评估与进化框架综述
- [[SkillHub_Growing_a_Skill_Library]]（智能体记忆，若存在）— 技能库增长
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]

### 对比分析

| 对比维度 | 本文 (VaG) | ConsistencyGate | 差异分析 |
|----------|-----------|----------------|----------|
| 核心问题 | 技能累积超临界后**组合污染**、且事后不可逆 | 单次写入的**幻觉事实**污染后续推理 | **发散/递进**：同是「污染」，但对象从「记忆事实」延展到「演化技能」，且本文多出「组合污染」这一维度 |
| 方法范式 | 三异构评审器 + 边际增益子集选择（pre-commit 门） | 单一 self-consistency 软分数阈值门 | **不同路径**：ConsistencyGate 单检查自洽性；VaG 强调「互补不可替代」的多评审器 + 组合安全 |
| 污染层级 | 个体/组合/系统三级 | 单轮个体事实 | **更全面**：VaG 明确覆盖组合污染（各自无害合起来有害）这一 ConsistencyGate 没处理的情形 |
| 转移对象 | 冻结技能池跨 5 基座 + 跨基准 | 模型无关、无需微调 | **互补证据**：都证明「准入控制」的收益可迁移 |
| 结论一致性 | 准入前置是结构必要 | 写入时验证降低污染 | **互相支持**：两篇独立达成「写入/准入时必须把关」结论 |

| 对比维度 | 本文 (VaG) | SkillEvolBench | 差异分析 |
|----------|-----------|----------------|----------|
| 核心问题 | 技能污染怎么**治理**（何时该挡） | 演化过程怎么**评估**（何时算好演化） | **递进**：SkillEvolBench 提供如评估演化的度量，VaG 提供在评估基础上的治理门 |
| 方法范式 | pre-commit 门控 + 贪心选择 | 基准 + 度量 | **互补分工**：评估基准识别问题，VaG 给出解决机制 |

### 位置定位
- **本文在领域中的位置**：不是「技能生成/蒸馏」这条主线（Trace2Skill、SkillDisCo、Skill-α 等），而是切入一个被忽视的**治理/可靠性**维度——技能 admission 的 pre-commit 把关。它和 ConsistencyGate 一起，把「污染治理」从记忆领域平行带到技能领域，并首次引入组合污染 + 不可逆性证明。
- **与已有论文的演进关系**：自进化技能这条线从「如何蒸馏」（Trace2Skill/SkillDisCo）→「如何评估」（SkillEvolBench/Agent Skill Evaluation）→「如何治理」（本文 VaG + ConsistencyGate）。本文是这条线在**治理**端的关键节点。
- **后续研究方向**：① 把 VaG 的门控与 SkillRevise（trace-conditioned 修订）结合——先门控准入、再修订被拒技能而非简单丢弃；② 与 SkillReducer（token 效率）联动——门控已压缩池子，可续做 token 优化；③ 扩展到多骨干门控（而非仅冻结池迁移）；④ 把组合污染检测从贪心启发式提升为有界近似。

## 我的评价

**8.6/10** — 把「自进化技能累积变差」这个反直觉现象做成了扎实的形式化理论（三级污染 + 不可逆性），并给出一个有完整证据链的 pre-commit 门控方案。与 ConsistencyGate 形成记忆/技能污染治理的互补双星。局限在规模小、贪心无界、依赖 holdout 回放，但作为「技能治理」方向的奠基性工作价值很高。

## 相关论文
- [[ConsistencyGate_Preventing_Memory_Contamination_in_LLM_Agents_via_Self-Consistency_Admission_Control|ConsistencyGate]] — 平行工作：记忆污染写入时准入，互补
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — 前序：演化评估基准，本文在此基础上做治理
- [[Skill-Alpha_Progressive_Agent_Skill_Generation|Skill-α]] — 平行：技能生成（RL），本文是治理端对照
- [[SkillRevise_Improving_LLM-Authored_Agent_Skills_via_Trace-Conditioned_Skill_Revision|SkillRevise]] — 关联：修订被拒技能的可结合方向

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.05810)
- [PDF](https://arxiv.org/pdf/2608.05810)