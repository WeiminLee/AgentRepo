---
date: "2026-08-07"
paper_id: "arXiv:2606.07436"
title: "Skill-3D: Evolving Scene-Aware Skills for Agentic 3D Spatial Reasoning"
authors: "Haoyuan Li, Zhengdong Hu, Jun Wang, Hehe Fan, Yi Yang"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - skill-acquisition
  - skill-library
  - scene-aware
  - self-evolving
  - scene-memory
  - 3d-spatial-reasoning
  - tool-use
  - 技能获取
  - 技能库
quality_score: "8.0/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# Skill-3D: Evolving Scene-Aware Skills for Agentic 3D Spatial Reasoning

## 基础信息
- **论文ID**：arXiv:2606.07436
- **作者**：Haoyuan Li, Zhengdong Hu, Jun Wang, Hehe Fan, Yi Yang
- **机构**：浙江大学、悉尼科技大学（UTS）、OPPO 研究院
- **发布时间**：2026-06-07
- **会议/期刊**：arXiv (cs.CV, cs.AI)
- **链接**：[arXiv](https://arxiv.org/abs/2606.07436) | [Project](https://skill-3d.github.io/)

## 摘要

### 英文摘要
This paper explores agentic 3D spatial understanding, i.e., MLLM agents performing 3D reasoning through tool use. Existing methods often misuse tools and exhibit biased tool preferences under 3D scenario, leaving the agentic paradigm with only marginal gains over non-agentic strategies. We reveal that 3D spatial reasoning tasks are heterogeneous across scenes, while these agents apply a uniform tool-use strategy to all scenes rather than selecting tools according to the specific scene and task. To address this, we propose Skill-3D, a framework that learns self-evolving scene-aware skills. Specifically, Skill-3D identifies the task scene and records the agent's tool-use trajectory into a Scene Memory, where successful trajectories from similar scenes are aggregated and distilled into a reusable scene-aware skill, with failed ones attached to the skill as lessons. During training, once a similar scene recurs, the corresponding skill is injected to guide the agent, producing new trajectories whose successes and failures further refine the skill, forming a loop in which the memory and the skill library co-evolve. Experiments show that Skill-3D substantially improves tool utilization in 3D spatial reasoning (from 39% to 78% on VSI-Bench), driving the agent toward correct and sufficient tool use. For instance, it improves Gemini-3-Flash by 67% on MMSI-Bench. Furthermore, we conduct agentic post-training over skill-guided trajectories, which boosts Qwen3-VL-8B by 43% on VSI-Bench.

### 中文翻译
这篇论文研究 **agentic 3D 空间理解**，即 MLLM agent 通过调用外部工具做 3D 推理。现有方法经常**误用工具**、在 3D 场景下表现出**有偏的工具偏好**，使 agentic 范式相对非 agentic 策略只有边际增益。作者揭示：**3D 空间推理任务跨场景是异构的**，但这些 agent 对所有场景套用统一工具策略，而不是按具体场景与任务选工具。为此提出 **Skill-3D**，一个学习**自进化场景感知技能**的框架。Skill-3D 识别任务场景、把 agent 的工具使用轨迹记入 **Scene Memory**，把相似场景的成功轨迹聚合并蒸馏成可复用的场景感知技能，失败轨迹则作为 lessons 附在技能上。训练时，一旦相似场景重现，对应技能被注入引导 agent，产生的新轨迹的成功/失败又进一步精化该技能，形成"记忆与技能库共同进化"的闭环。实验显示 Skill-3D 大幅提升 3D 空间推理的工具利用率（VSI-Bench 上 39%→78%），把正确充分的工具使用引导到 agent 上；例如在 MMSI-Bench 上把 Gemini-3-Flash 提升 67%。进一步，作者在技能引导轨迹上做 agentic 后训练，把 Qwen3-VL-8B 在 VSI-Bench 上提升 43%。

## 1. 解决什么问题？

### 背景
Agentic 3D 空间推理让多模态大模型（MLLM）agent 通过调用外部工具来解决室内 3D 理解任务——比如从场景里数物体、估距离、判大小、规划路线。工具包括物体检测/分割（2D 感知）、深度估计/3D 重建（几何 grounding）等。这些工具能提供 MLLM 单靠自身难以推断的空间与几何证据。近年方法在每道题的推理循环里迭代调用工具。

### 问题是什么
作者发现：**现有 agent 常常用不好工具，对工具选型有明显偏好，导致 agentic 范式相对非 agentic 策略只有边际提升**。根因是 **3D 空间推理任务的"场景异构性"**：不同场景需要不同的证据与工具工作流。例如"物体到物体的距离估计"需要**深度证据**，但多数方法套用统一工具策略、依赖物体检测 + 3D 重建——这些主要提供相对空间关系，而非绝对距离所需的深度 grounding。结果是工具调用与场景需求错配，得到的证据不可靠。作者在 Sec 4.3 证实这种失败在多种 3D 场景里一致出现。

核心问题：**如何让 agent 按"场景-任务"选择并执行正确的工具工作流，而不是对所有场景套统一策略？** 这需要把"什么场景该用什么工具流程"沉淀成可复用、可随经验进化的技能。

## 2. 用了什么方法？

### 核心思想
Skill-3D 让 agent 从自己的工具使用轨迹里进化出**场景感知技能**：把轨迹按场景存进 Scene Memory，成功轨迹蒸馏成可复用技能、失败轨迹附成 lessons，技能随后注入回 agent 引导后续相似场景的工具规划，新轨迹再回流精化技能——**Scene Memory 与 Skill Library 共同进化**。一句话：**技能不是预设的，是 agent 边用工具边按"场景"沉淀出来的工具使用先验。**

### 方法架构
论文框架图（Figure 1, Figure 2）：

![[2606.07436_x1.png|800]]

> 图1：(a) 场景无关的工具调用会产生错配证据与不可靠答案。(b) Skill-3D 检索场景感知技能来引导工具工作流（检测/深度/3D 重建等）。(c) 在多个空间推理维度上 Skill-3D 优于强 MLLM 基线。

![[2606.07436_x2.png|800]]

> 图2：Skill-3D 总览。(a) 把场景-任务 rollout 记入 Scene Memory（存场景上下文、工具证据、失败模式），成功 rollout 蒸馏成动态技能、失败 rollout 附成 lessons，Scene Memory 与 Skill Library 共同进化。(b) 对新查询识别场景-任务上下文、检索静态与动态技能、选出紧凑技能集引导工具工作流。(c) 用技能引导轨迹做 agentic SFT 与 GRPO，让紧凑 agent 内化技能选择、工具使用与证据 grounded 的空间推理。

三阶段流程：

```mermaid
graph LR
    A[场景-任务 rollout] -->|记入| B[Scene Memory<br/>场景/证据/失败模式]
    B -->|成功轨迹蒸馏| C[动态技能 Dynamic Skills]
    B -->|失败轨迹附 lessons| C
    C -->|维护 add/merge/patch/reject| D[Skill Library<br/>静态+动态+失败 lessons]
    D -->|检索 top-k + 策略选紧凑集| E[技能引导推理<br/>工具工作流/证据积累]
    E -->|新轨迹回流<br/>成功/失败| B
    E -->|技能引导轨迹| F[agentic SFT + GRPO 后训练]
    F -->|内化| G[紧凑 agent 推理]
```

### 关键创新
1. **Scene Memory + Skill Library 共同进化（核心洞见）** — 工具轨迹按场景记入 Scene Memory；Skill Manager 决定候选更新是 insert/merge/patch/reject——成功轨迹升级为新动态技能或并入兼容技能、失败更新附成 lessons 或变 fallback 规则。**技能动态更新**（相似场景新轨迹写回拓宽覆盖，避免过拟合某场景窄片如"厨房深度估计 vs 客厅深度估计"），且记忆与技能库都不预设、随 agent 遇到更多 3D 任务而愈发有判别力。
2. **成功=工作流 / 失败=lessons 的双轨提炼** — 成功轨迹提取"触发条件 + 所需证据 + 工具顺序 + 关键参数 + 证据到答案映射"的可复用 routine；失败轨迹做诊断（错选工具/缺证据/工具输入无效/忽视工具输出/冗余调用），证据支持的失败附到相关技能作 lessons，可纠正的失败打 fallback 规则，反复失败则建失败感知动态技能。
3. **技能引导推理（检索 + 选择）** — 推理时先识别场景-任务上下文（任务类别/目标实体/场景签名/所需证据），对 Skill Library 做 top-k 检索（按语义对齐 + 历史成功率 + 失败 lessons + 工具成本），再用 policy 选紧凑技能子集 + 生成 fallback 规则，最后按选中技能做迭代工具推理。**不把整个技能库灌进 prompt**。
4. **技能引导 agentic 后训练（核心洞见）** — 冻结技能库避免非平稳，先 SFT 教格式（技能检索/工具调用/证据积累），再用 GRPO 复合奖励 `R(τ)=R_ans+R_fmt+R_tool` 优化，其中 `R_tool(τ)=R_exec−|𝒜|/B`（执行奖励 + 工具预算惩罚）。关键设计：`R_exec` 由**冻结场景-任务 parser** 判所需证据是否得到，而非模型自选技能——防止 policy 挑容易技能刷工具奖励。让紧凑 agent 内化技能库编码的场景感知工具行为。

## 3. 实验怎么设计的？

### 数据集
四个 3D 空间推理基准（每类采样 30% 训练、其余测试，用 Think3D 脚本）：
- **VSI-Bench**：8 类室内空间推理（物体计数/距离估计/大小估计/房间大小/路线规划/出现顺序等），采 7 帧作输入。
- **BLINK**：多视角推理。
- **CV-3D**：深度排序 + 相对距离。
- **MMSI-Bench**：位置关系推理。
- 训练：SFT 500 样本、GRPO 1k 样本，单全局 Scene Memory/Skill Library（跨基准混合），评估与后训练时冻结库。

### 基线方法
四种 backbone（GPT-4o、GPT-5.4、Gemini-2.5-Pro、Gemini-3-Flash）× 四设置（w/o Tools / w/ Tools / Think3D / Skill-3D）；开源 Qwen3-VL-4B/8B（Skill-3D-4B/8B 为后训练版）。教师 GPT-5.4 只用于技能蒸馏与 SFT 数据生成。工具：Pi3、GroundingDINO、SAM3、Orient Anything v2、SwinIR、Depth Anything v2（室内 metric-depth）。

### 评估指标
各基准空间推理指标（VSI 8 类、BLINK MV、CV-3D Depth Order/Rel. Dist、MMSI PR）+ **有效工具使用率 ETU**（工具调用中返回有效证据且被后续真正使用的比例）。

### 主要结果
**主结果（Table 1，闭源，GPT-5.4 行为例）**：
| 方法 | VSI Obj.Cnt | Abs.Dist | Obj.Size | Room | MMSI PR |
|------|------|------|------|------|------|
| Think3D | 61.1 | 55.0 | 70.8 | 69.9 | 53.4 |
| **Skill-3D** | **66.2** | **61.5** | **74.9** | **77.6** | **60.4** |

**开源（Table 2，Qwen3-VL-8B）**：
| 方法 | VSI Avg | MMSI PR |
|------|------|------|
| w/o Tools | 41.1 | 33.4 |
| Think3D-8B | 48.3 | 41.2 |
| **Skill-3D-8B** | **56.5** | **42.8** |

- **闭源四模型全最优**：相对 w/o Tools 在 VSI-Bench 平均 +50.6%；Gemini-3-Flash 在 MMSI-Bench +67%。单共享技能库让一个基准学到的技能可迁移到相似场景的其它基准。
- **开源后训练有效**：Skill-3D-8B 使 VSI 平均 41.1→58.8（+42.9% 相对增益）、Skill-3D-4B 36.8→46.4；8B 更好利用检索技能与工具证据，4B 证明小模型也能学场景感知工具行为。
- **有效工具使用率（Figure 3）**：ETU 从 39.2%→78.7%（VSI）、36.4→79.2%（BLINK）、31.8→87.5%（CV-3D）、30.5→80.3%（MMSI）——**不是多调工具，而是调对工具并真正用上证据**。
- **工具分布去偏（Figure 4）**：GPT-5.4/Think3D 对深度距离类任务偏 Pi3/GroundingDINO，Skill-3D 转向 Depth Anything v2（直接给尺寸/深度）、方向类转向 Orient Anything v2，同时保留 Pi3/GroundingDINO/SAM3 做布局/定位/边界——按场景路由到最相关功能工具。

## 4. 消融实验与结论

### 消融设计
Table 3（GPT-5.4，VSI-Bench）拆技能库组件与推理选址；Figure 5 研究技能更新与冷启动对 GRPO 的影响。

### 关键结论
| 变体 | Avg | Δ |
|------|------|------|
| Full Pipeline | 69.9 | -- |
| w/o Failure Lessons | 68.1 | −1.8 |
| w/o Dynamic Skills | 67.8 | −2.1 |
| w/o Static Skills | 65.6 | −4.3 |
| w/o MLLM Skill Selection | 65.5 | −4.4 |
| w/o Skill Retrieval | 64.1 | −5.8 |

1. **静态/动态技能 + 失败 lessons 互补**：静态技能给通用工具先验（去之降最多 −4.3）、动态技能做场景适配（−2.1）、失败 lessons 帮避坑（−1.8）。三者缺一不可。
2. **检索与选择互补**：去 skill selection −4.4（top-k 检索可能含冗余/部分匹配技能），去 skill retrieval −5.8（场景相关技能对工具规划至关重要）。
3. **冻结库 + SFT 冷启动对 GRPO 稳定至关重要**：Offline（GRPO 时冻结动态库）+ SFT 冷启动最稳最高；Online 更新引入非平稳（policy 与检索技能同时变）；无冷启动则早期退化、收敛慢。
4. **ETU 增益非"多调工具"**：ETU 按总调用数归一化，证明增益来自选对工具并整合证据，而非工具数量。

## 5. 借鉴价值

### 对该领域的贡献
把"技能"引入 **agentic 3D 空间推理**这一新领域：用 Scene Memory 记轨迹、Skill Library 从成功/失败共同进化出**场景感知技能**，推理时按场景检索+选紧凑集引导工具工作流，再做技能引导后训练把行为内化进紧凑 agent。对用户研究的 skill 生命周期，这是**技能获取/建库/自进化侧在 3D 场景的代表**——直接演示了"轨迹→场景记忆→技能库共同进化→技能引导 RL 内化"的完整闭环，且回答了"工具使用场景下技能该怎么帮 agent 决策"。

### 横向对比
- 相比 **Think3D**（3D reconstruction 推理循环）：Skill-3D 不套统一重建工作流，而是按场景检索场景感知技能，ETU 从 39%→78%。
- 相比 **Voyager / GSE / CODESKILL**（通用/编码技能库）：Skill-3D 的技能编码的是**感知 grounded 的工具工作流**（对象/几何/多视角证据），且源于场景记忆的成功+失败双轨。
- 相比 **Siri / Seed**（技能内化进参数、推理免技能库）：Skill-3D 推理时仍**检索技能库**（不内化消依赖），后训练 GRPO 是补充而非替换推理路径；其 `R_tool` 用冻结 parser 定所需证据，与 WML 的"归因路由"同理防取巧。

### 局限性
- 评估聚焦室内 3D 空间推理；室外/具身导航/实时机器人需新工具接口、场景签名与安全约束。
- 推理时仍依赖技能库检索（相对"技能进参数"路线多一层检索开销）。
- 技能库维护的细致度（merge/patch 判据）依赖 LLM 诊断，未像 CODESKILL 用 RL 学管理策略。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[ComfyClaw_Self-Evolving_Skill_Harnesses_for_Image_Generation_Workflows|ComfyClaw]] — 图像生成工作流的技能自进化
- [[ASPIRE_Agentic_Skills_Discovery_for_Robotics|ASPIRE]] — 具身机器人技能形成
- [[CODESKILL_Learning_Self-Evolving_Skills_for_Coding_Agents|CODESKILL]] — 编码技能管理可学习策略
- [[Siri_Self-Internalizing_Reinforcement_Learning_with_Intrinsic_Skills_for_LLM_Agent_Training|Siri]] — RL 技能内化

