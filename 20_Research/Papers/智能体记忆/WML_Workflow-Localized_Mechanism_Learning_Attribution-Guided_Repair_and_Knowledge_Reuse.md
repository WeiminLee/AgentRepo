---
date: "2026-08-07"
paper_id: "arXiv:2607.20999"
title: "Workflow-Localized Mechanism Learning: Attribution-Guided Repair and Knowledge Reuse for Structured Agent Skills"
authors: "Zibin Lin, Shengli Zhang, Taotao Wang, Yihan Xia, Deen Ma, Guofu Liao"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-optimization
  - skill-repair
  - attribution
  - knowledge-reuse
  - workflow-localized
  - third-party-skill
  - 技能优化
  - 技能修复
quality_score: "8.1/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# Workflow-Localized Mechanism Learning: Attribution-Guided Repair and Knowledge Reuse for Structured Agent Skills

## 基础信息
- **论文ID**：arXiv:2607.20999
- **作者**：Zibin Lin, Shengli Zhang, Taotao Wang, Yihan Xia, Deen Ma, Guofu Liao
- **机构**：深圳大学（SZU）
- **发布时间**：2026-07-21
- **会议/期刊**：arXiv (cs.AI, cs.LG)
- **链接**：[arXiv](https://arxiv.org/abs/2607.20999) | [GitHub](https://github.com/xiaolin9595/workflow-localized-mechanism-learning)

## 摘要

### 英文摘要
Agent Skills package reusable procedural knowledge as external artifacts for frozen language-model agents, yet existing optimizers do not jointly resolve where a failure occurs in a workflow, which mechanism caused it, and how relevant knowledge from third-party Skills should be reused locally. We introduce Workflow-Localized Mechanism Learning (WML). Its Node–Mechanism Attribution identifies the failed workflow node, implicated mechanisms, and smallest valid edit target, routing single-mechanism defects to L3 resources and relational defects across mechanisms to L2 composition protocols. A six-module Workflow-Guided Skill Optimization (WGSO) loop then selects provenance- and scope-aware third-party knowledge, applies bounded patches, evaluates candidates, and stores verified outcomes in optimizer-side memory. On SpreadsheetBench, WML reaches 90.33 ± 1.53 and 74.67 ± 3.51 Hard Accuracy with DeepSeek and Qwen3.6-Flash, respectively; without additional optimization, the learned Skills transfer to WikiTableQuestions with 84.00 ± 2.00 and 83.00 ± 2.00 Denotation Accuracy. On Compiler-Supported50, WML attains both the highest hard-PASS rate and the lowest cost per successful task; compiled execution sharply reduces tokens and calls relative to a direct SkillAgent while retaining most of its successful tasks. Code and artifacts are available at https://github.com/xiaolin9595/workflow-localized-mechanism-learning.

### 中文翻译
Agent Skills 把可复用程序性知识打包成冻结 LLM agent 的外部工件，但现有优化器不能联合解决三件事：**工作流里失败发生在哪、是哪个机制造成的、第三方 Skills 的相关知识该怎么局部复用**。作者提出 **WML**（Workflow-Localized Mechanism Learning，工作流局部机制学习）。其 **Node–Mechanism Attribution** 识别失败的工作流节点、牵涉的机制与最小有效编辑目标，把**单机制缺陷**路由到 L3 资源、把**跨机制关系缺陷**路由到 L2 组合协议。一个六模块 **WGSO**（Workflow-Guided Skill Optimization）闭环选择带来源与作用域感知的第三方知识、施加有界补丁、评估候选、把验证过的结果存进优化器侧记忆。在 SpreadsheetBench 上，WML 用 DeepSeek 与 Qwen3.6-Flash 分别达 90.33±1.53 与 74.67±3.51 Hard Accuracy；**无需额外优化**，学到的 Skills 迁移到 WikiTableQuestions 达 84.00±2.00 与 83.00±2.00 Denotation Accuracy。在 Compiler-Supported50 上，WML 同时拿到最高 hard-PASS 率与每成功任务最低成本；编译执行相对直接 SkillAgent 大幅降低 token 与调用、同时保留其大部分成功任务。

## 1. 解决什么问题？

### 背景
LLM agent 能读文件、调工具、执行代码、用验证器反馈修订动作。但它们的任务能力不只依赖模型权重或一次性 prompt，还依赖**可复用程序、工具策略、失败模式、验证规则**。Agent Skills 把这些程序性知识打包成可移植工件，用**渐进披露**把"常载工作流"与"按需加载资源"分开（L1 元数据 / L2 工作流体 / L3 机制资源）。

现有 **第三方 Skills** 提供第二个互补学习信号：其他开发者或先前任务编码的程序、决策规则、回退、验证模式。但第三方 Skills 在假设、文件组织、触发条件、作用域、工具环境上各异。因此关键问题不是检索更多文本，而是确定**当前失败缺什么知识、哪个候选适用、该在目标 Skill 的哪里适配**——第三方复用本身就是局部修复问题。

### 问题是什么
SkillOpt / SkillGrad 把外部 Skill 文档当冻结 agent 的可训练状态，做有界文本编辑。SkillGrad 的**层感知**回答了"编辑哪一层"，但**工作流内部仍有歧义**：一个阶段可能涉及输入语义、目标约束、操作选择、提交契约、后置条件。通用 patcher 必须同时推断缺失知识与本地协议，这可能把小失败变成整体重写、重复已有资源、或把任务特定规则放进常载工作流。

以一个状态提交节点的两类失败为例：如果 agent 已获取上下文、绑定目标、完成变换，但把结果提交成了任务契约禁止的表示——单个输出契约机制缺指导，最小目标是它的 **L3 资源**；但如果序列化、提交顺序、恢复、提交后验证规则都已存在、只是协调不完整——扩任一个资源都修不好关系，最小目标是 **L2 组合协议**。两个失败共享节点，却需要不同的归因状态与更新契约。

核心问题：**能否把 Skill 修复从"文档/层级编辑"推进到"工作流节点 + 机制关系 + L2/L3 编辑地址的类型化定位"？**

## 2. 用了什么方法？

### 核心思想
WML 把结构化 Skill 优化拆成**工作流局部诊断 + 知识复用**：先用 Node–Mechanism Attribution 把执行证据归因到(失败节点 n, 机制集合 Γ, 缺陷关系 ρ, 类型化编辑地址 τ)，按缺陷关系路由到 L3 单机制资源或 L2 组合协议；WGSO 闭环只在自有 Skill 与记忆不足时才查第三方、补丁后经评估门控才提交。一句话：**先定位"工作流里哪一步、哪个机制、怎么改最局部"，再决定要不要借第三方知识与怎么安全借用。**

### 方法架构
论文框架图（Figure 1）：

![[2607.20999_x1.png|800]]

> 图1：WGSO 总览。Node–Mechanism Attribution 把证据映射到 (n, Γ, ρ, τ)，把单机制缺陷路由到 L3 资源、多关系缺陷路由到 L2 组合协议。只有被评估确认的提升才更新部署的 Skill；外部记录与 PSM 留在优化器侧。

迁移式：

```mermaid
graph LR
    A[执行证据 E_t] -->|Node-Mechanism Attribution| B[(n, Γ, ρ, τ)]
    B -->|ρ=单机制| C[Patch_L3 资源]
    B -->|ρ=多关系| D[Patch_L2-comp 组合协议]
    E[第三方知识索引 K_t] -->|GuidanceInsufficient 才检索| F[有界补丁 X_t]
    C --> G[候选 Skill Ŝ_{t+1}]
    D --> G
    F --> G
    G -->|StructuredDiff + ValidateAndGate| H[提交/回滚]
    H -->|验证提升| I[PSM 补丁策略记忆]
    H -->|更新| J[S_{t+1} 部署 Skill]
```

### 关键创新
1. **Node–Mechanism Attribution（核心洞见）** — 归因状态 `A=(n, Γ, ρ, τ)`：失败工作流节点 n、诊断机制集合 Γ、缺陷关系 ρ∈{single-guidance, multi-relation}、类型化编辑地址 τ（层+文件+section）。路由契约：`ρ=single ⇒ |Γ|=1, τ∈L3`；`ρ=multi ⇒ |Γ|≥2, τ∈L2`。把 Skill 修复从"文档/层级编辑"推进到"工作流节点 + 机制关系 + L2/L3 地址"的类型化定位。确定性 registry 把机制锚点映射到合法节点/地址候选，防止模型选任意文件；guarded resolver 测指导覆盖分类缺陷。
2. **六模块 WGSO 闭环（核心洞见）** — 执行证据→归因→聚合→读记忆→（指导不足才）检索第三方→按 ρ 路由补丁→StructuredDiff→ValidateAndGate（同批重评、分数门控）→更新记忆。非进化路径每轮单个候选；去归因消融整个去掉归因约束修复路径。
3. **有来源/作用域感知的第三方知识复用** — 把第三方 Skill 转成记录 `x=(u来源, m机制, s作用域, p程序, v验证要求, γ置信度)` 存优化器侧索引 K_t。仅当自有 Skill 指导不足时 `RetrieveExtract` 才选有界 X_t；记录带来源与作用域边界，外部记录**绝不逐字进入部署工件**。检索决定"什么知识可能有用"，类型化路由决定"能写到哪里"。
4. **Patch-Strategy Memory（PSM）** — 按归一化归因签名（节点+机制集+缺陷关系+目标层）索引，记录"哪种编辑类型/作用域范围/保留约束/验证要求"对局部缺陷成功。只在验证提升后更新，拒绝/回归只留负面记录。防止复用之前有害的编辑，同时不把优化器历史或第三方文本放进部署 Skill。

## 3. 实验怎么设计的？

### 数据集
- **SpreadsheetBench**：读输入工作簿→产输出工作簿→保留非目标内容。Hard Accuracy（每任务所有必需单元格正确）+ Cell Accuracy（注释单元格平均）。
- **WikiTableQuestions**（random-split-1-dev）：把表写进工作簿、agent 把 denotation 放固定答案单元格——表格形式的**跨基准零额外训练迁移**测试。
- **Compiler-Supported50**：从 WML 开发轨迹里固定挑选 50 个可编译任务，统一编译器协议。

### 基线方法
No Skill、Seed Skill、Official SkillGrad、SkillOpt、EvoSkill、WML。训练法同优化样本量、同冻结评估集/执行骨干/评估器。骨干：DeepSeek-chat（禁 thinking）、Qwen3.6-Flash。DeepSeek WML 用 40 优化样本、batch 4、5 轮、100 任务评估。

### 评估指标
SpreadsheetBench Hard/Cell Accuracy、WikiTableQuestions Denotation Accuracy（跨基准迁移）、Compiler-Supported50 hard-PASS 数 + 每 PASS 成本（token/调用）。

### 主要结果
**主结果（Table 1）**：
| 方法 | DeepSeek Spread | DeepSeek WTQ | Qwen Spread | Qwen WTQ |
|------|------|------|------|------|
| No Skill | 83.00 | 77.00 | 63.00 | 24.00 |
| Official SkillGrad | 82.00±1.00 | 81.00±1.00 | 66.00±3.61 | 76.00±3.00 |
| SkillOpt | 81.67±1.53 | 81.67±2.52 | 60.00±3.61 | 80.00±3.00 |
| EvoSkill | 84.33±2.08 | 81.67±2.52 | 55.33±3.51 | 76.67±2.52 |
| **WML** | **90.33±1.53** | **84.00±2.00** | **74.67±3.51** | **83.00±2.00** |

- **四列全第一**：vs 各列最强非 WML +6.00/+2.33/+4.67/+3.00 pp；vs Official SkillGrad +8.33/+3.00/+8.67/+7.00 pp。两执行器、域内+跨基准迁移都成立。
- **5 轮是预定义操作点**：十轮诊断运行第 5 轮先达 0.90 Hard/0.9510 Cell，翻倍预算 Hard 仍 0.90、Cell 仅升到 0.9526——不是事后挑 checkpoint。
- **成本**：一次完整优化 991 请求、23.14M 输入 token、0.561M 输出、90.42% 缓存——离线工件构建成本，下游复用无需重复优化。
- **Compiler-Supported50（Table 3）**：WML 解 40/50，比最强非 WML 多 17 个（领先 34 点），Cell 领先 21.30 点；每 PASS token 少 32.73%、调用少 48.28%。同 Skill 对照：直接 SkillAgent 多解 6 个、Cell +6.84，但编译执行保留其 46 成功任务里 40 个（87%）同时 token 减 84.90%、LLM 调用减 90.39%——**编译换取效率、直接保规划的精确-效率权衡**。

## 4. 消融实验与结论

### 消融设计
Table 2，三独立种子（42/123/456），同协议：去 Node–Mechanism Attribution、去完整程序性知识增强路径、去补丁策略元策略（PSM）。

### 关键结论
| 变体 | Hard / Cell | Δ Hard / Δ Cell |
|------|------|------|
| Full WML | 90.00/95.78 | -- |
| w/o Attribution | 84.67/87.89 | −5.33/−7.89 |
| w/o Knowledge Enh. | 84.67/90.25 | −5.33/−5.53 |
| w/o Meta-Policy | 86.67/94.77 | −3.33/−1.01 |

1. **归因是核心（最大的 Cell 退化）**：去 Node–Mechanism Attribution 降 5.33/7.89 点，且引入 2±1 次重试——归因约束的局部性是精确修复的中枢机制。
2. **失败条件化知识补充必要**：去知识增强路径降 5.33/5.53 点，说明第三方知识复用不是边角料。
3. **PSM 有额外增益**：去补丁策略元策略降 3.33/1.01 点——学习"验证过的局部编辑该跨轮怎么应用"额外有用。
4. **五轮预算符合稳定性**：延长到十轮无明显持续增益，round 5 是成本-性能-稳定的预定义操作点。

## 5. 借鉴价值

### 对该领域的贡献
把 Skill 修复从"文档/层级的文本编辑"推进到"**工作流节点 + 机制关系 + L2/L3 地址的类型化定位**"，并给出"归因→局部补丁→第三方有界复用→评估门控→策略记忆"的完整闭环。对用户研究的 skill 生命周期，这是**技能优化/修复侧**的强代表——回答了"技能怎么改才最局部、第三方知识怎么安全借用"，与 SkillGrad/SkillOpt 形成"层感知→节点机制定位"的递进。

### 横向对比
- 相比 **SkillGrad**（层感知多文件补丁）：WML 解决了层内歧义——用一个类型化路由契约把"单机制缺陷→L3、多关系缺陷→L2"分开，最小编辑目标可机械检查。
- 相比 **SkillRevise**（冷启动技能修订）：WML 聚焦局部归因 + 第三方有界复用 + 优化器侧 PSM，而非通用修订。
- 相比 **ASPIRE / ComfyClaw**（技能从失败归因学习）：WML 的归因面向**结构化 Skill 工件本身**（节点/机制/L2/L3 地址），且复用第三方知识而非仅自身轨迹。

### 局限性
- 实证聚焦电子表格 agent；六节点本体/机制词汇/L2/L3 schema 需在软件维护、浏览器控制、具身任务验证。
- WikiTableQuestions 是工作表形式迁移，非通用 OOD 迁移。
- 补丁门控用同批比较，独立长程回归集是未来工作。
- 归因依赖 LLM 诊断 + 确定性 registry，registry 覆盖有限时归因可能 abstain。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillRevise_Orchestrating_Cold-Start_Skill_Refinement_for_Self-Improving_AI_Agents|SkillRevise]] — 技能修订
- [[SkillGrad]] — 层感知技能补丁（WML 直接前身）
- [[SkillOpt]] — 外部 Skill 文档有界编辑
- [[ASPIRE_Agentic_Skills_Discovery_for_Robotics|ASPIRE]] — 失败归因→技能（具身）

