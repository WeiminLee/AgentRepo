---
date: "2026-07-29"
paper_id: "2607.17352"
title: "Self-Modifying Lean Proof Agents with Verifier-Grounded Benchmark Coevolution"
authors: "Yuqing Li, Zeguan Wu, Yu Gan, Junyu Liu"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - Lean-Proof-Agent
  - Self-Modifying
  - Benchmark-Coevolution
  - Verifier-Grounded
  - Automatic-Curriculum
  - Mutable-Workspace
related_papers: []
quality_score: "7.8/10"
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# Self-Modifying Lean Proof Agents with Verifier-Grounded Benchmark Coevolution

## 核心信息
- **论文ID**：arXiv:2607.17352
- **作者**：Yuqing Li, Zeguan Wu, Yu Gan, Junyu Liu
- **机构**：University of Pittsburgh（Junyu Liu 兼 Caltech）
- **发布时间**：2026-07-19
- **会议/期刊**：预印本（cs.AI）
- **链接**：[arXiv](https://arxiv.org/abs/2607.17352) | [PDF](https://arxiv.org/pdf/2607.17352)

## 摘要翻译

### 英文摘要
Designing effective Lean proof agents is a central challenge in formal mathematical reasoning. While one line of work builds stronger Lean-oriented provers, recent perspectives emphasize that theorem-proving agents also need better workflows around Lean … We present a self-evolving Lean proof agent in which a small fixed, trusted runtime wraps a fully mutable workspace — the proof workflow, prompts, and tools. Unlike most self-evolving agent systems, which optimize against an externally supplied, fixed benchmark, our system coevolves the agent and its benchmark. … All evolution stays inside a Lean-grounded verification loop: however the agent rewrites itself, a success counts only when its behavior yields Lean-verified proofs under a trusted snapshot.

### 中文翻译
设计有效的 Lean 证明 agent 是形式化数学推理的核心挑战。一条线建更强 Lean prover；近年视角强调证明 agent 还需围绕 Lean 的更好工作流（如何分解证明义务、用工具与编译器反馈、诊断失败、修复证明、维护结构化证明上下文）。受代码级自进化 agent 启发，作者研究这些工作流能否被**进化**而非手工设计。提出自进化 Lean 证明 agent：小型固定可信运行时包裹**完全可变工作区**（证明工作流、prompt、工具）。与多数对着外部固定 benchmark 优化的自进化系统不同，本系统**agent 与 benchmark 共演化**——代间最高分 agent（champion）通过 mastery-throttled 课程更新修订活跃任务分布，仅当当前级别被掌握后才引入更难证明义务；single-anchor 重校在更新 benchmark 上重跑 champion 使难度上升时分数仍可比较。所有进化留在 Lean-grounded 验证循环内：无论 agent 如何重写自己，只有当其行为在可信快照下产出 Lean 验证证明时才算成功。每次求解尝试须发出机器可读、Lean-grounded 的证明上下文，其表示可演化但 groundedness 被强制。held-out miniF2F 测试：最佳共演化 agent 45.1% vs seed 12.7% vs 最佳固定 benchmark 基线 32.0%。

### 核心要点提炼
- **研究背景**：Lean 证明 agent 的瓶颈不仅在 prover 强度，还在围绕 Lean 的工作流（LEAP/Goedel-Architect 靠手工设计工作流，Goedel-Architect miniF2F-test 99.2%）。
- **研究动机**：工作流能否被进化而非手工设计？且固定 benchmark 在 Lean 域有问题——太难则大部分评估失败无选择信号，易则很快饱和。
- **核心方法**：固定可信运行时 + 可变工作区 + champion 驱动 benchmark 共演化（mastery-throttled 自硬化课程 + single-anchor 重校）+ Lean-grounded 证明上下文契约（表示自由、groundedness 强制）。
- **主要结果**：held-out miniF2F 12.7% → 45.1%（共演化）vs 32.0%（固定 benchmark）；难度系数 1.00 → 3.17。
- **研究意义**：把代码级自进化（DGM/Hyperagents）迁移到 Lean；引入 agent-benchmark 共演化；固定验证器 + 共演化难度分布（区别于 RQGM 共演化成功判据）。

## 研究背景与动机

### 领域现状
- 一条线：建更强 Lean prover（专门模型/tactic/搜索）。
- 另一条线（workflow-centered）：LEAP（AND-OR DAG 中间引理）、Goedel-Architect（blueprint 依赖图迭代精化，miniF2F-test 99.2%）——证明工作流本身是性能主要决定子，但靠**手工设计静态工作流**。

### 现有方法的局限性
- 自进化 agent（DGM/Hyperagents）多对着**外部固定 benchmark** 演化 agent。
- 固定 benchmark 在 Lean 域尤其问题：seed 仅 12.7% held-out，几乎解不出竞赛级（AMC/AIME/IMO）——太难则大部分评估失败无选择信号；易则很快饱和若不硬化。

### 研究动机
若不给 Lean 证明 agent 精心手工设计的工作流，它能为自己进化出什么证明工作流？且用**共演化 benchmark** 提供"开始可处理、随能力提升自硬化"的选择信号。

## 研究问题

能否把代码级自进化（DGM/Hyperagents）迁移到 Lean 证明工作流，并用 agent-benchmark 共演化（固定验证器 + 自硬化难度分布）在保持 Lean-grounded 验证下提升 held-out 泛化？

## 方法概述

### 核心思想
固定可信运行时（Lean 验证/评估/benchmark 管理/证明上下文校验，留在进化搜索外）包裹可变工作区（证明工作流 + meta 级适应逻辑，唯一进化对象）。champion 驱动 benchmark 自硬化；Lean 作固定可信 substrate 检查正确性，改进对象是其周围的 agent 证明工作流。

### 方法框架

#### 整体架构：champion 驱动 agent-benchmark 共演化

![[2607.17352_system_overview_page1.png|800]]]]

