---
date: "2026-08-06"
paper_id: "arXiv:2608.02680"
title: "TraceCompiler: Skill-Guided Mining and Compilation of LLM Agent Traces into Mostly Deterministic Workflows"
authors: "Salma El Yadouni, Guanyi Li"
domain: "AgentSkill"
tags:
  - 论文笔记
  - AgentSkill
  - trace-to-skill
  - workflow-compilation
  - trace-compiler
  - dependency-verification
  - process-mining
  - provenance
  - agent-traces
quality_score: "8.4/10"
created: "2026-08-06"
updated: "2026-08-06"
status: analyzed
---

# TraceCompiler: Skill-Guided Mining and Compilation of LLM Agent Traces into Mostly Deterministic Workflows

## 基础信息
- **论文ID**：arXiv:2608.02680
- **作者**：Salma El Yadouni（EPFL，Lausanne）、Guanyi Li（Binome Technologies，London）
- **机构**：EPFL + Binome Technologies（从源码 `main.tex` 提取）
- **发布时间**：2026-08-03
- **会议/期刊**：arXiv 预印本（article 模板）
- **链接**：[arXiv](https://arxiv.org/abs/2608.02680)

## 摘要

### 英文摘要
Tool-using language-model agents repeatedly rediscover procedures they have already executed, producing traces that mix reusable structure with retries, exploration, accidental ordering, and repeated lookups. We present TraceCompiler, a skill-guided system that mines clusters of noisy agent traces and compiles them into executable, mostly deterministic workflows. It admits an inter-tool dependency only when a consumer argument contains a value attributable uniquely to an earlier producer; every hard edge carries an auditable evidence tuple, and ambiguous relations are marked suspected and impose no ordering constraint. Bindings are classified as constants, user inputs, copied outputs, transforms, or residual LLM decisions. On T1, a mechanized form of the rule recovers producer–consumer dependencies at 0.928 precision and 0.943 recall over 15,775 def–use edges of its training split, against 0.711 F1 for adjacency and 0.712 for a frequency-thresholded directly-follows measure on identical data; the compiler skill run blind reaches 0.992 on 250 of those edges. On AppWorld we replay released trajectories in the deterministic simulator to recover masked return values and measure the rule against 563 token edges at 0.993 precision — a self-consistency check, since replay injects tokens by a related heuristic. We compile two recurring intents: a Venmo money-request intent reduces 34 observed API calls to 11 runtime calls and, under leave-one-out execution against the benchmark's own state tests, passes 15 of 21, the failing fold escalating rather than acting because its required branch was never observed; and a Spotify/Todoist intent the compiler correctly refuses to compile, because an irreversible side effect is under-determined. We measure call reduction but not offline compilation cost, so we claim no net efficiency result.

### 中文翻译
会调用工具的 LLM 智能体**反复重发明自己已经执行过的流程**，产出的轨迹里混着可重用的结构 + 重试、探索、偶然顺序、重复查询。我们提出 **TraceCompiler**，一个技能引导（skill-guided）的系统：挖掘成簇的噪声 agent 轨迹，并把它们**编译成可执行的、接近确定性的工作流**。它只在「消费者参数里含有一个能唯一归因到更早生产者的值」时才承认一条工具间依赖；每条硬边都带一个可审计的证据元组，模糊关系被标记为 _suspected（疑似）_ 且不施加任何顺序约束。绑定被分类为常量、用户输入、拷贝输出、变换、或残余 LLM 决策。在 T1 上，规则的一种机械化形式在训练划分的 15,775 条 def–use 边上取得 0.928 精确率、0.943 召回率，对比同一数据上 adjacency 的 0.711 F1 与频度阈值化 directly-follows 的 0.712 F1；编译器技能盲跑在其 250 条子集上达到 0.992。在 AppWorld 上我们在确定性模拟器里重放已发布的轨迹以恢复被掩码的返回值，对着 563 条 token 边测得规则 0.993 精确率——这是一个自洽性检查，因为重放用相关启发式注入 token。我们编译了两个反复出现的意图：Venmo 收款意图把 34 次观测 API 调用削减到 11 次运行时调用，并在 leave-one-out 执行下用基准自己的状态测试通过 15/21，失败的那一折因为其所需分支从未被观测到而升级（escalate）而非行动；另一个 Spotify/Todoist 意图编译器正确地拒绝编译，因为不可逆副作用未被确定。我们测了调用削减但没测离线编译成本，所以不声称净效率结论。

## 1. 解决什么问题？

### 背景
Tool-using agent **每次处理同一个重复任务都要重新付一遍"重新发明流程"的代价**：重新解析稳定的身份/配置、重试等价调用、重读读过的工具文档、拖着越来越长的推理历史。这些大部分不是任务本身的要求，而是"把每次请求当新请求"的代价。已有的工作流记忆（AWM、WISE-Flow、WorkflowGen、Memp）会把检索到的流程作为上下文交给 LLM，但运行时还是要 LLM 重新选择、实例化动作——**没有真正把流程"固化"成可执行程序**。本文问的是更彻底的问题：能不能把重复轨迹**编译成可执行工作流**，让有证据支撑的决策不再占用模型运行时？

### 问题是什么
把轨迹编译成工作流，比传统流程挖掘（process mining）难在哪？
- **事件顺序本身不够**：两条调用连在一起，可能是因为第二条消费了第一条产出的标识符（真依赖），也可能只是 agent 顺序发了两个独立操作（无关），还可能第一条是失败尝试（噪声）。光看顺序无法区分。
- **参数溯源（provenance）决定顺序真假**：agent 日志暴露结构化参数，这些参数的来源决定顺序是否真实。但**可观测性往往不完整**——导出的轨迹可能记录了参数却没记录输出，逼着依赖只能从消费者一侧保守推断。
- **核心归因难题**：一条轨迹里既含可复用流程、又含偶然执行历史（重试、放弃的探索、风格化顺序、schema 发现查询、跨请求稳定的事实重复解析）。怎么把"必须的流程"和"偶然的历史"分开，是本方向一切方法（SkillDisCo、MIND-Skill、Skill-α、TraceCompiler）共同的拦路虎。TraceCompiler 的处理是**参数级依赖验证**：一条边 a→b 只有当 b 的某个参数消费了一个唯一能归因于 a 的值时才成立。

## 2. 用了什么方法？

### 核心思想
把"重复轨迹重用"当成一个**编译问题**来解：从多个噪声轨迹里用**参数级依赖验证**（argument-level dependency verification）恢复"哪些顺序是真实数据流支撑的"、哪些是偶然，把有证据支撑的决策编译掉，只把真正开放的语义选择留给 LLM。一条贯穿全文的原则：**观测到的相邻 ≠ 依赖**（observed adjacency does not imply dependency）。

### 方法架构

![[pipeline.png|800]]


> 图1：整体流程。① 同一意图的多次噪声执行 → ② 行为聚类（语义嵌入 + 阈值聚合）→ ③ 去噪分离信号与偶然历史（折叠重试、保留真扇出、检测分页、把 schema 查询移到编译期、丢弃未消费的读）→ ④ 依赖验证：仅当一个值能证明源自 P 且无其他来源时才承认 hard 边 P→C → ⑤ 类型化工作流，有证据支撑的决策被编译掉、只剩真正开放的选择作为 LLM 节点。底部带子点明核心原则：观测相邻不证明依赖。

**五阶段流水线**：
1. **意图发现（Intent discovery）**：每条对话作为"初始请求(加权×2) + 逐轮执行"的文档嵌入，用余弦阈值聚合（平均链接）聚类。欠合并好于过合并（一个意图分两个簇 = 两个有效工作流；过合并污染提取）。低于支持下限的簇标记为"暂不可编译"。幂等预遍历检测混合意图的对话并拆分。
2. **归一化与行为去噪**：工具标识符映射到规范 `app.action` 词汇（延伸到参数路径）。每个动作标注 essential / recovery / exploratory / redundant / dead_output / policy_required / unknown。**dead_output** = 轨迹里没有下游参数、保留决策或最终答案元素能归因到它的输出（schema 发现查询是典型）。**重试 vs 结构**的判别靠参数比较而非调用次数：参数抖动趋向最终成功调用 = 重试噪声；参数系统性不同（每首歌一次搜索）= 真扇出 → 编成并行调用；跨重复递增的字面量计数器 = 分页循环。
3. **参数级依赖验证（核心）**：相邻 ≠ 依赖。对 a≺b 只在 b 的某参数消费了"只有 a 能产出"的值时承认 a→b。要求 (i) 值可追溯到 a 的输出，(ii) **每个替代来源都被排除**（用户话语、嵌入式静态上下文、工具 schema 默认值、b 之前所有其他调用的输出）。条件 (ii) 把验证从模式匹配提升为"排除法"。每条硬边带证据元组 ⟨consumer, arg_path, value, presumed producer, exclusions⟩；有合理替代来源时降级为 *suspected*（报告但不施顺序约束）。生产者扫描覆盖**所有**更早调用（非相邻），因为凭证可能被无关调用隔开。
4. **溯源与静态上下文**：每个绑定标为 constant / user_input / copy_edge / transform_edge / llm_or_dynamic——只有真正的语义绑定才值得保留运行时 LLM 节点。凭证需要小心：账号凭证可 scope-stable 解析一次，但 auth 调用返回的 bearer token 是会话工件会过期，所以是 copy_edge 而非 constant。constant 绑定允许更强的优化：编译期执行一次发现工具、把解析值嵌入解析器节点、运行时禁用该工具。
5. **编译、验证与运行时**：分析编译成可执行定义，然后当"候选程序"而非可信输出。机械验证（schema 一致、变量先定义后使用、结构对得上规范）+ 有界修复循环。**当不可逆副作用被轨迹欠确定时，编译器不产出可执行图并升级**。

### 关键创新
1. **把"重复轨迹重用"重铸为编译问题** — 引入"参数溯源 + 排除法依赖验证"作为编译单元，而非既有方法的控制流过渡。区别定位：别人的抽象单元是"哪些过渡重复出现"，本文的是"哪些运行时值无需模型判断即可解析、哪些观测顺序有真实消费支撑"。
2. **排除法 + 明确弃权（suspected / 拒绝编译）** — 承认硬边的条件不是"看起来从 P 来"，而是"排除了所有替代来源"。验证失败时降级为 suspected 或直接拒绝编译。对不可逆副作用（如加/删播放列表）欠确定时**拒绝产出可执行图**，而不是把选择丢给运行时 LLM（运行时模型证据比分析时更少）。
3. **非相邻生产者扫描 + 审计证据元组** — 每条硬边带 ⟨consumer, arg_path, value, producer, exclusions⟩，可逐条审计。RESTler 已做过 producer–consumer 推断，本文增量是"排除替代来源 + 排除失败时明确弃权"。
4. **实现为冻结的 skill 而非训练模型** — 编译器 v1 是一个版本化的 LLM 指令包（skill），声言在五个对抗审计 pass 后冻结。每执行一次都记录 (cluster, workflow, evidence) 三元组，供未来学习的编译器训练。引擎无关。

## 3. 实验怎么设计的？

### 数据集
- **T1**：模板生成的任务对话，九个旅行域，参考计划是可执行代码。13,500 段对话（60 模板/域族），分 15 train / 5 val / 40 test。**只用训练划分**：adapter 转换 3,375 段对话（14,250 计划，零解析失败），提取 def–use 依赖图 → 22,850 边去重成 **15,775** 条 (conversation, producer, consumer)。
- **AppWorld**：可执行基准，九个应用、457 个 API，56 个重复场景各实例化三次。**记录参数但不记录输出** → 值不透明（value-opaque）机制。
- **Hermes-Function-Calling-v1**：单轮函数调用语料，压测参数-schema 归一化（负结果）。

### 基线方法（依赖推断对比）
- **adjacency**（相邻对）：0.584 精确率——近一半边是偶然顺序。
- **all-pairs**（A<B）：0.231 精确率。
- **recurrence**（重复，directly-follows 频度阈值化，Heuristics Miner 类）：adjacent candidate 下 0.617 精确率 / 0.712 F1。
- **机械化参数级规则**（确定性、无模型）：0.928 精确率 / 0.943 召回 / 0.936 F1。
- **编译器 skill**（LLM 盲跑）：0.992 精确率（250 边，单次未审计 run）。

### 评估指标
- **依赖恢复精确率/召回/F1**（T1 def–use 边、AppWorld 值匹配边）
- **最小性**：观测调用 vs 运行时调用
- **确定性**：残余 LLM 节点数
- **泛化**：leave-one-out 执行（被留出的实例上跑编译器只允许其他两实例展现的分支）
- **可审计性**：结构性（证据元组）
- **移除率**：跨全部 56 场景的 schema-discovery + 字节相同重复占比

### 主要结果
- **依赖恢复**：机械化规则 0.928/0.943（15,775 边）；对比 adjacency 0.711 F1、recurrence(adjacent) 0.712 F1。编译器 skill 盲跑 0.992（250 边）。AppWorld 重放参考 563 条 token 边，同应用末次登录规则 0.993 精确率 / 0.970 召回。
- **核心自曝（消融揭示）**：固定排除过滤器、消融归属步骤——随机选幸存者精确率从 0.928 跌到 0.403，选最早跌到 0.146。**在本语料上排除过滤器近乎空转（均值 8.2 个候选幸存），真正起作用的是"选最近的幸存者"（recency），不是排除法**。排除纪律只由 skill 行使，而 skill 只有一个未审计 run 支撑。所以 0.928 证明的是"参数级共指 + 近因恢复依赖"，不是"排除法"本身。
- **Venmo 意图**：观测 34 次调用 → 11 次运行时调用（3、3、5）。恢复 token 依赖为硬边、恢复非相邻凭证边（9 次调用前）、留下收款人解析为 llm_or_dynamic 分支。leave-one-out 下 15/21 状态测试，失败折（接收人在 phone 目录、训练对只展现 search_friends 分支）正确升级而非行动。
- **Spotify/Todoist 意图**：观测 106 次调用；36 个 api_docs 查询（34%）移除后 70，再删 6 个死读 + 5 个重试/分页 → 59 逻辑活动；更严的重试规则 → 45。**但"每首歌是加进还是移出播放列表"方向欠确定**（三个实例都读了 add 和 remove 文档，无调用记录方向），两个相反不可逆副作用 → **编译器拒绝产出可执行图**。
- **整库移除率**：56 场景中位数 51.4%（IQR 41.9–74.1%，范围 12.1–99.3%）；51/56 超过 30%，33/56 超过 50%。
- **意图发现**：purity 0.930、ARI 0.235、NMI 0.668——高纯度低 ARI 是"比参考标签系统性地更细"的特征。**但该划分无法从发布语料复现**（论文明确承认 discovery 是最弱组件）。

## 4. 消融实验与结论

### 消融设计
本文的消融不是删组件，而是**隔离"归属"与"排除"两个决策的贡献**：固定排除过滤器（drop 携带 ref 的候选），只变换候选选择策略——most recent survivor / random survivor / second-most-recent / earliest / all survivors。另在 AppWorld 上做 token 归属消融（first login any app / nearest login any app / all prior logins / same-app last login）。

### 关键结论
- **指标不宽容**：随机选幸存者精确率 0.928→0.403，说明高分不是指标放水。
- **准确性来源出乎意料**：动作的不是排除法（排除过滤器近乎空转），而是**先近幸存者选择**。机械化规则应描述为"most recent survivor"而非"排除测试"。排除纪律是 skill 的贡献，机械化测不到它。
- **AppWorld 自洽性**：注入器偏好同应用 token，所以 app-blind 规则必然分数更低——0.993 是自洽性检查 + 消融，不是独立证明；"两语料收敛"的旧推断站不住（0.928 与 0.993 的 Wilson 区间不重叠）。
- **意图发现**：高纯度 + 低 ARI + 中 NMI = 划分比九类参考标签更细（原子域 → 模板级任务），不是错误率。

## 5. 借鉴价值

### 对该领域的贡献
为 trace→skill 谱系补上**"编译成可执行工作流"这一明确的工程朝向**。既有的 SkillDisCo（结构抽象）、MIND-Skill（质量约束）、Skill-α（RL 编辑）产出的是**还要 LLM 运行时解释的文本/结构技能**；TraceCompiler 产出的是**可执行、接近确定性的程序**，把有证据支撑的决策真正搬出模型运行时。它强调的"参数级排除法 + 明确弃权"正是前述方法共同的归因痛点的一个可执行解法。

### 横向对比
- **vs SkillDisCo（PFSM 结构蒸馏）**：SkillDisCo 在 FSM 环境从**成功**轨迹蒸馏控制流子图，不验证参数溯源；TraceCompiler 在**噪声**对话日志上按数据流验证依赖，且明确拒绝欠确定的不可逆副作用。一个是"可执行结构"，一个是"证据审计的工作流"。
- **vs MIND-Skill（多智能体归纳+演绎）**：MIND-Skill 用重建/结果/rubric 损失保证提炼质量；TraceCompiler 用依赖验证 + 机械一致性保证编译正确。都处理"从轨迹提炼"，一个保语义保真度、一个保执行正确性。
- **vs Skill-α（RL 顺序编辑）**：Skill-α 学习如何编辑技能文本；TraceCompiler 把技能当**可编译程序**而非文本，关注意图复用与确定性。
- **vs 工作流记忆族（AWM/WISE-Flow/WorkflowGen/Memp）**：那些把流程作上下文交回给 LLM 运行时；TraceCompiler 编译掉有证据的决策。更近的 PreAct 也从单条 GUI 轨迹编译状态机，但无跨轨迹合并、无参数溯源、无拒绝编译。
- **vs 流程挖掘（GRADE/AgentTrails）**：那些给依赖边"打分"（observed/declared/inferred）；TraceCompiler 加的是**充分性标准**——边会被执行，所以必须排除所有替代来源，失败则弃权。

### 局限性（论文自曝得非常诚实）
1. **无 56 场景的 compile/decline 率** — 只有两个用例研究，adoption 相关的"编译器多常拒绝"率未报告。**这是最便宜的补做实验**。
2. **无运行时 IR 解释器** — Venmo 结果是手抄进模拟器得出的，不可扩展；端到端正确率无法在 56 场景上测。
3. **核心数字的归属存疑** — 0.928 靠 recency 而非排除法；排除纪律只有一次未审计 skill run 支撑。
4. **意图发现不可复现** — 参考划分在另一序列化上跑的，无法从发布语料复现。
5. **无净效率结果** — 测了调用削减但没测离线编译成本，无 break-even 点。
6. **无语义保真证明** — 验证是 schema + 结构一致性 + 单意图状态测试，规模差异重放是未来工作。
7. **无工作流版本化/失效/契约监控** — API 变更会把"自愈事件"变成"静默错误行为"。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[20_Research/Papers/AgentSkill/SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]]（结构抽象，PFSM 子图蒸馏）
- [[20_Research/Papers/AgentSkill/MIND-Skill_Quality-Guaranteed_Skill_Generation_via_Multi-Agent_Induction_and_Deduction|MIND-Skill]]（多智能体归纳+演绎，质量约束）
- [[20_Research/Papers/AgentSkill/Skill-Alpha_Progressive_Agent_Skill_Generation|Skill-α]]（RL 顺序编辑技能）
- [[20_Research/Papers/AgentSkill/Inducing_Reasoning_Primitives_from_Agent_Traces|Inducing Reasoning Primitives]]（从轨迹归纳推理原语）

