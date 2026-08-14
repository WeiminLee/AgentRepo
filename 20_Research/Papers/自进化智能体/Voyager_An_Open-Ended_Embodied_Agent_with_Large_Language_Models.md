---
date: "2026-07-29"
paper_id: "2305.16291"
title: "Voyager: An Open-Ended Embodied Agent with Large Language Models"
authors: "Guanzhi Wang, Yuqi Xie, Yunfan Jiang, Ajay Mandlekar, Chaowei Xiao, Yuke Zhu, Linxi 'Jim' Fan, Anima Anandkumar"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - LLM-Agent
  - skill-library
  - open-ended
  - lifelong-learning
  - Minecraft
quality_score: "8.5/10"
related_papers:
  - "[[From_Atomic_Actions_to_SOPs_EvoSOP]]"
  - "[[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills]]"
  - "[[Skill-Pro_Learning_Reusable_Skills_via_Non-Parametric_PPO]]"
  - "[[KnowAct-GUIClaw_Self-Evolving_Memory_and_Skill_GUI_Assistant]]"
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# Voyager: An Open-Ended Embodied Agent with Large Language Models

## 核心信息
- **论文ID**：arXiv:2305.16291
- **作者**：Guanzhi Wang¹², Yuqi Xie³, Yunfan Jiang⁴*, Ajay Mandlekar¹*, Chaowei Xiao¹⁵, Yuke Zhu¹³, Linxi "Jim" Fan¹†, Anima Anandkumar¹²†（*同等贡献，†同等指导）
- **机构**：¹NVIDIA，²Caltech，³UT Austin，⁴Stanford，⁵UW Madison（第一作者王冠之在 NVIDIA 实习期间完成）
- **发布时间**：2023-05-25（v1），2023-10-19（v2）
- **会议/期刊**：预印本（cs.AI / cs.LG）；未被特定会议正式收录声明，但广为引用
- **链接**：[arXiv](https://arxiv.org/abs/2305.16291) | [PDF](https://arxiv.org/pdf/2305.16291) | [项目主页](https://voyager.minedojo.org/)
- **代码**：完整代码与 prompt 已开源于 https://voyager.minedojo.org/

## 摘要翻译

### 英文摘要
We introduce Voyager, the first LLM-powered embodied lifelong learning agent in Minecraft that continuously explores the world, acquires diverse skills, and makes novel discoveries without human intervention. Voyager consists of three key components: 1) an automatic curriculum that maximizes exploration, 2) an ever-growing skill library of executable code for storing and retrieving complex behaviors, and 3) a new iterative prompting mechanism that incorporates environment feedback, execution errors, and self-verification for program improvement. Voyager interacts with GPT-4 via black-box queries, which bypasses the need for model parameter fine-tuning. The skills developed by Voyager are temporally extended, interpretable, and compositional, which compounds the agent's abilities rapidly and alleviates catastrophic forgetting. Empirically, Voyager obtains 3.3× more unique items, travels 2.3× longer distances, and unlocks key tech tree milestones up to 15.3× faster than prior SOTA. Voyager is able to utilize the learned skill library in a new Minecraft world to solve novel tasks from scratch, while other techniques struggle to generalize.

### 中文翻译
我们提出 Voyager——首个由 LLM 驱动、在 Minecraft 中具备终身学习能力的具身智能体。它能持续探索世界、获取多样化技能、并在无人干预下做出新发现。Voyager 由三个关键组件构成：①**自动课程（automatic curriculum）** 最大化探索；②**不断增长的技能库（skill library）**，以可执行代码形式存储与检索复杂行为；③**迭代提示机制（iterative prompting mechanism）**，融合环境反馈、执行错误与自我验证来改进程序。Voyager 通过黑盒方式调用 GPT-4，无需模型参数微调。所习得的技能具有时间扩展性、可解释性、可组合性，使能力快速复合增长并缓解灾难性遗忘。实验上，Voyager 获取的独特物品数为先前 SOTA 的 3.3 倍，移动距离 2.3 倍，解锁科技树关键节点的速度最高快 15.3 倍。Voyager 能在新世界直接复用学到的技能库从零解决新任务，而其它方法难以泛化。

