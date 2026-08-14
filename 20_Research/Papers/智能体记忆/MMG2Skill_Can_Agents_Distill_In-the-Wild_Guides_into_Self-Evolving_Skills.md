---
date: "2026-08-07"
paper_id: "arXiv:2606.01993"
title: "MMG2Skill: Can Agents Distill In-the-Wild Guides into Self-Evolving Skills?"
authors: "Xinyu Che, Junqi Xiong, Yunfei Ge, Xinping Lei, Shihao Li, Hang Yan, Han Li, Yuanxing Zhang, Zhiqi Bai, Jinhua Hao, Ming Sun, Jiaheng Liu"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - guide-to-skill
  - skill-acquisition
  - self-evolving
  - skill-revision
  - multimodal-guide
  - benchmark
  - 技能获取
  - 技能自进化
quality_score: "8.1/10"
created: "2026-08-07"
updated: "2026-08-07"
status: analyzed
---

# MMG2Skill: Can Agents Distill In-the-Wild Guides into Self-Evolving Skills?

## 基础信息
- **论文ID**：arXiv:2606.01993
- **作者**：Xinyu Che, Junqi Xiong, Yunfei Ge, Xinping Lei, Shihao Li, Hang Yan, Han Li, Yuanxing Zhang, Zhiqi Bai, Jinhua Hao, Ming Sun, Jiaheng Liu
- **机构**：南京大学、快手（Kuaishou Technology）
- **发布时间**：2026-06-01
- **会议/期刊**：arXiv (cs.AI, cs.CL)
- **链接**：[arXiv](https://arxiv.org/abs/2606.01993)

## 摘要

### 英文摘要
Abundant procedural knowledge on the Web holds great potential for helping agents solve long-horizon tasks. However, such knowledge is often multimodal, heterogeneous, noisy, and implicitly assumes human executors, making it difficult to use directly as the skills required by agents. To bridge the gap between human-oriented guides and agent-executable skills, we formalize this problem as guide-to-skill learning: converting in-the-wild guides into executable skills and continuously improving them from trajectories observable to the agent. To evaluate the capability of existing agents on this task, we introduce MMG2Skill-Bench, the first benchmark designed for this problem. We further propose MMG2Skill, a closed-loop framework that compiles guides into editable skills, conditions a fixed vision-language model (VLM) agent on these skills during execution, and revises the skills from trajectory-level root-cause feedback without using benchmark scores. Across GUI control, open-ended gameplay, and strategic card play with six VLM backbones, MMG2Skill consistently outperforms vanilla baseline agents in every model–domain setting, achieving macro-average gains of +12.8 to +25.3 percentage points across backbones. Ablation studies show that directly prompting agents with raw guides can degrade performance, while both structured skill construction and trajectory-driven revision are necessary for the observed improvements. On success-inferable tasks, analyzer-based early stopping further prevents late-stage performance regressions and saves 25%–53% of attempts when the success signal is properly calibrated.

### 中文翻译
Web 上丰富的程序性知识对帮助 agent 解决长程任务潜力巨大。但这类知识往往**多模态、异构、含噪、且隐含假设人类执行者**，难以直接当作 agent 需要的技能。为弥合"面向人的指南"与"agent 可执行技能"之间的鸿沟，作者把该问题形式化为 **guide-to-skill learning（指南到技能学习）**：把野生指南转成可执行技能，并从 agent 可观察的轨迹持续改进它们。为评估现有 agent 在此任务上的能力，作者提出 **MMG2Skill-Bench**，该问题的首个基准。作者进一步提出 **MMG2Skill** 闭环框架：把指南编译成可编辑技能、执行时让固定的 VLM agent 以这些技能为条件、并**不用基准分数**而从轨迹级根因反馈修订技能。在 GUI 控制、开放世界游戏、策略打牌三个领域、六个 VLM 后端上，MMG2Skill 在每个模型-领域组合都一致胜过 vanilla 基线，跨后端宏平均增益 **+12.8 到 +25.3 个百分点**。消融显示：直接用原始指南提示 agent 会降低性能；结构化技能构建与轨迹驱动的修订对观察到的提升都必要。在可推断成功的任务上，基于分析器的早停能防止后期性能退化，并在成功信号校准恰当时节省 25%–53% 的尝试。

## 1. 解决什么问题？

### 背景
VLM agent 越来越多地承担长程程序性工作：操作桌面 GUI、完成开放世界游戏目标、打受限规则卡牌。主要障碍不只是感知或下一步动作推理，更是**弱的程序性接地（procedural grounding）**——把可复用程序锚定到 agent 运行时状态的能力。程序必须告诉 agent"何时适用、哪些中间状态表示进展、执行漂移时怎么恢复"，且要作为**可编辑对象**存续，能查询、定位到当前状态、失败后修订。手写每任务的技能太累；靠 agent 探索发现技能又受限于 agent 自身的失败，会把人类指南里已有的程序性知识浪费在重复试错上。

### 问题是什么
公开 Web 指南提供了大量原材料，但它们是**人工产物**而非接地到 agent 运行时状态的技能：可能含兄弟程序、前置假设、导航文本、以及 agent 一旦偏离名义路径就失效的恢复建议；agent 还得自己跟踪哪些步骤已满足、把其余部分对齐到当前观察。核心挑战不是"能不能访问指南"，而是**把指南转成可执行、可针对自身轨迹局部修订的紧凑技能**。现有工作都不完整：上下文学习基准用精选文本、不配对野生多模态指南与环境接地执行；技能基准/自改进方法的技能通常是专家提供、模型生成或 agent 自身经验发现——缺乏"公开指南能否变成 agent 可执行技能"的系统证据，也缺乏不依赖基准分数做修订的框架。

## 2. 用了什么方法？

### 核心思想
MMG2Skill 用一个**闭环**把"面向人的多模态指南"编译成"可编辑技能"，让固定 VLM agent 以技能为条件执行，再从**agent 可见的轨迹**做根因诊断来修订技能——全程不用基准分数。一句话：**指南只是起点，真正有用的是"把指南编成可编辑 SKILL.md + 用轨迹根因持续修订"这个闭环。**

### 方法架构
论文框架图（Figure 3）：

![[2606.01993_x3.png|800]]

> 图3：MMG2Skill 框架。闭环管线：构造指南派生的技能 → rollout 时使用 → 从跨尝试的轨迹诊断修订技能缓存。

闭环流程（Algorithm 1）：

```mermaid
graph LR
    A[指南 G + 指令 I] -->|ConstructSkills| B[可编辑 SKILL.md 技能集 S1]
    B -->|skill-conditioned execution| C[固定 VLM agent 执行 rollout]
    C -->|轨迹 τk| D[Analyzer 诊断 ρk=e,r<br/>不用基准分数]
    D -->|r=likely_success| E[早停返回]
    D -->|否则| F[Refiner 修订 S_{k+1}]
    F --> B
```

### 关键创新
1. **guide-to-skill 学习的形式化 + MMG2Skill-Bench（首个基准）** — 把"野生多模态指南→可执行技能"定义为独立问题。基准横跨 GUI 控制（OSWorld）、开放游戏（OpenHA Minecraft）、策略卡牌（RLCard 斗地主/麻将），含 130 个**可推断成功（success-inferable）**任务（结果能从 agent 可见轨迹或公开终态推断，保证修订/早停在部署信息边界内）。并做防泄漏控制（排除能直接从公开参考抄答案的任务）。
2. **可编辑 SKILL.md 技能表示（核心洞见）** — 把多模态指南规范化为可编辑技能 `z_i=(u_i, c_i, v_i, q_i)`：可复用程序 u_i、适用条件 c_i、期望状态线索 v_i、恢复知识 q_i。**关键价值是"可编辑接口"，而非压缩的指南上下文**——消融证明把根因固化成 SKILL.md 编辑比累积成 in-context 历史有效。
3. **轨迹驱动修订 + Analyzer/Refiner 解耦（不用基准分数）** — Analyzer 只读指令+agent 可见轨迹，产出 `ρ_k=(e_k,r_k)`（接地证据 + 自判结果 likely_success）；Refiner 合并指南+当前技能+累积诊断链 ρ_1:k（不截断，保留早期修复）做局部技能编辑（补缺失检查、锐化状态线索、强化成功行为、删误导性恢复建议）。固定 VLM 策略 θ 从不更新——优化变量是技能集 S。
4. **Analyzer 早停** — 用 analyzer 的 likely_success 信号做部署早停，防后期性能回归，节省 25–53% 尝试。

## 3. 实验怎么设计的？

### 数据集
- **MMG2Skill-Bench**：130 个可推断成功任务，三域。
  - GUI：OSWorld 桌面应用操作。
  - Game：OpenHA Minecraft 任务（MineStudio）。
  - Strategy：RLCard 斗地主/麻将。
- 指南语料：GUI 用产品文档/how-to；Game 用 wiki/walkthrough；Strategy 用规则+入门策略。HTML+图片表示。
- 6 个 VLM 后端：Claude-Opus-4.6、GPT-5.5、Claude-Sonnet-4.6、Kimi-K2.6、Gemini-3.1-Pro-Preview、Qwen3.6-Plus。

### 基线方法
- **Vanilla**：同 agent 无外部技能。
- **Raw Guide**：直接给原始指南，跳过技能构建、禁用 refiner。
- MMG2Skill：同模型跑构建/执行/分析/修订（无独立更强 judge）。

### 评估指标
- 每任务分数×100（域内评估器），变化用 pp。
- 消融：结构提取 vs 轨迹修订的贡献。
- 早停校准：Precision/Recall，尝试/API 调用节省。

### 主要结果
**主结果（Table 1，early-stop 视图）**：
| 模型 | GUI | Game | Strategy | Avg |
|------|------|------|------|------|
| Claude-Opus-4.6 | 62.22→64.75 | 66.67→83.33 | 41.67→60.83 | 56.85→**69.64** |
| GPT-5.5 | 39.74→57.24 | 73.33→80.00 | 49.17→65.00 | 54.08→**67.41** |
| Claude-Sonnet-4.6 | 49.76→59.76 | 56.67→73.33 | 40.00→61.67 | 48.81→**64.92** |
| Kimi-K2.6 | 69.75→77.25 | 16.67→46.67 | 46.67→52.50 | 44.36→**58.81** |
| Gemini-3.1-Pro-Preview | 19.97→35.00 | 33.33→66.67 | 54.17→60.83 | 35.82→**54.17** |
| Qwen3.6-Plus | 15.00→39.99 | 16.67→46.67 | 48.33→69.17 | 26.67→**51.94** |

- **18/18 模型-域组合全正增益**，最大单格 +33.33pp（Gemini Game）。跨后端宏平均 +12.8 到 +25.3 pp。
- 弱起点收益最大（Qwen GUI +25pp），强后端仍受益（GPT Game +6.67pp）——指南派生的技能提供与强后端内部先验**不冗余**的程序性知识。
- 例：Game 的 bamboo-to-sticks 制作，vanilla 仍尝试木木板配方耗尽预算找木头，MMG2Skill 走指南的竹路径。
- 增益不来自更长 rollout（平均步数还减少）。

## 4. 消融实验与结论

### 消融设计
Table 2 对比 raw guide 注入、仅结构提取（w/o revision）、完整闭环。另对比"根因固化为 SKILL.md 编辑 vs in-context 历史"（Reflexion 式）。

### 关键结论
| Domain | Vanilla | Raw Guide | w/o revision | MMG2Skill |
|------|------|------|------|------|
| GUI | 42.74 | 42.79 | 51.08 | 55.67 |
| Game | 43.89 | 42.22 | 43.89 | 66.11 |
| Strategy | 46.67 | 45.14 | 47.92 | 61.67 |

1. **原始指南注入不可靠**：GUI 基本持平、Game/Strategy 反而降低（最大 -1.67pp）。原因是指南-环境接地错配（兄弟任务、隐式起始状态假设、运行偏离后失效的步骤），raw 注入没有可编辑接口解决这些错配，误导性片段会压过有用程序信息。
2. **增益沿"指南-运行时接地梯度"分布**：GUI 上一次性提取就抓住大部分增益（人写指令转命令行/CLI 操作干净）；Game/Strategy 上修订贡献 >90% 总增益（Game 最大单阶段 +22.22pp）——因为游戏指南留库存状态/制作界面/空间交互给运行时解决，策略指南只是高级启发式需重写成手牌特定决策规则。**SKILL.md 的价值是"可编辑接口而非压缩上下文"**。
3. **技能编辑 > in-context 反馈**：Reflexion 式（保留原始指南+累积根因进上下文）在匹配预算下仍落后于 SKILL.md 编辑——根因反馈固化为持久编辑比累积为临时上下文贡献更大。
4. **修订增益非单调，最新一次尝试不一定更安全**：Strategy 单手方差高，full-run 视图（总取最新尝试）会平台化或回归 → 需早停。

## 5. 借鉴价值

### 对该领域的贡献
首次把"野生多模态指南→可执行技能"形式化为 guide-to-skill 学习，并给出闭环框架 + 首个基准。对用户研究的 skill 生命周期，这是**技能形成/获取侧**的强代表——回答了"技能从哪来"的另一个来源：**公开人类指南**（而非只从 agent 轨迹/参数），并强调"可编辑技能 + 轨迹根因修订"比"原始指南注入"安全有效。

### 横向对比
- 相比 **Anything2Skill / Search2Skill**（外部知识→技能）：MMG2Skill 定义"guide-to-skill 学习"问题 + 首个基准，且**不用基准分数**做修订（Search2Skill 用 rubric RL 优化，MMG2Skill 用轨迹根因 + analyzer/refiner 解耦）。
- 相比 **SkillRevise**（冷启动技能修订）：MMG2Skill 的修订是**从轨迹根因**驱动且针对指南派生的技能，且含 analyzer 早停。
- 相比 **SkillDisCo / W2S**（agent 轨迹→技能）：MMG2Skill 的源是**人类指南**而非 agent trace，是"编译式"来源的变体。

### 局限性
- 不研究上游的指南发现/检索/过滤（把指南当静态输入）。
- 低质量/错配指南仍会引入修订只部分修复的错误。
- 评估前沿 VLM 昂贵、GUI/模拟器评估慢。

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]] — 外部知识→技能
- [[Search2Skill_Skill_Distillation_Beyond_Knowledge_Boundaries_Via_Rubric-Based_Reinforcement_Learning|Search2Skill]] — 越界技能蒸馏
- [[SkillRevise_Orchestrating_Cold-Start_Skill_Refinement_for_Self-Improving_AI_Agents|SkillRevise]] — 技能修订
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — trace→技能

