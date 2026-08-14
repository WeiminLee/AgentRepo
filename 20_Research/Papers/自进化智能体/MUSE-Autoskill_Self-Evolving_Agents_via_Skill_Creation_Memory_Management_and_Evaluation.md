---
date: "2026-08-11"
paper_id: "arXiv:2605.27366"
title: "MUSE-Autoskill: Self-Evolving Agents via Skill Creation, Memory, Management, and Evaluation"
aliases: [MUSE-Autoskill, MUSE-Autoskill Agent]
authors: "Huawei Lin, Peng Li, Jie Song, Fuxin Jiang, Tieying Zhang"
institution: "ByteDance Inc. (字节跳动), Rochester Institute of Technology"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - skill-evolution
  - skill-lifecycle
  - MUSE
  - skill-memory
  - skill-management
  - skill-transfer
  - context-management
  - training-free
quality_score: "8.5/10"
related_papers:
  - "AutoSkill_Experience-Driven_Lifelong_Learning_via_Skill_Self-Evolution"
  - "EvoSkill_Automated_Skill_Discovery_for_Multi-Agent_Systems"
  - "SkillGen_Iterative_Refinement_via_Contrastive_Induction"
  - "Skill1_Unified_RL_for_Skill_Evolution"
  - "SkillOS_Trainable_Curator_for_Skill_Repositories"
  - "Voyager_An_Open-Ended_Embodied_Agent_with_Large_Language_Models"
  - "Anthropic_Skills_Standardized_Portable_Skill_Folders"
  - "SkillProx_Self-Evolving_Agent_Skills_via_Proximal_Textual_Gradient_Descent"
  - "SkillHone_Continual_Agent_Skill_Evolution_Through_Persistent_Decision_History"
  - "D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL"
created: "2026-08-11"
updated: "2026-08-11"
status: analyzed
---

# MUSE-Autoskill: Self-Evolving Agents via Skill Creation, Memory, Management, and Evaluation

## 基础信息

- **论文ID**：arXiv:2605.27366
- **标题**：MUSE-Autoskill: Self-Evolving Agents via Skill Creation, Memory, Management, and Evaluation
- **作者**：Huawei Lin, Peng Li, Jie Song, Fuxin Jiang, Tieying Zhang
- **机构**：ByteDance Inc.（字节跳动），Rochester Institute of Technology
- **领域**：自进化智能体
- **标签**：`论文笔记` `自进化智能体` `skill-evolution` `skill-lifecycle` `MUSE` `skill-memory` `skill-management` `skill-transfer` `context-management` `training-free`
- **质量评分**：8.5/10
- **arXiv链接**：https://arxiv.org/abs/2605.27366
- **提交日期**：2026-05-26（v1），2026-07-03（v2）
- **DOI**：10.48550/arXiv.2605.27366

## 摘要（中英文对照）

> **English Abstract:**
> Large language model (LLM) agents rely on reusable skills to solve complex tasks, but existing skill creation approaches often treat skills as isolated, static artifacts, limiting reusability, reliability, and long-term improvement. We propose **MUSE-Autoskill Agent** (**M**emory-**U**tilizing **S**kill **E**volution), a skill-centric agent framework that creates, reuses, and refines skills under a unified lifecycle: creation, memory, management, evaluation, and refinement. MUSE creates skills on demand, stores them across tasks, retrieves them through a skill catalog, and accumulates per-skill experience for later reuse and adaptation. Across the main reported settings on SkillsBench and SkillLearnBench, MUSE-Autoskill outperforms Hermes, Codex, and Claude Code. On SkillsBench, its self-created skills surpass human-authored skills on the successfully covered subset (85.24% vs. 81.17%), showing that lifecycle-managed skills can distill agent experience into highly effective reusable assets; MUSE-created skills also transfer to Hermes more effectively than Codex- or Claude-created skills, reaching 51.90% accuracy under transfer. These results highlight the importance of treating skills as long-lived, experience-aware, and testable assets.

