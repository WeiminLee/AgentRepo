---
date: "2026-06-22"
paper_id: "arXiv:2606.23127"
title: "Managing Procedural Memory in LLM Agents: Control, Adaptation, and Evaluation"
authors: "Julia Belikova, Rauf Parchiev, Evgeny Egorov, Grigorii Davydenko, Gleb Gusev, Andrey Savchenko, Maksim Makarenko"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - memory-to-skill
  - procedural-memory
  - skill-transfer
  - benchmark
quality_score: "8.5/10"
pdf_path: "2606.23127.pdf"
created: "2026-08-13"
updated: "2026-08-13"
status: analyzed
---

# Managing Procedural Memory in LLM Agents: Control, Adaptation, and Evaluation

## 基础信息
- **论文ID**：arXiv:2606.23127
- **作者**：Julia Belikova, Rauf Parchiev, Evgeny Egorov, Grigorii Davydenko, Gleb Gusev, Andrey Savchenko, Maksim Makarenko
- **机构**：未在论文中明确标注所属机构
- **发布时间**：2026-06-22
- **会议/期刊**：arXiv 预印本 (cs.CL / cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2606.23127) | [PDF](https://arxiv.org/pdf/2606.23127) | [本地PDF](2606.23127.pdf)
- **数据集**：[HuggingFace](https://huggingface.co/datasets/DavydenkoGr/AFTER)

## 摘要

### 英文摘要
Procedural memory is increasingly used to improve LLM agents on recurring workplace tasks, yet its ability to produce reusable skills remains poorly understood. We introduce AFTER, a benchmark of 382 realistic enterprise tasks spanning six professional roles and 22 procedural skills, designed to evaluate how skills transfer across tasks, roles, and model backbones. The benchmark includes controlled evaluation settings for local improvement, cross-task transfer, cross-role transfer, and cross-model generalization. Experiments show that procedural memory delivers consistent gains in industrial workflows: a single refinement round improves aggregate performance by 3.7-6.7 points, while skills evolved from diverse multi-model execution traces achieve 73.1% cross-model test accuracy, outperforming all single-model trace sources. We further find that some skills generalize broadly across tasks and models, whereas others become specialized to role-specific workflows and lose effectiveness under transfer. These results provide practical guidance for building, evaluating, and deploying procedural memory systems in production agent platforms.

### 中文翻译
程序性记忆（procedural memory）越来越多地被用于提升 LLM agent 在重复性工作场景中的表现，但程序性记忆产生可复用技能的能力仍不清晰。本文提出 AFTER 基准，包含 382 个真实企业任务，覆盖 6 个职业角色和 22 个程序性技能，旨在系统评估技能在任务、角色和模型骨干之间的迁移能力。该基准包含受控的评估设置：本地改进、跨任务迁移、跨角色迁移和跨模型泛化。实验表明，程序性记忆在企业工作流中带来持续稳定的增益：单轮 refinement 提升聚合性能 3.7-6.7 个百分点，而从多模型执行迹中演化的技能达到 73.1% 跨模型测试准确率，优于所有单模型 trace 来源。进一步发现，部分技能在任务和模型间广泛泛化，而另一些技能则特化为特定角色工作流，迁移后失效。这些结果为生产级 agent 平台中构建、评估和部署程序性记忆系统提供了实用指导。

## 1. 解决什么问题？

### 背景
LLM agent 在重复性工作场景中需要处理大量结构化的操作任务，如文档处理、数据清洗、基础设施配置等。为了提升 agent 在这些任务上的效率和可靠性，研究者提出将成功执行的经验压缩为程序性记忆（procedural memory），即一系列可复用的技能（skill）。然而，目前尚不清楚这些技能到底有多"可复用"——它们是否能在不同任务间迁移？是否能在不同角色间共享？是否能在不同模型间泛化？这些问题的答案直接决定了程序性记忆系统在生产环境中的部署价值。

### 问题是什么
现有程序性记忆研究主要存在三个缺口：
1. **缺乏标准化的迁移评估基准**：已有基准（GAIA、SWE-bench、SkillsBench、MLE-bench）要么不评估技能迁移，要么不区分技能质量和检索质量，无法单独衡量程序性记忆本身的贡献。
2. **技能特异性和泛化性的 trade-off 未被量化**：技能在源上下文中的改进（特异性）和跨分布迁移的能力（泛化性）之间的张力缺乏系统的实证研究。
3. **多模型经验对技能质量的影响未知**：生产环境中 agent 使用多种模型骨干，不同模型产生的执行迹对技能演化质量的影响尚未被系统探索。

## 2. 用了什么方法？

### 核心思想
构建一个面向企业工作流的程序性记忆评估基准 AFTER，通过受控的交叉评估设置（同任务/跨任务/跨角色/跨模型），量化技能的特异性（source-context improvement）和泛化性（transfer under distribution shift），并引入 EVOLUTION 框架标准化技能演化流程，使不同更新机制的对比可复现。

### 方法架构

**AFTER 基准结构**：
```
AFTER Benchmark
├── 382 个企业任务
│   ├── 318 个单技能任务 (single-skill)
│   └── 64 个多技能任务 (multi-skill, 2-3 技能组合)
├── 6 个专业角色
│   ├── Data Engineers (DE)
│   ├── Data Scientists (DS)
│   ├── Generative AI Engineers (GenAI)
│   ├── Infrastructure Engineers (Infra)
│   ├── Project Managers (PM)
│   └── Software Engineers (SWE)
├── 22 个程序性技能 (5 个能力领域)
│   ├── Document Processing (文档处理)
│   ├── Data Operations (数据操作)
│   ├── ML and AI (机器学习与人工智能)
│   ├── Infrastructure (基础设施)
│   └── Software Engineering (软件工程)
├── 任务来源
│   ├── 56 个改编自 13 个公开基准
│   ├── 38 个作者新撰写
│   └── 288 个由 Claude Sonnet 4.6 起草、专家校订
└── 数据划分：Train (50%) / Validation (25%) / Test (25%) per (role, skill) cell
```

**EVOLUTION 评估框架**：
```
COLLECT → DIAGNOSE → REVISE → PROMOTE
    ↓          ↓          ↓         ↓
 执行源任务  聚合失败迹  提出候选体  验证提升后升级
 收集 trace  识别错误模式  分支存储  不通过则保留为 inactive branch
```

**程序性记忆优化形式化**：
- 给定程序性记忆配置 Sigma（技能或技能库）
- 在 Sigma 下收集的 N 条 trace 池 D
- 更新算子 U
- 目标：找到最大化目标上下文期望值的最优更新规则
- 当目标分布 = 源分布时，测量**特异性**（specificity）
- 当目标分布偏移任务/角色/模型分布时，测量**泛化性**（generality）

### 关键创新
1. **首个面向技能迁移的程序性记忆基准** — AFTER 首次将角色结构、显式技能标注和受控交叉评估（跨任务/跨角色/跨模型）结合，且通过在任务定义时固定技能标注而非在求解时检索，将技能质量与检索质量解耦，这是区别于所有现有基准的关键设计。
2. **EVOLUTION 可复现技能演化框架** — 标准化 trace 收集、技能版本化、更新执行和迁移测量，实现 COLLECT-DIAGNOSE-REVISE-PROMOTE 循环，支持版本谱系追踪，使不同更新机制在相同条件下可公平对比。
3. **特异性-泛化性分析框架** — 将程序性记忆优化形式化为特异性（源上下文提升）和泛化性（分布偏移下的迁移）的二元结构，并通过实证数据揭示多模型经验是通向"高特异性+高泛化性"理想状态的关键路径。
4. **多模型 trace 优于单模型 trace 的实证发现** — 反直觉结果：弱模型提供的执行迹比强模型更具迁移价值，暗示程序性知识受益于不完美的执行经验。

### 数学公式（如果有）

**M1 -- 部分进展（Partial Progress）**：
$$M1 = \frac{1}{N_{\text{tasks}}} \sum_{t=1}^{N_{\text{tasks}}} \frac{1}{N_{\text{att}}} \sum_{k=1}^{N_{\text{att}}} \frac{\text{passed}_{k,t}}{\text{total}_t}$$

**M2 -- 完全任务成功（Complete Task Success）**：
$$M2 = \frac{1}{N_{\text{tasks}}} \sum_{t=1}^{N_{\text{tasks}}} \frac{1}{N_{\text{att}}} \sum_{k=1}^{N_{\text{att}}} \mathbb{I}[\text{passed}_{k,t} = \text{total}_t]$$

## 3. 实验怎么设计的？

### 数据集
- **名称**：AFTER (AFter: procedural memory TRansfEr benchmark)
- **总任务数**：382
- **任务来源**：56 个改编自 13 个公开基准（SkillsBench、SWE-bench Verified/Pro、MLE-bench、FeatureBench、RE-Bench、Terminal-Bench、CodeScaleBench、DevOps-Gym、SRE-skills-bench，以及 vLLM、Haystack、PostHog 等开源仓库的 GitHub issues），38 个作者新撰写，288 个由 Claude Sonnet 4.6 起草并经过专家校订
- **任务格式**：每个任务包含元数据 (task.toml)、指令 (instruction.md)、输入文件 (inputs/) 和验证 (tests/test_outputs.py，使用 pytest)
- **质量保证**：双人审查，按 8 项标准（清晰度、技能匹配度、真实性、依赖清洁度、验证器可靠性、无 oracle 泄露、确定性、自包含性）逐条检查，每人审查时间约 32 小时

### 基线方法

**静态技能条件**：
- **No skill (empty)**：仅提供任务指令，无程序性指导
- **Handcrafted skills (H)**：专家撰写的 SKILL.md 正文，改编自公开技能源
- **LLM-generated skills (G)**：由前沿模型自动起草的更广泛程序性参考

**程序性记忆框架（演化实验）**：
- **Codex** (GPT-5.5)：基于 LLM 的技能 refinement
- **Hermes** (Ayed et al., 2024)：结构化 YAML 蓝图，在多 agent Designer/Coder 流水线中生成和 refinement
- **Memento-Skills** (Zhou et al., 2026a)：结构化 markdown 技能，含行为可训练路由器和在线技能写入
- **MemP** (Fang et al., 2025)：将轨迹蒸馏为细粒度逐步指令和脚本式程序，含 build/retrieval/update 三个阶段
- **EvoSkill** (Alzubi et al., 2026)：生成-验证-refinement 循环，强化成功模式

**评估模型**：GPT 5.4、GPT 5.4 Mini、DeepSeek V4 Flash、Nemotron 3 120B、Gemma 4 (31B, 26B-A4B, E4B)、Qwen 3.5 (397B-FP8, 122B-A10B, 35B-A3B, 9B)、GPT-oss (120B, 20B)。跨模型迁移额外使用 Qwen 3.5-27B、Llama 8B。

### 评估指标
- **M1（部分进展）**：每个任务平均通过的测试比例，跨所有尝试取均值。公式见上文。
- **M2（完全任务成功）**：所有测试全部通过的尝试比例（全通过准确率）。公式见上文。
- **特异性（Specificity）**：源上下文改进（train gain）
- **泛化性（Generality）**：分布偏移下的迁移（test gain、cross-role、cross-model）
- **Token 效率**：agentic 循环中使用的总 token 数和生成 token 数，以及美元成本

### 主要结果

**静态技能估值（M2）**：
- 技能在所有模型和角色上平均提升聚合性能 +2.8 个百分点
- 弱模型获益更大：Gemma 4 E4B 在 GenAI 角色上提升 +14.2 点，GPT 5.4 提升 +3.1 点
- LLM 生成的技能 (G) 经常优于手工技能 (H)
- DS 和 GenAI 角色获益最大；DE 和 SWE 角色改善较小

**单轮 refinement（M2）**：
- 一次 refinement（Codex reflector）在不同模型规模上带来 +3.7 到 +6.7 聚合点提升
- Qwen 3.5-9B (S): +3.7，Qwen 3.5-35B (M): +6.7，Qwen 3.5-122B (L): +3.8
- Infra 和 SWE 角色展示最强增益

**框架引导的技能演化（M1 增益）**：
- 所有框架都在泛化上面临挑战；大的训练增益不转化为测试提升
- Narrow evolution (n=1)：MemP +13.9 train / +2.5 test；EvoSkill +14.9 train / -2.7 test
- Diverse evolution (n=5)：Hermes +3.7 train / +18.0 test（最优）；Codex +0.4 train / +8.3 test

**跨模型迁移**：
- 从多模型 trace 演化的技能达到 **73.1% 测试准确率**
- 最佳单模型源：Qwen 9B 为 59.4%
- 多模型 trace 比最佳单模型源高 **+13.7 个百分点**
- 弱模型提供的 trace 比强模型更具迁移价值

**跨角色泛化（pdf 技能）**：
- 角色内演化：PM to PM +11.7，DS to DS +6.2
- 跨角色迁移：PM to DS -4.8，DS to PM -7.5
- 技能会过度特化到特定角色工作流，迁移后失效

**Token 效率**：
- 演化后的技能显著减少 token 消耗：Claude 减少 326k (62%)，Hermes 减少 48k (16%)，在 Kafka Lag Anomaly Detection 任务上
- 模式在任务间一致：演化后的技能自动减少 token 使用和推理成本

## 4. 消融实验与结论

### 消融设计
**Reflector 消融（附录 H）**：在 pptx 和 xlsx 技能上，使用四种不同的推理器（Script/GPT-oss-120B、Claude Code/Opus 4.8、Codex/GPT-5.5、Hermes/DeepSeek V4 Flash），固定求解器为 GPT-oss-120B。每个推理器在 n=1 到 n=5 训练任务上调整手工基线，并在 3 个留出任务上测试。

### 关键结论
1. **多训练任务优于窄训练对所有推理器都成立**：
   - pptx：Script 60.1→79.3，Claude 56.8→87.5，Codex 65.0→82.7，Hermes 59.1→82.7
   - xlsx：Script 62.6→68.1，Claude 51.7→68.2，Codex 45.8→56.1，Hermes 53.5→67.4
   - 这证实增益来自演化本身，而非特定 agent
2. **Narrow evolution 导致过拟合**：单 trace 训练在训练集上表现好但测试集上退化或改善微弱
3. **Diverse evolution 是泛化的关键**：多 trace 训练在泛化上显著优于 narrow evolution，尤其在 Hermes 框架下达到 +18.0 test 增益
4. **弱模型 trace 提供更可迁移的信号**：这一反直觉发现暗示不完美的执行迹包含更多关于"什么可能出错"的信息，使技能更具鲁棒性

## 5. 借鉴价值

### 对该领域的贡献
1. **标准化评估基础设施**：AFTER 为程序性记忆研究提供了第一个有角色结构、技能标注和迁移评估维度的基准，填补了 GAIA/SWE-bench/SkillsBench 等现有基准与程序性记忆研究需求之间的空白
2. **实践指导**：多模型 trace 优于单模型 trace 的发现直接指导了生产系统中技能构建的数据收集策略
3. **分析框架**：特异性-泛化性框架为理解和优化程序性记忆系统提供了理论工具

### 横向对比
- **vs SkillEvolBench**：SkillEvolBench 关注通用 agent 能力和技能演化过程，AFTER 关注企业工作流和技能迁移评估，且 AFTER 独有的跨模型泛化评估维度是 SkillEvolBench 不具备的
- **vs MSCE**：MSCE 提出 memory-to-skill 的转换方法，AFTER 提供评估这些方法的标准平台；MSCE 的 L2 policies 可在 AFTER 的 cross-role 和 cross-model 设置中测试迁移能力
- **vs Experience Compression Spectrum**：AFTER 的"技能迁移"实证发现与 Experience Compression Spectrum 的 trade-off 理论一致——通用技能低特异性高迁移性，专用技能高特异性低迁移性——AFTER 为这一理论提供了企业场景的实证数据

### 局限性
1. **领域覆盖**：AFTER 聚焦科技行业角色和作者实践中的工作场景，可能低估医疗、法律、科研等领域的特殊性。22 个技能覆盖 5 个能力领域，但有意排除了开放式创意或对话任务，结论限于程序性、工具使用导向的工作流
2. **评估范围**：实验固定每次演化运行的 trace 预算以实现受控对比，真实部署中可能积累更大 trace 池，trace 量与迁移质量的关系仍是开放问题。评估使用自动 pytest 验证，测量功能正确性但不捕捉代码可读性、测试集外边缘情况的鲁棒性、用户偏好等质量
3. **模型和框架选择**：评估了代表性但非穷尽的 LLM 和程序性记忆框架集合，近期发布的若干前沿模型和记忆系统因 API 访问限制或发布时间与基准最终确定的时间冲突而未能纳入

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]]
- [[Experience_Compression_Spectrum_Unifying_Memory_Skills_and_Rules|Experience Compression Spectrum]]