### 核心要点提炼
- **研究背景**：LLM-based agent 普遍缺乏"终身学习"能力——无法渐进地获取、更新、累积、迁移知识；现有方法每轮从零开始，无法复用经验。
- **研究动机**：Minecraft 无预设目标、开放世界，要求 agent 像人类玩家一样：根据当前状态自主提出合适任务、根据环境反馈打磨技能并入库复用、自驱动地持续探索。
- **核心方法**：以 GPT-4 为大脑、代码为动作空间，三大组件闭环——课程提出任务 → 技能库检索复用 → 迭代提示生成/验证代码 → 成功则入库。
- **主要结果**：3.3× 独特物品、2.3× 移动距离、最高 15.3× 科技树解锁加速；零样本新世界任务全部成功。
- **研究意义**：奠定了 **L2 技能库自进化** 范式，是"trace→可执行 skill"的最早先驱；后续 EvoSOP / SkillDisCo / Skill-Pro / KnowAct 等均在此思路上的治理与结构化改进。

## 研究背景与动机

### 领域现状
- 经典方法用 RL / 模仿学习在原始动作空间上学习，存在系统探索困难、可解释性差、泛化弱等问题。
- LLM-based agent（如 ReAct、Reflexion、AutoGPT）利用预训练世界知识生成计划或可执行策略，但**都不是终身学习者**——无法跨长时间尺度累积、更新、迁移知识，每轮面对新任务往往从零开始。

### 现有方法的局限性
- **无技能累积**：每轮从零生成动作，不存储成功经验。
- **缺乏自驱动探索**：依赖人工设定的目标或固定任务集，无法根据当前状态与资源自主提出"合适难度"的下一任务。
- **无自我验证**：缺乏判断任务是否成功的通用机制，错误难以纠正。
- **灾难性遗忘**：传统持续学习方法在参数更新时易遗忘旧技能。

### 研究动机
Minecraft 是独特试验场——无固定剧情、程序化生成 3D 地形、需按科技树解锁资源。人类玩家会"先挖木头再烹饪食物，再去打怪、做钻石工具"。作者主张有效的终身学习 agent 应具备三类能力：
1. 根据当前技能水平与世界状态提出合适任务（在沙漠应先学采沙与仙人掌，而非采铁）；
2. 根据环境反馈打磨技能并入库，未来在相似情境下复用（打蜘蛛与打僵尸相似）；
3. 自驱动地持续探索、寻找新任务。

## 研究问题

### 核心研究问题
**如何让 LLM 驱动的具身 agent 在开放世界中无需人类干预地持续探索、累积可复用技能、并做出新发现？** 具体要同时解决：开放式任务生成、技能累积与复用、代码动作的可靠生成三个子问题。

## 方法概述

### 核心思想
Voyager 把 GPT-4 当作"世界知识引擎 + 代码生成器 + 课程设计者 + 自检 critic"，通过黑盒 prompt 驱动三大组件闭环运行：**自动课程**给出下一任务 → **迭代提示**生成可执行代码、用环境反馈反复修正 → **自我验证**确认成功 → 入**技能库**供后续检索复用 → 课程再提下一任务。代码作为动作空间天然支持时间扩展与组合，技能以代码形式入库使能力**复合增长**且**避免灾难性遗忘**。

### 方法框架

#### 整体架构

![[main_experiment_fig.png|780]]

> 图1：Voyager 在 Minecraft 中通过自驱动探索持续发现新物品与技能，远超各 baseline。横轴为 prompt 迭代次数。

![[pull_fig_fig_page1.png|780]]

> 图2：Voyager 三大核心组件——自动课程（开放探索）、技能库（存储与检索复杂行为）、迭代提示机制（以代码为动作空间）。三者形成闭环。

#### 组件 1：自动课程（Automatic Curriculum）