> **中文摘要：**
> 大型语言模型（LLM）智能体依赖可复用技能来解决复杂任务，但现有的技能生成方法通常将技能视为孤立、静态的产物，限制了可复用性、可靠性和长期改进能力。本文提出 **MUSE-Autoskill Agent**（Memory-Utilizing Skill Evolution），一个以技能为中心的智能体框架，在统一的技能生命周期（创建、记忆、管理、评估和优化）中创建、复用和优化技能。MUSE 按需创建技能，跨任务存储，通过技能目录检索，并积累每个技能的跨任务经验以供后续复用和适应。在 SkillsBench 和 SkillLearnBench 的主要报告设置中，MUSE-Autoskill 优于 Hermes、Codex 和 Claude Code。在 SkillsBench 上，其自创技能在成功覆盖的子集上超越了人类编写的技能（85.24% vs 81.17%），表明生命周期管理的技能可以将智能体经验提炼为高效的复用资产；MUSE 创建的技能在迁移到 Hermes 时也优于 Codex 或 Claude Code 创建的技能，在迁移条件下达到 51.90% 的准确率。这些结果凸显了将技能视为长期存在、经验感知和可测试资产的重要性。

## 1. 解决什么问题？

### 背景

LLM 智能体在执行复杂、多步骤的真实世界任务时，需要复用可模块化的能力单元——即 **技能（skills）**。技能将过程、可执行代码或领域特定指令封装成可组合的解决方案，是实现可扩展智能体系统的自然抽象。然而，现有技能系统在以下四个关键环节存在缺口：

1. **创建-使用错位（Creation-Usage Mismatch）**：技能是在脱离智能体运行时上下文的情况下生成的，导致生成的技能与智能体实际执行环境不匹配。
2. **缺乏结构化技能记忆（No Structured Per-Skill Memory）**：技能使用后，跨任务的执行经验无法被积累和复用，每次使用都从零开始。
3. **静态未验证的技能（Static, Unvalidated Skills）**：生成的技能没有经过单元测试驱动的评估和迭代优化，可靠性无法保证。
4. **上下文处理能力弱（Poor Context Handling）**：使用扁平对话历史记录，在长周期任务中容易出现截断或溢出问题。

### 核心问题

> 现有技能生成方法将技能视为一次性、孤立的输出产物，限制了可复用性、可靠性和长期改进能力。

### 关键洞察

**技能不应该是单次生成的输出，而应该是智能体系统的长期演进资产。** 一个有用的技能应该在智能体推理循环内按需创建，与相关经验和元数据一起存储，在上下文相关时检索，通过测试和运行时反馈验证，并随着新证据的积累不断优化。

## 2. 用了什么方法？

### 核心思想

MUSE-Autoskill 将技能组织为一个统一的 **五阶段生命周期**：**创建（Creation）→ 记忆（Memory）→ 管理（Management）→ 评估（Evaluation）→ 优化（Refinement）**，使技能从一次性产物转变为可管理、可测试、可迁移的基础设施。

![[2605.27366_overview_page1.png|994]]

### 方法架构

#### 2.1 智能体框架（Agent Framework）

采用 ReAct 模式的迭代决策循环，包含三个核心阶段：

- **规划（Planning）**：解释输入查询，分解问题，选择策略，决定是否调用外部技能
- **行动（Action）**：执行计划步骤，通过内置工具调用技能（检索现有技能或调用 `skill_create` 创建新技能）
- **观察（Observation）**：收集执行结果，评估进度，迭代优化行为

![[2605.27366_agent_flow_page1.png|1026]]

#### 2.2 技能生命周期五阶段

**阶段一：技能创建（Skill Creation）**

通过内置的 `skill_create` 技能实现。当现有技能不足时，智能体提供高级功能规格，系统按以下流程构建技能：

