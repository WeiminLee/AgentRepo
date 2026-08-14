---
date: "2026-08-07"
paper_id: "arXiv:2607.01709"
title: "ComfyClaw: Self-Evolving Skill Harnesses for Image Generation Workflows"
authors: "Zongxia Li, Dawei Liu, Fuxiao Liu, Yuhang Zhou, Xiyang Wu, Jingxi Chen, Jing Xie, Xiaomin Wu, Lichao Sun"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-evolution
  - skill-library
  - self-evolving
  - workflow-agent
  - VLM-verifier
  - image-generation
  - 技能自进化
  - 技能库
quality_score: "8.0/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# ComfyClaw: Self-Evolving Skill Harnesses for Image Generation Workflows

## 基础信息
- **论文ID**：arXiv:2607.01709
- **作者**：Zongxia Li, Dawei Liu, Fuxiao Liu, Yuhang Zhou, Xiyang Wu, Jingxi Chen, Jing Xie, Xiaomin Wu, Lichao Sun
- **机构**：Maryland、Penn、NVIDIA、Lehigh
- **发布时间**：2026-07-01
- **会议/期刊**：arXiv (cs.CV, cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2607.01709) | [GitHub](https://github.com/Moms-Organic-Agent-Lab/comfyclaw)

## 摘要

### 英文摘要
Agents are increasingly used to construct workflows and help humans complete recurring tasks more efficiently. As these workflows become repeated and domain-specific, agent memory and reusable skills become increasingly important: agents should be able to recall workflow patterns, execution constraints, and user preferences from past runs. We study this problem in workflow-based image generation and introduce ComfyClaw, an agentic skill evolution harness for controlling ComfyUI workflows. ComfyClaw represents workflow construction as typed graph editing, exposes tools organized by construction stage, reverts back invalid edits, and uses a region-level vision-language model (VLM) verifier to translate visual failures into actionable repair suggestions. The framework further evolves a progressively disclosed skill library, where trajectories, execution errors, and verifier feedback from previous runs are distilled into reusable Agent Skills. Across four benchmark splits, three agent models, and two image backbones, ComfyClaw achieves the best average image-generation evaluation score across all six agent configurations, outperforming a verifier-only baseline without skill evolution. Human annotations further show that annotators prefer ComfyClaw over variants without skill evolution. Our results suggest that skill evolution is an effective mechanism for improving agent reliability and performance in recurring visual workflow construction.

### 中文翻译
Agent 越来越多地被用来构建工作流、帮人类更高效地完成重复性任务。随着这些工作流变得重复且领域特定，**agent 记忆与可复用技能**变得愈发重要：agent 应能从过去的运行中回忆工作流模式、执行约束与用户偏好。作者在基于工作流的图像生成场景研究该问题，提出 **ComfyClaw**——一个用于控制 ComfyUI 工作流的 agentic 技能进化 harness。ComfyClaw 把工作流构建表示为**类型化图编辑**，按构建阶段组织暴露工具、回滚无效编辑，并用**区域级 VLM 验证器**把视觉失败转成可执行的修复建议。框架进一步进化一个**渐进披露的技能库**：把之前运行的轨迹、执行错误与验证器反馈蒸馏成可复用的 Agent Skills。在四个基准 split、三个 agent 模型、两个图像骨干上，ComfyClaw 在所有六个 agent 配置里拿到最佳平均图像生成评估分，胜过无技能进化的纯验证器基线。人类标注也显示标注者更偏好 ComfyClaw 而非无技能进化的变体。结果说明技能进化是提升重复视觉工作流构建中 agent 可靠性与性能的有效机制。

## 1. 解决什么问题？

### 背景
Agent 正从"纯提示词聊天"走向"工作流执行"。这个转变在**图像生成**领域尤其关键：纯提示词界面遮蔽了决定最终结果的很多决策——conditioning 怎么施加、视觉组件怎么组合、生成图像失败怎么检测和修复。工作流系统（如 ComfyUI）把这些决策暴露成可编辑的流水线，使图像生成更可检查、可控制、可复用。但反过来，这把图像创作变成了一个**工作流问题**：agent 必须选择兼容组件、满足模型约束、诊断视觉失败、且不破坏执行地修复工作流。

### 问题是什么
因为相似的工作流模式在图像生成任务间反复出现，有效 agent 不能只在单次运行里规划和反思，还要**从先前执行中获取可复用技能**，避免重复同样的错误。现有工作流生成 agent（ComfyGen/ComfyGPT/ComfyUI-R1 等）大多只针对单条提示词做工作流生成或精修，其**控制接口与技能库是静态的**，或者只是被动把经验存成 memory，而不是主动精修成可复用技能。于是"在某次运行里成功的修复"很少变成"以后可安全调用的已验证过程"。

核心问题：**agent 自身验证器的反馈，能否同时支撑"当前工作流的即时修复"和"可复用技能库的长期进化"？** 这需要两个组件：①一个**harness**，向 agent 暴露工具、反馈、记忆、状态转移；②**技能管理**，把重复轨迹与过往执行经验转成可复用的程序性知识。没有进化的技能库，harness 会反复重新发现相似的修复；没有强的 harness，技能又会变成脆弱的指令。

## 2. 用了什么方法？

### 核心思想
ComfyClaw 把工作流执行建模成**技能增强的马尔可夫决策过程（MDP）**，把 harness 设计与技能复用变成控制问题的显式部分。它把"一次修复"变成"可复用工作流能力"：类型化图编辑建工作流 + 区域级 VLM 验证器诊断修复视觉失败 + **技能进化循环**（聚类→变异→验证→提交）把重复轨迹蒸馏成可复用技能。一句话：**不只是修好当前流程，而是把每次成功/失败变成可安全复用的工作流知识。**

### 方法架构
论文框架图（Figure 1）：

![[2607.01709_x1.png|800]]

> 图1：ComfyClaw 总体框架。agent 编辑 ComfyUI 工作流图，runtime 渲染候选图像，验证器返回需求级与区域级反馈，agent 进化可在未来工作流构建中复用的技能。三组件：工作流构建、验证器引导精修、技能进化。

闭环流程：

```mermaid
graph LR
    A[prompt p] --> B[工作流构建<br/>类型化图编辑 DAG]
    B --> C[ComfyUI 渲染图像]
    C --> D[VLM 验证器<br/>需求级 pass/fail + 区域级反馈]
    D -->|r 未达阈值| E[图编辑精修 Edit(G_t, a_t)]
    E --> C
    D -->|轨迹 成功/失败| F[技能进化<br/>聚类→变异→验证→提交]
    F -->|SkillBank 渐进披露检索| B
```

### 关键创新
1. **类型化图编辑 + 分阶段工具暴露（核心洞见）** — 工作流表示为 DAG，动作空间 𝒜 含节点插入/连接/参数更新/提示词编辑/LoRA 插入/区域 conditioning/精修 pass。构造分阶段：planning→construction→enhancement，工具按阶段暴露，无效编辑可回滚。让 agent 做"比纯提示词改写更广的工作流优化"——实验里非提示词编辑占全部事件的 60.7%。
2. **区域级 VLM 验证器（核心洞见）** — 验证器把 prompt 分解成**可观察二元需求清单** Q={q_i}，逐条返回 pass/fail + 简短理由，外加整体细节分 s_det∈[0,10]。奖励 `r = 0.6·|Q_pass|/|Q| + 0.4·s_det/10`。关键在**区域级**：把视觉失败翻译成"左边人物有三只手臂"这类可定位描述 + 具体工作流术语的修复建议（如"用区域提示分离抛掷的手臂"），让精修不是盲目重试。
3. **渐进披露的技能库（progressive disclosure）** — 技能存成 SKILL.md，初始只给轻量元数据（名称/描述/标签/触发短语），按阶段与验证器反馈打分只展示 top-K，需要时才取全文。保持上下文小，技能作为可检索的工作流编辑知识跨运行复用。
4. **技能进化循环（核心洞见）** — 四阶段：把轨迹按验证器奖励分成功/失败（r≥0.9 成功），分别聚类（失败簇捕获重复失败模式，成功簇捕获可复用策略）；agent 当技能进化器提议变异 μ∈{create,revise,reinforce,merge,delete}；对每个候选变异**合成 3 个 held-out 验证 prompt**，比较当前库 vs 候选库的平均验证器奖励 Δ_ℓ，**仅当 Δ_ℓ≥0（不退化）才提交**，拒绝则回滚。让技能库扎根 held-out 泛化，而非默认信任。

## 3. 实验怎么设计的？

### 数据集
四个 text-to-image 基准 split（约 4300 条 prompt）：
- **GenEval2**：800 英文 prompt，组合推理（物体/属性/空间/数量），Soft-TIFA 几何平均。
- **DPG-Bench**：1065 密集英文 prompt（多物体多属性多关系），Soft-TIFA 算术平均。
- **OneIG-EN**：1120 prompt，主体-元素对齐/文本渲染/推理/风格/多样性，VQAScore。
- **OneIG-ZH**：1320 中文 prompt，跨语言泛化，VQAScore。

### 基线方法
- **Base**：只有初始工具与技能集，不接收验证器反馈、不做精修，单次执行直接返回图像。
- ComfyClaw：VLM 验证器 + 精修循环 + 技能进化。

### 评估指标
- 各基准头条指标（Soft-TIFA gm/am、VQAScore），judge 用 Qwen3-VL-8B-Instruct。
- 人类 1–5 Likert 视觉质量标注（2400 张图）。
- 技能读取分布、工作流事件构成（RQ 分析）。

### 主要结果
**主结果（Table 1，Avg 列）**：
| Agent | 骨干 | 方法 | GenEval2 | DPG | OneIG-EN | OneIG-ZH | Avg |
|------|------|------|------|------|------|------|------|
| claude-sonnet-4.5 | longcat | Base | 31.31 | 88.65 | 74.65 | 73.72 | 67.08 |
| | | **ComfyClaw** | **54.76** | **90.25** | **83.64** | **77.36** | **75.52** |
| claude-sonnet-4.5 | z-image-turbo | Base | 41.88 | 89.00 | 71.56 | 69.30 | 67.94 |
| | | **ComfyClaw** | **62.01** | **91.12** | **80.93** | **77.06** | **77.78** |
| Qwen-3.6-35B-A3B | longcat | Base | 30.40 | 88.18 | 72.15 | 69.47 | 65.05 |
| | | **ComfyClaw** | **47.08** | **90.97** | **86.86** | **80.46** | **76.34** |
| Gemma-4-E4B-it | longcat | Base | 16.41 | 65.55 | 37.31 | 37.01 | 39.07 |
| | | **ComfyClaw** | **21.94** | **71.33** | **42.35** | **40.15** | **43.94** |

- **6 个 agent 配置全部最优**，比 harness-only 高约 4 点、比无精修基线高约 10 点。
- GenEval2 提升最大（对象计数/属性绑定/空间关系最难、纯提示词最易失败）。
- 人类标注：ComfyClaw 平均 4.49–4.53 vs Base 3.65–4.26。
- **技能使用**：进化技能占技能读取平均 ~50%（DPG 70%、GenEval2 56.2%，OneIG 仅 7.5–16.3%）；8 个设定共 318 个独特技能、4768 个技能版本。
- **工作流事件**：35612 事件里提示词编辑仅占 39.3%，其余为采样器/guidance 超参（35.8%）、区域/掩码拓扑（11.4%，GenEval2 达 27%）、LoRA/checkpoint（7.3%）、多 pass 放大（3.2%）——是**广泛工作流优化而非纯 prompt 工程**。

## 4. 消融实验与结论

### 消融设计
- **Base vs 加验证器+精修 vs 加技能进化**：逐步验证器与进化的贡献。
- 定性分析：精修是否单调、是否验证器驱动。

### 关键结论
1. **验证器+精修循环提升明显**：Base→ComfyClaw 平均涨约 8–10 点，说明 VLM 验证器把视觉失败翻译成可执行修复建议、agent 据此定向重试，比单次 prompt-only 更可靠。
2. **技能进化进一步增益**：ComfyClaw 胜过"纯验证器无技能进化"变体约 4 点，且人类标注者更偏好——技能库让 agent 从强知识起点出发，跨 prompt 复用已归纳的程序。
3. **精修不是单调的**：中间尝试可能比基线差（猪消失、时钟丢失），但 **best-so-far 缓冲**在允许 agent 从失败学习、后续迭代恢复的同时保留最佳有效候选。
4. **精修是验证器驱动的**：每个精修指令直接回应前一次 critique（纠正狮子颜色、物体消失后移除无效 LoRA），不是盲目重试，而是把额外图编辑花在验证器定位的特定失败上。
5. **技能进化是基准/风格特定的**：进化技能不是通用记忆而是可复用程序——GenEval2 诱导计数/属性绑定技能、DPG 空间关系/姿态、OneIG 动漫风格控制。

## 5. 借鉴价值

### 对该领域的贡献
首次把"工作流图像生成"作为**技能进化的闭环控制**问题：把工作流构建建模成技能增强 MDP，用"聚类→变异→held-out 验证→提交"把重复轨迹蒸馏成可复用 Agent Skills（SKILL.md），并配渐进披露降低上下文。对用户研究的 skill 生命周期，这是**技能自进化/技能库侧**在图像生成工作流领域的强代表——直接演示了"经验→技能"的闭环如何落地到视觉工作流，且验证了"验证过的技能才提交"这一质量门控原则。

### 横向对比
- 相比 **GEMS**（多模态生成的闭环精修+memory）：ComfyClaw 不是被动存 memory，而是**主动把经验精修为可复用技能**，且用 held-out 验证门控提交。
- 相比 **Voyager / EvoSkill / COS-PLAY**（技能进化）：ComfyClaw 把技能进化带到**工作流图控制**场景，技能是命名 SKILL.md 工作流编辑程序而非代码/文本记忆，且带渐进披露 + 分阶段工具暴露。
- 相比 **SkillRL**（分层 SkillBank）：ComfyClaw 强调技能从自身运行的**失败/成功簇**进化并经 held-out 验证，而非分层检索。

### 局限性
- 技能进化依赖验证器奖励质量；验证器误判会污染轨迹分组与技能验证。
- 技能库是"渐进披露"但长期记忆管理（陈旧/冗余条目）未深入，多个版本（4768 版本）的维护成本未讨论。
- 评估在图像生成领域，技能进化在更宽 agent 场景的泛化未验证。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[ASPIRE_Agentic_Skills_Discovery_for_Robotics|ASPIRE]] — 机器人技能形成（闭环执行引擎+技能库+进化搜索）
- [[Siri_Self-Internalizing_Reinforcement_Learning_with_Intrinsic_Skills_for_LLM_Agent_Training|Siri]] — RL 技能内化（技能进自身体验）
- [[MMG2Skill_Can_Agents_Distill_In-the-Wild_Guides_into_Self-Evolving_Skills|MMG2Skill]] — 人类指南→技能
- [[Learning_Globally_Reusable_Skills_for_Coding_Agents|GSE]] — 技能库演化/维护