### 对比分析
| 对比维度 | 本文 (Skill-3D) | ComfyClaw | CODESKILL | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 3D 空间推理场景感知工具技能 | 图像工作流技能自进化 | 编码技能管理可学习化 | **Skill-3D 聚焦"按场景选工具"** |
| 方法范式 | Scene Memory+Skill Library 共进化+GRPO | 类型化图编辑+VLM验证器+技能进化 | 管理策略+GRPO+混合奖励 | 场景记忆 vs 验证器 vs RL 管理策略 |
| 技能来源 | 场景轨迹成功/失败双轨 | 成功/失败轨迹簇 | 轨迹证据+库上下文 | 都从自身轨迹进化，Skill-3D 强调"场景"维度 |
| 推理依赖 | **检索技能库** | 渐进披露检索 | 检索注入 | Skill-3D 不内化消依赖 |
| 领域 | **3D 空间推理（视觉）** | 图像生成（ComfyUI） | 编码 agent（SWE） | 视觉 3D vs 视觉工作流 vs 编码 |

### 位置定位
- **本文在领域中的位置**：技能**获取/建库/自进化侧**在 3D 空间推理 (agentic tool use) 的代表。
- **演进关系**：技能形成（trace→skill）→ 建库（SkillCenter）→ **场景化自进化（Skill-3D 场景感知技能 / ComfyClaw / ASPIRE）** → 演化维护（CODESKILL / GSE）。Skill-3D 补上"技能如何按场景区分、工具使用场景下技能如何引导决策"这一环，且与 Siri/Seed 的"技能进参数"路线对照。
- **后续研究方向**：① 把 Skill-3D 的"场景签名/场景记忆"与 Skill Coverage 的 SBC 分母结合，量化场景级覆盖率；② 把 CODESKILL 的可学习维护策略或 Siri 的内化机制接到 Skill-3D 上，解决"推理仍依赖检索库"的局限；③ 把场景感知工具技能推广到具身/室外导航。