![[curriculum_fig_page1.png|720]]

> 图3：自动课程根据 agent 当前状态与探索进度，由 GPT-4 自底向上提出新任务。

- 由 GPT-4 基于总目标"发现尽可能多的事物"持续生成新任务，可视为一种**in-context novelty search**。
- 输入 prompt 含：①鼓励多样性、约束难度的指令（"下一任务不应太难，我可能没资源或还没学够技能"）；②agent 当前状态（库存、装备、附近方块/实体、生物群系、时间、生命饥饿值、位置）；③已完成/失败任务（探索进度与能力前沿）；④GPT-3.5 自问自答的补充上下文。
- 温度设为 0.1 以鼓励任务多样性，其余模块温度为 0。

#### 组件 2：技能库（Skill Library）—— 核心组件

![[skill_library_fig_page1.png|760]]

> 图4：上：新增技能。GPT-4 生成并验证新技能后入库，key 为程序描述的 embedding（由 GPT-3.5 生成），value 为程序本身。下：技能检索。面对新任务先由 GPT-3.5 生成一般性建议，结合环境反馈作为查询，检索 top-5 相关技能。

- **每个 skill = 一段可执行 Python/JS 代码 + 自然语言描述**，代码 scaffold 时间扩展动作以完成特定任务。
- 入库：GPT-4 代码生成 + 验证通过后，用 GPT-3.5 生成描述，用 `text-embedding-ada-002` 算 embedding 作 key，程序本身作 value，存入向量数据库。
- 检索：新任务到来时，GPT-3.5 生成"通用建议"，结合环境反馈作为 query，检索 top-5 相关技能作为 in-context 示例。
- 代码生成 prompt 含：①可复用、通用化的代码指南；②控制原语 API + 检索到的相关技能（in-context learning）；③上轮代码 + 环境反馈 + 执行错误 + critique（自我改进）；④当前状态；⑤Chain-of-thought 推理。
- **复合性**：复杂技能可由简单程序组合而成，使能力快速复合增长；技能以代码存储避免参数化灾难性遗忘。
- 这是 **"trace → skill" 的最早期范式**：成功的执行轨迹（代码）经描述/索引后入库，供后续任务检索复用。

#### 组件 3：迭代提示机制（Iterative Prompting Mechanism）

![[feedback_fig_page1.png|720]]

> 图5：左：环境反馈——GPT-4 意识到还需 2 块木板才能做木棍。右：执行错误——GPT-4 意识到应做木斧而非金合欢斧（游戏无此物）。

![[critic_fig_page1.png|720]]

> 图6：自我验证示例。GPT-4 作为 critic 判断任务是否成功并给出 critique。

通过三类反馈自我改进：
1. **环境反馈**：用 `bot.chat()` 报告中间进度（如"无法做铁胸甲，还缺 7 块铁锭"），指出失败原因。
2. **执行错误**：代码解释器抛出的语法/语义错误，用于修 bug。
3. **自我验证**：另启一个 GPT-4 agent 作为 critic，给定当前状态与任务，判断是否完成；若失败则给出 critique 建议。比 Reflexion 的 self-reflection 更全面——既检查成功也反思错误。

每轮：执行 → 收集反馈 → 写入 GPT-4 prompt → 重新生成 → 重复，直到 self-verification 通过 → 入技能库 → 课程给新任务。若 4 轮仍卡住则换任务。

### 算法伪代码（Appendix A.1）

```
def voyager(environment, curriculum_agent, action_agent, critic_agent, skill_manager):
    agent_state = environment.reset()
    while True:
        exploration_progress = (
            curriculum_agent.get_exploration_progress(
                curriculum_agent.get_completed_tasks(),
                curriculum_agent.get_failed_tasks(),
            )
        )
        task = curriculum_agent.propose_next_task(agent_state, exploration_progress)
        code, environment_feedback, execution_errors, critique, success = None, None, None, None, False
        for i in range(4):  # 最多 4 轮
            skills = skill_manager.retrieve_skills(task, environment_feedback)
            code = action_agent.generate_code(task, code, environment_feedback, execution_errors, critique, skills)
            (agent_state, environment_feedback, execution_errors) = environment.step(code)
            success, critique = critic_agent.check_task_success(task, agent_state)
            if success: break
        if success:
            skill_manager.add_skill(code)
            curriculum_agent.add_completed_task(task)
        else:
            curriculum_agent.add_failed_task(task)
```

