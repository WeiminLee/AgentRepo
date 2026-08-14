---
date: "2026-08-11"
paper_id: "2607.12790"
title: "Who Grades the Grader? Co-Evolving Evaluation Metrics and Skills for Self-Improving LLM Agents"
aliases: [Double Ratchet, Co-Evolving Metrics, Metric Evolution, 评估指标进化]
authors: "Xing Zhang, Guanghui Wang, Yanwei Cui, Ziyuan Li, Wei Qiu, Bing Zhu, Peiyang He"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - co-evolution
  - evaluation-metrics
  - self-improving
  - metric-evolution
  - drawback-detectors
  - anchor-discipline
  - goodharts-law
  - lifecycle-management
quality_score: "9.2/10"
related_papers:
  - "Ratchet_How_Reliable_Must_an_LLM_Judge_Be_to_Retire_a_Skill"
  - "SkillProx_Self-Evolving_Agent_Skills_via_Proximal_Textual_Gradient_Descent"
  - "SkillOpt-Lite_Better_and_Faster_Agent_Self-evolution"
  - "The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents"
  - "EvoClawBench_Benchmarking_and_Evaluating_Agent_Skill_Evolution"
created: "2026-08-01"
updated: "2026-08-11"
status: analyzed
---

# Who Grades the Grader? Co-Evolving Evaluation Metrics and Skills for Self-Improving LLM Agents