1. 生成 `SKILL.md` 定义接口（名称、描述、输入、输出）
2. 规划内部结构（`scripts/`、`resources/`、`tests/`）
3. 生成对应文件
4. 注册前检查：有 `tests/` 目录的代码技能需通过测试；否则回退到沙箱执行检查和运行时反馈

**阶段二：技能记忆（Skill Memory）**

三种层级的记忆结构：

- **技能级记忆（Skill-level Memory）**：每个技能携带自己的 `.memory.md` 文件，记录跨任务的笔记、教训和使用观察。当同一技能后续被加载时，记忆内容与 `SKILL.md` 一起呈现，使智能体无需重新推导已有经验。
- **短期记忆（Short-term Memory）**：维护当前任务上下文，包括中间推理步骤、观察和临时执行结果，支持自适应压缩。
- **长期记忆（Long-term Memory）**：跨会话持久化的笔记，包括可复用结论、环境特性等，不会被压缩。

**阶段三：技能管理（Skill Management）**

- 使用 `SKILL.md` 元数据（名称、描述、输入、输出）作为技能索引
- 在任务启动时注入技能目录，实现渐进式披露（progressive disclosure）
- 支持三种维护操作：**优化（refinement）**、**合并（merging）** 和 **剪枝（pruning）**

**阶段四：技能评估（Skill Evaluation）**

- 代码技能：最强的评估信号来自 `tests/` 目录中的单元测试
- 纯文本技能和无测试代码技能：回退到沙箱执行、源轨迹检查和运行时反馈
- 只有通过测试/检查的技能才能注册到技能库

**阶段五：技能优化（Skill Refinement）**

- 当技能在评估或执行中失败时，自动触发 `update_skill` 修补包
- 形成 "创建→评估→注册" 循环，确保生成的技能具有可检查性和可优化性

#### 2.3 技能的解剖结构

![[2605.27366_skill_anatomy_page1.png|600]]

MUSE 创建的技能遵循 Anthropic Agent Skills 格式，每个技能是一个结构化目录：

```
skill-name/
  +-- SKILL.md          # 接口定义（YAML frontmatter + Markdown 正文）
  +-- .memory.md        # 技能级记忆（按需创建，不随技能传输）
  +-- scripts/          # 可执行代码（Python/shell/Node）
  +-- tests/            # pytest 兼容的代码验证
  +-- resources/        # 辅助数据文件
```

**关键特征**：MUSE 生成的技能以 `SKILL.md` 为主（90% 仅含 `SKILL.md`），中位数 310 行，远超人类编写的 165 行和 Codex/Claude Code 生成的 128/89 行，且是唯一会生成 `tests/` 目录的智能体。

#### 2.4 上下文管理（Context Management）

![[2605.27366_context_management_page1.png|600]]

MUSE 将上下文维护为 **对话节点的 DAG 图**，每个节点包含模型响应、工具调用、观察和 token 用量。每个节点有两组指针：

- 可变 `parent_id`：定义当前发送给 LLM 的 **活跃链（active chain）**
- 不可变 `history_prev`/`history_next`：定义 **完整历史（full history）**

**两级自适应压缩**：

- **Level-1 单节点压缩**：扫描活跃链中超过阈值（15K tokens）的单个节点，将其内容替换为简洁摘要
- **Level-2 链压缩**：当 Level-1 不足以将上下文控制在预算内（180K tokens）时，将中间连续范围的节点合并为一个合成摘要节点

**持久化机制**：完整会话状态（包括对话历史、技能使用记录和执行元数据）在每次会话后持久化为快照，支持跨会话恢复。

### 关键创新