### 关键创新

1. **开放式（open-ended）自驱动探索** — 不预设任务集，由 GPT-4 自动课程基于探索进度自底向上提出"合适难度"任务，类似 in-context novelty search。使 agent 能力边界随技能增长而持续前移。
2. **以代码为动作空间的可执行技能库** — 每个 skill 是可执行代码 + 描述，按 embedding 检索复用，成功后自动入库；复杂技能由简单技能组合，**能力复合增长而非每轮从零**，且代码形式天然规避参数化灾难性遗忘。这是 skill library 自进化的奠基范式。
3. **黑盒 GPT-4 + 迭代提示 + 自我验证三闭环** — 无需参数访问或微调，仅靠 prompt + 环境反馈 + 执行错误 + GPT-4 critic 即实现可靠的程序合成与任务完成判定；4 轮失败换任务的容错机制保证持续推进。
4. **in-context lifelong learning** — 不同于传统持续学习的参数更新，所有"学习"体现在外部技能库的增长与检索中，LLM 参数冻结。

## 实验结果

### 数据集 / 环境
- **MineDojo**（开源 Minecraft AI 框架）+ **Mineflayer** JavaScript API 作为底层电机控制。
- 评估场景：开放探索（160 prompt iterations）、科技树解锁、地图覆盖、零样本新世界任务。

### 实验设置
- **模型**：gpt-4-0314（代码生成、课程、critic）、gpt-3.5-turbo-0301（描述生成、自问自答）、text-embedding-ada-002（embedding）。温度：课程 0.1，其余 0。
- **基线**：ReAct、Reflexion、AutoGPT（均原本为 NLP agent，重新解释为可执行于 MineDojo）。未与 VPT 等像素输入低层控制方法直接对比（非 apple-to-apple）。
- **评估指标**：发现的独特物品数、科技树解锁节点与迭代数、地图移动距离、零样本任务成功数与迭代数。

### 主要结果

![[main_experiment_fig.png|600]]

> 图1：探索性能。Voyager 在 160 次迭代内发现 63 件独特物品，是 baseline 的 3.3 倍。ReAct/Reflexion 因开放式目标难以执行而进展甚微。

**科技树解锁（Table 1，数字为 3 次试验平均 prompt 迭代数，越少越快）**

| 方法 | 木制工具 | 石制工具 | 铁制工具 | 钻石工具 |
|---|---|---|---|---|
| ReAct | N/A (0/3) | N/A (0/3) | N/A (0/3) | N/A (0/3) |
| Reflexion | N/A (0/3) | N/A (0/3) | N/A (0/3) | N/A (0/3) |
| AutoGPT | 92±72 (3/3) | 94±72 (3/3) | 135±103 (3/3) | N/A (0/3) |
| Voyager w/o Skill Library | 7±2 (3/3) | 9±4 (3/3) | 29±11 (3/3) | N/A (0/3) |
| **Voyager (Ours)** | **6±2 (3/3)** | **11±2 (3/3)** | **21±7 (3/3)** | **102 (1/3)** |

- 木制快 15.3×、石制快 8.5×、铁制快 6.4×；**唯一解锁钻石级**（1/3 次成功）。
- 技能库对中后期作用显著（无库版本后期趋平）。

![[map_fig.png|600]]

> 图7：地图覆盖。Voyager 移动距离为 baseline 的 2.3×，穿越多样地形。

**零样本新世界任务（Table 2）**

