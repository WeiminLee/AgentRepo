---
date: "2026-07-29"
paper_id: "arXiv:2505.22954"
title: "Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents"
authors: "Jenny Zhang, Shengran Hu, Cong Lu, Robert Lange, Jeff Clune (UBC / Vector Institute / Sakana AI)"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - 递归自修改
  - L4-Harness
  - Open-Ended
  - Darwinian-Evolution
  - Self-Improving
  - Gödel-Machine
  - SWE-bench
  - Polyglot
quality_score: "8.5/10"
related_papers:
  - "arXiv:2506.13131"
  - "arXiv:2504.08048"
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents

## 核心信息
- **论文ID**：arXiv:2505.22954 (v3, 2026-03-12)
- **作者**：Jenny Zhang*, Shengran Hu*, Cong Lu, Robert Lange†, Jeff Clune† (*共同一作，†共同通讯)
- **机构**：University of British Columbia / Vector Institute / Sakana AI / Canada CIFAR AI Chair
- **发布时间**：2025-05-29 (v1)；v3 收录 ICLR 2026
- **会议/期刊**：**ICLR 2026 (Published as a conference paper)**
- **类别**：cs.AI
- **链接**：[arXiv abs](https://arxiv.org/abs/2505.22954) | [HTML](https://arxiv.org/html/2505.22954v3) | [PDF](https://arxiv.org/pdf/2505.22954) | [Code](https://github.com/jennyzzt/dgm)
- **引用**：Schmidhuber (Gödel Machine, 2007) 的经验化实现；继承 FunSearch / OMNI / ADAS 路线

## 摘要翻译

### 英文摘要
> Most of today's AI systems are constrained by human-designed, fixed architectures and cannot autonomously and continuously improve themselves. … The Gödel machine proposed a theoretical alternative: a self-improving AI that repeatedly modifies itself in a provably beneficial manner. Unfortunately, proving that most changes are net beneficial is impossible in practice. We introduce the Darwin Gödel Machine (DGM), a novel self-improving system that iteratively modifies its own code (thereby also improving its ability to modify its own codebase) and empirically validates each change using coding benchmarks. Inspired by Darwinian evolution and open-endedness research, the DGM grows an archive of generated coding agents. … Empirically, the DGM automatically improves its coding capabilities (e.g., better code editing tools, long-context window management, peer-review mechanisms), increasing performance on SWE-bench from 20.0% to 50.0%, and on Polyglot from 14.2% to 30.7%. All experiments were done with safety precautions (e.g., sandboxing, human oversight).

### 中文翻译
当今 AI 系统大多受限于人类设计、固定架构，无法自主持续地自我改进。Schmidhuber 提出的 Gödel Machine 构想了一种自指、自改进的求解器，要求每一次自修改都被**形式化证明**是有益的；然而在实践里，要证明对 AI 系统的任意修改净有益是不可能的前提。本文提出 **Darwin Gödel Machine（DGM）**：一种以**经验验证**取代形式化证明的自改进系统——它迭代地修改自身代码（从而同时提升"修改自身代码库"的能力），并用代码基准测试实证校验每一次改动。受达尔文演化与开放式（open-endedness）研究启发，DGM 维护一个**agent 档案**，通过非零概率从任意历史 agent 分支，并行探索多条改进路径，形成一棵不断生长的、多样化、高质量的 agent 树。实验上，DGM 自动进化出更好的代码编辑工具、长上下文管理、peer-review 机制等，将 SWE-bench 性能从 20.0% 提升到 50.0%，Polyglot 从 14.2% 提升到 30.7%。所有实验均在沙箱隔离与人类监督下进行。

### 核心要点提炼
- **研究背景**：AI 系统架构被人工固定，无法递归自改进；Gödel Machine 因"形式化证明"假设不可行
- **研究动机**：用**经验基准验证**替代形式化证明，借鉴 Darwinian 演化 + open-endedness 维护 stepping stones
- **核心方法**：自修改阶段（选中 agent 分析基准日志→生成修改版本）→ 评估阶段（SWE-bench/Polyglot 通过才入档）；档案 + 非零概率父节点选择
- **主要结果**：SWE-bench 20.0%→50.0%；Polyglot 14.2%→30.7%；显著优于无自改进 / 无 open-ended 两个基线
- **研究意义**：首个由 FM 驱动、带 open-ended 探索的**自指自改进**系统，是 L4 递归自修改路线的标杆

## 研究背景与动机

### 领域现状
- 当前 LLM agent 的设计（prompt、CoT、反思、多智能体辩论、记忆、RAG、工具使用）大多为**人工组合**，受限于设计者的巧思
- 元学习（meta-learning）/ ADAS 等工作虽能自动搜索 agent 设计，但：① 依赖**固定**的 meta-agent；② 搜索空间由人预设；③ 下游任务性能提升**未必**转化为"更好地自修改"的能力
- Gödel Machine (Schmidhuber, 2007) 给出了理论上自指自改进的蓝图，但要求形式化证明自修改净有益——在通用 FM 系统上不可行

### 现有方法的局限性
- **ADAS / FunSearch 类**：meta-agent 固定，下游改进不反哺"改自身"的能力，未闭合递归自修改回路
- **Self-Refine / Agent-as-Judge 类**：单一系统同时解任务与改自身，但下游任务与"自改能力"未必对齐
- **Robeyns et al. 2025 (Hill-climbing 自改)**：始终从最新节点分支，一旦自修改破坏基础功能便难以恢复，易陷入局部最优
- **Gödel Machine 原始构想**：形式化证明假设过强，实践中不可用

### 研究动机
1. **用经验证据替代形式证明**：类似生物演化——突变不预先验证，而是产生、试错、选择
2. **维护 stepping stones**：suboptimal 但"有趣"的中间解可能在未来触发突破，避免 hill-climbing 陷入局部最优
3. **闭环自加速**：让"下游代码能力"与"自改能力"对齐——benchmark 提升 ⇒ 更会改自己 ⇒ 形成 self-accelerating 轨迹

## 研究问题

### 核心研究问题
> 能否构造一个由 FM 驱动、**自指地**修改自身代码库的 agent 系统，使其在公开代码基准上持续自我提升，并通过 open-ended 档案探索跨越局部最优，同时在沙箱与人类监督下保持安全可控？

## 方法概述

### 核心思想
DGM = **自指自改进的 coding agent** + **基于档案的 Darwinian open-ended 探索**。
- 用 Python（Turing-complete）写 agent 代码库；agent 既是**问题求解器**也是**自身代码的修改者**
- 每次自修改后用**代码基准**实证校验：通过才入档，丢弃无法编辑代码库的退化 agent
- 从档案中按"性能 ∝ / 子代数"的概率选父节点，**任何节点都有非零被选概率**——这是跳出局优的关键

### 方法框架

#### 整体架构

![[dgm_x1.png|800]]

> 图1：Darwin Gödel Machine 总览。DGM 交错执行**自修改**与**下游任务评估**，逐步构建一棵不断生长的 agent 档案树。档案中的 agent 通过 open-ended 探索被选中进行自修改。

#### 各模块详细说明

**模块1：自指自改进（Self-referential Self-improvement）**
- **功能**：agent 修改"自身代码库"（不含 open-ended 探索逻辑本身）以提升能力
- **输入**：父 agent 的代码库 + 自改进指令 + 基准评估日志
- **输出**：新 agent 的代码库（diff）
- **处理流程**：
  1. 父 agent 分析自身在基准上的评估日志
  2. 提出下一个应实现的功能（feature proposal）
  3. 将该 proposal 作为问题陈述，执行代码编辑生成新 agent
- **关键技术**：以 frozen FM (Claude 3.5 Sonnet New) 为大脑；Python Turing-complete 给出"任意可计算机器"的表达力
- **关键假设**：下游 coding benchmark ↑ ⇔ 自改进能力 ↑（因为自改进本身就是一个 coding 任务）

**模块2：基于种群的 Open-ended 探索**
- **功能**：维护 agent 档案，按演化原则选父分支
- **输入**：档案（所有历史 agent + 性能 + 子代数）
- **输出**：被选中的父 agent
- **处理流程**：
  1. 父节点选择概率 ≈ 正比于性能分数，反比于其已有子代数
  2. **所有节点保留非零选择概率**——任何改进路径在足够算力下都可达
  3. 新 agent 必须编译成功且保留 codebase-editing 能力才入档，否则丢弃
  4. 循环：父选择 → 自修改 → 评估 → 入档
- **关键技术**：Darwinian variation/selection/lineage preservation；open-endedness 的 stepping stones 原则
- **与 hill-climbing 的本质差异**：archived 解可作为很久之后的 stepping stone，而非只看当下最优

**模块3：评估与筛选**
- **功能**：用代码基准实证校验新 agent
- **输入**：新 agent 代码库
- **输出**：性能分数 + 是否入档
- **处理流程**（**staged evaluation**，节省算力）：
  1. 10 个任务：验证基础 codebase-editing 功能
  2. 通过 → 50 个任务（SWE-bench-verified-mini 或 Polyglot 随机子集）
  3. SWE-bench 上 ≥40% 且档案 top-2 → 再扩到 200 任务精确评估
- **关键技术**：staged evaluation cascade；pass@1（Polyglot 严格于 leaderboard 的 pass@2）

### 算法伪代码（精简）

```
Archive ← {a0}  # 单个初始 coding agent
for iteration in 1..N:
    parent ← SelectParent(Archive)  # 性能 ∝, 子代数 ∝⁻¹, 非零概率
    child  ← parent.SelfModify(own_logs, proposal)  # FM 编辑自身代码
    if child.compiles() and child.can_edit_codebase():
        score ← Evaluate(child, benchmark_subset)
        Archive.add(child, score)
```

### 关键创新

1. **经验验证替代形式化证明** — 让 Gödel Machine 从理论构想变为可工程实现的自改进系统
2. **档案 + 非零概率分支** — 任何历史 agent 都可作为 stepping stone，跳出 hill-climbing 局优；这是与 Robeyns et al. 2025 的核心差异
3. **下游能力 ⇔ 自改能力对齐** — 用 coding benchmark 同时度量二者，闭合自加速回路
4. **自指性** — 单一系统既是下游任务求解器，也是自身代码库的修改者，无需固定 meta-agent

## 实验结果

### 数据集

| 基准 | 语言 | 任务规模 | 评估方式 | 特点 |
|------|------|----------|----------|------|
| SWE-bench Verified | Python | 500 题（人筛可解子集） | staged: 10→60→200 | 多文件编辑；主流基准，疑似进入 FM 训练集 |
| Polyglot | C++/Rust/Python 等 | 多语言 | pass@1（严格于 leaderboard pass@2） | 单文件从零实现；更 niche，对比 Aider |

### 实验设置

- **基线方法**：
  1. **DGM w/o self-improve**：meta-agent 固定为 base agent（复刻 ADAS 思路）
  2. **DGM w/o open-ended exploration**：移除档案，始终从"最新可用" agent 自改
  3. **DGM Greedy**：父节点恒选最优（复刻 Robeyns et al. 2025）
  4. **人工方案**：SWE-bench 已验证开源 SoTA；Polyglot 用 Aider
- **评估指标**：任务解决率 (%)
- **实验环境**：
  - 80 iterations / run；SWE-bench 并行 2 路，Polyglot 并行 4 路
  - 自修改用 Claude 3.5 Sonnet (New)；SWE-bench 评估用 Claude 3.5 Sonnet (New)，Polyglot 评估用 o3-mini
  - 单次 SWE-bench run ≈ **2 周**，API 成本高昂

### 主要结果

| 方法 | SWE-bench | Polyglot (full) |
|------|-----------|-----------------|
| **DGM (本文)** | **50.0%** | **30.7%** (子集 38.0%) |
| DGM w/o Open-ended | 23.0% | 14.0% |
| DGM w/o Self-improve | 39.0% | 28.0% |
| DGM Greedy | 39.7% | 30.0% |
| 人工开源 SoTA / Aider | 持平 (SWE-bench) | 远超 Aider (Polyglot) |

> 注：DGM 在 SWE-bench 上追平已验证开源 SoTA；Polyglot 从低于 Aider 起步，最终远超 Aider。但仍**落后于闭源 SoTA**。

![[dgm_x2.png|800]]

> 图2：DGM 在 SWE-bench (左) 与 Polyglot (右) 上的自改进曲线。两个基线（无自改进 / 无 open-ended）均显著劣于完整 DGM，证明两要素缺一不可。

### 关键自进化发现（SWE-bench 最优 agent 沿革）
DGM 自动发现的关键功能（非人工设计）：
1. **Non-empty patch validation and retry** — 空补丁重试
2. **More granular file viewing via lines** — 按行查看（而非整文件）
3. **More granular file editing via string replacement** — 按字符串替换编辑
4. **Auto-summarize on context limit** — 长上下文自动摘要管理
5. **Multiple patch generations and ranking** — 生成多补丁并排序
6. **History-aware patch generation** — 考虑历史尝试的补丁生成
7. （Polyglot 上）peer-review 机制等

![[dgm_x3.png|800]]

> 图3：DGM 在 SWE-bench 上的 agent 档案树（左）与进度曲线（右）。节点颜色=性能，边=自修改父子关系。**许多创新路径穿越低性能节点**（如 node 24 触发后续爆炸式创新），印证 open-ended 价值。最优 lineage 包含两次性能下沉，说明 stepping stones 远胜贪心。

### 迁移与泛化实验

![[dgm_x4.png|800]]

> 图4：DGM 发现的 agent 跨模型 / 跨基准 / 跨编程语言迁移。SWE-bench 上进化的最优 agent 迁移到 Polyglot 达 28.9%（基线 14.2%）；用 o3-mini 评估时 base 23.0% → DGM agent 33.0%；Claude 3.7 Sonnet 时 19.0% → 59.5%。

### 消融与分析
- **DGM Greedy（贪心父选择）**：39.7% / 30.0% — 显著低于完整 DGM 的 50.0% / 38.0%，证明"非零概率从任意历史节点分支"是跳出局优的关键
- **基础功能保留率**：DGM 51.3% vs 两个基线均 32.5% — open-ended + 自改进协同提升 agent 不退化率
- **稳定性**：Polyglot 3 次独立 run，mean 40.7%，std 2.3%
- **安全**：全程沙箱隔离 + 严格时限 + 限定自改 Python 代码库 + 完整 lineage 可审计；未发现恶意行为；初步探索用 DGM 抑制 FM 幻觉（Appendix H）

## 深度分析

### 研究价值评估

#### 理论贡献
- **Gödel Machine 的工程化实现**：首次把"自指自改进 + 可证明有益"松绑为"自指自改进 + 经验证有益"，使递归自修改从理论走向可复现实验
- **open-endedness 闭环**：把 open-endedness 研究（quality-diversity、intrinsic motivation、stepping stones）引入**自改进 agent** 搜索，闭合"下游能力 ↔ 自改能力"回路
- **可进化性（evolvability）实证**：印证"演化出更善于演化的系统"这一生物学直觉在 agent 自改进中同样成立

#### 实际应用价值
- **自动化 agent 设计**：替代人工调 prompt / 工具 / workflow，释放工程师精力
- **可迁移的 agent 构件**：跨 FM、跨基准、跨语言均有效，非 benchmark-specific 过拟合
- **安全自改进范式**：沙箱 + 可审计 lineage + 限定自改范围，为更强自改进系统提供安全模板

#### 领域影响
- **短期**：推动 coding agent 自动设计工业化；为 SWE-bench/Polyglot 提供新 SoTA 基线
- **中期**：激发"自改进 + open-ended"组合范式在更多领域（视觉、写作）的尝试
- **长期**：是通往 AI-Generating Algorithms (AI-GA) 的关键砖石，可能催化自加速轨迹
- **潜在变革**：若扩展到重写自身训练脚本，则逼近真正的递归自改进 AI

### 方法优势详解

#### 优势1：经验验证替代形式证明
- **技术基础**：coding benchmark 可自动、可重复、可量化
- **实验验证**：SWE-bench 20%→50%，Polyglot 14.2%→30.7%
- **对比**：Gödel Machine 原构想因形式证明不可行而停滞；DGM 走出实践路径

#### 优势2：open-ended 档案 + 非零分支概率
- **技术基础**：性能 ∝ / 子代数 ∝⁻¹ 的选择 + 非零保底概率
- **实验验证**：DGM Greedy 仅 39.7%，完整 DGM 50.0%；档案树显示关键创新来自低性能节点（node 24）
- **对比**：hill-climbing（Robeyns 2025）易陷入局优且一旦退化即崩

#### 优势3：自指性
- **技术基础**：单一 Python 代码库既是问题求解器又是自改目标
- **实验验证**：自改进 agent 持续提升，无自改进基线很快饱和
- **对比**：ADAS 需固定 meta-agent，DGM 移除该限制

### 局限性分析

#### 局限1：算力与评估门槛极高
- **表现**：单次 SWE-bench run ≈ 2 周 + 高昂 API 成本
- **原因**：每代需多次 staged evaluation；FM 推理昂贵
- **影响**：难以大规模复现与扩展；研究门槛过高
- **可能的解决方案**：更便宜的推理 / 更高效的 staged eval / surrogate 评估器

#### 局限2：弱底座模型突变发散
- **表现**：生成 agent 中仅 51.3% 保留基础 codebase-editing 功能；弱 FM 下退化率更高
- **原因**：自修改是自由代码生成，无静态保证；FM 能力不足时易破坏代码库
- **影响**：底座 FM 能力下限决定 DGM 可行性；不适用于弱模型
- **可能的解决方案**：引入形式化不变量 / 类型检查 / 回归测试门控

#### 局限3：open-ended 探索逻辑本身不可自改
- **表现**：档案维护、父选择算法是固定 Python，DGM 不能自改这部分
- **影响**：真正的"完全自指"尚未达成；自加速受限
- **可能的解决方案**：未来工作把探索过程也纳入可进化代码

#### 局限4：仅 frozen FM + 代码层自改
- **表现**：未涉及重写训练脚本 / 更新 FM 权重
- **影响**：自改进天花板受限于底座 FM 能力
- **可能的解决方案**：作者明确将"重写训练脚本"列为未来工作

### 适用性与场景分析

#### 适用场景
- **强 FM 可得的 coding agent 自动设计**：SWE-bench / Polyglot 类基准可自动评估
- **需要可迁移 agent 构件的工业场景**：跨模型、跨语言均有效
- **有沙箱与监督的研究环境**：安全前提满足

#### 不适用场景
- **弱底座 FM**：突变发散风险高
- **无自动评估器的领域**：如自然语言写作、开放式科学发现（缺乏 ground truth）
- **无沙箱/监督的生产部署**：自修改可能引入漏洞或对齐偏移

## 与相关论文对比

### [[AlphaEvolve_A_Coding_Agent_for_Scientific_and_Algorithmic_Discovery|AlphaEvolve]] - 算法/科学发现的进化 coding agent

| 对比维度 | AlphaEvolve | DGM |
|----------|-------------|-----|
| 自指性 | 否（进化外部代码） | **是（进化自身代码库）** |
| 进化对象 | 用户标注的 EVOLVE-BLOCK | agent 自身完整 Python 代码库 |
| 评估器 | 用户提供的 evaluate 函数（多指标） | coding benchmark（单指标） |
| 数据库 | MAP-Elites + island model | 性能 ∝ / 子代数 ∝⁻¹ + 非零概率档案 |
| 模型规模 | Gemini 2.0 Flash + Pro 集成 | Claude 3.5 Sonnet (New) / o3-mini |
| 标志结果 | Strassen 56 年首破（4×4 复矩阵 rank 48） | SWE-bench 20%→50% |
| 递归自修改层级 | L3（代码进化，非自指） | **L4（自指自改进）** |

### [[FunSearch]] (Romera-Paredes et al., 2024) - LLM 引导演化的前身
- **关系**：DGM 的 open-ended 档案思想部分源自 FunSearch；但 FunSearch 进化单函数、小 LLM、无自指；DGM 进化整个 agent 代码库并闭合自改进回路

### [[ADAS| Automated Design of Agentic Systems]] (Hu et al., 2024)
- **关系**：DGM w/o self-improve 基线即复刻 ADAS；DGM 移除"固定 meta-agent"限制，让系统自指地改自身

### Robeyns et al., 2025 - Hill-climbing 自改 coding agent
- **关系**：最接近的并发工作；DGM Greedy 即复刻其贪心父选择。DGM 的关键差异 = open-ended 档案 + 非零分支概率，在 SWE-bench 上 50.0% vs 39.7%

### Schmidhuber, 2007 - Gödel Machine
- **关系**：理论前身；DGM 松绑其"形式化证明"假设为"经验验证"

## 技术路线定位

### 所属技术路线
本文属于 **L4 Harness 代码自进化的递归自修改路线**，核心特点：
- 特点1：系统**自指地**修改自身代码库（而非仅进化外部代码或仅调 prompt）
- 特点2：**下游能力 ↔ 自改能力对齐**，形成潜在自加速
- 特点3：用**经验基准验证**替代形式化证明
- 特点4：open-ended 档案维护 stepping stones，跨越局部最优

### 技术路线发展历程
```
Gödel Machine (Schmidhuber 2007)  ──理论蓝图──►  [形式证明不可行瓶颈]
        │
FunSearch (2024)  ──LLM 引导演化单函数──►  ADAS (2024) ──自动设计 agent──►
        │                                                        │
        ▼                                                        ▼
Robeyns 2025 (hill-climb 自改) ──┐
        │                        │
        ▼                        ▼
   **DGM (本文, ICLR 2026)** ◄── open-ended + 自指自改进
        │
        ▼
  未来：重写训练脚本 / 完全自指 / 跨域自改进 (AI-GA)
```

### 本文在技术路线中的位置
- **承上**：继承 Gödel Machine 自指构想 + FunSearch/ADAS 的 FM 驱动演化 + open-endedness 的 stepping stones
- **启下**：为 AlphaEvolve 类"代码进化"向"自指代码进化"升级提供范式；为 AI-GA 路径提供 L4 锚点
- **关键节点**：**MOC 的 L4 锚点** — 首个由 FM 驱动、带 open-ended 探索的自指自改进系统，且通过 ICLR 2026 同行评审

### 具体子方向
本文主要关注 **自指自改进 coding agent**，研究重点：
- 自修改与下游评估的对齐
- open-ended 档案 vs hill-climbing
- 跨模型/基准/语言迁移

### 相关工作图谱
```
              Gödel Machine (2007)
                    │ (松绑形式证明)
                    ▼
FunSearch ──► ADAS ──► Robeyns 2025 ──► DGM (本文)
                              ▲
              Open-endedness ──┘
              (Stanley/Lehman/Clune)
```

## 未来工作建议

### 作者建议的未来工作
1. **重写自身训练脚本** — 自改进扩展到 FM 权重更新
   - 可行性：中（算力门槛高）
   - 价值：高（逼近真正递归自改进）
   - 难度：高
2. **把 open-ended 探索过程本身纳入可自改代码** — 完全自指
   - 可行性：中
   - 价值：高（解除当前探索逻辑固定限制）
   - 难度：中高
3. **跨域自改进** — 视觉、写作等
   - 可行性：中（需自动评估器）
   - 价值：高
4. **co-evolve 目标任务分布** — 解除"自改进绑死单一基准"
   - 可行性：中
   - 价值：中高

### 基于分析的未来方向
1. **形式化不变量门控** — 用类型系统/契约/回归测试作为"软证明"，在经验验证之上加一层安全网
2. **廉价 surrogate 评估器** — 用小模型预测 agent 性能，降低 2 周 / run 的算力门槛
3. **与 AlphaEvolve 融合** — 用 EVOLVE-BLOCK 标注可自改区，结合 DGM 的自指回路与 AlphaEvolve 的多指标进化数据库

### 改进建议
1. **算力**：staged eval + surrogate 双层评估，目标把单 run 压到 1-2 天
2. **稳定性**：对弱 FM 引入静态分析门控，提升基础功能保留率从 51.3% 到 >80%
3. **完全自指**：把档案维护 / 父选择也写进可进化代码

## 我的综合评价

### 价值评分

#### 总体评分
**8.5/10** — 首个由 FM 驱动、带 open-ended 探索的自指自改进系统，ICLR 2026 同行评审，是 L4 递归自修改路线的标杆。算力门槛与弱底座发散风险是主要扣分点。

#### 分项评分

| 评分维度 | 分数 | 评分理由 |
|----------|------|----------|
| 创新性 | 9/10 | Gödel Machine 工程化 + open-ended 自指自改进，首次闭环 |
| 技术质量 | 8/10 | staged eval、档案、非零分支设计严谨；伪代码完整 |
| 实验充分性 | 8/10 | 双基准 + 三基线 + 跨模型/基准/语言迁移 + 三次 run 稳定性；但单 run 2 周限制复现 |
| 写作质量 | 8/10 | 结构清晰，安全讨论专章；附录丰富 |
| 实用性 | 8/10 | 追平开源 SoTA，跨迁移强；但算力门槛高 |

### 重点关注

#### 值得关注的技术点
- **非零概率从任意历史 agent 分支** — 跳出局优的关键
- **staged evaluation cascade** — 在昂贵评估下平衡精度与算力
- **下游能力 ⇔ 自改能力对齐假设** — 自加速的基石
- **自动发现的 6 大功能**（按行查看、字符串替换、多补丁排序、history-aware、auto-summarize、retry）—— 非人工设计

#### 需要深入理解的部分
- Appendix C.4 算法伪代码
- Appendix F.1/F.2 最优 agent 的完整 diff
- Appendix G 同一功能多实现的性能差异
- Appendix H 用 DGM 抑制幻觉的安全探索

## 我的笔记

%% 用户可以在这里添加个人阅读笔记 %%

- 在 MOC 中标记为 **L4 递归自修改锚点**
- 与 AlphaEvolve 对比时，关键区分 = **自指性**（DGM 改自身 vs AlphaEvolve 改外部代码）
- 安全前提（沙箱 + 监督 + 限定自改范围）是 L4 可实验化的前提

## 相关论文

### 直接相关
- [[AlphaEvolve_A_Coding_Agent_for_Scientific_and_Algorithmic_Discovery|AlphaEvolve]] - 同属 L4 代码自进化，但非自指；DGM 是自指版
- [[Robeyns_2025_Self_Improving_Coding_Agent|Robeyns et al. 2025]] - 最接近并发工作；DGM Greedy 即复刻其贪心策略

### 背景相关
- Schmidhuber, 2007 - Gödel Machine 理论前身
- FunSearch (Romera-Paredes et al., 2024) - LLM 引导演化前身
- ADAS (Hu et al., 2024) - 自动设计 agent 系统；DGM w/o self-improve 基线

### 后续工作
- 未来：自改进扩展到 FM 训练脚本重写
- 未来：open-ended 探索过程本身可自改
- 未来：跨域自改进（视觉、写作）

## 外部资源
- 代码仓库：https://github.com/jennyzzt/dgm
- arXiv HTML：https://arxiv.org/html/2505.22954v3
- ICLR 2026 会议论文

> [!tip] 关键启示
> 用经验验证替代形式证明，让 Gödel Machine 从理论构想变为可工程实现的自改进系统；open-ended 档案 + 非零分支概率是跨越自修改局优的关键。

> [!warning] 注意事项
> - 算力与评估门槛极高：单次 SWE-bench run ≈ 2 周 + 高昂 API 成本
> - 弱底座模型下突变发散：仅 51.3% 生成 agent 保留基础功能，弱 FM 风险更大
> - open-ended 探索逻辑本身当前不可自改，完全自指尚未达成
> - 仅代码层自改，未涉及 FM 权重更新
> - 安全前提（沙箱 + 人类监督 + 限定自改范围）不可省

> [!success] 推荐指数
> ⭐⭐⭐⭐⭐ 强烈推荐。L4 递归自修改路线的标杆，ICLR 2026；MOC 的 L4 锚点必读。
