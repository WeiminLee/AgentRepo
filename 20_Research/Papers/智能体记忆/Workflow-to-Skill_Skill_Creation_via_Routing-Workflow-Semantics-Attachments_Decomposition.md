---
date: "2026-08-07"
paper_id: "arXiv:2606.06893"
title: "Workflow-to-Skill: Skill Creation via Routing-Workflow-Semantics-Attachments Decomposition"
authors: "Yuyang Zhang, Xinyuan Han, Xudong Jiang, Run Wang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - trace-to-skill
  - skill-induction
  - workflow
  - 技能蒸馏
quality_score: "8.2/10"
created: "2026-08-07"
updated: "2026-08-12"
status: analyzed
---

# Workflow-to-Skill: Skill Creation via Routing-Workflow-Semantics-Attachments Decomposition

## 基础信息
- **论文ID**：arXiv:2606.06893
- **作者**：Yuyang Zhang, Xinyuan Han, Xudong Jiang, Run Wang
- **机构**：武汉大学（Key Laboratory of Aerospace Information Security and Trusted Computing）
- **发布时间**：2026-06-05
- **会议/期刊**：arXiv (cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2606.06893) | [PDF](https://arxiv.org/pdf/2606.06893)
- **代码**：[GitHub: Q1ngSong/RWSA](https://github.com/Q1ngSong/RWSA)

## 摘要

### 英文摘要
Large language model agents increasingly rely on Skills to encode procedural knowledge, including when to invoke a capability, how to decompose a task, what constraints to follow, and how to verify intermediate outcomes. Despite their importance, high-quality Skills are still largely hand-written, making them difficult to scale across domains, tools, and execution environments. This paper studies how to automatically construct executable Skills from heterogeneous interaction evidence, such as demonstrations, agent trajectories, tool-use traces, and execution logs. We argue that this is not a standard summarization problem: historical traces are often fragmented across scenarios, contain redundant or accidental steps, and may omit low-frequency but safety-critical operations. To address this challenge, we introduce RWSA, an intermediate representation that interprets a Skill from a workflow perspective and decomposes its content into three complementary components: Workflow structure, execution Semantics, and runtime Attachments. Together, these WSA components capture the structural, behavioral, and operational elements required for executable Skills. Building on RWSA, we propose W2S, a trace-to-skill construction framework that converts historical execution evidence into reusable agent Skills. W2S segments traces into procedural units, induces local Skill drafts from individual paths, aligns and merges shared structures across scenarios, reconciles conditional branches, and compresses redundant steps while preserving verification, approval, rollback, and state-management behaviors with evidence and confidence annotations. Experiments on 70 skills show that W2S improves behavioral replay consistency over summarization- and prompting-based baselines, with an improvement of 10.5%.

### 中文翻译
大语言模型智能体越来越依赖 Skill 来编码程序性知识，包括何时调用能力、如何分解任务、遵循什么约束、如何验证中间结果。尽管这些技能很重要，但高质量 Skill 仍主要靠手工编写，难以跨领域、工具和运行环境扩展。本文研究如何从异构交互证据（演示、智能体轨迹、工具调用痕迹、执行日志）自动构造可执行 Skill。作者论证这**不是标准的摘要问题**：历史轨迹常跨场景碎片化、含冗余或偶然步骤，且会遗漏低频但安全关键的操作。为此提出 **RWSA** 中间表示，从工作流视角把一个 Skill 分解为三个互补成分：Workflow 结构、执行 Semantics（语义）、运行时 Attachments（附件）。在此基础上提出 **W2S** 框架，把历史执行证据转化为可复用 agent Skill：分段轨迹、从各路径归纳局部 Skill 草稿、跨场景对齐合并共享结构、调和条件分支、压缩冗余步骤，同时保留验证/审批/回滚/状态管理行为并带证据与置信度标注。在 70 个 Skill 上，W2S 相比摘要式和提示式基线在行为回放一致性上提升 10.5%，表明**可靠的 Skill 生成需要把历史轨迹当作可执行运行时规格的证据，而非待压缩的文本**。

---

## 1. 解决了什么问题？

### 问题定义：trace→skill 不是摘要，是运行时规格重建

LLM agent 越来越多地依赖 Skill（技能）来打包可复用操作流程——但高质量 Skill 仍然靠手工写，没法规模化。自动化的思路不外乎从历史轨迹（agent 执行记录、工具调用日志、专家演示等）中提取 Skill。但现有方法本质上把这件事当成**文本摘要**：把轨迹压缩成一段自然语言描述，让 agent 照着读。

**这犯了根本性错误。** 一个 Skill 一旦生成，它就是 agent 未来反复使用的**持久运行时契约**——它决定了 agent 什么时候激活、怎么做决策、调用什么工具、验证什么条件、出了错怎么回滚。如果轨迹被压缩成流畅的摘要，会发生三个致命问题：

| 问题 | 摘要的表现 | 运行时契约的要求 |
|------|-----------|----------------|
| **碎片化** | 一条轨迹只覆盖一个场景，摘要综合多条轨迹时容易丢失局部细节 | 必须保留所有路径的分支覆盖 |
| **冗余/偶然步骤** | 摘要可能把偶发操作当成必要步骤写进 Skill | 必须区分"常规操作"和"事故处理" |
| **安全关键操作遗漏** | 低频但关键的验证、审批、回滚、状态管理行为在摘要时被当作"不重要细节"丢掉 | 这些恰恰是 runtime 最不能丢的部分 |

### 所以核心矛盾是：

> **Skill 生成不是"把历史说清楚"，而是"从执行证据中重建一份未来可执行的运行时规格"。**

这需要一套**结构化的中间表示**来承载这些信息，而不是一段流畅的文本。

---

## 2. 使用了什么方法？

### 2.1 核心思想：RWSA 中间表示

W2S 的核心洞察是：**把 Skill 建模为 Skill = (R, W + S + A)**。R 是路由头（决定何时选中），WSA 是运行时规格（决定选中后怎么执行）。

![[2606.06893_skill-Method_page1.png|850]]

> 图1：W2S 框架总览。历史交互轨迹 → 结构化证据（W/S/A 三类）→ 中间表示（路由头+W+S+A）→ 渲染为可执行 Skill → 反馈精炼。

**RWSA 的四个成分：**

| 成分    | 全称                    | 含义                            | 类比         |
| ----- | --------------------- | ----------------------------- | ---------- |
| **R** | Routing               | 路由头：Skill 的元数据，描述何时激活、适用条件    | 快递单上的地址标签  |
| **W** | Workflow Backbone     | 工作流骨架：执行单元（节点 N）+ 执行顺序（有向边 E） | 流程图        |
| **S** | Operational Semantics | 操作语义：每个节点该做什么、怎么决策、什么算成功/失败   | 节点的"岗位说明书" |
| **A** | Runtime Attachments   | 运行时附件：工具、资源、脚本、模板、约束、输出要求     | 工具箱 + 操作手册 |

![[2606.06893_skill-IR-W_page1.png|298]] ![[2606.06893_skill-IR-S_page1.png|316]] ![[2606.06893_skill-IR-A_page1.png|363]]

> 图2/3/4：WSA 三类成分的示意——W 重建执行单元与依赖顺序，S 重建节点函数与决策规则，A 重建工具/资源/验证/状态/输出契约。

**关键设计原则：W、S、A 是正交的。** 一个正确的 W 不代表 S 正确，一个正确的 S 不代表 A 正确。这种正交性使得后续的反馈修复可以"定点"进行。

### 2.2 WSA 的 8 种 Skill 类型

根据 W/S/A 成分的有无，W2S 把 Skill 分为 8 种类型（T0-T7）：

| 类型 | W | S | A | 含义 | 示例 |
|------|---|---|---|------|------|
| T0 | ✗ | ✗ | ✗ | 纯提示片段 | "用专业语气写邮件" |
| T1 | ✗ | ✗ | ✓ | 附件包装 | 暴露一个 API 文档模板 |
| T2 | ✗ | ✓ | ✗ | 语义指南 | "优先用户安全，而非功能完整" |
| T3 | ✗ | ✓ | ✓ | 语义资源 | "查数据库，但只查活跃账户" |
| T4 | ✓ | ✗ | ✗ | 裸工作流 | "取数据→解析→返回" |
| T5 | ✓ | ✗ | ✓ | 工具驱动工作流 | "查库存→预留→发确认邮件" |
| T6 | ✓ | ✓ | ✗ | 语义引导工作流 | "紧急则升级，否则排队" |
| T7 | ✓ | ✓ | ✓ | 完整运行时工作流 | "取用户→应用规则→调支付→写日志" |

### 2.3 整体流程

W2S 的三阶段流水线（这也是轨迹蒸馏的核心，详见第 3 节）：

```
轨迹证据 D
    ↓
[阶段1] WSA 重建（从轨迹分离出 W/S/A 三类证据，记录 provenance）
    ↓
[阶段2] WSA 约束的 Skill 生成（逐路径归纳 → 对齐合并 → 调和分支 → 压缩冗余）
    ↓
[阶段3] 反馈精炼（coverage + consistency + executability 检查，WSA 局部定点修复）
    ↓
可执行 Skill
```

---

## 3. 如何做的轨迹蒸馏？

轨迹蒸馏是 W2S 最核心的技术贡献。它不是"把轨迹摘要得更精炼"，而是**将轨迹证据重建为 WSA 结构化中间表示，再渲染为可执行 Skill**。分三个阶段：

### 阶段1：WSA 重建（从轨迹到证据）

**输入**：多条异构轨迹（agent 执行记录、工具调用日志、用户反馈等）

**输出**：三类结构化证据 `E = {E_W, E_S, E_A}`

**核心操作——信号分离：**

W2S 把一条轨迹当作**多信号对象**，每个信号对应不同的 WSA 成分：

| 轨迹中的信号 | 提取为 | 对应 WSA 成分 |
|-------------|--------|-------------|
| 用户请求 | 激活条件与任务范围 | R |
| agent 动作序列 | 工作流顺序（节点+依赖） | W |
| agent 的推理/justification | 决策标准、节点函数 | S |
| 失败/被拒绝路径 | 节点局部约束 | S |
| 最终响应 | 输出契约 | A |
| 工具调用 | 工具绑定、资源依赖 | A |

**关键纪律——Provenance（出处）追踪：**

W2S 为每条证据记录 provenance，分为三档：

| 出处等级 | 含义 | 示例 |
|---------|------|------|
| **直接观察** | 在轨迹中明确看到 | 轨迹中明确写了"调用 parse API" |
| **推断** | 从重复行为推断 | 多条轨迹都在切分文本前做了格式校验，推断"格式校验是必要步骤" |
| **未观察** | 轨迹中没有证据 | 技能需要某个工具参数，但轨迹从未展示该参数怎么填 |

这个纪律确保：**输出 Skill 是持久运行时契约，不是示例摘要**——避免把偶发行为固化为规则，也避免凭空捏造缺失信息。

### 阶段2：WSA 约束的 Skill 生成（从证据到中间表示）

**输入**：E_W, E_S, E_A 三类证据

**输出**：WSA 中间表示 `(Ŵ, Ŝ, Â)`

**四步操作：**

1. **逐路径归纳局部草稿**：每条轨迹产生一个"局部 Skill 草稿"（只包含该轨迹观察到的 W/S/A 成分）
2. **对齐合并共享结构**：跨场景比对，把相同/相似的执行单元合并为共享节点
3. **调和条件分支**：不同轨迹展示的不同分支路径（如"通过→继续"vs"失败→重试"），显式保留为条件分支，不吸收进泛化描述
4. **压缩冗余**：合并重复步骤，但**保留验证、审批、回滚、状态管理行为**

**三条生成规则：**
1. 每一条主要指令必须能回溯到 W/S/A 证据
2. 分支替代方案（branch alternatives）和稀有路径必须显式保留，不吸收进泛化描述
3. 不确定性必须表示为不确定性——如果轨迹没有展示某个工具参数或失败模式，标记为"未观察"，不捏造精确规则

**两个防错机制：**
- **防过度压缩**：不让不同分支被合并为一条模棱两可的指令
- **防过度泛化**：不凭空捏造 W/S/A 证据不支持的环节

### 阶段3：反馈精炼（迭代修复）

**三个检查：**

| 检查 | 检测什么 | 失败时修什么 |
|------|---------|------------|
| **Coverage** | 重建的 WSA 成分是否覆盖了轨迹中的全部路径、分支结果、决策标准、附件 | 缺失的边/节点/决策→补 |
| **Consistency** | 是否有矛盾（如 W 要求审批但 A 让动作无条件执行） | 矛盾→消解 |
| **Executability** | 步骤是否有序、决策标准是否放对节点、验证/输出要求是否具体 | 不可执行→改 |

**关键设计——WSA 局部化定点修复：**

反馈修复是**类型化**的，不像传统方法整篇重写：

```
Δ_W  → 修 W（缺边补边、节点分裂、路径分离）
Δ_S  → 修 S（含糊指令改写成节点局部谓词、补增接收/拒绝标准、转移条件移到对应节点）
Δ_A  → 修 A（资源绑定到使用它的节点、审批标记为强制、补输出 schema）
```

迭代公式：
```
Ŝ^(t+1) = Revise(Ŝ^(t), Δ_W^(t), Δ_S^(t), Δ_A^(t))
```

迭代直到无高危 WSA 错误或预算耗尽。

### 轨迹蒸馏的完整公式

从输入到输出，用一条公式概括：

```
轨迹证据 D  →WSA重建  E = {E_W, E_S, E_A}
E = {E_W, E_S, E_A}  →WSA生成  (Ŵ, Ŝ, Â)  →渲染  Skill_draft
Skill_draft  →反馈精炼  Skill_final
```

其中每一步的约束是：
- `Parse_WSA(Skill_final) ≈ (Ŵ(D), Ŝ(D), Â(D))` — 最终 Skill 的解析结果要尽可能接近从轨迹重建的 WSA

---

## 4. 如何做的 Skill 管理？

W2S 的 Skill 管理能力**有限**——它聚焦于"如何从轨迹生成高质量的 Skill"，而不是"如何管理 Skill 的完整生命周期"。具体来说：

### 4.1 W2S 覆盖的 Skill 管理维度

| 管理维度 | W2S 的做法 | 程度 |
|---------|-----------|------|
| **Skill 生成** | 从轨迹蒸馏生成 WSA 中间表示，再渲染为 SKILL.md | ✅ 核心贡献 |
| **Skill 表示** | WSA 结构化表示（W+S+A），明确区分结构/语义/附件 | ✅ 覆盖 |
| **Skill 分类** | 8 种类型（T0-T7），按 W/S/A 成分有无分类 | ✅ 覆盖 |
| **Provenance 追踪** | 每条证据标注"直接观察/推断/未观察" | ✅ 覆盖 |
| **Skill 质量保证** | 三个检查（coverage/consistency/executability）+ 局部定点修复 | ✅ 覆盖 |
| **Skill 渲染导出** | 最终渲染为 agent 可执行的 SKILL.md 文件 | ✅ 覆盖 |
| **Skill 版本管理** | 无版本号、无变更历史 | ❌ 未覆盖 |
| **Skill 检索/发现** | R 路由头提供描述性元数据，但无检索系统设计 | ⚠️ 部分 |
| **Skill 进化/更新** | 新轨迹来了如何更新已有 Skill？未讨论 | ❌ 未覆盖 |
| **Skill 去重/合并** | 多条轨迹生成 Skill 时有合并，但跨 Skill 的去重未讨论 | ❌ 未覆盖 |
| **Skill 废弃/淘汰** | 无 | ❌ 未覆盖 |

### 4.2 W2S 的 Skill 管理核心机制

**1. Provenance 出处纪律（最重要的管理机制）**

这不是简单的"打标签"，而是**确保 Skill 作为持久运行时契约可信度**的纪律：
- 直接观察的 → 高置信度，写进 Skill 主流程
- 推断的 → 中等置信度，可能需要人工确认
- 未观察的 → 标记为"需要澄清"，不捏造

**2. WSA 类型化修复**

当 Skill 需要修正时，W2S 不是整篇重写，而是**按 W/S/A 成分定点修复**。这意味着：
- 修复是可追溯的（知道改了 W 的哪里）
- 修复是可验证的（改完重新 parse 检查是否匹配）
- 修复是局部的（不会因为改一个边就重写整个 Skill）

**3. 8 种 Skill 类型分类**

T0-T7 的分类让不同类型的 Skill 有不同的重建策略：
- 纯文本型（T0-T1）：直接用语义匹配
- 语义型（T2-T3）：侧重决策规则重建
- 工作流型（T4-T5）：侧重节点和边重建
- 完整型（T6-T7）：全成分重建

### 4.3 关键局限

W2S 的 Skill 管理是**生成导向**的，不是**生命周期导向**的。它回答了"怎么造出好 Skill"，但没有回答"Skill 造出来之后怎么维护、怎么进化、怎么淘汰"。这是与其他 skill 管理论文（如 MUSE-Autoskill 的全生命周期管理）的主要区别。

---

## 5. 实验怎么设计的？

### 数据集：WSASkill（自建）
- 70 个参考 Skill，覆盖 8 种 WSA 类型（T0-T7）
- 每个 Skill 先人工/程序解析出 (W,S,A) 参考表示
- 含工作流的 Skill 枚举 W-路径（每条 INPUT→OUTPUT 路径，循环折叠、分支标注保留）
- 每条路径收集 10 条真实轨迹作为重建输入证据

### 基线方法
- **Anthropic Skill Creator (ASC)**：Anthropic 官方技能构造工作流，通过结构化访谈+起草把交互证据转成 SKILL.md。与 W2S 设置直接可比（都是"从交互证据构造可复用 skill"）

### 评估指标
- **Replay-based behavioral fidelity（回放行为保真度）**：用重建后的 Skill 去回放同样的评测场景，对照参考 Skill 的行为一致性。覆盖：任务推进、决策结果、工具约束、验证要求、最终响应。分数越高 = 保真度越强。

### 主要结果

| WSA 类型 | W2S | ASC | Gap |
|----------|-----|-----|-----|
| T0（纯提示） | **0.623** | 0.520 | +0.103 |
| T1（附件包装） | **0.522** | 0.407 | +0.115 |
| T2（语义指南） | **0.760** | 0.638 | +0.122 |
| T3（语义资源） | **0.573** | 0.533 | +0.040 |
| T4（裸工作流） | **0.276** | 0.227 | +0.049 |
| T5（工具驱动工作流） | 0.480 | **0.550** | **-0.070** |
| T6（语义引导工作流） | **0.515** | 0.450 | +0.065 |
| T7（完整运行时工作流） | **0.652** | 0.613 | +0.039 |
| **Average** | **0.503** | **0.455** | **+0.048** |

**关键发现：**
- W2S 在 7/8 类型上优于 ASC，平均提升 10.5%
- **唯一反例 T5**：结合工作流骨架+附件但无显式语义的类型。此时模型需在无语义指引下恢复"工具/资源/约束如何绑定到工作流步骤"，对附件放置和工具绑定细节敏感，导致回放行为不匹配
- **T4 绝对分数最低（0.276）**：裸工作流（无语义无附件）反而最难重建——说明"纯结构"类型的 Skill 需要额外信息才能恢复完整行为

---

## 6. 借鉴价值

### 对该领域的贡献

1. **范式确立**：明确 trace→skill 是"可执行运行时规格的重建，不是摘要"，这是该领域最重要的概念澄清
2. **WSA 中间表示**：为 Skill 生成提供了一个可分解、可验证、可定点修复的中间表示 —— W/S/A 三成分正交，使错误可定位（"是工作流错了，还是语义错了，还是附件错了？"）
3. **Provenance 出处纪律**：区分"直接观察/推断/未观察"的做法，应该成为 trace→skill 领域的标准实践
4. **回放行为评测**：告别"文本相似度"评测，用"行为保真度"衡量 Skill 是否真的可执行——这个评测方法论比论文本身可能更有持久影响

### 横向对比

| 对比维度 | W2S | Trace2Skill | SKILL-DISCO | TraceCompiler |
|----------|-----|-------------|-------------|---------------|
| **核心范式** | 运行时规格重建 | 经验教训蒸馏 | 模式挖掘+编译 | 工作流编译 |
| **中间表示** | 有（WSA 三成分） | 无（文本） | 有（程序性代码） | 有（确定性 DAG） |
| **出处追踪** | ✅ 直接观察/推断/未观察 | ❌ | ❌ | ❌ |
| **评测方式** | 行为回放保真度 | 下游任务迁移 | 任务成功率 | 任务成功率 |
| **Skill 类型** | 8 种（T0-T7） | 单一 | 单一 | 单一 |

### 局限性

1. **数据集规模小**：70 个参考 Skill，在 8 种类型上分布不均，统计显著性有限
2. **T5 短板未解决**：附件密集的无语义工作流类型（T5）表现不如基线，论文未提出有效解决方案
3. **手工 WSA 解析成本高**：依赖"参考 Skill 先被人工/程序解析出 WSA"，这本身是昂贵的前置步骤
4. **Skill 管理不完整**：只覆盖"生成"，不覆盖"维护/进化/淘汰"（详见第 4 节）
5. **绝对分数偏低**：W2S 平均 0.503，说明即使 WSA 辅助，轨迹→Skill 的自动化仍远未成熟

---

## 7. 与已有笔记的对比分析

### 同领域已有笔记
- [[Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills|Trace2Skill]] — 把轨迹局部教训蒸馏成可迁移技能
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — 从 agent trace 蒸馏编译可复用程序性技能
- [[TraceCompiler_Mining_and_Compiling_Agent_Traces_into_Workflows|TraceCompiler]] — 把轨迹挖掘编译成确定性工作流
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]] — memory↔skill 协同演化

