---
date: "2026-04-18"
paper_id: "arXiv:2604.15097"
title: "From Procedural Skills to Strategy Genes"
authors: "Junjie Wang, Yiming Ren, Haoyang Zhang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - memory-to-skill
  - experience-representation
  - strategy-genes
  - test-time-evolution
  - skill-compression
quality_score: "8.8/10"
pdf_path: "2604.15097.pdf"
created: "2026-08-13"
updated: "2026-08-13"
status: analyzed
---

# From Procedural Skills to Strategy Genes

## 基础信息
- **论文ID**：arXiv:2604.15097
- **作者**：Junjie Wang, Yiming Ren, Haoyang Zhang
- **机构**：Infinite Evolution Lab (EvoMap); Tsinghua University (wangjunjie@sz.tsinghua.edu.cn, rym24@mails.tsinghua.edu.cn, 17@evomap.ai)
- **发布时间**：2026-04-18
- **会议/期刊**：arXiv preprint (cs.SE)
- **链接**：[arXiv](https://arxiv.org/abs/2604.15097) | [PDF](https://arxiv.org/pdf/2604.15097) | [本地PDF](2604.15097.pdf)

## 摘要

### 英文摘要
This beta technical report asks how reusable experience should be represented so that it can function as effective test-time control and as a substrate for iterative evolution. We study this question in 4,590 controlled trials across 45 scientific code-solving scenarios. We find that documentation-oriented Skill packages provide unstable control: their useful signal is sparse, and expanding a compact experience object into a fuller documentation package often fails to help and can degrade the overall average. We further show that representation itself is a first-order factor. A compact Gene representation yields the strongest overall average, remains competitive under substantial structural perturbations, and outperforms matched-budget Skill fragments, while reattaching documentation-oriented material usually weakens rather than improves it. Beyond one-shot control, we show that Gene is also a better carrier for iterative experience accumulation: attached failure history is more effective in Gene than in Skill or freeform text, editable structure matters beyond content alone, and failure information is most useful when distilled into compact warnings rather than naively appended. On CritPt, gene-evolved systems improve over their paired base models from 9.1% to 18.57% and from 17.7% to 27.14%. These results suggest that the core problem in experience reuse is not how to supply more experience, but how to encode experience as a compact, control-oriented, evolution-ready object.

### 中文翻译
这份 beta 技术报告探讨了一个核心问题：**可复用的经验应该如何表示，才能既作为有效的测试时控制信号，又能作为迭代进化的基底？** 作者在 45 个科学代码求解场景的 4,590 次对照试验中系统地研究了这个问题。研究发现：面向文档的 Skill 包提供不稳定的控制——其有用信号稀疏，将紧凑的经验对象扩展为完整文档包通常不仅无帮助，反而会降低整体平均性能。进一步证明，**表示形式本身就是一阶因素**。紧凑的 Gene 表示取得了最强的整体平均性能，在较大结构扰动下保持竞争力，且优于同预算的 Skill 片段，而重新附加文档材料通常会削弱而非增强它。在一次性控制之外，Gene 也是更好的迭代经验积累载体：附加的失败历史在 Gene 中比在 Skill 或自由文本中更有效，可编辑结构的重要性超越内容本身，失败信息最有用的是蒸馏为紧凑警告而非简单追加。在 CritPt 上，基因进化系统的性能从 9.1% 提升到 18.57%，从 17.7% 提升到 27.14%。这些结果表明，经验复用的核心问题不是如何提供更多经验，而是如何将经验编码为紧凑、面向控制、可进化的对象。

## 1. 解决什么问题？

### 背景
LLM 智能体在执行真实任务时积累了大量操作经验。这些经验以多种形式保存：原始轨迹（episodic traces）、反思摘要、程序性技能（procedural skills）等。但一个根本问题始终未得到系统解答——**经验应该以什么形式表示，才能在测试时有效引导模型行为，同时又支持持续迭代进化？**

当前主流做法是将经验组织为"文档化技能包"（documentation-oriented Skill packages），类似于人类编写的技术文档，包含概述、工作流、注意事项、API 参考、示例代码等。这种形式在为人类读者设计时很自然，但作为模型推理时的控制信号时，其有效性从未被严格检验。

### 问题是什么
三大核心问题：

1. **文档化技能是否是一个好的控制信号载体？** 技能包包含大量文本，但其中真正能影响模型行为的有用信号可能非常稀疏。扩展经验对象的体积是否真的有助于控制？

2. **经验表示形式本身是否比经验内容更重要？** 同样是 230 tokens 的预算，用于描述策略步骤 vs 压缩的工作流片段，哪个更有效？表示形式是否是一个独立于内容的一阶因素？

3. **什么样的表示最适合作为迭代进化的载体？** 经验积累不是一次性的事——智能体会经历失败、修正、再尝试。在迭代过程中，失败历史应该以什么格式附着在经验对象上？结构是否比内容更重要？

现有方法（MSCE、SKILL-DISCO 等）不加批判地采用文档化技能表示，从未系统检验过"这是否是好的控制表示"。本文通过 4,590 次对照试验，用严格的实验证据回答了这个问题。

## 2. 用了什么方法？

### 核心思想
**经验复用的核心问题不是"给多少经验"，而是"经验怎么编码"。** 作者提出两种经验表示范式的对比：传统文档化 Skill（~2,500 tokens，面向人类阅读） vs 紧凑策略 Gene（~230 tokens，面向模型控制）。通过大规模消融实验证明：表示形式是一阶因素，更紧凑、面向控制的表示在几乎所有场景中优于更详细的文档化表示。

30 秒版本：与其把经验写成一本"操作手册"给 AI 看，不如把它写成一组"控制基因"——紧凑、结构化、只包含最关键的控制信号，并配有明确的"避免"提示和验证钩子。

### 方法架构

![[2604.15097_teaser_page1.png|800]]

*图 1：本文核心对比——文档化 Skill（~2,500 tokens，面向人类阅读，控制信号稀疏） vs 紧凑 Gene（~230 tokens，面向模型控制，信号密集）*

**经验表示框架**：形式化定义可复用经验为从问题求解轨迹 H 中导出的外部化对象 r = phi(H)。在测试时，参数冻结的模型 theta 根据任务输入 x 和经验表示 r 生成输出。只有能引起测试时行为可测量偏移的表示才被视为"控制相关"。

**两种表示范式**：

- **Procedural Skills（文档化技能）**：~2,500 tokens，包含主文档（概述、工作流、陷阱、错误处理）和辅助材料（API 笔记、示例、脚本），面向人类阅读和文档维护。
- **Strategy Genes（策略基因）**：~230 tokens，面向模型控制的结构化表示，建模为 g = (m, u, pi, alpha, c, v)，其中 m 为任务匹配信号，u 为紧凑摘要，pi 为策略步骤，alpha 为失败感知的 AVOID 提示，c 为可选执行约束，v 为可选验证钩子。

**Gene Evolution Protocol (GEP)**：将 Gene 规范化为结构化、可进化的对象，定义三种对象类型和六阶段进化循环：

- 三种对象：Gene（原子能力单元）、Capsule（已验证的任务级执行路径，含审计轨迹）、Event（不可变的进化日志）
- 六阶段循环：Scan（监控运行时轨迹）→ Signal（将原始轨迹转换为协议信号）→ Intent（确定进化目标）→ Mutate（生成候选资产）→ Validate（沙箱执行验证）→ Solidify（持久化已验证能力）

![[2604.15097_skill-components_page1.png|800]]

*图 2：Skill 分解与 Gene 结构对比——展示 Skill 的各个组件（概述、工作流、陷阱、快速参考、错误处理）与 Gene 的紧凑结构（匹配信号、摘要、策略步骤、AVOID 提示、执行约束、验证钩子）*

**实验设计——三大分析探针**：

1. **Skill Probe（1,440 次试验）**：分解 Skill 为各个组件，测试每个组件单独的控制效果，以及预算匹配后的对比。
2. **Gene Probe（1,890 次试验）**：测试 Gene 的渐进式构建、内容/结构扰动鲁棒性、文档重附加、多 Gene 组合。
3. **Evolution Probe（1,260 次试验）**：测试 Gene 作为经验积累载体的优势——载体格式对比、可编辑结构 vs 扁平白话、失败历史编码策略。

**评估流水线**：所有 4,590 次试验共享执行流水线——两个固定 Gemini 模型（Gemini 3.1 Pro Preview 和 Gemini 3.1 Flash Lite Preview），模型生成 Python 程序，在沙箱中执行（120 秒超时），场景特定测试脚本评估预定义检查点。主指标为检查点通过率，温度固定 0.05，最大输出 16,384 tokens。

### 关键创新

1. **从"内容导向"到"控制导向"的表示转变**：将经验复用问题从"提供多少经验"重构为"经验对象如何编码才能有效控制测试时行为"。这是对 memory-to-skill 方向根本假设的挑战——文档化技能可能不是最优表示。

2. **Strategy Genes 作为控制导向经验对象**：提出 Gene 这一紧凑（~230 tokens）、结构化、面向行为控制的经验表示，与文档化 Skill（~2,500 tokens）有本质区别——不是压缩的 Skill，而是不同的抽象层次，围绕控制逻辑（匹配信号、策略步骤、AVOID 提示）而非文档逻辑组织。

3. **Gene Evolution Protocol (GEP)**：将有用提示片段提升为可分析、可组合、可进化的经验对象，定义了稳定的边界、显式字段和生命周期管理。这是从"提示工程"到"软件工程化经验管理"的关键一步。

4. **选择性（而非叠加式）经验积累的证据**：证明经验积累最有效的方式是选择性和结构化的，而非叠加式的。紧凑警告优于混合策略-失败捆绑，可编辑结构的重要性超越内容本身，简单追加失败历史会稀释原本有效的控制对象。

### 数学公式

Gene 形式化定义：

$$g = (m, u, \pi, \alpha, c, v)$$

其中：
- m = 任务匹配信号（task-matching signals）
- u = 紧凑摘要（compact summary）
- pi = 策略步骤（strategic steps）
- alpha = 失败感知的 AVOID 提示（failure-aware AVOID cues）
- c = 可选执行约束（optional execution constraints）
- v = 可选验证钩子（optional validation hooks）

检查点通过率（主指标）：

$$r_i = \frac{p_i}{n_i}$$

其中 p_i = 通过的检查点数，n_i = 总检查点数。性能提升以相对于无引导基线的百分点（delta pp）报告。

## 3. 实验怎么设计的？

### 数据集

**Gene-Bench（自定义基准）**：
- 4,590 次保留试验，跨 45 个科学代码求解场景
- 每个场景是自包含任务，配有场景特定测试脚本
- 评估基于检查点（非二元通过/失败），每场景 1-15 个检查点
- 检查点分布：15 检查点（6 场景）、14（1）、13（2）、12（5）、11（4）、10（10）、8（1）、3（2）、2（4）、1（9）
- 领域：生物信息学、神经科学、化学、地震学、气候/大气科学、信号处理、网络分析、金融、机器人、量子计算
- 任务类型：结构化解析/转换、科学分析流水线、模拟/拟合、算法规划、结构化输出生成

![[2604.15097_scenario_checkpoint_distribution_page1.png|600]]

*图 3：Gene-Bench 场景检查点分布——覆盖 45 个科学代码场景的复杂度分布*

**CritPt（用于进化实验的外部基准）**：
- 前沿物理学推理基准 [Zhu et al. 2025]
- 测试高级物理推理和代码生成能力
- 用于评估基因进化系统与基线和前沿模型的对比

### 基线方法

- **无引导**：仅任务描述，无辅助控制提示
- **完整 Skill 包**：文档化经验对象（~2,500 tokens），含主文档和辅助材料
- **Skill 组件分解**：Skill-Overview / Skill-Workflow / Skill-Pitfalls / Skill-QuickRef / Skill-ErrorHandling
- **预算匹配 Skill 片段**：Skill 组件压缩至 ~230 tokens 以匹配 Gene 预算
- **Gene 变体**：渐进式构建（仅关键词 / 关键词+摘要 / 完整 Gene）、内容扰动（错误算法/错误领域）、结构扰动（优先级反转/过度约束/过时范式）
- **Gene + 文档**：Gene 附加 API 笔记或示例
- **多 Gene 组合**：两个互补 / 三个互补 / 两个冲突
- **载体格式对比**：Skill+失败 / Freeform+失败 / Gene+失败
- **结构对比**：Gene 结构化 vs Gene 扁平白话
- **失败编码**：失败优先 / 策略优先 / 仅策略 / 仅失败警告
- **CritPt 基线**：Gemini 3 Pro Preview, Gemini 3.1 Pro Preview, GPT-5.4 Pro, GPT-5.4, GPT-5.3 Codex, Claude Opus 4.6, GPT-5.4 mini, Gemini 3 Pro Preview (high), Claude Sonnet 4.5

### 评估指标

- **主指标**：检查点通过率（ri = pi/ni），报告为所有试验的试验级通过率平均值
- **辅助指标**：完全通过率（所有检查点通过），仅用于描述性参考
- **相对指标**：相对于无引导基线的提升百分点（delta pp）
- **聚合**：算术平均试验级通过率；"Avg." 表示 Pro 和 Flash 模型的均值
- **执行约束**：每试验 120 秒超时，沙箱执行

### 主要结果

**整体对比（Table 1）**：
| 条件 | Pro | Flash | Avg. | Delta |
|------|-----|-------|------|-------|
| 无引导 | 60.1% | 41.8% | 51.0% | -- |
| Skill（完整） | 50.7% | 49.0% | 49.9% | -1.1pp |
| **Gene** | **59.9%** | **48.2%** | **54.0%** | **+3.0pp** |

**Skill 分解（Table 12）**：
| 组件 | Avg. | Delta |
|------|------|-------|
| Skill-Overview | 46.3% | -4.7pp |
| Skill-Pitfalls | 50.1% | +0.1pp |
| Skill-QuickRef | 51.5% | +0.5pp |
| Skill-ErrorHandling | 51.7% | +0.7pp |
| **Skill-Workflow** | **52.5%** | **+1.5pp** |
| **Gene（对比）** | **54.0%** | **+3.0pp** |

**预算匹配 Skill vs Gene（Table 13）**：
| 条件 | Avg. | Delta |
|------|------|-------|
| Skill-Workflow-Short | 51.5% | +0.5pp |
| Skill-Pitfalls-Short | 52.0% | +1.0pp |
| **Gene** | **54.0%** | **+3.0pp** |

**渐进式 Gene 构建（Table 2）**：
| 条件 | Avg. | Delta |
|------|------|-------|
| 关键词 + 摘要 | 51.0% | 0.0pp |
| 仅关键词 | 53.5% | +2.5pp |
| 关键词 + 摘要 + 策略（完整 Gene） | 54.0% | +3.0pp |

**Gene 扰动鲁棒性（Table 14）**：
| 条件 | 性能 |
|------|------|
| 干净 Gene | 54.0% |
| 错误算法 | 48.8%（严重退化） |
| 错误领域 | 49.4%（严重退化） |
| 优先级反转 | 52.8%（仍有竞争力） |
| 过度约束 | **55.9%（超干净 Gene）** |
| 过时范式 | **56.6%（最佳）** |

**文档重附加（Table 3）**：
| 条件 | Avg. | Delta |
|------|------|-------|
| Gene 单独 | 54.0% | +3.0pp |
| Gene + API 笔记 | 51.5% | +0.5pp |
| Gene + 示例 | 52.0% | +1.0pp |

**CritPt 进化结果**：
![[2604.15097_figure_model_ranking_vs_evolver_page1.png|700]]

*图 4：CritPt 进化结果——基因进化系统（Evolver）与其配对基线模型的对比，以及与前沿模型的横向比较*

| 模型 | 基线 | 进化后 | 提升 |
|------|------|--------|------|
| Gemini 3 Pro Preview | 9.1% | 18.57% | +9.47pp |
| Gemini 3.1 Pro Preview | 17.7% | 27.14% | +9.44pp |

## 4. 消融实验与结论

### 消融设计

**4.1 Skill 组件分解（Section 8.1）**。将完整 Skill 包分解为各个组件，测试每个组件的单独控制效果。发现：仅 Skill-Workflow（+1.5pp）明显有用；Skill-Overview 强烈有害（-4.7pp）；有用信号稀疏且集中在狭窄的过程性切片中。

**4.2 预算匹配对比（Section 8.2）**。将 Skill 片段压缩至 ~230 tokens 以匹配 Gene 预算。发现：缩短后的 Skill 片段大幅优于完整 Skill 包，但 Gene（+3.0pp）仍优于缩短的 Skill-Workflow（+0.5pp）和 Skill-Pitfalls（+1.0pp），证明优势不可归因于简洁性。

**4.3 渐进式 Gene 构建（Section 8.3）**。从仅关键词 → 关键词+摘要 → 完整 Gene 逐步构建。发现：收益非线性，仅关键词已有不错表现（53.5%，+2.5pp），但完整 Gene 达到最高（54.0%，+3.0pp）。收益仅在经验达到策略层时出现。

**4.4 内容 vs 结构扰动（Section 8.4）**。测试语义污染（错误算法、错误领域）和结构扭曲（优先级反转、过度约束、过时范式）。发现：语义污染伤害更大（错误算法 48.8%，错误领域 49.4%），而结构扭曲保持竞争力甚至超过干净 Gene（过度约束 55.9%，过时范式 56.6%）。

**4.5 文档重附加（Section 8.5）**。将文档材料（API 笔记、示例）附加回 Gene。发现：Gene 单独（54.0%）优于 Gene+API 笔记（51.5%）和 Gene+示例（52.0%）。添加文档稀释而非补充。

**4.6 多 Gene 组合（Section 8.6）**。测试两个互补、三个互补、两个冲突 Gene。发现：互补组合比冲突组合更有害（两个互补 44.9%，-6.1pp；两个冲突 53.2%，+2.2pp）。最佳条件仍然是单个目标导向的 Gene。可复用性存在范围边界。

**4.7 失败历史载体格式（Section 8.7）**。将相同失败历史附加到 Gene、Skill 和自由文本载体。发现：Gene+失败（52.0%，+1.0pp）是失败附加条件下最好的，但仍低于 Gene 单独（54.0%）。载体格式至关重要。

**4.8 可编辑结构 vs 扁平白话（Section 8.8）**。将 Gene 内容以结构化 GEP 形式 vs 扁平白话呈现。发现：结构化 Gene（54.0%，+3.0pp）大幅优于扁平白话（50.5%，-0.5pp）。可编辑结构的重要性超越内容本身。

**4.9 失败历史编码（Section 8.9）**。以不同顺序组合失败和策略信息。发现：**仅失败警告（54.4%，+4.6pp）是最强条件**，优于混合顺序（失败优先 50.5%，策略优先 51.8%）和仅策略（52.3%）。失败信息最有用的是蒸馏为独立紧凑警告。

### 关键结论

1. **表示形式是一阶因素**：Gene 的结构和紧凑性本身贡献了额外的性能优势，超越简短的 Skill 片段。
2. **"少即是多"的实验证据**：紧凑 Gene 优于完整文档化 Skill，添加文档材料稀释而非增强控制信号。
3. **语义准确性 > 结构完整性**：内容错误比结构扭曲更具破坏性，过度的结构约束甚至可能意外有益（过度约束 55.9%）。
4. **可组合性存在边界**：多 Gene 组合在当前形式下不可靠，单个目标导向的 Gene 最佳。
5. **失败信息最有效的是蒸馏为紧凑警告**：独立、紧凑的失败警告（54.4%）优于任何混合策略-失败捆绑（最差 50.5%）。
6. **结构 > 内容**：相同内容以结构化 vs 扁平白话呈现，性能差距达 4.5pp。

## 5. 借鉴价值

### 对该领域的贡献

1. **对 memory-to-skill 方向的根本挑战**：本文提供了系统性的实验证据，质疑了当前主流方法（MSCE、SKILL-DISCO 等）采用文档化技能表示的假设。紧凑、面向控制的 Gene 表示可能比文档化 Skill 更适合作为经验复用的载体。

2. **"表示形式是一阶因素"的实证证据**：通过 4,590 次对照试验，证明了表示形式对性能的影响是独立的、可测量的，且大于内容量的影响。这是对"更多信息 = 更好控制"直觉的反驳。

3. **Gene Evolution Protocol 作为提示工程→软件工程的桥梁**：将提示片段提升为结构化、可验证、可进化的软件对象，为经验复用的工程化实践提供了原型。

### 横向对比

与 memory-to-skill 方向的已有工作相比：

- **MSCE** 将 memory 转换为 L2 policies（文档化 skills），但本文的发现直接挑战了 MSCE 的表示选择——紧凑 Gene 可能比文档化 Skill 更适合作为 memory→skill 的中间表示。MSCE 的证据链接和决策指导虽增加了可解释性，但可能稀释了控制信号。

- **Experience Compression Spectrum** 提出 memory→skills→rules 是一个压缩谱系。本文的 Gene 可以理解为压缩谱系上的一个最优压缩点——比 Skill 更紧凑（更高压缩），但保留了足够的控制信号。Gene 的"可编辑结构"正是压缩谱系中"跨级别自适应"的一种实现。

- **SkillEvolBench** 关注"能否将经验转换为技能"，本文关注"转换后的表示是否有效"。两者结合：SkillEvolBench 评估转换能力，本文评估表示质量。

- **EvoClawBench** 关注智能体能否从自身运行中学习可复用技能，但未系统性地比较不同表示形式的差异。

### 局限性

1. **单一模型家族**：所有实验仅使用 Gemini 模型（Gemini 3.1 Pro Preview 和 Gemini 3.1 Flash Lite Preview），结果可能不泛化到其他模型家族。
2. **限于科学代码求解领域**：基准限制在科学代码求解场景，发现可能不转移到其他任务领域（如对话、工具使用、创意写作）。
3. **Beta 技术报告**：论文明确标注为"beta technical report"，表明工作仍是初步的，可能修订。
4. **非组合性**：在专门化场景下，Gene 的组合性受限；论文指出这不应被解读为 Gene 本质非组合性，而是朴素组合不足。
5. **成本统计不完整**：CritPt 进化实验仅统计了输入/输出 token 成本（~$0.81），推理 token 成本无法可靠恢复。
6. **可复用性有范围边界**：Gene 可复用但不是无约束的"技能袋"意义上的，其有效性取决于选择足够目标导向的控制对象。
7. **文档化技能在其他用途仍有价值**：论文承认文档化技能在文档、教学、维护和迁移方面仍有价值，只是在测试时控制方面表现不佳。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]]
- [[Experience_Compression_Spectrum_Unifying_Memory_Skills_and_Rules|Experience Compression Spectrum]]
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]