1. **完整的技能生命周期**：首个将所有五个生命周期阶段（创建、记忆、管理、评估、优化）统一在一个训练无关（training-free）框架中的方法
2. **技能级记忆**：每个技能携带自己的 `.memory.md`，跨任务积累经验，这是区别于 MemGPT、Generative Agents、Reflexion 等现有记忆方案的关键创新
3. **自适应 DAG 上下文压缩**：两级压缩策略，保留关键上下文的同时控制 token 预算
4. **跨智能体技能迁移**：生成的技能无需修改即可被其他智能体使用，并得到了实验验证
5. **训练无关（Training-free）**：纯推理时操作，无需微调或RL训练，可跨 LLM 主干和智能体架构移植

### 与其他方法的对比

| 方法 | 创建 | 记忆 | 管理 | 评估 | 优化 | 跨智能体 | 训练无关 |
|------|:----:|:----:|:----:|:----:|:----:|:--------:|:--------:|
| Voyager | ✓ | ✗ | ✓ | △ | ✓ | △ | ✓ |
| AutoSkill | ✓ | △ | △ | ✗ | ✓ | ✗ | ✓ |
| EvoSkill | ✓ | ✗ | △ | ✓ | ✓ | ✗ | ✓ |
| SkillGen | ✓ | ✗ | ✗ | ✓ | ✓ | △ | ✓ |
| Anthropic Skills | ✓ | ✗ | ✓ | ✗ | ✗ | △ | ✓ |
| SkillMaster | ✓ | ✗ | △ | △ | ✓ | ✗ | ✗ |
| Skill1 | ✓ | △ | △ | △ | △ | ✗ | ✗ |
| SkillOS | ✓ | ✓ | ✓ | △ | ✓ | ✗ | ✗ |
| **MUSE-Autoskill** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** |

## 3. 实验怎么设计的？

### 数据集

- **SkillsBench**：75 个真实世界任务（四领域：18 科学工程 + 18 数据分析 + 14 文档处理 + 25 运维规划），每个任务在隔离 Docker 容器中运行，由自动验证器评分（[0,1]），每个任务-配置组合独立运行 5 次
- **SkillLearnBench**：20 个技能依赖任务 × 每个任务多个验证实例 = 100 个实例，专门用于评估持续技能生成

### 基线方法

四个智能体系统，**全部使用 GPT-5.5 作为骨干模型**（`gpt-5.5-2026-04-24`），确保性能差异反映的是系统设计而非模型能力：

- **Hermes**：baseline 智能体
- **Codex**：OpenAI 代码智能体
- **Claude Code**：Anthropic 代码智能体（通过兼容桥接调用 GPT-5.5）
- **MUSE-Autoskill**（本文方法）

### 评估指标

- **准确率（Accuracy）**：SkillsBench 为 75 任务 × 5 次 = 375 运行的奖励总和除以 375；SkillLearnBench 为成功实例数除以 100
- **严格分母**：自创技能设置中，未生成技能的任务记为 0（而非回填无技能结果）
- **成本指标**：Token 用量、延迟（秒）、交互轮数

### 主要结果

#### 3.1 技能使用效果（Skill Usage Effect）

| 基准 | 智能体 | 无技能 | 人类技能 | 自创技能 |
|------|--------|:------:|:--------:|:--------:|
| SkillsBench | Hermes | 37.24% | 48.02% | -- |
| SkillsBench | Codex | 44.80% | 57.58% | 47.52% |
| SkillsBench | Claude Code | 42.43% | 56.15% | 44.27% |
| SkillsBench | **MUSE-Autoskill** | **46.95%** | **59.67%** | **53.42%** |
| SkillLearnBench | Hermes | 37.0% | 70.0% | -- |
| SkillLearnBench | Codex | 39.0% | 68.0% | 40.0% |
| SkillLearnBench | Claude Code | 33.0% | 63.0% | 37.0% |
| SkillLearnBench | **MUSE-Autoskill** | **43.0%** | **72.0%** | **48.0%** |

#### 3.2 自动技能生成（Automatic Skill Generation）