### 对比分析

| 维度 | AFTER | SkillEvolBench | MSCE | Experience Compression Spectrum |
|------|-------|----------------|------|------|
| 任务数量 | 382 | 180 | 不适用（方法论文） | 不适用（理论框架） |
| 任务领域 | 企业工作流（6角色） | 通用 agent 能力（6环境） | Memory-skill 协同演化 | 记忆压缩理论 |
| 评估维度 | 特异性+泛化性（跨任务/角色/模型） | 技能演化轨迹 | 技能质量 | 压缩率 vs 泛化性 |
| 跨模型泛化 | 有（多模型 trace 73.1%） | 无 | 无 | 无 |
| 技能形式 | SKILL.md 版本化制品 | 环境特定 | L2 policies | 压缩谱系 |
| 核心贡献 | 标准化迁移评估基准 | 技能演化过程量化 | 记忆-技能协同方法 | 压缩-泛化理论框架 |

### 位置定位
AFTER 在 memory-to-skill 研究生态中扮演**评估基础设施**的角色。它不提出新的技能演化算法，而是为 SkillEvolBench、MSCE 等方法提供标准化的迁移评估平台。其"多模型 trace 优于单模型 trace"的发现，直接连接了 Experience Compression Spectrum 的理论框架（泛化性来自多样性）和企业场景的实证需求。AFTER 是连接"方法研究"与"生产部署"的桥梁性工作。

## 我的评价

**8.5/10** -- 首个面向企业场景的程序性记忆迁移评估基准，EVOLUTION 框架使技能演化可复现，"多模型 trace 优于单模型"的反直觉发现具有重要实践指导意义，但领域覆盖和评估维度仍有扩展空间。

## 相关论文
- [[SkillEvolBench_Benchmarking_the_Evolution_from_Episodic_Experience_to_Procedural_Skills|SkillEvolBench]]
- [[MSCE_Memory-Skill_Co-Evolution_Long-Horizon_Agents|MSCE]]
- [[Experience_Compression_Spectrum_Unifying_Memory_Skills_and_Rules|Experience Compression Spectrum]]
- [[MemP_Distilling_LLM_Agent_Trajectories_into_Procedural_Skills|MemP]] -- 轨迹蒸馏为程序性技能
- [[EvoSkill_Generative_Refinement_for_Agent_Skills|EvoSkill]] -- 生成-验证-refinement 技能演化

## 外部资源
- [arXiv](https://arxiv.org/abs/2606.23127)
- [PDF](https://arxiv.org/pdf/2606.23127)
- [HuggingFace 数据集](https://huggingface.co/datasets/DavydenkoGr/AFTER)