### 对比分析

| 对比维度 | 本文 (Strategy Genes) | MSCE | Experience Compression Spectrum | SkillEvolBench |
|----------|------|------|------|------|
| 论文类型 | 方法（对照实验） | 方法（治理框架） | 立场/综述 | 基准 |
| 核心问题 | 经验应以何种形式表示？ | 如何将受治理的记忆结晶为技能？ | 记忆、技能、规则是同一压缩轴上的不同点？ | 经验能否蒸馏为可复用技能？ |
| 对经验的看法 | 表示形式是一阶因素，紧凑优于文档 | 有证据支撑、正收益的策略才可结晶 | 经验压缩程度决定性能 | 当前技能蒸馏存在有损抽象瓶颈 |
| 与本文的关系 | -- | 本文挑战 MSCE 的文档化表示选择 | 本文的 Gene 是压缩谱系上的最优压缩点 | 本文关注表示质量，SkillEvolBench 关注转换能力 |
| 实验规模 | 4,590 次对照试验 | 5 域 + 跨域迁移 | 22 篇论文引用分析 | 180 任务，10 模型配置 |
| 核心结论 | 紧凑面向控制的表示最优 | 受治理的记忆→技能提拔有效 | 存在"缺失对角线" | 局部适应但不形成可靠技能 |
| 表示范式 | Compact Gene (~230 tokens) | 文档化 L2 policies | 压缩谱系（L0-L3） | 技能（蒸馏自经验） |
| 可编辑结构 | 是核心优势 | 部分支持 | 提出但未实现 | 未涉及 |
| 失败处理 | 蒸馏为紧凑警告 | 反证据约束边界 | 未涉及 | 未涉及 |

