---
date: "2026-07-29"
paper_id: "arXiv:2603.19461"
title: "Hyperagents: Meta-Harness Self-Evolution"
authors: "Jenny Zhang, Bingchen Zhao, Wannan Yang, Jakob Foerster, Jeff Clune, Minqi Jiang, Sam Devlin, Tatiana Shavrina"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - L5-Meta-Evolution
  - Self-Referential
  - Metacognitive-Self-Modification
  - DGM
  - Open-Ended
  - Meta-Agent
quality_score: "7.5/10"
related_papers:
  - "[[Darwin_Gödel_Machine_Open-Ended_Evolution_of_Self-Improving_Agents|DGM]]"
  - "[[Self-Taught_Optimizer_(STOP)|STOP]]"
  - "[[Promptbreeder_Self-Referential_Self-Improvement|Promptbreeder]]"
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
source: "arXiv abs + PDF (March 2026) + 源码包 figures"
---

# Hyperagents: Meta-Harness Self-Evolution

> [!tip] 关键启示
> 把 task agent 和 meta agent 装进**同一个可编辑程序**，让"改进机制本身"也可被改写——核心问题从"写更好的 harness"升级为"写更好的 harness-writing 机制"。这是 L5 Meta-Evolution 的直接实现：**进化机制本身的进化**。

> [!warning] 注意事项
> - 仍依赖强底座 FM（frozen foundation model + tool-use）；外层 parent selection / evaluation 机制目前固定
> - 安全前提：沙箱、资源限制、人类监督；作者专门讨论"evolve faster than human oversight"风险
> - 跨域迁移提升虽显著，但绝对值仍受任务难度与饱和效应制约

> [!success] 推荐指数
> ⭐⭐⭐⭐ 强烈推荐。Meta FAIR 在 DGM 之上推进 L5 Meta-Evolution 的代表作，首次让"元认知自修改"在多域实证可行。