### 对比分析
| 对比维度 | 本文 (ComfyClaw) | ASPIRE | Siri | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 工作流图像生成技能自进化 | 机器人调试经验→技能 | RL 技能内化免检索 | **ComfyClaw 聚焦视觉工作流+held-out 验证** |
| 方法范式 | 类型化图编辑+VLM验证器+技能进化 | 执行引擎+技能库+进化搜索 | 三阶段RL+优势加权蒸馏 | 控制/验证器 vs 执行引擎 vs RL |
| 技能来源 | 成功/失败轨迹簇 | 归因失败→验证修复 | 自身成功轨迹自挖掘 | 簇变异 vs 失败归因 vs 成功自挖 |
| 验证机制 | held-out 合成 prompt Δ_ℓ≥0 | 调试配置验证 | 配对 rollout 治疗效应 | held-out 泛化 vs 环境验证 vs 治疗效应 |
| 领域 | 图像生成（ComfyUI） | 具身机器人 | LLM agent（ALFWorld/WebShop） | 视觉 vs 具身 vs 文本 |

### 位置定位
- **本文在领域中的位置**：技能**自进化/技能库侧**在图像生成工作流的代表（harness + 技能进化）。
- **演进关系**：技能进化三环——从自身运行学习（Siri RL 内化 / ComfyClaw 簇变异 / ASPIRE 失败归因）→ 建库检索（SkillCenter/SkillTrace）→ 演化维护（GSE）。ComfyClaw 特有"渐进披露 + held-out 验证提交"为技能库质量门控补充了"验证后才提交"的一环。
- **后续研究方向**：① 把 ComfyClaw 的 held-out 验证与 Siri 的配对 rollout 治疗效应结合，量化"技能提交门控"的阈值设计；② 与 Skill Coverage 的 SBC 分母结合，用覆盖率判断进化技能是否被充分测试；③ 把渐进披露技能库与 GSE 的长期记忆维护接上，解决其 4768 技能版本的陈旧管理问题。

## 我的评价

**8.0/10** — 以"类型化图编辑 harness + 区域级 VLM 验证器 + 技能进化循环（held-out 验证才提交）"把工作流图像生成变成技能自进化闭环，6 个 agent 配置全最优、人类标注更偏好，且"非提示词编辑占 60.7%"证明是真工作流优化而非 prompt 工程。局限是依赖验证器质量、技能库长期记忆管理未深入。

## 相关论文
- [[ASPIRE_Agentic_Skills_Discovery_for_Robotics|ASPIRE]] — 技能形成/自进化，同属闭环技能库
- [[Siri_Self-Internalizing_Reinforcement_Learning_with_Intrinsic_Skills_for_LLM_Agent_Training|Siri]] — 技能自挖掘+内化，验证机制对照
- [[MMG2Skill_Can_Agents_Distill_In-the-Wild_Guides_into_Self-Evolving_Skills|MMG2Skill]] — 技能自进化，轨迹修订对照
- [[Learning_Globally_Reusable_Skills_for_Coding_Agents|GSE]] — 技能库演化/维护，补长期记忆管理之缺

## 外部资源
- [论文链接](https://arxiv.org/abs/2607.01709)
- [GitHub](https://github.com/Moms-Organic-Agent-Lab/comfyclaw)