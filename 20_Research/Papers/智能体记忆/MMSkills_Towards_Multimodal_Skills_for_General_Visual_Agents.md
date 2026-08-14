---
date: "2026-08-07"
paper_id: "arXiv:2605.13527"
title: "MMSkills: Towards Multimodal Skills for General Visual Agents"
authors: "Kangning Zhang, Shuai Shao, Qingyao Li, Jianghao Lin, Lingyue Fu, Shijian Wang, Wenxiang Jiao, Yuan Lu, Weiwen Liu, Weinan Zhang, Yong Yu"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-library
  - multimodal-skill
  - skill-representation
  - visual-agent
  - branch-loading
  - 多模态技能
  - 技能表示
quality_score: "8.3/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# MMSkills: Towards Multimodal Skills for General Visual Agents

## 基础信息
- **论文ID**：arXiv:2605.13527
- **作者**：Kangning Zhang, Shuai Shao, Qingyao Li, Jianghao Lin, Lingyue Fu, Shijian Wang, Wenxiang Jiao, Yuan Lu, Weiwen Liu, Weinan Zhang, Yong Yu
- **机构**：上海交通大学、小红书（Xiaohongshu Inc.）、东南大学
- **发布时间**：2026-05-13
- **会议/期刊**：arXiv (cs.AI, cs.CL)
- **链接**：[arXiv](https://arxiv.org/abs/2605.13527) | [GitHub](https://github.com/DeepExperience/MMSkills) | [Skill Source](https://huggingface.co/datasets/zhangkangning/mmskills) | [Website](https://zkangning.github.io/towards_mmskills)

## 摘要

### 英文摘要
Reusable skills have become a core substrate for improving agent capabilities, yet most existing skill packages encode reusable behavior primarily as textual prompts, executable code, or learned routines. For visual agents, however, procedural knowledge is inherently multimodal: reuse depends not only on what operation to perform, but also on recognizing the relevant state, interpreting visual evidence of progress or failure, and deciding what to do next. We formalize this requirement as multimodal procedural knowledge and address three practical challenges: (I) what a multimodal skill package should contain; (II) where such packages can be derived from public interaction experience; and (III) how agents can consult multimodal evidence at inference time without excessive image context or over-anchoring to reference screenshots. We introduce MMSkills, a framework for representing, generating, and using reusable multimodal procedures for runtime visual decision making. Each MMSkill is a compact, state-conditioned package that couples a textual procedure with runtime state cards and multi-view keyframes. To construct these packages, we develop an agentic trajectory-to-skill Generator that transforms public non-evaluation trajectories into reusable multimodal skills through workflow grouping, procedure induction, visual grounding, and meta-skill-guided auditing. To use them, we introduce a branch-loaded multimodal skill agent: selected state cards and keyframes are inspected in a temporary branch, aligned with the live environment, and distilled into structured guidance for the main agent. Experiments across GUI and game-based visual-agent benchmarks show that MMSkills consistently improve both frontier and smaller multimodal agents, suggesting that external multimodal procedural knowledge complements model-internal priors.

### 中文翻译
可复用技能已成为提升 agent 能力的核心基座，但大多数现有技能包主要把可复用行为编码成**文本提示、可执行代码或学到的例程**。然而对视觉 agent 而言，程序性知识本质上是**多模态**的：复用不仅取决于"执行什么操作"，还取决于"识别相关状态、解读进展/失败的视觉证据、决定下一步做什么"。作者把这一需求形式化为**多模态程序性知识**，并解决三个实际挑战：(I) 多模态技能包该装什么；(II) 从哪里的公开交互经验可以推导出这些包；(III) 推理时 agent 如何咨询多模态证据而不引入过多图像上下文、不过度锚定参考截图。作者提出 **MMSkills** 框架，用于表示、生成和使用可复用多模态程序来做运行时视觉决策。每个 MMSkill 是一个紧凑的**状态条件化包**：把文本程序 + 运行时状态卡 + 多视图关键帧耦合在一起。为构建这些包，作者开发了一个**agentic 轨迹→技能生成器**，通过工作流分组、程序归纳、视觉接地、meta-skill 引导审计，把公开的非评估轨迹转化为可复用多模态技能。为使用它们，作者引入**分支加载（branch loading）**的多模态技能 agent：选中的状态卡和关键帧在临时分支里被检查、与实时环境对齐、蒸馏成结构化指导交给主 agent。在 GUI 和游戏类视觉 agent 基准上，MMSkills 一致提升前沿和小型多模态 agent，表明外部多模态程序性知识与模型内部先验互补。

## 1. 解决什么问题？

### 背景
技能是构建 agent 的核心抽象之一：把可复用行为存成提示、代码、执行图或学到的例程，之后检索组合。但这些技能大多共享一个表示假设：**可复用知识能被表达成"文字的/代码级的动作规范"**。当相关状态能被语言充分抽象时这种设计有效，但对决策依赖视觉证据的多模态 agent 不够——桌面 agent 可能知道正确的操作，却认不出"对话框还没就绪"；游戏 agent 可能知道目标，却需要视觉线索区分"进行中 vs 完成"。

### 问题是什么
纯文本技能变得冗长又不充分，而演示（demonstration）保留了视觉上下文却冗长、实例特定、难适配。这引出**多模态程序性知识**的需求：把动作程序与"应用所需的视觉证据 + 状态依赖决策"绑定。但落地有三个挑战：
1. **表示**：多模态技能包该含什么？如何把程序、可见线索、验证线索绑成连贯可复用单元？
2. **生成**：从哪来？不能靠手写示例或原始演示重放，要用公开的非评估交互经验。
3. **利用**：推理时怎么咨询多模态技能证据，同时避免过多图像上下文、分心状态描述、过度锚定参考截图？

## 2. 用了什么方法？

### 核心思想
MMSkills 把技能从"纯文本/代码的动作规范"升级成"**状态条件化的多模态包**"：每个 MMSkill = 文本程序 P + 运行时状态卡 S（when-to-use/not、可见线索、验证线索、可用视图）+ 多视图关键帧 K（full-frame/focus/before/after），让 agent 能决定"何时遵循/跳过/验证"程序。推理时用**分支加载**把技能-环境对齐挪出主轨迹，避免参考图污染主上下文。一句话：**不是给文本技能贴截图，而是把"程序 + 状态判定 + 视觉证据"绑成一个可决策的复用单元。**

### 方法架构
论文框架图（Figure 2）：

![[2605.13527_x2.png|800]]

> 图2：MMSkills 框架总览。多模态技能包存一个可复用的文本程序、运行时状态卡、多视图关键帧。meta-skill 引导的 Generator 把公开非测试轨迹转成可复用多模态技能库。推理时主视觉 agent 用分支加载在临时分支里检查选中的技能证据，收到紧凑结构化指导后再行动。

生成与利用流程：

```mermaid
graph LR
    A[公开非测试轨迹 Ts] -->|Phase0 embed+cluster| B[聚类]
    B -->|Phase1 cluster plan| C[技能规划表]
    C -->|Phase2 merge| D[合并技能规格]
    D -->|Phase3 text draft| E[文本草稿 D,P,S]
    E -->|Phase4 image ground+audit| F[MMSkill 库 M]
    F -->|推理时预召回| G[候选集 Can]
    G -->|主 agent 咨询| H[临时分支 Branch<br/>SelectViews+PlanBranch]
    H -->|结构化指导 Gt| I[主轨迹决策]
```

### 关键创新
1. **多模态技能包表示（核心洞见）** — `M=(D,P,S,K)`：文本程序 P 指定可复用工作流；运行时状态卡 S 指定"工作流何时有效/无效"，是**面向 agent 的状态节点而非图像描述**（when_to_use / when_not_to_use / visible_cues / verification_cue / available_views）；关键帧 K 让状态在运行时视觉可识别（full-frame 全局、focus crop 局部、可选 before/after）。纯文本技能只是退化包 `(D,P,∅,∅)`。这种表示让技能能支撑"遵循/跳过/验证"三向决策。
2. **agentic 轨迹→技能 Generator（元技能引导）** — 从公开非评测轨迹生成，五阶段：embed+cluster → cluster plan → merge（拒绝过度宽泛的 umbrella 技能）→ 文本优先起草（不读图）→ 图像接地+审计。视觉接地策略保守：只为"状态识别/过渡比较/完成验证"加视图，存**诊断状态而非重放演示**。用可复用 multimodal-skill-factory meta-skill 提供脚本/模式/质量门控。
3. **分支加载（branch loading）（核心洞见）** — 不把整个技能包注入主轨迹（会带来上下文压力 + 参考图与实时观察竞争 + 主 agent 过度锚定相似参考截图）。而是：主 agent 考虑某技能时开临时分支，Stage1 门控选视图（先读文本/状态卡，够就不加载图），Stage2 PlanBranch 把选中证据与实时环境对齐，返回紧凑结构化指导 `Gt=(applicable, subgoal, plan, do_not_do, verify)`。主轨迹只收**蒸馏后的决策支持**，可执行动作仍接地到实时观察。
4. **分支加载对文本技能也有效** — 分支加载的文本技能变体比直接文本加载更强，说明临时分支在引入多模态前就改善了技能解读。

## 3. 实验怎么设计的？

### 数据集
- **OSWorld**（主 GUI，360 测试用例，Ubuntu 桌面：浏览器/办公/创意工具/系统/编辑器/邮件/多应用）。
- **macOSWorld**（143 用例，跨 OS GUI）。
- **VAB-Minecraft**（VisualAgentBench 的 Minecraft 子集，物品获取）。
- **LMGame-Bench 的 Super Mario Bros**（游戏）。
- 技能全从**非测试数据**提取。模型：Gemini 3.1 Pro / Gemini 3 Flash / Qwen3-VL-235B / GLM-5V / Kimi-K2.6 / Qwen3-VL-8B-Instruct。

### 基线方法
- **No skill**（无技能）。
- **Text-only skill**（纯文本技能）。

### 评估指标
- OSWorld/macOSWorld 应用级成功率、VAB-Minecraft 成功率+平均分、Super Mario 总分+奖励。
- 技能调用率、交互步数、视图选择分布（RQ3）。
- 低层动作原语分布、重复动作、完成感知（RQ4）。

### 主要结果
**OSWorld Overall（Table 1）**：
| 模型 | No skill | Text-only | MMSkills |
|------|------|------|------|
| Gemini 3.1 Pro | 44.08 | 40.76 | **50.11** |
| Gemini 3 Flash | 36.65 | 40.27 | **47.97** |
| Qwen3-VL-235B | 21.34 | 28.57 | **39.17** |
| GLM-5V | 28.71 | 36.61 | **38.51** |
| Kimi-K2.6 | 34.98 | 39.66 | **46.59** |
| **Qwen3-VL-8B-Instruct** | 10.78 | 14.93 | **25.40** |

- 所有模型族 MMSkills 都超过 no-skill 与 text-only。**弱视觉 agent 收益最大**：Qwen3-VL-8B OSWorld 10.78→25.40、VAB-Minecraft 23.28→38.79——显式视觉程序性能补偿有限模型内部先验。
- 跨 GUI/游戏通用：macOSWorld、VAB-Minecraft、Super Mario 一致提升。
- **RQ3（交互动态）**：MMSkills 更常被调用（Qwen3-VL-235B OSWorld 调用率 37.50→65.28%），且**缩短轨迹**（Qwen3-VL-235B 步数 -5.35/-7.67），focus crop 是最常被选的视图。
- **RQ4（行为迁移）**：MMSkills 减少低层动作负载（Qwen3-VL-235B 点击占比 75.8%→63.7%）、抑制重复动作（精确重复 21.8%→6.2%）、提升 DONE 完成感知——从探索试错转向接地的状态感知执行。

## 4. 消融实验与结论

### 消融设计
Figure 3 分两组：技能内容（去状态卡 / 去图像）与分支加载（direct load / branch load ± 视图选择）。

### 关键结论
1. **状态卡与关键帧互补**：去掉状态卡削弱区分相关运行时状态的能力；去掉图像保留决策规则但失去视觉接地证据。两者都降，确认互补——一个支撑状态判别、一个帮识别对应视觉证据。
2. **分支加载对文本技能也有效**：分支加载的文本技能 > 直接文本加载，说明临时分支在引入多模态前就改善技能解读。
3. **分支加载与视图选择解决不同失败模式**：direct-full 加载因未过滤图像/状态描述污染主上下文而伤性能；视图选择能减少损伤但接近基线；分支加载给明确增益，完整两阶段设计最佳——**分离的证据检查 + 过滤的视觉证据两者都必要**（核心洞见）。

## 5. 借鉴价值

### 对该领域的贡献
首次把"多模态技能包"作为可复用技能的形式化：技能不再只是文字/代码，而是"程序 + 状态判定 + 视觉证据"绑定的状态条件化单元。对用户研究的 skill 生命周期，这是**技能表示侧**的强代表——回答了"技能内部该用什么结构承载可复用知识"，尤其补上了 RESOURCE2SKILL 提到的多模态技能在视觉 agent 领域的具体落地（含运行时状态卡 schema 与分支加载机制）。

### 横向对比
- 相比 **W2S / SKILL-DISCO**（文本 trace→技能，RWSA 中间表示）：MMSkills 是**多模态**版本的技能表示，把"状态卡（when/not/when, visible/verification cues）"与文本程序绑定。
- 相比 **RESOURCE2SKILL**（多模态人类资源→技能）：MMSkills 更聚焦**视觉 agent 运行时如何用**（分支加载），RESOURCE2SKILL 更聚焦输入源扩展。
- 相比 **SkillTrace / SkillZip**：MMSkills 分支加载是"技能内容不进主上下文"的利用机制，与 SkillZip 的"预算内暴露最小可执行上下文"目标一致但手段不同（分支隔离 vs 节级压缩）。

### 局限性
- 依赖源轨迹覆盖率；技能生成或视觉接地可能出错。
- 分支加载带来额外推理成本。
- 扩展到更宽具身或安全关键场景需更强验证与在线技能修复。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Workflow-to-Skill_Skill_Creation_via_Routing-Workflow-Semantics-Attachments_Decomposition|Workflow-to-Skill (W2S)]] — trace→技能表示升级
- [[RESOURCE2SKILL_Integrating_Multimodal_Human_Resources_into_Agentic_Skills|RESOURCE2SKILL]] — 多模态资源→技能
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]] — 技能库压缩/执行上下文
- [[SkillCenter_A_Large-Scale_Source-Grounded_Skill_Library_for_Autonomous_AI_Agents|SkillCenter]] — 大规模技能库