### 对比分析

| 对比维度 | 本文 (W2S) | Trace2Skill | SKILL-DISCO | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 从异构轨迹重建"可执行运行时规格" | 从轨迹提炼可迁移的局部教训 | 从 trace 蒸馏编译可复用程序性技能 | **空前强调结构化表示**；后者偏文本/经验归纳 |
| 方法范式 | RWSA 中间表示 + 出处纪律 + 局部化反馈 | 轨迹局部 lesson 蒸馏 | 模式挖掘 + 编译 | W2S 更工程化、可验证 |
| 实验设计 | 回放行为保真度（WSASkill） | 下游任务迁移 | 任务成功率 | **W2S 用行为回放评测，更贴近"可执行"** |
| 结论一致性 | 轨迹是运行时规格证据 | 轨迹含可迁移经验 | 轨迹可编译为技能 | 三者互补，W2S 是把"经验/教训"升级为"运行时契约" |

### 位置定位
- **本文在领域中的位置**：已有路线（trace→skill）的**改进者/范式提升者**——把 skill 生成从"归纳/编译经验"提升到"重建可执行运行时规格"
- **演进关系**：Trace2Skill → SKILL-DISCO → TraceCompiler → **W2S**，一条从"文本经验"到"结构化运行时契约"的演进线，W2S 在表示层最结构化
- **后续研究方向**：结合库内 skill 进化与验证机制，补 W2S 的 T5 短板（附件作用域），并加大数据集规模

---

## 我的评价

**8.2/10** — 把 trace→skill 从"摘要"升级为"结构化运行时规格重建"，WSA 中间表示 + 出处纪律 + 局部化反馈是扎实的工程贡献。回放保真度评测也比文本质量更贴合"可执行"目标。但数据集规模小、T5 短板未解、Skill 管理不完整是明显局限。定位上它更像**一个坚实的工程框架**，而非理论突破。

---

## 相关论文
- [[Trace2Skill_Distill_Trajectory-Local_Lessons_into_Transferable_Agent_Skills|Trace2Skill]] — 同路线前作，改进关系
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SKILL-DISCO]] — 同路线前作，改进关系
- [[TraceCompiler_Mining_and_Compiling_Agent_Traces_into_Workflows|TraceCompiler]] — 工作流方向，扩展关系
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]] — memory↔skill，相关关系

## 外部资源
- [论文链接](https://arxiv.org/abs/2606.06893)
- [代码](https://github.com/Q1ngSong/RWSA)