### 对比分析
| 对比维度 | 本文 (WML) | SkillRevise | ASPIRE | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 工作流局部归因+第三方复用 | 冷启动技能修订 | 机器人调试经验→技能 | **WML 聚焦"改哪最局部+借谁知识"** |
| 方法范式 | 节点-机制归因+WGSO闭环+PSM | 修订循环 | 执行引擎+技能库+进化搜索 | 类型化定位 vs 通用修订 vs 经验蒸馏 |
| 编辑目标 | L2/L3 类型化地址 | 文档级 | 程序级 | WML 最小编辑目标可机械检查 |
| 信号 | 归因证据+同批门控 | 根因诊断 | 逐原语轨迹 | 归因路由 vs 诊断 vs 归因定位 |
| 结论一致性 | 局部归因是精确修复中枢 | 修订必要 | 归因失败→验证修复 | 三者在"技能修复"环节互补 |

### 位置定位
- **本文在领域中的位置**：技能**优化/修复侧**的类型化定位代表（SkillGrad 层感知的推进）。
- **演进关系**：技能形成（trace→skill）→ 优化修复（SkillOpt/SkillGrad → **WML 节点机制定位**）→ 建库检索（SkillCenter/SkillTrace）→ 演化维护（GSE）。WML 补上"技能怎么改得最局部、第三方知识怎么安全借用"。
- **后续研究方向**：① 把 WML 的 L2/L3 类型化归因与 Skill Coverage 的 SBC 分母结合，量化"修复后哪些行为约束被补测"；② 与 GSE 的重放验证结合做独立长程回归门控；③ 把归因路由推广到非电子表格的具身/软件维护域。

## 我的评价

**8.1/10** — 以"Node–Mechanism Attribution 类型化定位 + WGSO 闭环 + PSM 策略记忆"把 Skill 修复从"改哪一层"推进到"改哪个节点、哪个机制、哪个 L2/L3 地址"，四列全第一、去归因降 5.33/7.89 点、第三方知识有界复用不污染部署工件。局限是实证聚焦电子表格、registry 覆盖有限时归因会 abstain。

## 相关论文
- [[SkillRevise_Orchestrating_Cold-Start_Skill_Refinement_for_Self-Improving_AI_Agents|SkillRevise]] — 技能修订，同属修复环节
- [[SkillGrad]] — 层感知技能补丁，WML 的直接前身
- [[SkillOpt]] — 外部 Skill 文档有界编辑，对照
- [[ASPIRE_Agentic_Skills_Discovery_for_Robotics|ASPIRE]] — 失败归因→技能，归因机制同簇

## 外部资源
- [论文链接](https://arxiv.org/abs/2607.20999)
- [GitHub](https://github.com/xiaolin9595/workflow-localized-mechanism-learning)