### 对比分析

| 对比维度 | TraceCompiler（本文） | SkillDisCo | MIND-Skill | Skill-α |
|----------|---------------------|------------|------------|---------|
| 核心问题 | 把重复轨迹**编译成可执行、确定性工作流** | 从成功轨迹蒸馏可执行控制流子图 | 从轨迹**提炼**质量保证的技能文本 | 从异构证据**学习编辑**出好技能 |
| 方法范式 | 意图聚类 + 参数级排除法依赖验证 + 编译 | PFSM 子图启发式流水线 | 双智能体归纳+演绎 + TextGrad 多损失 | RL 顺序编辑 + rollback reward |
| 产出物 | **可执行程序**（运行时少用 LLM） | 可执行结构（FSM 子图） | 技能文本（describe → plan code） | 技能文本/代码 |
| 归因解法 | **排除法**：值是唯一可归因才承认为硬边；否则 suspected/拒绝编译 | 结构抽象（成功轨迹） | 重建损失（skill 单独重建轨迹） | 逐编辑回滚奖励 |
| 监督信号 | 无标签、无参考答案（自监督聚类 + 依赖验证） | 成功轨迹 + 结构约束 | reconstruction/outcome/rubric 损失 | rollback reward（验证器对比） |
| 实验场景 | T1 + AppWorld + Hermes（依赖恢复、2 用例、LEO 执行） | ALFWorld + WebArena | MIND-Skill-Bench + 多任务 | CL-Bench + SpreadsheetBench + tau2 |
| 关系 | 工程朝向最彻底——把"技能"当程序编译 | 同属 trace→skill 谱系，产出最接近 | 同谱系，重语义保真 | 同谱系，重编辑学习 |