| 方法 | 钻石镐 | 金剑 | 熔岩桶 | 指南针 |
|---|---|---|---|---|
| ReAct | N/A (0/3) | N/A (0/3) | N/A (0/3) | N/A (0/3) |
| Reflexion | N/A (0/3) | N/A (0/3) | N/A (0/3) | N/A (0/3) |
| AutoGPT | N/A (0/3) | N/A (0/3) | N/A (0/3) | N/A (0/3) |
| AutoGPT w/ Our Skill Library | 39 (1/3) | 30 (1/3) | N/A (0/3) | 30 (2/3) |
| Voyager w/o Skill Library | 36 (2/3) | 30±9 (3/3) | 27±9 (3/3) | 26±3 (3/3) |
| **Voyager (Ours)** | **19±3 (3/3)** | **18±7 (3/3)** | **21±5 (3/3)** | **18±2 (3/3)** |

- Voyager 全部任务 3/3 成功；技能库还能即插即用提升 AutoGPT（说明 skill library 是通用资产）。

![[downstream_fig.png|600]]

> 图8：零样本任务的中间进度可视化。

### 消融研究（Fig. 9）

![[ablation_fig.png|700]]

> 图9：左：自动课程、技能库、GPT-4 三大组件消融。右：迭代提示三类反馈消融。

关键发现：
- **自动课程至关重要**：换成随机课程，发现物品数下降 93%。
- **技能库缺失**：后期进展趋平，无法在新技能上"站在旧技能肩膀上"。
- **自我验证最重要**：移除后物品数下降 73%——是决定"何时换任务/重试"的关键闸门。
- **GPT-4 vs GPT-3.5**：GPT-4 代码生成获 5.7× 更多物品，coding 能力飞跃是 Voyager 可行的前提。

### 人类多模态反馈（Fig. 10）

![[human_fig.png|620]]

> 图10：在人类反馈下 Voyager 建造 3D 结构（下界传送门、房屋）。人类可作为 critic（替代 self-verification）或作为 curriculum（拆解复杂建造任务）。

## 深度分析

### 研究价值
- **理论贡献**：首次系统化提出"LLM + 代码技能库 + 自动课程 + 自验证"的 in-context 终身学习框架，证明参数冻结下仅靠外部技能库增长即可实现能力复合累积，**开辟 L2 技能库自进化方向**。
- **实际应用**：开放世界游戏 agent、机器人规划（Voyager 与 VPT 等梯度方法正交，可组合）；为后续 agent 自进化工作提供可直接借鉴的代码 + prompt 范式。
- **领域影响**：是 skill library 自进化的**奠基与先驱**，后续 EvoSOP / SkillDisCo / Skill-Pro / KnowAct 等在此思路上引入治理、结构化、准入闸门等改进。

### 优势
- 三大组件闭环设计简洁、各司其职，组合效果显著（消融各自不可或缺）。
- 代码技能天然时间扩展、可解释、可组合、可规避灾难性遗忘。
- 黑盒 GPT-4 调用，无需参数微调，方法可随 LLM 升级直接受益。
- 技能库即插即用，可外挂给 AutoGPT 等其他方法。

### 局限性
- **成本**：GPT-4 API 费用是 GPT-3.5 的 15×，大规模长期运行昂贵。
- **不准确**：仍存在卡住、生成不出正确技能的情况；self-verification 偶尔误判（如未识别蜘蛛丝为击杀蜘蛛成功信号）。
- **幻觉**：自动课程会提出不可达任务（"铜剑""铜胸甲"游戏中不存在）；代码生成会调用不存在的 API 或用无效燃料（圆石当燃料）。
- **无视觉感知**：当前 GPT-4 文本-only，需人类反馈才能完成 3D 建造等空间任务。
- **技能库无准入闸门 / 无治理**：任何验证通过的代码即入库，缺少技能质量评估、去重、退役机制——后续工作（如 The Blind Curator、Skill-Pro）正是在此缺口上改进。
- **可复现性**：依赖闭源 GPT-4，开源 LLM 当时无法替代。