| 智能体 | 覆盖任务 | 未覆盖 | 全部75任务准确率 | 覆盖任务准确率 | 提升 vs 无技能 |
|--------|:-------:|:-----:|:---------------:|:--------------:|:------------:|
| Codex | 47 | 28 | 47.52% | 75.83% | +2.72 pp |
| Claude Code | 44 | 31 | 44.27% | 75.45% | +1.84 pp |
| **MUSE-Autoskill** | **47** | **28** | **53.42%** | **85.24%** | **+6.47 pp** |

**关键发现**：MUSE 自创技能在覆盖任务上达到 **85.24%**，超过人类技能在相同子集上的 **81.17%**，表明生命周期管理的技能可以匹配甚至超越人类编写的指导。

#### 3.3 跨智能体技能迁移（Cross-Agent Skill Transfer）

| Hermes 配置 | 覆盖 | 未覆盖 | 全部75任务准确率 | 提升 vs 无技能 |
|-------------|:----:|:-----:|:---------------:|:------------:|
| 无技能 | 75 | 0 | 37.24% | -- |
| 人类技能 | 75 | 0 | 48.02% | +10.78 pp |
| 使用 Codex 自创技能 | 47 | 28 | 37.01% | -0.23 pp |
| 使用 Claude Code 自创技能 | 44 | 31 | 45.97% | +8.73 pp |
| **使用 MUSE 自创技能** | **47** | **28** | **51.90%** | **+14.66 pp** |

**关键发现**：MUSE 创建的技能迁移到 Hermes 后达到 **51.90%**，**超过 Hermes 使用人类技能的结果（48.02%）**，验证了 MUSE 技能的可迁移性。

#### 3.4 技能成本分析

| 智能体 | 配置 | 覆盖 | 准确率 | Token | 延迟(s) | 轮数 |
|--------|------|:---:|:-----:|:-----:|:-------:|:---:|
| **MUSE** | 一次性技能创建 | 47 | -- | **364K** | 156.3 | **6** |
| **MUSE** | 无技能 | 47 | 74.9% | 579K | 729.3 | 20 |
| **MUSE** | 人类技能 | 47 | 81.2% | 638K | 755.7 | 20 |
| **MUSE** | **自创技能** | 47 | **85.2%** | 499K | 434.7 | 15 |
| Hermes | 使用 MUSE 自创技能 | 47 | **82.8%** | -- | **262.9** | 13 |

**ROI 分析**：与人类技能相比，MUSE 自创技能每次复用节省约 139K tokens 和 321 秒延迟，token 成本约 3 次复用后回本，延迟成本首次复用即回本。

#### 3.5 案例研究

**成功案例**：

1. **adaptive-cruise-control**：无技能 40% → 自创技能 **100%**。技能封装了离散 PID 控制器方程、抗饱和、增益调优启发式和验证器要求的 JSON 格式
2. **flink-query**：无技能 20% → 自创技能 **100%**。技能打包了 schema 解析、AppBase 扩展协议、事件时间 session 化和 Maven 验证配方
3. **weighted-gdp-calc**：无技能 20% → 自创技能 **100%**。技能指定 openpyxl 为正确工具，列出公式模式，添加验证步骤

**回退案例**：

4. **hvac-control**：80% → 20%。技能编码了特定于源轨迹噪声分布的增益估计，在新鲜运行中校准数据方差导致调优增益超出验证器稳定性边界，导致技能不如基线尝试

## 4. 消融实验与结论

### 记忆系统消融（SkillLearnBench）

在 SkillLearnBench 上进行的 100 个实例记忆系统开/关消融实验：

| 条件 | 轮次 | 准确率 | Token/run | 轮数/run | 延迟/run |
|------|:---:|:-----:|:---------:|:--------:|:--------:|
| 记忆关闭 | 第1轮 | 48.0% | 524.4K | 12.7 | 419.1s |
| 记忆关闭 | 第2轮 | 60.0% | 408.4K | 11.6 | 338.6s |
| **记忆开启** | **第1轮** | **64.0%** | **467.3K** | **11.4** | **347.7s** |
| **记忆开启** | **第2轮** | **74.0%** | **423.9K** | **11.7** | **295.4s** |