### 对比分析
| 对比维度 | 本文 (MMSkills) | W2S | RESOURCE2SKILL | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 视觉 agent 的多模态技能表示与利用 | trace→技能可执行运行时规格 | 多模态人类资源→技能 | **MMSkills 补"技能表示+运行时利用"** |
| 方法范式 | 状态卡+关键帧+分支加载 | RWSA 分解 | 分层多模态 Skill Wiki | 状态条件化 vs 分解 vs 资源编译 |
| 领域 | 视觉 agent（GUI/游戏） | 通用 agent | 多模态资源 | MMSkills 聚焦视觉运行时 |
| 利用机制 | 分支加载（隔离证据） | 可执行规格 | 检索注入 | **分支加载 vs 直接注入** |
| 结论一致性 | 多模态程序性知识与内部先验互补 | 轨迹可当运行时规格 | 编译优于纯 RAG | **三者在多模态技能形成侧互补** |

### 位置定位
- **本文在领域中的位置**：多模态**技能表示与利用侧**的代表（首次形式化多模态技能包）。
- **演进关系**：技能形成（W2S/SkillDisCo 文本 → **MMSkills 多模态**）→ 建库（SkillCenter）→ 检索组合（SkillTrace）→ 压缩执行（SkillZip）。MMSkills 分支加载与 SkillZip 的"最小可执行上下文"构成"隔离 vs 压缩"两条利用路径。
- **后续研究方向**：① 把 MMSkills 的状态卡与 Skill Coverage 的 SBC 分母结合，用覆盖率指导多模态技能该补哪些视图；② 与 SkillTrace 的查询-技能图结合，做多模态技能的组合检索；③ 把分支加载与 SkillZip 的节级压缩结合，进一步降低多模态上下文成本。