### 对比分析
| 对比维度 | 本文 (MMG2Skill) | Anything2Skill | Search2Skill | 差异分析 |
|----------|------|-----------|-----------|----------|
| 核心问题 | 人类指南→可执行技能 | 外部知识→技能 | 越过知识边界蒸馏 | **MMG2Skill 定义 guide-to-skill 问题+基准** |
| 方法范式 | 编译 SKILL.md + 轨迹根因修订 | taxonomy 编译+SkillBank | 能力缺口识别+外部搜索+rubric RL | 轨迹修订 vs 编译 vs RL |
| 信号 | 轨迹根因（无基准分数） | 编译 | rubric 奖励 | MMG2Skill 不用基准分数 |
| 领域 | GUI/游戏/牌（VLM） | qsv/GitHub-CLI | 问答型 | 覆盖多模态交互 |
| 结论一致性 | 原始指南注入有害、可编辑技能+修订必要 | 编译优于纯 RAG | 技能抽象+RL 校准有效 | **三者在"外部源→技能"互补** |

### 位置定位
- **本文在领域中的位置**：技能**形成/获取侧**的"人类指南"来源代表（guide-to-skill 学习）。
- **演进关系**：技能形成（内部：SkillDisCo/W2S → 越界获取 Search2Skill → **人类指南 MMG2Skill**）→ 建库（SkillCenter）→ 检索组合（SkillTrace）→ 演化（GSE）。MMG2Skill 补上"从人类指南编译技能"这一来源。
- **后续研究方向**：① 把 MMG2Skill 的指南发现/检索接到 Search2Skill 的"能力缺口识别"，先判缺口再找指南；② 与 Skill Coverage 的 SBC 分母结合，用覆盖率指导指南编译后该补哪些技能行为；③ 把 analyzer 早停与 GSE 的重放验证结合做技能库部署决策。

## 我的评价

**8.1/10** — 以"guide-to-skill 学习"的形式化 + 首个基准 + 闭环框架，正面回答了"野生人类指南能否变成 agent 可执行、可自进化的技能"。关键洞见是"可编辑 SKILL.md 接口 + 轨迹根因修订"优于"原始指南注入"（raw 注入反而降性能），且清楚拆解了 GUI（一次性提取为主）vs Game/Strategy（修订贡献 >90%）的领域差异。局限是未覆盖指南发现/检索、依赖成功可推断任务。

## 相关论文
- [[Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents|Anything2Skill]] — 外部知识→技能，同属"外部源"
- [[Search2Skill_Skill_Distillation_Beyond_Knowledge_Boundaries_Via_Rubric-Based_Reinforcement_Learning|Search2Skill]] — 越界技能蒸馏，对比路线
- [[SkillRevise_Orchestrating_Cold-Start_Skill_Refinement_for_Self-Improving_AI_Agents|SkillRevise]] — 技能修订，同属自进化
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — trace→技能形成，来源互补

## 外部资源
- [论文链接](https://arxiv.org/abs/2606.01993)
- [PDF](https://arxiv.org/pdf/2606.01993)