**结论**：记忆系统在第 2 轮验证器反馈中提升 **+14.0 个百分点**（60% → 74%），同时降低执行成本和延迟。

### 自创技能稳定性分析

在覆盖任务子集上的运行稳定性：

| 智能体 | 覆盖 | 平均奖励 | 平均标准差 | 平均 MAD | 非恒定任务 | 低方差任务 |
|--------|:---:|:--------:|:---------:|:--------:|:---------:|:---------:|
| Codex | 47 | 75.83% | 0.124 | 0.110 | 17/47 | 32/47 |
| Claude Code | 44 | 75.45% | 0.182 | 0.160 | 21/44 | 26/44 |
| **MUSE-Autoskill** | **47** | **85.24%** | **0.109** | **0.096** | **13/47** | **35/47** |

**结论**：MUSE 自创技能不仅在奖励上最高，而且运行间方差最低，说明从成功轨迹蒸馏的技能编码了更精确的可执行过程。

### 瓶颈分析

MUSE 有 28/75 个任务未覆盖，集中在 Ops & Planning（12 个）和 Data Analysis（9 个），少量在 Science & Engineering（5 个）和 Document Processing（2 个）。**覆盖瓶颈是当前限制技能生成效果的主要问题**，而非已有技能质量。

## 5. 借鉴价值

### 主要贡献

1. **系统化技能生命周期框架**：明确提出了技能管理的五个阶段，为后续研究提供了参考框架
2. **技能级记忆**：首创性地将记忆与单个技能绑定，使技能可以跨任务积累经验
3. **跨智能体技能迁移验证**：首次通过实验验证了生成的技能可以在不同智能体间直接迁移，无需修改
4. **训练无关设计**：纯推理时操作，不依赖微调或 RL，具有良好的可移植性
5. **自适应上下文管理**：DAG 结构 + 两级压缩为长周期任务提供了实用解决方案

### 横向对比

| 维度 | MUSE-Autoskill | SkillProx | SkillHone | D2Skill |
|------|:--------------:|:---------:|:---------:|:-------:|
| 核心方法 | 生命周期管理 | 近端文本梯度下降 | 决策历史持续演进 | 双粒度技能库+RL |
| 训练方式 | 训练无关 | 训练无关 | 训练无关 | RL 训练 |
| 技能记忆 | ✓ 技能级 .memory.md | ✗ | ✓ 决策历史 | ✗ |
| 技能评估 | ✓ 单元测试+沙箱 | ✓ 效用审计 | ✗ 间接 | ✗ |
| 技能优化 | ✓ 自动触发 | ✓ 梯度下降迭代 | ✓ 决策历史驱动 | ✓ RL 优化 |
| 跨智能体迁移 | ✓ 实验验证 | 未验证 | 未验证 | 未验证 |
| 上下文管理 | ✓ DAG 压缩 | 未涉及 | 未涉及 | 未涉及 |
| 覆盖瓶颈 | 28/75 未覆盖 | 未报告 | 未报告 | 未报告 |

### 局限性

1. **覆盖不完整**：MUSE 和 Codex 仅覆盖 47/75 任务，Claude Code 仅覆盖 44/75，大量任务因缺乏成功源轨迹而无法生成技能
2. **单轨迹蒸馏**：每个技能仅从一条成功轨迹中蒸馏，可能过度适应该轨迹的特定假设
3. **迁移验证有限**：仅测试了向 Hermes 的迁移，未测试完整的四智能体两两迁移
4. **同任务评估**：技能在生成它的同一任务上评估，可能高估域内增益
5. **Token 跟踪不完整**：不同运行时的 token 数据不完整，成本分析仅具诊断价值
6. **幻觉风险**：技能可能编码不支持的假设、脆弱的文件路径或 API 依赖