> 图1：champion 驱动的 agent-benchmark 共演化。seed agent 产生 G1 子代流入共享 archive；最强子代成 champion，种子下一代（G2）并驱动 benchmark 更新。候选问题池分难度级（L1 单 tactic 引理 / L2 miniF2F valid / L3 PutnamBench）。champion 达更新阈值后，已掌握任务退休，被同级新任务或（该级掌握后）更难级任务替换。single-anchor 重校：champion 在更新 benchmark 上重跑，使其归一化分数等价（如 0.39×1 = 0.32×c → c=1.24）。

#### 可变工作区与进化接口
- **代码有效性 ≠ 证明成功**：变异 agent 先过代码级 stage（基本执行 + smoke test 确认工作流跑通并返回预期接口），通过则准入评估但**不标记任何定理已解**——是否解决仅由可信运行时在可信 Lean 快照下重验证决定。
- seed agent 故意极简（单次证明尝试、单次检查、无修复/搜索/分解），使后续修复/搜索/证明上下文结构可归因于自进化而非手工设计。

#### 证明上下文契约（表示自由，groundedness 强制）
- **Part A 契约**：每次尝试返回 `{ok, proof_body, proof_context}`；proof_context 记录数学结构（claim/lemma/subgoal/依赖/如何支撑最终定理）。标 solved 的项必须有 Lean 验证证据支撑。原则：**表示灵活，groundedness 强制**。
- **Part B 可信重验证 + 防伪造**：① 最终分忽略所有可变代码自报，固定运行时独立重验证；② 拒绝 proof_body 顶层 Lean 命令（防替换无关定理）；③ 证书消毒（proof-context 项仅在其 Lean 证据过可信验证后标 solved）；④ 不可变运行时文件与验证器配置防篡改；⑤ 可变入口在隔离 worker 进程跑复制工作区；⑥ 拒绝 `sorry`/`admit`。

#### 共演化 benchmark
- 候选池分 L1<L2<L3（seed 在 L1 大量成功、L3 低成功）。
- champion 达更新阈值（原始求解率 > γ=0.30）才更新；否则 benchmark 不变。
- 退休条件：被该代所有评估 agent 解决的任务；每代最多退 κ 个。
- 替换级由 champion 当前级求解率 $m_\ell$ 决定：$m_\ell\ge\tau$（0.70）→ 用下一级 $\ell+1$ 任务替换；否则同级新任务。新插入任务视为未解直到后续代评估——**自节流**：一级只有在 champion 级掌握率高时才毕业，重复替换降低测得掌握率，防 benchmark 突然硬化。
- **single-anchor 重校**：难度系数乘性更新 $c_{t+1}=c_t\cdot\frac{r_t}{\max(r_{t+1},\epsilon)}$，$c_0=1$；归一化分 $q=r\times c$。champion 归一化分跨重校保留（它是锚），使不同难度 benchmark 上的 agent 在同一尺度比较。