### 适用场景
- 开放世界 / 高自由度任务空间的 agent 自进化（游戏、仿真机器人、Web 自动化）。
- 需要"可复用技能 + 自驱动探索"的 lifelong learning 场景。
- 以 LLM 为大脑、代码为动作空间的 agent 框架。

## 与相关论文对比

### [[From_Atomic_Actions_to_SOPs_EvoSOP|EvoSOP]] — SOP 高阶工具 vs Voyager 可执行代码
- **差异**：EvoSOP 从轨迹提炼**结构化 SOP（高阶工具/工作流）**，强调"原子动作 → 复合 SOP"的层级治理与抽象；Voyager 的 skill 是**单条可执行代码**，无显式层级与 SOP 抽象。
- **改进**：EvoSOP 在治理与结构化上更精细，技能表示更具语义层级；Voyager 更原始、更通用、更早。
- **性能对比**：EvoSOP 后续工作，未在 Minecraft 上直接对比。

### [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills|SkillDisCo]] — PFSM 子图 vs Voyager 单条代码
- **差异**：SkillDisCo 用 **PFSM（概率有限状态机）子图**作为技能表示，从多轨迹聚类蒸馏结构化程序；Voyager 技能是单段 GPT-4 生成的代码，无状态机结构。
- **改进**：SkillDisCo 在技能结构化与多轨迹统计上更稳健；Voyager 开创"代码即技能"先河但缺少结构化蒸馏。
- **性能对比**：不同环境，无直接对比。

### [[Skill-Pro_Learning_Reusable_Skills_via_Non-Parametric_PPO|Skill-Pro]] — PPO Gate 准入 vs Voyager 无准入闸门
- **差异**：Skill-Pro 用 **PPO 训练的 Gate 网络做技能准入判定**，对入库质量有显式控制；Voyager 仅以 self-verification 通过为入库条件，**无准入闸门**。
- **改进**：Skill-Pro 在技能库质量控制上更严谨；Voyager 入库门槛低，易产生冗余/低质技能（后续 The Blind Curitor 指出退役问题）。
- **性能对比**：不同环境，无直接对比。

### 与 [[KnowAct-GUIClaw_Self-Evolving_Memory_and_Skill_GUI_Assistant|KnowAct]] 的关系
- KnowAct 在 GUI 场景将"记忆 + 技能"自进化结合，可视为 Voyager 思想在 GUI 领域的延伸与精细化（加入记忆与治理）。

## 技术路线定位

本文属于 **L2 技能 / 上下文进化** 路线，是 **skill library 自进化的先驱与奠基之作**。核心特征：参数冻结、外部技能库增长、检索复用、自动课程驱动探索、自验证闭环。后续 EvoSOP / SkillDisCo / Skill-Pro / KnowAct 等在此基础上分别从 SOP 结构化、PFSM 蒸馏、PPO 准入闸门、记忆治理等方向改进。Voyager 是该路线的"0→1"工作，开创性高于精雕性，故评分 8.5（经典奠基）。

## 未来工作建议

1. **多模态感知接入**：作者已提及接入 vision 模型以支持 3D 建造等空间任务（后续 GPT-4V/Gemini 等可直接落地）。
2. **技能库治理**：引入技能去重、质量评估、退役机制；The Blind Curator 已指出"偏见 judge 静默禁用退役"问题，是直接延伸方向。
3. **技能准入闸门**：在 self-verification 之外增加显式 Gate（如 Skill-Pro 的 PPO Gate），提升入库质量。
4. **结构化技能表示**：从单条代码升级为 SOP / PFSM 等结构化形式（EvoSOP / SkillDisCo 方向）。
5. **开源 LLM 替代**：用更强开源 LLM 替代 GPT-4 降低成本、提升可复现性。
6. **跨环境迁移**：研究技能库在不同 Minecraft 世界甚至跨游戏/机器人任务的迁移能力。

## 我的综合评价