## 6. 与已有笔记的对比分析

### 与 SkillProx 对比

[[SkillProx_Self-Evolving_Agent_Skills_via_Proximal_Textual_Gradient_Descent|SkillProx]] 采用"近端文本梯度下降"的类比，将技能优化视为前向-后向传播过程，核心创新在于**闭式诊断**和**效用审计**机制。相比之下，MUSE-Autoskill 更侧重于**完整的技能生命周期系统**，而非单一的优化方法。SkillProx 在技能评估和优化阶段更精细（如依据效用得分决定技能保留），而 MUSE 的优势在于**覆盖了所有五个阶段**并引入了**技能级记忆**和**跨智能体迁移**。两者都采用训练无关设计，但 MUSE 在系统完整性上更全面。

### 与 SkillHone 对比

[[SkillHone_A_Harness_for_Continual_Agent_Skill_Evolution_Through_Persistent_Decision_History|SkillHone]] 通过持续记录决策历史来驱动技能演进，核心创新在于**角色分离架构**（创作者 vs 执行者 vs 保持者）和**历史驱动的技能优化**。MUSE 与 SkillHone 都关注技能的生命周期管理，但 MUSE 的体系更完整——增加了明确的**技能评估**（单元测试）和**技能级记忆**机制。SkillHone 在 long-horizon 任务（如 Deep Research）上着墨更多，而 MUSE 在 SkillsBench 标准任务上进行了更系统的评估。

### 与 D2Skill 对比

[[D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL|D2Skill]] 提出双粒度技能库（任务级 + 步骤级技能），并通过强化学习（DPO）进行优化。MUSE 与 D2Skill 的定位差异很大：D2Skill 依赖 RL 训练，而 MUSE 是训练无关的；D2Skill 关注技能库的粒度结构，MUSE 关注技能管理的完整生命周期。在技能评估方面，D2Skill 使用后见之明（hindsight）机制，MUSE 使用单元测试和沙箱。两者在技能记忆方面都有涉及，但 MUSE 的技能级 `.memory.md` 机制更轻量、更直接。

### 总结

MUSE-Autoskill 在**系统完整性**和**实用性**方面具有明显优势——它是目前唯一同时覆盖创建、记忆、管理、评估、优化五个阶段，并验证了跨智能体迁移的训练无关方法。相比之下，SkillProx 在优化粒度上更精细，SkillHone 在长期演进上更专注，D2Skill 在 RL 驱动上更深入。MUSE 的**技能级记忆**和**自适应上下文管理**是其区别于其他方法的独特贡献。

## 我的评价

### 优点

1. **系统完整性**（9/10）：首次将技能生命周期的五个阶段统一在一个框架中，表格对比（Table 2）清晰展示了与现有方法的差异
2. **实验严谨性**（8.5/10）：严格的 75 任务 × 5 次运行协议，统一模型骨干（GPT-5.5），公平对比
3. **跨智能体迁移验证**（9/10）：这是目前唯一验证了跨智能体技能迁移的方法，MUSE 技能迁移后甚至超过人类技能效果
4. **技能级记忆的创新**（8/10）：`.memory.md` 设计简洁实用，将记忆与技能绑定而非与智能体绑定
5. **训练无关设计**（8/10）：无需微调或 RL，可移植性强，实用价值高

### 不足

1. **覆盖瓶颈未解决**（6/10）：28/75 任务未覆盖是主要短板，论文虽然指出了问题但未提供解决方案
2. **单轨迹蒸馏**（6/10）：每个技能仅从一条成功轨迹蒸馏，可能导致过度拟合并缺乏鲁棒性
3. **迁移验证范围有限**（7/10）：仅测试了向 Hermes 的迁移，未做完整的双向迁移实验
4. **同任务评估局限性**（6.5/10）：技能在生成它的任务上评估，可能不能反映真实泛化能力
5. **Token 成本分析不完整**（6/10）：部分智能体的 token 数据缺失，成本分析仅具诊断价值

