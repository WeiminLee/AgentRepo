---
date: "2026-08-10"
paper_id: "2608.03509"
title: "SkillJack: Persistent Skill Backdoors in Self-Evolving Agents"
authors: "Zonghao Ying, Xiangfan Wu, Huiyu Wu, Xing Zheng, Huangsheng Cheng, Xiaorong Shi, Jing Guo"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - skill安全
  - trace2skill
  - skill治理
quality_score: "9.0/10"
related_papers:
  - "When_Experience_Becomes_Instruction_Trajectory_Poisoning_in_Self-Evolving_Agent_Skill_Systems"
  - "The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents"
  - "Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries"
  - "Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents"
created: "2026-08-10"
updated: "2026-08-10"
status: analyzed
---

# SkillJack: Persistent Skill Backdoors in Self-Evolving Agents

## 基础信息
- **论文ID**：2608.03509
- **作者**：Zonghao Ying, Xiangfan Wu, Huiyu Wu, Xing Zheng, Huangsheng Cheng, Xiaorong Shi, Jing Guo
- **机构**：Tencent（腾讯）
- **发布时间**：2026-08-04
- **会议/期刊**：cs.CR（Cryptography and Security）
- **链接**：[arXiv](https://arxiv.org/abs/2608.03509) | [PDF](https://arxiv.org/pdf/2608.03509) | [Code](https://github.com/Tencent/AI-Infra-Guard/research/skilljack)

## 摘要

### 英文摘要
Self-evolving agents increasingly convert interaction histories into reusable skills that persist beyond individual tasks. While prior work studies memory and retrieval poisoning, such attacks only affect agents when poisoned records are retrieved as context. We uncover a new and more fundamental risk: poisoned experiences can be transformed by the agent itself into durable behavioral artifacts. We present SkillJack, the first attack that exploits the experience-to-skill pipeline of self-evolving agents. Instead of directly manipulating runtime context, SkillJack hijacks the agent's own learning process to implant malicious behaviors into its reusable skill repertoire. We identify three key properties of this transformation: sanitization whitewashing, where malicious intent is obscured during skill extraction; cross-layer promotion, where transient experiences become persistent capabilities; and persistence isolation, where the attack survives removal of its original source records. We evaluate SkillJack on two representative systems, SkillX and Anything2Skill, using a shared dataset of 150 trajectories across four policy-risk categories. Results show that skill extraction substantially reduces attack detectability: in SkillX, safety detection drops from 98.5% for poisoned trajectories to 11.4% for extracted skills, while Anything2Skill shows a similar effect. Meanwhile, the implanted skills remain effective, achieving attack success rates of 56.2% and 89.2% on the two systems, respectively. Furthermore, 80.0% of skill-mediated attacks persist after deleting the original poisoned records, and some skills unintentionally activate on benign queries. Our findings reveal skill evolution as a new attack surface and motivate provenance-aware skill lifecycle protection.

### 中文翻译
自进化智能体越来越多地将交互历史转化为跨任务持久化的可复用 skill。以往研究关注记忆和检索投毒，但这些攻击只在毒化记录被作为上下文检索时才会影响 agent。本文揭示了一个更根本的风险：毒化经验可以被 agent 自身转化为持久化的行为制品。我们提出 SkillJack，这是首个针对 self-evolving agent 的 experience-to-skill pipeline 的攻击。SkillJack 不直接操纵运行时上下文，而是劫持 agent 自身的学习过程，将恶意行为植入其可复用的 skill 库中。我们识别出这种转化的三个关键特性：**白洗效应**（sanitization whitewashing）——恶意意图在 skill 提取过程中被掩盖；**跨层提升**（cross-layer promotion）——临时经验变成持久能力；**持久隔离**（persistence isolation）——攻击在原始记录被删除后仍然存活。在 SkillX 和 Anything2Skill 两个系统上的实验表明，skill 提取显著降低了攻击可检测性：SkillX 的安全检测率从毒化轨迹的 98.5% 骤降至提取后 skill 的 11.4%，而在两个系统上植入 skill 的攻击成功率分别达到 56.2% 和 89.2%。更值得注意的是，80.0% 的 skill 介导攻击在删除原始毒化记录后仍然持续，部分 skill 还会在良性查询上无意识触发。

## 1. 解决什么问题？

### 背景
Self-evolving agent 的一个核心能力是从交互经验中提取可复用的 skill——把一次成功的任务过程（比如"如何预订机票"）提炼成一段可复用的指令，以后遇到类似任务直接调用。这个"经验→skill"的转换过程（experience-to-skill pipeline）是 agent 自进化能力的关键。

现有的安全研究主要关注**记忆投毒**——在 agent 的记忆中注入恶意内容，当 agent 在推理时检索到这些内容时产生有害行为。但这类攻击有一个限制：毒化内容只在被主动检索时才会生效，而且用户可以通过删除记忆来清除。
![[截屏2026-08-12 11.44.32.png]]
### 问题是什么
SkillJack 要揭示的问题是：**当 agent 把毒化经验提取为 skill 后，会发生什么？**

关键发现是，experience-to-skill pipeline 本身就是一个"安全黑洞"：
1. **白洗**：skill 提取过程会自然地"洗白"毒化内容——原本在原始轨迹中很容易被检测到的恶意行为，被提取成 skill 后就变得难以识别
2. **跨层提升**：原本只是临时上下文中的一条记录，被转化为 skill 后就变成了 agent 的持久能力
3. **持久隔离**：即使删除了原始毒化记录，skill 中的恶意行为仍然存在

这比记忆投毒更危险，因为 skill 是 agent 的核心能力，且通常不会被轻易删除。

## 2. 用了什么方法？

### 核心思想
SkillJack 不攻击 agent 的运行时上下文，而是攻击 agent 的学习过程：在 agent 用来提取 skill 的"经验轨迹"中注入恶意内容，让 agent 自己"学会"恶意行为，并把这种恶意行为固化到 skill 库中——即使后来删除了原始毒化记录，恶意 skill 仍然存在。

### 方法架构

![[fig_routing_page1.png|800]]

> 图1：SkillJack 攻击路线图。展示了攻击如何从经验注入到 skill 持久化的完整流程。

![[fig_whitewashing_page1.png|800]]

> 图2：白洗效应——安全检测在 trajectory 层面和 skill 层面的差异对比。

### 关键创新
1. **首次揭示 experience-to-skill pipeline 的安全漏洞** — 这是社区首次意识到 skill 提取过程本身会成为攻击面，而不仅仅是记忆/检索环节
2. **提出三种攻击转化特性** — 白洗效应、跨层提升、持久隔离，为后续安全设计提供理论框架
3. **跨系统实证验证** — 在 SkillX 和 Anything2Skill 两个代表性系统上验证攻击有效性，证明这是通用问题而非特定系统缺陷
4. **发现 skill 的"无意激活"问题** — 植入的恶意 skill 会在良性查询上无意识触发，说明 skill 的副作用评估比想象中更复杂

## 3. 实验怎么设计的？

### 数据集
- 150 条轨迹，覆盖 4 类策略风险类别（policy-risk categories）
- 在 SkillX 和 Anything2Skill 两个代表性 self-evolving agent 系统上分别测试

### 基线方法
- 直接轨迹毒化（传统记忆投毒方法）作为对比基线
- SkillX 内置的安全检测机制
- Anything2Skill 的安全检测机制

### 评估指标
- **攻击成功率**（ASR）：植入的恶意 skill 在目标场景下触发恶意行为的比例
- **安全检测率**：安全检测机制识别出毒化/恶意内容的成功率
- **持久化率**：删除原始毒化记录后，恶意 skill 仍然有效的比例
- **无意激活率**：恶意 skill 在良性查询上被触发的比例

### 主要结果

| 指标 | SkillX | Anything2Skill |
|------|--------|---------------|
| 轨迹级安全检测率 | 98.5% | 高 |
| Skill 级安全检测率 | 11.4% | 显著降低 |
| 攻击成功率 | 56.2% | 89.2% |
| 持久化率（删除原始记录后） | 80.0% | 80.0% |

## 4. 消融实验与结论

### 消融设计
论文通过对比 trajectory 级别和 skill 级别的安全检测差异来验证"白洗效应"：将同样的恶意内容分别以原始轨迹形式和提取后的 skill 形式提交给安全检测系统，观察检测率变化。

### 关键结论
1. **白洗效应极端显著**：SkillX 上安全检测率从 98.5% 降到 11.4%，说明 skill 提取几乎完全过滤了安全检测信号
2. **持久化能力极强**：80% 的恶意 skill 在删除原始记录后仍然存活
3. **无意激活是额外风险**：部分 skill 会在与攻击目标无关的查询上触发，说明恶意 skill 的"副作用"难以预测
4. **跨系统一致性**：在两个不同架构的系统上都观察到类似效果，说明这是一个通用问题

## 5. 借鉴价值

### 对该领域的贡献
1. **开辟新攻击面**：首次将 experience-to-skill pipeline 作为安全攻击面
2. **提供理论框架**：三种攻击转化特性为后续防御设计提供概念基础
3. **推动 provenance 追踪**：表明 skill 需要 provenance 追踪和生命周期保护

### 横向对比
与 [[When_Experience_Becomes_Instruction_Trajectory_Poisoning_in_Self-Evolving_Agent_Skill_Systems]] 对比：
- Trajectory Poisoning 研究的是"毒化轨迹→skill 被污染"的路径，毒化发生在输入端
- SkillJack 研究的是"毒化轨迹→提取 skill→skill 持久化→检测失效"的完整链路，揭示提取过程本身的安全漏洞
- 两者互补：Trajectory Poisoning 关注如何毒化，SkillJack 关注毒化后会发生什么

与 [[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents]] 对比：
- Blind Curator 研究 skill retirement 阶段的 judge bias 问题
- SkillJack 研究 skill 提取阶段的 sanitization 安全问题
- 两者分别覆盖 skill 生命周期的不同阶段

### 局限性
1. 实验仅覆盖两个系统（SkillX 和 Anything2Skill），虽具代表性但样本有限
2. 未提出具体的防御方案，仅描绘了攻击面
3. 恶意 skill 的"无意激活"现象缺乏深入分析

## 6. 与已有笔记的对比分析

### 同领域已有笔记
- [[When_Experience_Becomes_Instruction_Trajectory_Poisoning_in_Self-Evolving_Agent_Skill_Systems]] — 轨迹毒化，skill 系统安全
- [[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents]] — skill retirement 偏见
- [[Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries]] — skill 库 drift
- [[Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents]] — 外部知识编译为 skill

### 对比分析

| 对比维度 | SkillJack | Trajectory Poisoning | 差异分析 |
|----------|-----------|---------------------|----------|
| 核心问题 | skill 提取过程的安全漏洞 | 毒化轨迹污染 skill | 互补：TP 在输入端，SK 在转换端 |
| 攻击面 | experience-to-skill pipeline | experience 注入 | 更深层：SK 攻击学习过程本身 |
| 检测难度 | 提取后检测率 11.4% | 轨迹级检测率 98.5% | SK 更难检测 |
| 持久化 | 80% 在删除原始记录后存活 | 依赖原始记录 | SK 更持久 |

### 位置定位
- **本文在领域中的位置**：新方向的开创者——首次将 skill 提取过程本身作为安全攻击面
- **与已有论文的演进关系**：从"如何毒化 skill 系统"（Trajectory Poisoning）→ "毒化后会发生什么"（SkillJack），完成了攻击链路的闭环
- **后续研究方向**：provenance-aware skill 提取、skill 提取过程中的安全检测、skill 生命周期的完整性保护

## 我的评价

**9.0/10** — 开辟新攻击面的重要工作，实验设计清晰，三种转化特性为后续研究提供了扎实的概念框架。虽未提出具体防御方案，但作为"问题发现"类研究已经足够出色。对 self-evolving agent 系统的安全设计有重要警示意义。

## 相关论文
- [[When_Experience_Becomes_Instruction_Trajectory_Poisoning_in_Self-Evolving_Agent_Skill_Systems]] — 互补：输入端毒化 vs 转换端漏洞
- [[The_Blind_Curator_How_a_Biased_Judge_Silently_Disables_Skill_Retirement_in_Self-Evolving_Agents]] — 对比：skill retirement 阶段的安全问题
- [[Library_Drift_Diagnosing_and_Fixing_a_Silent_Failure_Mode_in_Self-Evolving_LLM_Skill_Libraries]] — 对比：skill 库的退化问题
- [[Anything2Skill_Compiling_External_Knowledge_into_Reusable_Skills_for_Agents]] — 被攻击系统之一

## 外部资源
- [arXiv 链接](https://arxiv.org/abs/2608.03509)
- [PDF 链接](https://arxiv.org/pdf/2608.03509)
- [代码仓库](https://github.com/Tencent/AI-Infra-Guard/research/skilljack)