#### 代内父选择
DGM 式权重 $w=\max(q,0)\cdot\frac{1}{1+n_c}$（$q$=难度归一化分，$n_c$=子代数含 pending）；按 $\propto w$ 有放回采样。within-generation streaming：每个被接受子代评估后即归档并立即成为同代后续尝试的父候选。

### 关键创新

1. **agent-benchmark 共演化（固定验证器 + 自硬化难度分布）**——区别于 RQGM（共演化成功判据），本文保持判据固定（Lean）、共演化难度分布；mastery-throttled 课程 + single-anchor 重校使分数跨难度可比。
2. **固定可信运行时 + 完全可变工作区**——代码有效性 ≠ 证明成功，进化对象是工作流而非验证器。
3. **表示自由、groundedness 强制的证明上下文契约**——可变 agent 可重写表示，但 solved 必须有 Lean 证据；六层防伪造。
4. **DGM/Hyperagents 迁移到 Lean 证明工作流**——把代码级自进化迁移到形式化数学，meta 级修改过程本身可编辑。

## 实验结果

### 设置
- 活跃 benchmark 76 任务，分 L1（单 tactic 热身引理）/L2（miniF2F）/L3（PutnamBench）。
- 固定 held-out miniF2F test split 244 题（ disjoint，不用于训练）作稳定 yardstick。
- 共演化 run 与固定 benchmark 基线各 15 活跃代。

### 主要结果

#### held-out miniF2F test 求解率（Table 1）

| Gen | 0 | 2 | 4 | 5 | 9 | 10 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|
| Solve rate | 12.7% | 38.9% | 29.9% | 29.9% | 11.9% | 25.4% | 40.6% | 25.4% | **45.1%** |
| Agent | seed | c12 | c26 | c39 | c52 | c86 | c99 | c141 | c144 |

- 求解率非单调（选择优化活跃 benchmark 分而非 held-out）；难度系数 1.00 → 3.17。

#### 固定 vs 共演化 benchmark
- 固定 benchmark 基线最高两个 agent held-out：32.0% 与 26.6%。
- 共演化最佳 45.1%，高于任一固定基线。
- 固定 benchmark 早期掌握后进化压力变弱：解了稳定子集后，后续变异主要选"保持/略改同问题性能"，不退已掌握任务、不引入更难，迫使能力拓宽的信号缺失——代码一直在改但围绕同一窄解集，限制 held-out 泛化。

#### 工作流自修改
- **高分工作流是 repair-centered 而非 decomposition-centered**：接受 lineage 多保留紧凑 Lean-error 修复循环（生成完整证明→跑 Lean→用错误信息与引理名检查→有界反馈重试）。
- decomposition 工作流在搜索中出现（mutation trace 反复推理 blueprint/subgoal/隔离子引理验证/更深证明上下文树），但**gap 在"推理到 vs shipped"**——多个 agent 判断改动太大/风险高，回退到 label-only 节点/退化 whole-theorem 节点/常规修复机制。
- 该行为在稀疏目标下理性：若只奖励最终 Lean-checked 定理，紧凑 proof body + 编译器反馈修复常比构造检查中间证明节点更划算。

### 实验结果图

![[2607.17352_evolution_tree_page1.png|700]]]]

> 图2：进化树/工作流自修改——接受 lineage 的工作流结构演化，repair-centered 模式胜出。

## 深度分析

### 研究价值评估

#### 理论贡献
- **agent-benchmark 共演化（固定验证器 + 自硬化难度）**：区别于 RQGM 共演化判据，提出保持判据固定、共演化难度分布；mastery-throttled + single-anchor 重校。
- **表示自由/groundedness 强制契约**：可变表示 + 强制 Lean grounding + 六层防伪造，解决"自重写 agent 不能自报数学成功"。
- **DGM/Hyperagents → Lean**：代码级自进化迁移到形式化证明工作流。

#### 实际应用价值
- 形式化数学推理 agent；可迁移到其他"有固定可信验证器"的域。
- 自动课程（自硬化 benchmark）思想可用于任何"难易两难"的自进化域。