### 位置定位

在 memory-to-skill 方向中，本文处于**底层方法论**位置——它不提供新的 memory-to-skill 转换算法，而是挑战了整个领域对"经验表示形式"的基本假设。当前主流方法（MSCE、SKILL-DISCO、Trace2Skill 等）默认采用文档化技能表示，但本文提供了系统性的实验证据表明这种表示可能不是最优的。

**具体关系**：

- **与 MSCE**：MSCE 的"有证据支撑、正收益、近期稳定"的治理思路是优秀的，但其输出的技能是文档化形式。本文的发现建议：MSCE 的输出格式应当从文档化技能改为紧凑 Gene。如果 MSCE 的治理 + Gene 的表示，可能产生更好的协同效应。

- **与 Experience Compression Spectrum**：本文的 Gene 可以理解为压缩谱系上的一个实证最优压缩点——比 Skill 更紧凑（~230 tokens vs ~2,500 tokens，约 10x 压缩），但保留了足够的控制信号。Gene 的"可编辑结构"提供了压缩谱系中所缺失的"跨级别自适应"的一种实现形式。

- **与 SkillEvolBench**：SkillEvolBench 发现"技能蒸馏常是有损的"，本文从另一个角度给出了解释——技能蒸馏的质量问题很可能不仅是压缩方法的缺陷，更是**表示形式本身的问题**。文档化技能本身就不是一个好的控制信号载体，所以即使蒸馏保真度很高，控制效果也可能不佳。