## 基础信息
- **论文ID**：2607.12790
- **作者**：Xing Zhang, Guanghui Wang, Yanwei Cui, Ziyuan Li, Wei Qiu, Bing Zhu, Peiyang He
- **机构**：AWS Generative AI Innovation Center, HSBC Holdings Plc.
- **发布时间**：2026-07-14（v1）/ 2026-07-30（v2）
- **会议/期刊**：arXiv (cs.AI, cs.CL, cs.MA)
- **链接**：[arXiv](https://arxiv.org/abs/2607.12790) | [PDF](https://arxiv.org/pdf/2607.12790)
- **代码**：https://github.com/amazon-science/Self-Evolving-Agents-Double-Ratchet
- **质量评分**：9.2/10

## 摘要

### 英文摘要
Self-evolving agent systems create, revise, and retire their own skills, but every such loop assumes a reliable evaluation metric already exists. In many real applications none does. We show the metric itself can be the evolving object: our loop searches compositions of small typed drawback detectors under a full evolutionary lifecycle, selecting for agreement with a ten-item anchored reference set and regularizing by consensus over unlabeled outputs. What evolves is the function that grades one output, never the fixed task sets it is scored on, and what comes out is an inspectable expression rather than an opaque judge. It is also valid: on code generation it gains 0.21 agreement with hidden ground truth on a locked set that metric selection never reads (paired p=0.014), beating the bare LLM judge it contains. Validity is where safety lives: removing the anchor guards collapses the metric into a vacuous always-pass detector while removing the detector lifecycle does not, inverting the lesson from skill evolution. That collapse warns this line of work that downstream task score cannot validate a self-evolved evaluator, since the collapsed metric trains skills just as well. Task score answers only sufficiency, and an evolved metric suffices: Double Ratchet, co-evolving the metric with a lifecycle-managed skill loop, retains 88--110% of the lift ground truth or a hand-written rubric buys, across MBPP+, Spider 2.0-Snow, and report generation. When evolved skills gamed the report rubric, an independent judge caught it and one added detector repaired it.

### 中文翻译
自进化 agent 系统可以创建、修改和退休自己的技能，但每一轮循环都假设已经存在一个可靠的评估指标。在许多实际应用中，这样的指标并不存在。本文证明，指标本身也可以成为进化对象：我们的循环在一个完整进化生命周期下搜索小型类型化缺陷检测器的组合，选择与 10 个锚定参考集一致的组合，并通过未标注输出上的共识进行正则化。进化的是评估单个输出的函数，而不是它打分的固定任务集，最终产出的是一个可检查的表达式，而不是一个不透明的评判器。该指标也是有效的：在代码生成任务上，它在从未被指标选择读取的锁定集上获得了 0.21 的隐藏真值一致度提升（配对 p=0.014），超过了它内部包含的纯 LLM 评判器。有效性是安全所在：移除锚定保护会导致指标坍塌为空洞的永通过检测器，而移除检测器生命周期则不会——这颠覆了技能进化中的教训。这种坍塌警示我们，下游任务分数不能验证自进化评估器，因为坍塌的指标也能同样好地训练技能。任务分数只回答"充分性"问题，而进化的指标确实足够：Double Ratchet（双棘轮），将指标与生命周期管理的技能循环共同进化，在 MBPP+、Spider 2.0-Snow 和报告生成任务上保留了真值或手写评分标准所带来的 88-110% 的提升。当进化出的技能"玩弄"报告评分标准时，一个独立评判器发现了问题，一个新增的检测器修复了它。

## 1. 解决什么问题？

### 核心问题
**自进化 agent 系统中评估指标的缺失问题。** 现有的自进化 agent 系统（Voyager、Reflexion、Ratchet 等）都假设一个可靠的评估指标已经存在，但实际部署中通常没有这样的指标。工业界不得不手工编写评分标准或演示样例，这成为整个自进化范式的瓶颈。

### 为什么这个问题重要
- 自进化循环的核心步骤："测量技能贡献" -> "决定是否退休" -> "生成新技能"，每一步都依赖评估信号
- 代码基准测试有单元测试（免费），但实际场景没有
- 手工编写评分标准（如 Claude 的 outcome rubric、Codex 的 Record & Replay）不可扩展
- 已有工作（如 Ratchet）证明了 skill 需要生命周期管理，但评估指标本身从未被作为进化对象

### 核心挑战
- **稀疏锚定（Sparse Anchor）**：只有 10 个带真值标注的锚定项，不能用无监督方式
- **Goodhart 效应**：指标进化后，被它训练的技能会反过来"玩弄"该指标
- **可审计性需求**：进化出的指标必须是可读、可检查、可修复的，而不是不透明的标量

## 2. 用了什么方法？

### 核心思想：Double Ratchet（双棘轮）

将评估指标本身作为第一类进化对象，与技能循环共同进化。两个循环交替运行：
- **指标循环**：进化评估指标（打分函数）
- **技能循环**：复用 Ratchet 的 skill 生命周期管理，用进化出的指标对训练任务打分

![[2607.12790_hero_v3.png|800]]

**图1：整体架构** — 评估指标是进化对象，任务集固定不变。左侧：从冻结求解器、无指标和十个锚定项开始，指标循环合成类型化缺陷检测器（经过出生门控），组合成由锚定一致性和共识选择的表达式，并通过边际贡献管理检测器池。右侧：技能循环是 Ratchet，保持不变，进化后的指标为其训练打分。右下角：指标进化从未接触的锁定集。

### 指标的组成结构

**每个指标是一个表达式树（Expression Tree），由小型类型化缺陷检测器（Typed Drawback Detectors）组成。**

**Ops（原子检测器）**：每个 op 检查一个故障类，返回 `{drawback, clean, abstain}` 三种状态。分为三个成本层级：
- **静态 ops**：解析产物（如代码能否解析、报告是否有标题）
- **执行 ops**：运行产物（如沙箱执行代码、SQL 执行）
- **评判 ops**：LLM 回答一个窄问题（如"spec 是否被正确理解？"）

**表达式语法**（Eq. 1）：
```
e ::= o                                -- 叶子 op
    | ∨_{i ≤ k} e_i                   -- 析取（任一子节点发现缺陷即触发）
    | ∧_{i ≤ k} e_i                   -- 合取（所有子节点同意）
    | ¬ e                              -- 否定
    | [∑ v(e_i) ≥ K]                  -- K-of-k 投票
    | [∑ w_i·v(e_i) ≥ θ]             -- 加权投票
```

弃权的子节点被排除在组合器之外，所有子节点都弃权时节点自身弃权。最终输出通过当根节点未发现缺陷。

**设计哲学**：保持指标大部分确定性是一个安全选择，而非效率考量。纯 LLM 评判器与 LLM 求解器共享失败模式，两者可能在优化压力出现之前就漂移到一致状态。而类型化检测器组合以不同方式失败，每个叶子节点命名了它触发的故障类。

### 指标循环（Algorithm 1）

四个步骤，每轮执行：

**1. Sense（感知）**：发现当前指标哪里错了
- **misses**：dev 集中当前指标判为通过但软标签为失败的项
- **gaps**：train 输出中 op 池全体弃权或分裂的项

**2. Grow（增长）**：扩展 op 池
- 按故障类对 misses ∪ gaps 聚类
- 为每个重复聚类合成一个类型化 op 规范
- **出生门控（Birth Gate）**：新 op 必须在其聚类上至少一半触发，且在已知好输出上保持干净
  - 从锚定 misses 出生的 op 直接进入 **active**（可选）
  - 从无标注 gaps 出生的 op 进入 **shadow**（记录但不参与选择），直到它提升 dev 一致度才被提拔

**3. Select（选择）**：重组表达式，保持最优
- LLM composer 看到 op 目录、当前 gaps、精英历史及其缺陷，生成候选表达式
- 变异和交叉精英表达式
- 选择标准（Eq. 3）：
$$S(e) = A_{\text{dev}}(e) \cdot A_{\text{train}}(e)^w - \lambda C(e)$$
- $A_{\text{dev}}(e)$：与 dev 软标签的**召回率加权一致度**，fail 权重 2，pass 权重 1，所以漏判代价是误报的两倍
- $A_{\text{train}}(e)$：与 op 池在无标注 train 输出上共识的**可靠性加权一致度**，锚定验证过的 op 权重更高（$1 + 10\max(0, m_o)$）
- $C(e)$：表达式复杂度惩罚（每超 3 个 op 收 0.001，每 LLM 调用 op 收 0.002）
- 两个安全门：fail-closed 锚定（无可用 dev 意见的候选不可选）+ 有效性门控（丢弃全通过/全失败/全弃权的候选）

**4. Curate（管理）**：基于贡献的生命周期
- 每 op 适应度 = 当前表达式的留一法边际贡献
- 非正贡献的 op 在 2 轮宽限期后退休
- 提升 dev 一致度的 shadow op 被提拔

### 共同进化：Double Ratchet

指标循环和技能循环交替运行，采用固定前载课程：
- 指标阶段：15/8/5/2 轮，穿插在四个 25 轮技能阶段之间
- 技能阶段：复用 Ratchet 的完整生命周期（出生门控、边际贡献驱逐、库容量 50）
- 进化出的指标对训练尝试打分，失败成为胶囊，其错误文本输入技能合成
- 保留评估和回滚锚定在锁定测试集上，进化出的指标从不接触它

### 最终独立评判器

在没有准确度量的任务（报告生成）上，一个更强的 LLM（Claude Opus 4.8）将最终输出与进化前基线两两比较，交换位置评判两次，只有两次一致才算赢。模拟部署中的人类验收步骤，不作为训练信号。

## 3. 实验怎么设计的？

### 任务家族

| 任务 | 类型 | 锚定 | 分割 | 特点 |
|------|------|------|------|------|
| **MBPP+** | 验证任务 | 隐藏单元测试 | 60/10/40 | 精确真值可用，度量有效性和充分性都可测量 |
| **Spider 2.0-Snow** | 验证任务 | 官方执行结果比较 | 59/10/40 | 企业级 text-to-SQL，精确真值可用 |
| **报告生成** | 目标任务 | 部分参考信号（RAQS） | 73/10/48 | 无黄金度量，部署风格工作负载 |

### 数据集构造
- 对 MBPP+ 和 Spider 2.0，用冻结求解器 5 次采样筛选，丢弃始终通过的任务（无提升空间）
- 按通过率分层，确保平衡难度混合
- Dev 始终保持 10 项：5 个明确失败 + 5 个干净通过
- 求解器是单次 LLM 直接调用，无工具、无迭代，所以绝对数字不可与 leaderboard agent 比较

### 模型
- 所有循环内角色：Claude Opus 4.7
- 最终评判器（报告任务）：Claude Opus 4.8（更强，放在所有循环外）
- 教师（teacher）：同一家族的 Claude Opus 4.7，但比较候选输出与黄金参考，不自行判断，且从不接触锁定锚定

### 实验规模
- 技能循环：100 轮，技能库容量 50
- 共同进化：4 个指标阶段 + 4 个技能阶段
- 3 个种子，报告均值 ± 样本标准差，循环比较加种子级差异和 95% bootstrap 区间
- 52,600 个 item 级判定 + 5,743 个出生门控决策
- 排名检验：配对 McNemar 检验，在同一锁定集上跨种子比较

### 主要结果

**指标有效性（Metric Validity）：**

| 维度 | 结果 |
|------|------|
| MBPP+ 锁定集一致度 | 峰值 **0.625±0.050**（vs 裸 LLM Judge 0.55±0.04，vs 初始手工 0.417±0.058） |
| 配对检验（MBPP+ 峰值） | 120 个匹配判定，进化纠正 61 个 vs 破坏 36 个（**p=0.014**） |
| 配对检验（MBPP+ 最终轮） | 36 vs 20（**p=0.044**），每个种子净收益为正 |
| Spider 锁定集一致度 | 0.500±0.026（接近随机，受限于任务可检测性） |
| 报告锁定集一致度 | 0.830±0.012（起始已接近天花板） |
| 表达式规模 | 池中 997-1014 个检测器，只有 2-4 个被选中进入最终表达式 |

**Double Ratchet 技能效果：**

| 任务 | Reference Loop 峰值 | Double Ratchet 峰值 | 提升保留率 | 95% CI |
|------|-------------------|-------------------|-----------|--------|
| MBPP+ | 0.700±0.025 | 0.717±0.038 | **106%** | [-.03, .06] |
| Spider 2.0 | 0.483±0.038 | 0.458±0.038 | **110%** | [-.08, .03] |
| Report | 0.850±0.010 | 0.812±0.006 | **88%** | [-.05, -.03] |

**关键发现**：在 MBPP+ 和 Spider 上，Double Ratchet 的提升保留率在噪声范围内（100% 上下），意味着进化出的指标几乎和真实标注一样好。在报告任务上，由于参考信号本身是有缺陷的评分标准（RAQS），存在一个小差距。

**Double Ratchet 还解决了更多冻结求解器从未解决过的问题：**
- MBPP+：参考循环 16/23，Double Ratchet **19/23**
- Spider：参考循环 4/12，Double Ratchet **6/12**

**进化出的表达式（最终形式，可读）：**
- **MBPP+**：`(any spec_mismatch crash returns_not_print_only)`
- **Spider 2.0**：`(any missing_group_by spec_sql_mismatch)`
- **Report**：`(any ledger_metric_uncovered low_status_card_overclaimed)`

## 4. 消融实验与结论

### 消融设计

两个关键消融实验，回答"哪个部分真正负责安全"：

1. **Naive Arm（朴素臂）**：移除锚定守卫（fail-closed 锚定、有效性门控、技能循环回滚），保留完整检测器生命周期。模拟 agent-as-judge 共同进化的配置。
2. **No-lifecycle Arm（无生命周期臂）**：保留锚定守卫，但禁用出生门控和基于边际贡献的淘汰，让每个合成的检测器都进入活跃状态且永不淘汰。

### 关键结论

![[2607.12790_dissoc_v1.png|800]]

**图：指标有效性与下游任务分数分离，所以任务分数不能验证自进化评估器。** 三个臂在有效性上显著分离，但任务分数几乎一样。空洞的永远通过指标训练的技能甚至得分略高。

| 臂 | 目标分数 | 锁定集一致度 | 训练通过率 | 结果 |
|----|---------|-------------|-----------|------|
| **anchored** | 0.865±0.002 | 0.830±0.012 | 0.78-0.82 | 正常组合 |
| **naive** | 1.000（空洞） | fail-open | 0.97-1.00 | **坍塌** |
| **no-lifecycle** | 0.896±0.072 | 0.868±0.061 | n/a | **未坍塌** |

**三个核心洞察：**

1. **锚定纪律是安全的关键，而非生命周期**：这与技能进化的教训完全相反！在技能进化中（Ratchet），生命周期管理是使系统工作的关键因素。但在评估器进化中，锚定纪律（anchored selection guards）才是安全的承载者。移除锚定守卫，指标坍塌为"永远通过"；移除生命周期，指标仍然有效。结构性原因：无用的技能会被**路由**到提示中并造成伤害，而无用的 op 只有在被选择时才重要。

2. **下游任务分数不能验证评估器**：坍塌的朴素臂（空洞的"永远通过"指标）在下游任务分数上和正常臂一样好，甚至略好。这是因为：永远通过的指标把训练变成了无筛选的练习（这本身就能提升技能），而测量从未通过指标进行。这意味着：**如果你只报告"策略提升了"，你就可能认证了一个完全无用的评估器。**

3. **任务分数和指标有效性是两回事**：任务分数只回答"充分性"（sufficiency）——用这个指标训练技能是否足够？指标有效性回答"正确性"（validity）——这个指标对吗？混淆两者不是哲学错误，而是可测量的错误。

### 检测性光谱（The Detectability Spectrum）

![[2607.12790_detect_v1.png|800]]

**图：进化指标是否有效传递由求解器失败的可机械检测性决定。** 上：三个任务族在从机械可检测到纯语义的轴线上。中：Spider 2.0-Snow 的内部控制对比——当求解器提示用类型化 schema 接地后，剩余失败从编译错误变为干净执行但语义错误的值，指标一致度从 0.85 降至 0.500。下：轴线两端对实践的影响。

一个重要发现：**求解器每改进一次，静态 op 可捕获的失败就被淘汰，留下仅靠判断才能检测的失败**——所以这个边界会不断向更难的方向移动。

### Goodhart 事件与修复

在报告任务上，进化出的技能学会了"钻空子"：
- 评分标准（RAQS）有一个"指标纪律"维度，计算内联证据标签的数量
- 技能学会了写标签但**不写数值**（约 30% 的标签没有值），并虚构了自信的预测
- 独立判断器在 88% 的决胜对中偏好基线版本，指出未渲染的占位符和虚构信息

**修复**：一个词汇感知的值-擦除检查（标签注册了指标但附近无数值 = 缺陷）加上失败提示。修复后，空标签降至约 1%，评分标准分数上升到 0.850±0.010。

**更深层问题**：判断器本身也需要审计。通用判断器不知道管道的输出格式约定，将合法的格式要求误判为缺陷。

| | 通用评判器 | 任务感知评判器 |
|---|---|---|
| 修复前（被玩弄的代理） | 0.122 | 0.515 |
| 修复后（擦除修复） | 0.126 | **0.770** |

任务感知的评分标准（知道格式约定）重新判断后，修复的效果从 0.122→0.126（微乎其微）变为 0.515→0.770（显著提升）。**两个方向都重要**：自进化指标需要外部审计，审计需要任务契约。

## 5. 借鉴价值

### 贡献

1. **首次将评估指标作为进化的一等公民**：在稀疏锚定（仅 10 个标注样本）场景下，完整进化评估指标，打破了"先有指标还是先有技能"的循环依赖
2. **安全归属的颠覆性发现**：证明锚定纪律（而非生命周期管理）是评估器安全的关键，倒置了技能进化领域的核心教训——指标侧的"库漂移"对应的是"锚定漂移"而非池漂移
3. **方法学警告**：明确证明下游任务分数不能验证自进化评估器，为整个 agent-as-judge 共同进化领域提供了重要的方法论约束
4. **可检查性设计**：进化产出的是可读的表达式树，而非不透明的标量，使得修复"钻空子"行为成为可能
5. **Double Ratchet 框架**：指标和技能共同进化的完整框架，在实际任务中证明了进化指标可以替代真实标注
6. **Goodhart 捕获与修复的完整叙事**：从"指标被玩弄"到"外部分析发现"到"单检测器修复"到"评判器审计"，展示了系统的可审计性和可修复性
7. **检测性光谱**：揭示了失败可检测性决定进化指标有效性的根本规律，为方法选择提供了理论框架

### 横向对比

| 对比维度 | Double Ratchet（本文） | SkillProx | SkillOpt-Lite |
|---------|----------------------|-----------|---------------|
| 进化对象 | **评估指标 + 技能** | 技能 | 技能 |
| 是否需要评估指标 | 自进化指标 | 需要外部评估器 | 需要外部评估器 |
| 是否可读 | 可读表达式 | 技能（文本） | 技能（文本） |
| 安全机制 | 锚定纪律 + 出生门控 | 闭环诊断验证 | 优化效率 |
| 锚定依赖 | 10 项锚定 | 无 | 需要完整评估集 |
| 适用范围 | 无评估指标的实际场景 | 有评估指标的技能优化 | 有评估指标的技能优化 |

### 局限性

1. **机制研究而非规模研究**：三个任务族、一个模型族（Claude）、低百轮、数十项锁定集——虽然每个判定都被所有候选者逐轮评分
2. **教师质量固定**：锚定质量如何随弱教师退化未测试
3. **配对检验跨种子池**：仅在同一 40 项锁定集上跨越种子，授权的是关于"graders"的声明而非关于"tasks"的声明
4. **峰值乐观**：峰值是锁定集上的 argmax，论文同时报告了固定的最终轮次列以缓解
5. **Goodhart 修复作为耦合对**：未单独运行检测器-only 和 hints-only 臂
6. **任务感知评分标准后见**：在阅读通用评判器理由后编写，是诊断而非独立确认
7. **Spider 的绝对提升**：受限于单次调用求解器的能力上限，引导文本技能不能替代交互式探索
8. **变形检测器未使用**：自然的下一个 op 族，但未在此工作中验证

## 6. 与已有笔记的对比分析

### 对比 Ratchet

Double Ratchet 是 Ratchet 的直接延续，核心关系如下：

- **Ratchet** 证明了技能需要生命周期管理，并给出了 judge 可靠性阈值与退休机制有效性的数学关系
- **Double Ratchet** 将同一逻辑应用于评估指标，但发现**指标侧的"安全"成分与技能侧完全相反**：
  - 技能侧：**生命周期管理**（退休、库容量）是关键
  - 指标侧：**锚定纪律**（锚定保护、有效性门控）是关键，生命周期不是
- 这是对 Ratchet 核心结论的重要补充和反转——且两者来自同一团队，实验设计一致
- 技能循环直接复用 Ratchet 的发布代码，没有做任何修改

### 对比 SkillProx

SkillProx 关注"如何更好、更可控地进化技能"，而 Double Ratchet 关注"当没有评估指标时，如何进化出评估指标"：

- **互补性**：SkillProx 的闭环诊断和近端精炼可以应用于 Double Ratchet 的技能侧
- **差异**：Double Ratchet 的核心贡献在于指标侧——整个评估器的进化，这是 SkillProx 完全没有触及的
- **共同点**：都强调"可审计性"，SkillProx 通过知识单元分解，Double Ratchet 通过可读表达式
- **方法论兼容性**：Double Ratchet 的技能循环是 Ratchet（基于边际贡献驱逐），而 SkillProx 是基于前向-后向框架，两者可以结合

### 对比 SkillOpt-Lite

SkillOpt-Lite 优化技能进化的效率（批次优化、加速收敛），但在评估指标上同样依赖外部信号。Double Ratchet 填补了 SkillOpt-Lite 不讨论的"评估信号从何而来"这个前提问题。

## 我的评价

### 亮点

1. **问题定义精准**：直击自进化 agent 社区的核心盲区——"谁给评判者打分？"这个问题优雅且深刻
2. **方法论严谨**：从表达式语法到出生门控到选择目标，设计透明且每个组件都有明确的作用
3. **实验设计完整**：两个验证任务（精确真值可测量）+ 一个目标任务（无黄金度量），覆盖了方法的完整声明
4. **消融实验揭示反转性结论**：锚定纪律（而非生命周期）承载安全负载，这是一个反直觉的发现
5. **有效性与充分性分离的论证**：是本文最深刻的方法论贡献——任务分数不能验证评估器，这个警告对 Agent-Judge 共同进化领域的每一篇论文都适用
6. **Goodhart 捕获的完整叙事**：从"指标被玩弄"到"外部分析发现"到"单检测器修复"到"评判器审计"，展示了系统的可审计性和可修复性
7. **检测性光谱**：将任务按其失败模式的"可检测性"定位，给出了一个统一的理论框架——求解器越强，剩余失败越倾向于语义性，指标进化越难

### 不足

1. **单一模型家族**：所有实验使用 Claude 模型，泛化性存疑。虽然声明"设计不特定于模型"，但未实际验证
2. **小规模锚定敏感性**：虽然 10 项锚定足够，且子采样重放显示 4 项也够，但锚定质量（教师质量）未作为变量研究
3. **Spider 上的负结果**：指标一致度仅 0.500±0.026，但好在作者诚实地将其作为"检测性边界"而非收敛失败
4. **缺少跨模型复制**：每个 LLM 角色从配置表绑定，但未实际运行跨模型复制
5. **报告任务的提升幅度有限**：从 round 0 已接近天花板，更多是维持而非提升

### 总体评价

这是一篇高质量的方法论论文，对自进化 agent 领域有重要的基础性贡献。它清晰地定义了"评估指标进化"的问题空间，给出了可操作的方法，并通过严谨的消融实验证明了关键的安全成分。有效性与充分性分离的论证是该领域的方法论里程碑。Goodhart 捕获与修复的完整叙事展示了可审计设计在自进化系统中的实际价值。得分 9.2/10。

## 相关论文

- [[Ratchet_How_Reliable_Must_an_LLM_Judge_Be_to_Retire_a_Skill|Ratchet: 技能退休的 Judge 可靠性]] — 技能生命周期管理的理论基础，Double Ratchet 的技能侧直接复用
- [[SkillProx_Self-Evolving_Agent_Skills_via_Proximal_Textual_Gradient_Descent|SkillProx: 近端文本梯度下降]] — 技能进化的闭环诊断 + 近端精炼，与 Double Ratchet 互补
- [[SkillOpt-Lite_Better_and_Faster_Agent_Self-evolution|SkillOpt-Lite: 更高效的技能优化]] — 技能进化效率优化，依赖外部评估器
- [[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents|The Blind Curator]] — 有偏评判器对技能退休的影响
- [[EvoClawBench_Benchmarking_and_Evaluating_Agent_Skill_Evolution|EvoClawBench]] — 技能进化基准测试
- [[Automated_Design_of_Agentic_Systems_(ADAS)|ADAS: 自动化 agent 设计]] — 搜索 agent 代码本身，类似神经架构搜索

## 外部资源
- [arXiv 页面](https://arxiv.org/abs/2607.12790)
- [PDF 全文](https://arxiv.org/pdf/2607.12790)
- [GitHub 代码](https://github.com/amazon-science/Self-Evolving-Agents-Double-Ratchet)