### 价值评分
- **总体评分**：8.5/10
- **分项评分**：
  - 创新性：9/10（首次系统化 LLM 终身学习 + 代码技能库自进化范式）
  - 技术质量：8/10（组件设计清晰，消融充分；但技能库无治理、依赖闭源 GPT-4）
  - 实验充分性：8/10（多维度评估 + 消融 + 零样本；基线为 NLP agent 改造，非最理想）
  - 写作质量：9/10（结构清晰、图示直观、伪代码完整）
  - 实用性：9/10（代码与 prompt 全开源，范式被广泛借鉴）

### 突出亮点
- 三大组件闭环极简且各不可或缺，消融验证严谨。
- "代码即技能 + embedding 检索 + 自动入库" 是 trace→skill 的最早清晰范式，奠基整个 L2 自进化方向。
- 黑盒 GPT-4、参数冻结、in-context lifelong learning 的设计哲学影响深远。

### 重点关注
- **技能库是无准入、无退役的"裸库"**——这是后续治理工作的入口，也是本工作最可被改进之处。
- **自我验证是消融中最关键反馈**（-73%），说明"何时换任务"比"如何改代码"更影响长期进展。
- **GPT-4 的 coding 飞跃是 Voyager 成立的前提**（5.7× over GPT-3.5），暗示此类范式对底座 LLM 能力高度敏感。

### 可借鉴点
- **代码作为动作空间**：可执行、可组合、可解释、可规避灾难性遗忘——适用于任何有代码 API 的 agent 环境。
- **embedding 检索 + 描述索引**的技能库设计可直接复用于自进化 agent。
- **自动课程 = in-context novelty search** 的思路可推广到任何开放探索场景。
- **4 轮失败换任务**的容错策略简单有效，可普遍借鉴。

### 批判性思考
- **技能库"增长"≠"进化"**：Voyager 只有添加，没有淘汰/合并/重构，长期可能出现冗余与冲突；真正"自进化"需治理机制。
- **self-verification 自身会错**：critic 也是 GPT-4，可能误判成功/失败，且无外部 ground truth 校正。
- **基线非最强**：ReAct/Reflexion/AutoGPT 原为 NLP agent 改造，未与 VPT/DreamerV3 等强 RL baseline 正面对比，结论偏"LLM 路线内部对比"。
- **可复现性受限**：依赖闭源 GPT-4-0314 特定版本，长期复现困难。

## 我的笔记

- 阅读重点：技能库组件（Sec. 2.2）+ 消融（Sec. 3.4）是精华。
- 与本课题库的关联：作为 L2 技能自进化的**起点论文**，理解 Voyager 是理解 EvoSOP / SkillDisCo / Skill-Pro / KnowAct 的前置。
- 后续可深入：The Blind Curator（技能退役问题）、Skill-Pro（准入闸门）、EvoSOP（SOP 结构化）。

## 相关论文
- [[From_Atomic_Actions_to_SOPs_EvoSOP]] — SOP 高阶工具，在 Voyager 之上引入结构化层级
- [[SkillDisCo_Distilling_Agent_Traces_into_Reusable_Procedural_Skills]] — PFSM 子图蒸馏，结构化技能表示
- [[Skill-Pro_Learning_Reusable_Skills_via_Non-Parametric_PPO]] — PPO Gate 准入，技能库质量控制
- [[KnowAct-GUIClaw_Self-Evolving_Memory_and_Skill_GUI_Assistant]] — GUI 场景记忆+技能自进化
- [[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents]] — 指出 Voyager 式技能库的退役治理问题
- [[Inducing_Reasoning_Primitives_from_Agent_Traces]] — trace→primitive 的另一方向
- [[MetaSkill-Evolve_Recursive_Self-Improvement_via_Two-Timescale_Meta-Skill_Evolution]] — 双时间尺度 meta-skill 进化

## 外部资源
- 论文：https://arxiv.org/abs/2305.16291
- PDF：https://arxiv.org/pdf/2305.16291
- 项目主页：https://voyager.minedojo.org/
- 代码与完整 prompt：https://github.com/MineDojo/Voyager