## 我的评价

**8.8/10** — 一篇具有颠覆性意义的实验报告，用大规模对照试验挑战了 memory-to-skill 领域的根本假设（文档化技能是最优表示），提出了紧凑、面向控制、可进化的 Gene 作为替代方案。4,590 次试验的设计严谨、消融全面，结论有充分的实证支撑。扣分项在于：仅使用 Gemini 模型家族，需在更多模型上验证；Gene 的自动构建方法和与现有 memory-to-skill 系统的集成方案未充分讨论；作为"beta technical report"可能还有后续修订。但对 memory-to-skill 方向的研究者而言，本文提出的"表示形式是一阶因素"这一发现具有重要的指导意义——我们可能一直在用错误的表示形式。

## 相关论文
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]] — 本文挑战其文档化技能表示选择
- [[Experience_Compression_Spectrum_Unifying_Memory_Skills_and_Rules|Experience Compression Spectrum]] — 本文的 Gene 是其压缩谱系上的最优压缩点
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]] — 互补视角：转换能力 vs 表示质量
- [[EvoClawBench_Can_Agents_Learn_Reusable_Skills_from_Their_Own_Runs|EvoClawBench]] — 可复用技能学习的基准环境
- [[CODESKILL_Learning_Self-Evolving_Skills_for_Coding_Agents|CODESKILL]] — 代码智能体的自进化技能

## 外部资源
- [arXiv](https://arxiv.org/abs/2604.15097)
- [PDF](https://arxiv.org/pdf/2604.15097)
- 代码：暂无公开代码仓库
- 项目页面：暂无