### 整体评分：8.5/10

MUSE-Autoskill 是一篇系统性强、实验扎实的论文，完整地定义了技能生命周期框架并验证了其在标准基准上的有效性。主要扣分点在于覆盖瓶颈未得到有效解决，以及迁移验证范围有限。在技能管理的系统化框架方面，这是目前最全面的工作之一。

## 相关论文

### 直接相关

- [[AutoSkill_Experience-Driven_Lifelong_Learning_via_Skill_Self-Evolution|AutoSkill (2603.01145)]] — 经验驱动的终身学习技能自进化
- [[EvoSkill_Automated_Skill_Discovery_for_Multi-Agent_Systems|EvoSkill (2603.02766)]] — 多智能体场景的自动技能发现
- [[SkillGen_Iterative_Refinement_via_Contrastive_Induction|SkillGen]] — 通过对比归纳迭代优化技能
- [[Skill1_Unified_RL_for_Skill_Evolution|Skill1]] — 统一 RL 框架联合优化技能选择、使用和蒸馏
- [[SkillOS_Trainable_Curator_for_Skill_Repositories|SkillOS]] — 可训练策展人更新外部技能库
- [[Voyager_An_Open-Ended_Embodied_Agent_with_Large_Language_Models|Voyager]] — 开创性工作中的技能代码库
- [[Anthropic_Skills_Standardized_Portable_Skill_Folders|Anthropic Agent Skills]] — 标准化技能格式（MUSE 的格式基础）

### 技能演进相关

- [[SkillProx_Self-Evolving_Agent_Skills_via_Proximal_Textual_Gradient_Descent|SkillProx (2608.07449)]] — 近端文本梯度下降的技能优化
- [[SkillHone_A_Harness_for_Continual_Agent_Skill_Evolution_Through_Persistent_Decision_History|SkillHone (2606.08671)]] — 决策历史驱动的持续技能演进
- [[D2Skill_Dynamic_Dual-Granularity_Skill_Bank_for_Agentic_RL|D2Skill (2603.28716)]] — 双粒度技能库 + RL 优化
- [[SkillRise_Agentic_RL_for_Cross-Task_Skill_Evolution|SkillRise]] — 跨任务技能演进的强化学习方法
- [[SkillCenter_A_Large-Scale_Source-Grounded_Skill_Library_for_Autonomous_AI_Agents|SkillCenter]] — 大规模源接地的技能库
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]] — 技能库的图压缩
- [[SkillTrace_Multi-Trace_Provenance_Auditing_for_LLM-Agent_Skill_Reuse|SkillTrace]] — 技能复用的多轨迹溯源审计

### 记忆与反思

- [[MemGPT_Towards_LLMs_as_Operating_Systems|MemGPT]] — 操作系统式分层记忆管理
- [[Generative_Agents_Interactive_Simulacra_of_Human_Behavior|Generative Agents]] — 记忆流 + 高层次反思
- [[Reflexion_Language_Agents_with_Verbal_Reinforcement_Learning|Reflexion]] — 反思性文本记忆

### 基准与评估

- [[SkillsBench|SkillsBench]] — 真实世界任务技能基准
- [[SkillLearnBench|SkillLearnBench]] — 持续技能生成基准
- [[Agent_Skill_Evaluation_and_Evolution_Frameworks_and_Benchmarks|Agent Skill Evaluation and Evolution]] — 技能评估与演进综述

## 外部资源

- **arXiv 页面**：https://arxiv.org/abs/2605.27366
- **PDF 下载**：https://arxiv.org/pdf/2605.27366
- **HTML 版本**：https://arxiv.org/html/2605.27366v2
- **DOI**：https://doi.org/10.48550/arXiv.2605.27366