#### 领域影响
- 短期：为 Lean 证明 agent 工作流进化提供范式；held-out 12.7%→45.1%。
- 中期：agent-benchmark 共演化是固定 benchmark 自进化的改进方向。
- 长期：与 RQGM（共演化判据）形成"共演化什么"的两极对照。

### 方法优势详解
1. **自硬化课程**：开始可处理（有选择信号），随能力提升硬化（不饱和）——解决固定 benchmark 的两难。
2. **groundedness 强制**：表示可演化但 solved 必须 Lean 验证 + 六层防伪造，自重写 agent 不可自报。
3. **代码有效性 ≠ 证明成功**：进化对象是工作流，验证器固定可信。

### 局限性分析
1. **held-out 非单调**：选择优化活跃 benchmark 分，held-out 涨落；最佳 45.1% 但中间代有 11.9%。
2. **decomposition 工作流难 shipped**：稀疏目标下 agent 理性回退 repair-centered，更复杂工作流难被选择奖励。
3. **champion 驱动 benchmark 更新是固定规则**：长期目标让 agent 自提更难形式问题，本文是有界第一步。
4. **规模有限**：15 代、76 任务活跃 benchmark、244 held-out；更大规模待验证。

### 适用性与场景分析
- **适用**：有固定可信验证器的域（Lean/Coq/代码单元测试）；难易两难的自进化（太难无信号、易饱和）。
- **不适用**：无固定可信验证器的开放任务；验证器本身需进化的场景（那是 RQGM 范式）。

## 与相关论文对比

### [[The_Red_Queen_Gödel_Machine_Co-Evolving_Agents_and_Their_Evaluators|RQGM]] - 对照
- **差异**：RQGM 共演化**成功判据**（评估器与 agent 一起进化）；本文保持判据固定（Lean）、共演化**难度分布**。
- **互补**：二者是"共演化什么"的两极——判据 vs 难度；适用域不同（判据需进化 vs 有固定可信验证器）。

### DGM / Hyperagents - 基础
- DGM 代码级自进化；Hyperagents 区分 task agent 与可编辑 meta agent。本文迁移到 Lean + 引入 benchmark 共演化。

### [[Mako_A_Self-Evolving_Agentic_Operating_System_for_Autonomous_Web_Exploitation|Mako]] - 对比
- **差异**：Mako 能力可加不删 + 固定 benchmark（XBOW-104）；本文 benchmark 自硬化共演化。
- **互补**：Mako 的"能力在被证明时准入"与本文"Lean-grounded solved"都是验证驱动；本文额外解决固定 benchmark 饱和问题。

### [[Self-Authored_Verification_Is_Unreliable_in_Heuristic_Self-Improving_Agents|SEAL]] - 互补
- **差异**：本文验证器固定可信（Lean），无 self-authored 风险；SEAL 警告内生验证不可靠。
- **互补**：本文反衬"有可信验证器的域自进化安全"；Lean 即 SEAL 呼吁的外生接受信号。

### 对比总结
本文独特处：agent-benchmark 共演化（固定验证器 + 自硬化难度）+ 表示自由/groundedness 强制契约 + DGM→Lean 迁移，是 L4 在形式化证明域的强证据，与 RQGM 形成"共演化什么"两极。

## 技术路线定位

### 所属技术路线
本文属于 **"L4 代码/工作流自进化"** 路线，子方向为 **agent-benchmark 共演化 + 验证器 grounded 的可变工作区**。

### 技术路线发展历程
```
DGM(代码级自进化, 固定benchmark) → Hyperagents(meta可编辑)
   → 固定benchmark饱和问题 → 本文(Lean证明工作流自进化 + benchmark共演化, 固定验证器)
   ↕ RQGM(共演化判据) — 共演化什么的另一极
```

### 本文位置
- **承上**：继承 DGM/Hyperagents 代码级自进化 + LEAP/Goedel-Architect 工作流中心视角。
- **启下**：agent-benchmark 共演化（固定验证器 + 自硬化难度）是固定 benchmark 自进化的改进方向；与 RQGM 共演化判据形成两极。

## 未来工作建议

1. **agent 自提更难形式问题**：长期目标让 agent 自己提出更难形式化问题（本文是有界第一步）。
2. **奖励结构改进**：奖励中间证明节点以使 decomposition 工作流更可 shipped（缓解稀疏目标下 repair-centered 主导）。
3. **更大规模验证**：更多代、更大 benchmark、更强 backbone。
4. **与 RQGM 结合**：在验证器需进化的域用 RQGM，在验证器可信的域用本文共演化难度。