### 位置定位
- **本文在领域中的位置**：**工程朝向的收敛者/最激进者**——把 trace→skill 推向"可执行确定性程序"，而非"还要 LLM 解释的文本技能"。补上归因痛点的一个可执行解法（依赖验证 + 排除法 + 弃权）。
- **与已有论文的演进关系**：SkillDisCo（结构抽象）→ MIND-Skill（质量约束）→ Skill-α（RL 编辑）→ TraceCompiler（**编译 + 依赖验证**），是归因解法从"结构/质量/奖励"到"参数级排除法"的第四岔。它跟 SkillDisCo 共享"可执行"诉求，但把"可执行"从 FSM 环境推到了噪声对话日志。
- **后续研究方向**：① 把 TraceCompiler 的排除法/证据元组嫁接回正向提炼（如给 Skill-α 的 reward 加"依赖可验证性"）；② 补 56 场景 compile/decline 率与运行时 IR 解释器；③ 与 MIND-Skill 的 deduction（skill 重建轨迹）结合，用"重建是否产生同样的依赖结构"做质量校验。

## 我的评价

**8.4/10** — 把"重复轨迹重用"重铸为编译问题，用参数级排除法依赖验证给 trace→skill 谱系补上"可执行确定性"这一明确朝向，且对依赖恢复的"排除法 vs 近因"自曝得极诚实。局限在用例少、无 compile/decline 率、无运行时解释器、意图发现不可复现、无净效率结论。

## 相关论文
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — 对比：结构抽象 vs 依赖验证；本文引用（SkillDisCo 不验证参数溯源）
- [[MIND-Skill_Quality-Guaranteed_Skill_Generation_via_Multi-Agent_Induction_and_Deduction|MIND-Skill]] — 对比：质量约束 vs 执行正确性
- [[Skill-Alpha_Progressive_Agent_Skill_Generation|Skill-α]] — 对比：RL 编辑 vs 编译
- [[Inducing_Reasoning_Primitives_from_Agent_Traces|Inducing Reasoning Primitives]] — 相关：同从轨迹归纳

## 外部资源
- [arXiv](https://arxiv.org/abs/2608.02680)