## 我的评价

**8.0/10** — 以"Scene Memory + Skill Library 共同进化 + 技能引导 GRPO 后训练"把技能带进 agentic 3D 空间推理，有效工具使用率 39%→78%、闭源四模型与开源两模型全最优、且消融证实静态/动态技能+失败 lessons 互补、冻结库+冷启动对 GRPO 稳定关键。局限是聚焦室内 3D、推理仍依赖技能库检索、维护判据靠 LLM 诊断而非可学习策略。

## 相关论文
- [[ComfyClaw_Self-Evolving_Skill_Harnesses_for_Image_Generation_Workflows|ComfyClaw]] — 技能自进化，领域对照（视觉工作流）
- [[ASPIRE_Agentic_Skills_Discovery_for_Robotics|ASPIRE]] — 技能形成/自进化，同属技能库闭环
- [[CODESKILL_Learning_Self-Evolving_Skills_for_Coding_Agents|CODESKILL]] — 技能库可学习维护，维护侧互补
- [[Siri_Self-Internalizing_Reinforcement_Learning_with_Intrinsic_Skills_for_LLM_Agent_Training|Siri]] — RL 技能内化，内化路线对照

## 外部资源
- [论文链接](https://arxiv.org/abs/2606.07436)
- [项目主页](https://skill-3d.github.io/)