## 我的综合评价

### 价值评分
- **总体评分**：7.8/10 — 范式清晰（DGM→Lean + benchmark 共演化），groundedness 契约严谨，held-out 增益显著；held-out 非单调与 decomposition 难 shipped 是诚实短板。

| 评分维度 | 分数 | 评分理由 |
|---|---|---|
| 创新性 | 8/10 | DGM→Lean + agent-benchmark 共演化（固定验证器+自硬化难度）+ 表示自由/groundedness 强制 |
| 技术质量 | 8/10 | 可信运行时/可变工作区分离 + 六层防伪造 + 重校数学严谨 |
| 实验充分性 | 7/10 | 共演化 vs 固定基线对照 + held-out + 工作流分析；规模有限、held-out 非单调 |
| 写作质量 | 8/10 | 结构清晰，与 RQGM 对照明确 |
| 实用性 | 7/10 | Lean 证明 agent + 自动课程思想可迁移；decomposition 难 shipped 限制复杂工作流 |

### 突出亮点
- held-out 12.7% → 45.1%（共演化）vs 32.0%（固定基线），难度系数 1.00→3.17。
- 表示自由/groundedness 强制 + 六层防伪造。
- 与 RQGM 形成"共演化判据 vs 共演化难度"两极对照。

### 重点关注
- **固定 benchmark 饱和**：早期掌握后进化压力弱，limit held-out 泛化——共演化自硬化是解药。
- **repair-centered 胜出**：稀疏目标下 agent 理性回退，decomposition 难被选择奖励。

### 可借鉴点
- mastery-throttled 自硬化课程 + single-anchor 重校（使分数跨难度可比）。
- 代码有效性 ≠ 证明成功；进化对象与验证器分离。
- 表示自由/groundedness 强制契约。

### 批判性思考
- held-out 非单调（11.9%~45.1%），选择优化活跃分非 held-out。
- decomposition 工作流难 shipped，稀疏目标下 repair-centered 主导——奖励结构待改进。
- champion 驱动 benchmark 更新是固定规则，agent 自提问题未实现。
- 规模有限（15 代/76 活跃/244 held-out）。

## 我的笔记

%% 用户阅读后手动补充 %%

## 相关论文

### 直接相关
- [[The_Red_Queen_Gödel_Machine_Co-Evolving_Agents_and_Their_Evaluators|RQGM]] — 共演化判据 vs 共演化难度的两极
- [[Mako_A_Self-Evolving_Agentic_Operating_System_for_Autonomous_Web_Exploitation|Mako]] — 验证驱动自进化（fixed benchmark vs 共演化）
- [[Self-Authored_Verification_Is_Unreliable_in_Heuristic_Self-Improving_Agents|SEAL]] — Lean 即外生接受信号，反衬 verifier-free 域危险

### 背景相关
- DGM / Hyperagents — 代码级自进化基础
- LEAP / Goedel-Architect — 手工设计证明工作流

### 后续工作
- agent 自提更难问题、奖励中间证明节点、更大规模、与 RQGM 结合

## 外部资源
- arXiv：https://arxiv.org/abs/2607.17352
- 基准：miniF2F、PutnamBench
- 关键引用：DGM (2505.22954)、Hyperagents、RQGM (2606.26294)、LEAP、Goedel-Architect

> [!tip] 关键启示
> 把代码级自进化迁移到 Lean 证明工作流，用 agent-benchmark 共演化（固定可信验证器 + 自硬化难度分布）解决固定 benchmark 的"太难无信号/易饱和"两难；表示可自由演化，但 solved 必须由可信 Lean 验证——groundedness 强制，不可自报。

> [!warning] 注意事项
> - held-out 求解率非单调，选择优化活跃 benchmark 分而非 held-out
> - 稀疏目标下 repair-centered 工作流胜出，decomposition 难被选择奖励
> - champion 驱动 benchmark 更新是固定规则，agent 自提问题未实现

> [!success] 推荐指数
> ⭐⭐⭐⭐ 推荐。L4 在形式化证明域的强证据，与 RQGM 形成"共演化什么"两极对照；自动课程思想对"难易两难"自进化域有迁移价值。