## 我的评价

**8.3/10** — 以"状态条件化多模态技能包 + 分支加载"首次形式化视觉 agent 的多模态技能，解决"纯文本技能对视觉决策不充分"与"直接注入参考图会锚定/污染上下文"双重问题。消融清晰（状态卡与关键帧互补、分支加载与视图选择缺一不可），跨 6 模型 + GUI/游戏 4 基准，弱视觉 agent 收益尤其大。局限是依赖源轨迹覆盖、分支加载额外成本。

## 相关论文
- [[Workflow-to-Skill_Skill_Creation_via_Routing-Workflow-Semantics-Attachments_Decomposition|Workflow-to-Skill (W2S)]] — 技能表示升级，MMSkills 是其多模态版
- [[RESOURCE2SKILL_Integrating_Multimodal_Human_Resources_into_Agentic_Skills|RESOURCE2SKILL]] — 多模态资源→技能，互补
- [[SkillZip_Contract-Preserving_Graph_Compression_for_Scalable_Agent_Skill_Libraries|SkillZip]] — 技能库压缩/执行上下文，利用路径互补
- [[SkillCenter_A_Large-Scale_Source-Grounded_Skill_Library_for_Autonomous_AI_Agents|SkillCenter]] — 大规模技能库，多模态技能建库载体

## 外部资源
- [论文链接](https://arxiv.org/abs/2605.13527)
- [GitHub](https://github.com/DeepExperience/MMSkills)
- [Skill Source](https://huggingface.co/datasets/zhangkangning/mmskills)
- [Website](https://zkangning.github.io/towards_mmskills)