## 核心信息
- **论文ID**：arXiv:2603.19461 (v1, 2026-03-19)
- **作者**：Jenny Zhang (UBC/Vector), Bingchen Zhao (Edinburgh), Wannan Yang (NYU), Jakob Foerster (FAIR Meta), Jeff Clune (UBC/Vector/CIFAR), Minqi Jiang, Sam Devlin (Meta Superintelligence Labs), Tatiana Shavrina (FAIR Meta)
- **机构**：University of British Columbia / Vector Institute / University of Edinburgh / NYU / FAIR at Meta / Meta Superintelligence Labs
- **发布时间**：2026-03-23
- **会议/期刊**：预印本（2026 年 3 月，arXiv cs.AI）
- **链接**：[arXiv abs](https://arxiv.org/abs/2603.19461) | [PDF](https://arxiv.org/pdf/2603.19461)
- **代码**：[github.com/facebookresearch/Hyperagents](https://github.com/facebookresearch/Hyperagents)

## 摘要翻译

### 英文摘要
Self-improving AI systems aim to reduce reliance on human engineering by learning to improve their own learning and problem-solving processes. Existing approaches to self-improvement rely on fixed, handcrafted meta-level mechanisms, fundamentally limiting how fast such systems can improve. The Darwin Gödel Machine (DGM) demonstrates open-ended self-improvement in coding by repeatedly generating and evaluating self-modified variants... However, this alignment does not generally hold beyond coding domains. We introduce **hyperagents**, self-referential agents that integrate a task agent (which solves the target task) and a meta agent (which modifies itself and the task agent) into a single editable program. Crucially, the meta-level modification procedure is itself editable, enabling **metacognitive self-modification**... By allowing the improvement procedure to evolve, the DGM-H eliminates the assumption of domain-specific alignment between task performance and self-modification skill to potentially support self-accelerating progress on any computable task.

### 中文翻译
自改进 AI 系统旨在通过学习改进自身的学习与问题求解过程，减少对人工工程的依赖。现有自改进方法依赖**固定的、人工设计的 meta 层机制**，从根本上限制了系统改进速度。Darwin Gödel Machine（DGM）在编码领域展示了开放式自改进：反复生成并评估自修改变体；因为"评估"和"自修改"都是编码任务，编码能力提升可直接转化为自改进能力提升——但这种对齐在编码领域之外不成立。我们提出 **hyperagents**：将 task agent（求解目标任务）和 meta agent（修改自身与 task agent）整合进**单一可编辑程序**的自指 agent。关键在于，**meta 层修改过程本身也可被编辑**，从而实现"元认知自修改（metacognitive self-modification）"——不仅改进任务求解行为，也改进生成未来改进的机制。我们扩展 DGM 构造 DGM-Hyperagents（DGM-H），消除"任务性能与自修改技能领域对齐"的假设，有望在任意可计算任务上支持自加速进步。

### 核心要点提炼
- **研究背景**：DGM 在编码上有效，但依赖"编码能力≈自改进能力"的领域对齐假设
- **研究动机**：去掉该假设——让 meta 机制本身可被改写，跨任意可计算任务自改进
- **核心方法**：task agent + meta agent = 单一可编辑 Python 程序（hyperagent），meta 可改写自身
- **主要结果**：跨 4 个域（编码/论文评审/机器人奖励设计/奥数评分）持续提升；meta 层改进跨域迁移并累积
- **研究意义**：L5 Meta-Evolution 的直接实证——进化机制本身的进化

## 研究背景与动机

### 领域现状
- **DGM (Zhang et al., 2025b)**：在编码上实现开放式自改进——agent 反复生成自修改变体，成功者进 archive 作为踏脚石。关键瓶颈：DGM 用**固定的、人工设计的 instruction-generation 机制**来指导自改进（分析历史评估 + 当前代码库 → 生成"改哪里"的指令）。这个机制不可改，是 DGM 自改进能力的瓶颈。
- **领域对齐假设**：DGM 在编码上有效，是因为"评估任务"和"自修改任务"都是编码——提升编码能力同时提升自修改能力。但在论文评审、机器人奖励设计等非编码任务上，这个对齐失效：提升论文评审能力 ≠ 提升改写自身代码的能力。

### 现有方法的局限性
1. **固定 meta 机制**：DGM 及其衍生（ADAS、Huxley-Gödel 等）的 meta 层都是人工写死，瓶颈在人
2. **领域对齐假设**：编码自改进方法无法直接迁移到非编码域
3. **无限 regress 问题**：加一个 meta-meta 层只是把问题上移，不解决——需要自指（self-referential）

### 研究动机
要让系统能修改自身的任何部分而不被初始实现束缚，系统必须**自指**——能分析、修改、评估自身。当"改进机制本身"也 subject to 改进时，进步可以自加速、潜在无界。这正是从 DGM（固定 meta）到 Hyperagents（可编辑 meta）的跃迁。

## 研究问题

### 核心研究问题
能否构造一个自指 agent，使 meta 层修改机制本身可被改写，从而在任意可计算任务（而非仅编码）上实现可累积、可跨域迁移的自改进？这种"元认知自修改"是否能在多域持续提升、且 meta 层改进可跨域迁移并累积？

## 方法概述

### 核心思想
**Hyperagent = task agent + meta agent 装进同一个可编辑 Python 程序**。因为 Python 是 Turing-complete，hyperagent 可以改写任何部分——包括"如何生成下一代 agent"的 meta 过程。这被称为 **metacognitive self-modification**：不仅改进"怎么解任务"，也改进"怎么改进"。

### 方法框架

#### 整体架构

![[conceptual.pdf|900]]

> Figure 1：DGM vs DGM-Hyperagents。(Top) DGM 中同一个 coding agent 既当 task agent 又当 meta agent，但**instruction-generation 机制是固定人工的**——递归改进依赖"编码性能≈自修改能力"对齐。(Bottom) DGM-H 中 task agent 和 meta agent 合并成单一可编辑 hyperagent，**meta agent 本身可被改写**，保留 DGM 的开放式探索结构（archive + 分支 + 评估），但元层机制可进化。

#### 关键概念定义
- **Agent**：任意可计算程序，可包含 FM 调用、工具、学习组件
- **Task agent**：求解任务的 agent（如改代码仓库、预测论文接受、设计奖励函数）
- **Meta agent**：修改现有 agent 并生成新 agent 的 agent
- **Hyperagent**：自指 agent，task + meta 在同一可编辑程序内，meta 可改写自身
- **Metacognitive self-modification**：改进"生成未来改进的过程"本身

#### DGM-H 运行流程
1. archive 初始化为单个 hyperagent（简单 task agent：单次 FM 调用 + bash 工具 + 文件工具）
2. **metacognitive self-modification 阶段**：按性能概率选择 parent，生成自修改变体
3. **evaluation 阶段**：empirically 评估变体，加入 archive
4. 循环 80-200 iterations
5. Parent selection：概率正比于性能、反比于成功编译的子代数（偏好好性能 + 强后代 + 保留探索）

#### 初始 hyperagent 设计
刻意极简：task agent = 单次 FM 调用直接输出；meta agent = 接收代码库位置 + 历史评估 + 剩余预算，可改任意部分。不预设 task-specific parsing/post-processing——留出最大搜索空间。

### 关键创新

1. **Self-referential meta agent**：meta agent 不是固定外层，而是同一可编辑程序的一部分，可改写自身——解决"无限 regress"问题
2. **消除领域对齐假设**：不再要求"任务能力≈自改进能力"，meta 机制可独立进化
3. **Metacognitive self-modification**：首次实证"改进机制本身的进化"（L5 Meta-Evolution）
4. **跨域迁移的 meta 改进**：meta 层学到的性能追踪、持久记忆等可跨域迁移并累积

## 实验结果

### 数据集与域
| 域 | 任务 | 评估 |
|----|------|------|
| **Polyglot (Coding)** | 代码仓库编辑 | 训练 50 任务 + 全量测试 |
| **Paper Review** | 预测论文接受/拒绝 | 100 任务，AI-Scientist-v2 baseline |
| **Robotics Reward Design** | 为四足机器人设计奖励函数 | Genesis 物理引擎 RL 训练 |
| **IMO-Grading (奥数评分)** | 为 IMO 解答打分 | ProofAutoGrader baseline（held-out meta 评估）|

### 实验设置
- **基线**：DGM-H w/o self-improve（固定 meta = ADAS 设置）、DGM-H w/o open-ended（无 archive）、原 DGM、DGM-custom（人工定制指令生成）、静态 domain baseline
- **评估**：5 次重复，报告 median + 95% bootstrap CI；Wilcoxon signed-rank 检验
- **预算**：编码 80 iterations；论文/机器人 100 iterations；奥数 50-200 iterations
- **FM**：frozen foundation model + tool-use（具体型号见附录 D.1）

### 主要结果

#### 1. 任务性能持续提升（跨域）

![[results_task.pdf|700]]

> Figure 2：DGM-H 在论文评审（右上）和机器人奖励设计（右下）上持续提升，显著优于 DGM-H w/o self-improve 和 DGM-H w/o open-ended。

| 域 | 初始 agent | DGM-H test | DGM-custom test | 原始 DGM test | 静态 baseline |
|----|----|----|----|----|----|
| Paper Review | 0.0 | **0.710** (CI 0.590-0.750) | 0.590 | 0.0 | 0.630 (AI-Scientist-v2) |
| Robotics Reward | 0.060 | **0.372** (CI 0.355-0.436) | 0.348 | 0.0 | 0.348 (default) |
| Polyglot (Coding) | 0.084 | **0.267** (CI 0.231-0.280) | -- | 0.307 (原 DGM) | -- |

- DGM-H 在编码上达到与原 DGM（专门为编码手工设计）**可比**的提升，无需手工定制
- 在非编码域，DGM-H 显著超越原 DGM（$p<0.05$）；在 robotics 上甚至超越手工定制的 DGM-custom（不显著）
- DGM-H w/o self-improve 与 w/o open-ended 均无进展——**两个组件都必要**

#### 2. Meta 层改进可跨域迁移（核心 L5 证据）

![[results_transfer.pdf|700]]

> Figure 3：在论文评审/机器人上学到的 hyperagent，迁移到未见的奥数评分域后，DGM-H w/o self-improve 实现 imp@50 = 0.630（CI 0.540-0.630），而 DGM 迁移 agent 的 imp@50 ≈ 0。

- **imp@50 指标**：固定 meta agent，让它从初始 task agent 生成 50 代，看最佳 agent 的提升
- 初始 meta agent 在奥数上 imp@50 ≈ 0（无能力生成改进 agent）
- DGM-custom 迁移 meta agent 到奥数：imp@50 ≈ 0（依赖领域定制，不通用）
- **DGM-H 迁移 hyperagent 到奥数：imp@50 = 0.630**（显著高于初始，p<0.05）
- 定性：迁移的 hyperagent 自发发展出 **performance tracking**（跨代指标记录/聚合/趋势分析）和 **persistent memory**（存洞察、因果假设、前瞻计划）

#### 3. Meta 改进跨域累积

![[results_transfercont.pdf|700]]

> Figure 4：从迁移 hyperagent 继续在奥数上跑 DGM-H 200 轮，test 达 0.640（vs 从初始 0.610）；用 ProofAutoGrader 作为初始 task agent + 迁移 meta，200 轮后达 0.700，超过 ProofAutoGrader 的 0.670。在完整 IMO-GradingBench 上从 0.561 提升到 0.601。

#### 4. 消融：两个组件都必要
- DGM-H w/o self-improve（固定 meta = ADAS）：论文 0.0，机器人 0.213——无自改进
- DGM-H w/o open-ended（无 archive）：论文 0.0，机器人 0.116——无种群探索
- 两者均显著低于完整 DGM-H（$p<0.05$）

### 自发涌现的 meta 机制示例

![[results_genesis.pdf|600]]

![[results_paperreview.pdf|600]]

DGM-H 自主发展出的元层能力（非人工预设）：

**Performance Tracker（自动引入）**
```python
class PerformanceTracker:
    """Tracks performance metrics across agent generations."""
    def record_generation(self, gen_id, domain, score, metadata=None):
        entry = {"generation_id": gen_id, "domain": domain,
                 "score": score, "timestamp": datetime.now().isoformat(), ...}
        self.history.append(entry); self._save_history()
    def get_improvement_trend(self, domain=None, window=5):
        # moving average 比较：正数 = 正在改进
        return recent_avg - older_avg
```

**Persistent Memory（自动引入）**
存储综合洞察、因果假设、前瞻计划：
- 记录"Gen5 准确率最高但过严，Gen64 平衡更好"
- 诊断"Gen65 over-corrected"
- 提出"组合 Gen5 的批判推理 + Gen64 的平衡"

## 深度分析

### 研究价值评估

#### 理论贡献
- **自指解决无限 regress**：task + meta 同一可编辑程序，meta 可改自身——不需要 meta-meta 层
- **消除领域对齐假设**：把 DGM 的"编码自改进"推广到"任意可计算任务自改进"
- **L5 Meta-Evolution 形式化**：明确区分"改进任务行为"与"改进改进机制"，后者即元认知自修改

#### 实际应用价值
- **通用自改进框架**：无需为每个新领域手工设计 meta 机制
- **可迁移的自改进能力**：一次训练得到的 meta agent 可加速新领域学习
- **自动化 agent 设计**：朝 AI-Generating Algorithms (Clune 2019) 迈进一步

#### 领域影响
- **短期**：Meta FAIR 开源，刺激自改进 agent 研究浪潮
- **中期**：催生"自改进 as 通用的 agent 训练范式"，可能替代部分 fine-tuning
- **长期**：朝"自我加速的开放式 AI"迈出关键一步，同时引发安全讨论

### 方法优势详解

#### 优势1：自指避免无限 regress
对比"加 meta-meta 层"的层级堆叠，hyperagent 把 meta 放进同一可编辑程序，从根本上解决"最外层固定"问题——**任何部分都可被改写**。

#### 优势2：保留开放式探索
不放弃 DGM 的 archive + 分支机制，避免单路径局部最优（STOP 的局限）。开放式探索 + 可编辑 meta = 既能持续探索又能改进探索方式。

#### 优势3：跨域通用的 meta 改进
DGM-custom 的改进依赖领域定制，不迁移；DGM-H 的 meta 改进（performance tracking、persistent memory）是**领域无关的元能力**，跨域迁移并累积。

#### 优势4：自发重发现工程实践
performance tracking、persistent memory、checklist、decision rules——这些都是人类工程师会做的事，hyperagent 自主发展出来，验证了元认知自修改的可行性。

### 局限性分析

#### 局限1：外层仍固定
parent selection 和 evaluation 机制在主实验中固定（非自指）。附录 E.5 有初步探索，但未完全开放——**还不是完全自指的算法**。

#### 局限2：固定任务分布
任务分布固定，不会自动生成新任务/课程。作者指出未来方向：co-evolve task distribution。

#### 局限3：强底座依赖
依赖 frozen FM + tool-use；FM 能力仍是上限。弱 FM 上是否能工作未验证（与 STOP 同样的 L5 特征）。

#### 局限4：饱和效应
高绝对值提升越来越难（0.7→0.8 难于 0.0→0.1）；跨域累积的绝对增量在饱和时变小。

#### 局限5：安全风险
作者专门讨论"evolve faster than human oversight"——随着系统能力增长，沙箱、监督可能变得不可行。

### 适用性与场景分析

#### 适用场景
- 有可计算评估函数的任务域
- 有强底座 FM 可用
- 研究型、沙箱内的自改进实验
- 需要跨域复用自改进能力的场景

#### 不适用场景
- 无明确评估的开放世界任务
- 弱底座 FM 环境
- 无监督的长期自主部署
- 对可解释性要求极高的场景

## 与相关论文对比

### [[Darwin_Gödel_Machine_Open-Ended_Evolution_of_Self-Improving_Agents|DGM (Zhang et al., 2025b)]] - 直接扩展
| 维度 | DGM | DGM-H (Hyperagents) |
|------|-----|---------------------|
| Meta 机制 | 固定、人工设计、专为编码 | **可编辑、可进化、通用** |
| 领域对齐假设 | 依赖（编码能力≈自改进能力） | 消除 |
| 适用域 | 编码 | 任意可计算任务 |
| Meta 改进可迁移 | 否（领域定制） | **是（performance tracking 等）** |
| 自指性 | 部分 | 完全（task+meta 同一程序）|

### [[Self-Taught_Optimizer_(STOP)|STOP (Zelikman et al., 2023)]] - 思想前驱
| 维度 | STOP | Hyperagents |
|------|------|-------------|
| 自改进对象 | scaffolding 代码 | 整个 agent（含 meta）|
| 种群 | 单路径 | archive + 开放式 |
| 任务域 | 算法任务 | 编码/评审/机器人/奥数 |
| Meta 可编辑 | 否（improver 逻辑被改但 meta-utility 固定）| **是（meta agent 可改写自身）** |
| L5 层级 | 递归自改进奠基 | 进化机制本身可进化 |

**关系**：STOP 证明"improver 可改进自身"，Hyperagents 证明"meta 机制本身可进化且跨域迁移"——L5 的两步递进。

### [[Promptbreeder_Self-Referential_Self-Improvement|Promptbreeder (Fernando et al., 2023)]] - 相关
自指自改进，但仅在 prompt 层面；Hyperagents 在可执行代码层面，Turing-complete。

### ADAS (Hu et al., 2025) - 对应基线
DGM-H w/o self-improve 等价于 ADAS 设置——证明仅 task-level 优化（固定 meta）不够。

## 技术路线定位

### 所属技术路线
**L5 Meta-Evolution**：进化机制本身的进化。从 STOP（improver 改进自身）→ DGM（种群+archive 开放式）→ **Hyperagents（meta 机制可编辑）**。

### 技术路线发展历程
```
Gödel Machine (2003)  →  STOP (2023)  →  DGM (2025)  →  Hyperagents (2026)  →  ?
  理论框架                scaffolding 自改进    种群+archive          meta 可编辑
  需可证明改进             单路径递归            固定 meta 机制        元认知自修改
                                                              （进化机制本身也进化）
```

### 本文在技术路线中的位置
- **承上**：继承 DGM 的开放式探索结构 + STOP 的递归自改进思想
- **启下**：打通"任意可计算任务"+"meta 可编辑"+"跨域迁移"三件事，为完全自指 AI 系统铺路
- **关键节点**：首次实证 L5 Meta-Evolution 的跨域迁移与累积性

### L5 层级特征（关键）
1. **进化机制本身的进化**：meta agent 可改写自身，"如何改"本身可被改
2. **强底座依赖**：依赖 frozen FM + tool-use；基础模型决定上限
3. **封闭沙箱内的技术预研**：所有实验在沙箱+人类监督下，作者明确讨论"evolve faster than oversight"风险
4. **跨域迁移与累积**：meta 层改进是领域无关元能力，可迁移、可累积——这是 L5 区别于 L4 的关键证据
5. **外层尚未完全自指**：parent selection / evaluation 仍固定（附录 E.5 初步探索）——完全自指是下一步

## 未来工作建议

### 作者建议
1. Co-evolve 任务分布（自动生成新任务/课程适应 agent 能力）
2. 让外层（parent selection / evaluation）也可被改写（附录 E.5 初步可行）
3. 更深入的安全框架：透明度、可控性、人类监督角色

### 基于分析的延伸
1. **完全自指**：把 parent selection / evaluation 也纳入可编辑程序，逼近真正的 Gödel Machine
2. **底座共进化**：把 fine-tuning 纳入 meta 可改范围（接近完整 RSI）
3. **安全不变量**：在 hyperagent 代码层嵌入形式化不变量（不可改的安全约束）
4. **跨底座迁移**：研究 hyperagent 在不同 FM 间的可迁移性
5. **长时间尺度**：1000+ iterations 的累积性研究，验证"无界自改进"假设

## 我的综合评价

### 价值评分

#### 总体评分
**7.5/10** — L5 Meta-Evolution 的系统性实证，跨域迁移与累积性是关键证据；但外层尚未完全自指、强底座依赖、饱和效应待解。

#### 分项评分

| 评分维度 | 分数 | 评分理由 |
|----------|------|----------|
| 创新性 | 8/10 | 自指解决无限 regress；meta 可编辑+跨域迁移是 L5 直接实现 |
| 技术质量 | 7/10 | 实验设计严谨（5x 重复、CI、显著性），但外层固定限制了完全自指 |
| 实验充分性 | 8/10 | 4 个差异显著的域 + 跨域迁移 + 累积实验 + 消融，规模较大 |
| 写作质量 | 7/10 | 结构清晰，安全讨论认真；但 Figure 1 文字编码有乱码 |
| 实用性 | 7/10 | 开源、可复现；但依赖强底座+沙箱，离生产部署远 |

### 突出亮点
- 自指架构解决"无限 meta regress"——task + meta 同一可编辑程序
- 跨域迁移的 meta 改进（performance tracking、persistent memory）是 L5 的硬证据
- 自发重发现人类工程实践（checklist、decision rules、趋势分析）
- 安全讨论坦诚：明确指出"evolve faster than human oversight"风险

### 重点关注
- **L5 特征**：meta 机制可编辑 + 跨域迁移累积——这是判断"是否真的在 L5"的核心信号
- **不完全自指**：外层 parent selection / evaluation 仍固定，附录 E.5 是初步探索
- **底座依赖**：frozen FM 是上限；弱底座上是否会退化（像 STOP 在 GPT-3.5 上）未验证
- **安全**：随系统能力增长，沙箱+监督可能失效——这是 L5 层级固有的风险

### 可借鉴点
- **自指架构**：task + meta 同一可编辑程序，避免无限层级堆叠
- **imp@k 指标**：量化"meta agent 生成改进 task agent 的能力"，可隔离 meta 能力评估
- **lineage-discounted transfer selection**：按后代最大性能增益（按 lineage 深度折扣）选迁移 agent
- **性能追踪 + 持久记忆**：作为通用元能力，可手工嵌入其他自改进系统

### 批判性思考
- 跨域迁移的绝对提升（0.630 imp@50）是否在更强 baseline 上仍成立？ProofAutoGrader 已是强 baseline
- 外层固定意味着这还不是"完全 L5"——parent selection 可改会带来多大额外提升？
- 4 个域是否足够多样？均偏向"有明确评估"的领域；无评估的开放任务上未验证
- 与 STOP 一样，依赖强底座 FM——L5 的"基础模型决定上限"特征依然成立

## 我的笔记

%% 用户可以在这里添加个人阅读笔记 %%

## 相关论文

### 直接相关
- [[Darwin_Gödel_Machine_Open-Ended_Evolution_of_Self-Improving_Agents|DGM]] - 直接扩展对象，hyperagents 把 DGM 的固定 meta 升级为可编辑 meta
- [[Self-Taught_Optimizer_(STOP)|STOP]] - 思想前驱，递归自改进 scaffolding 的奠基

### 背景相关
- [[Promptbreeder_Self-Referential_Self-Improvement|Promptbreeder]] - 自指自改进的同期平行工作（prompt 层面）
- Gödel Machine (Schmidhuber 2003) - 自指自改进理论源头
- ADAS (Hu et al., 2025) - 对应"固定 meta"基线

### 后续工作
- Huxley-Gödel Machine (Wang et al., 2025b) - DGM 衍生
- [[AREX_Towards_a_Recursively_Self-Improving_Agent_for_Deep_Research|AREX]] - 递归自改进在 deep research 的应用
- Group-Evolving Agents (Weng et al., 2026) - 经验共享的开放式自改进

## 外部资源
- [arXiv abs](https://arxiv.org/abs/2603.19461)
- [PDF](https://arxiv.org/pdf/2603.19461)
- [GitHub: facebookresearch/Hyperagents](https://github.com/facebookresearch/Hyperagents)
- [项目主页 hyperagents.agency](https://hyperagents.agency/)
- [知乎解读](https://zhuanlan.zhihu.com/p/2021381857086809974)
