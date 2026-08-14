---
date: "2026-07-29"
paper_id: "2607.07436"
title: "The Blind Curator: How a Biased Judge Silently Disables Skill Retirement in Self-Evolving Agents"
authors: "Xing Zhang, Yanwei Cui, Guanghui Wang, Ziyuan Li, Wei Qiu, Bing Zhu, Peiyang He"
domain: "自进化智能体"
tags:
  - 论文笔记
  - 自进化智能体
  - Skill-Retirement
  - LLM-as-Judge
  - False-Pass-Bias
  - Library-Drift
  - Ratchet
  - Behavioral-Safety
related_papers: []
quality_score: "8.4/10"
created: "2026-07-29"
updated: "2026-07-29"
status: analyzed
---

# The Blind Curator: How a Biased Judge Silently Disables Skill Retirement in Self-Evolving Agents

## 核心信息
- **论文ID**：arXiv:2607.07436
- **作者**：Xing Zhang, Yanwei Cui, Guanghui Wang, Ziyuan Li, Wei Qiu, Bing Zhu, Peiyang He
- **机构**：AWS Generative AI Innovation Center；HSBC Holdings Plc. / HSBC Technology Center (China)
- **发布时间**：2026-07-08
- **会议/期刊**：预印本
- **链接**：[arXiv](https://arxiv.org/abs/2607.07436) | [PDF](https://arxiv.org/pdf/2607.07436) | [HTML](https://arxiv.org/html/2607.07436v1)

## 摘要翻译

### 英文摘要
A self-evolving agent retires its bad skills by watching them fail, so what happens when the judge cannot see the failures? Skill retirement is the structural constraint that keeps a growing library from drifting below the no-skill baseline, but its guarantee assumes an unbiased reward, which is false for the LLM judges that reference-free tasks force upon us. We show that a biased judge does not merely add noise; it silently switches off the curator. … Symmetric noise leaves retirement intact, but false-pass bias (failures slipping through as passes) disables contribution-based retirement past a sharp threshold that no amount of data can cross. … A cheap defect-injection audit then tells an operator, before deployment, which side of the threshold their judge occupies.

### 中文翻译
自进化 agent 通过观察坏技能失败来淘汰它们——那么当裁判看不见失败时会怎样？技能退休（skill retirement）是防止不断增长的技能库漂移到 no-skill 基线之下的结构性约束，但其保证依赖一个隐含假设：奖励信号是诚实的（每技能贡献估计无偏）。这对有单元测试/精确匹配评分器的任务成立，但对 agent 日益面对的无参考答案任务（研究综述、长文报告、分析）不成立——唯一可扩展的评分器是 LLM judge，其误差并非白噪声而是**系统偏置**：倾向放行某些失败类（自信误引、流畅但翻转的结论），即误差**不对称**——失败被报为通过（false-pass）。后果是**盲眼策展人**：本该淘汰坏技能的组件看不见它赖以淘汰的证据。作者用 corrupted-reward 分析 + 在确定性奖励上注入腐败以隔离因果通道，在无参考报告写作测试床 + 代码生成交叉验证上做行为研究：对称噪声不破坏退休，但 false-pass 偏置越过尖锐阈值后**永久**关闭基于贡献的退休，再多数据也无法挽回；机制失效是**普遍**的（跨域跨失败率，仅近零 false-pass 的 verifier 式评分器幸免），但下游**结果**是**制度相关**的——只在腐败同时饿死技能合成处退化，否则保持平稳，故盲眼策展人是**静默**的，不浮现于任何聚合指标。贡献是行为安全结果而非性能结果。最后给出一套廉价 defect-injection 审计，让运营者在部署前判定其 judge 落在阈值的哪一侧。

### 核心要点提炼
- **研究背景**：技能库只增不减导致 library drift；Ratchet 用"退休+上限"给非发散保证，但假设奖励无偏——这在 LLM judge 下不成立。
- **研究动机**：LLM judge 的误差不对称（false-pass），会从源头切断失败驱动循环的唯一输入（失败），同时饿死合成、使策展人失明。
- **核心方法**：corrupted-reward 通道建模 + 阈值理论（Prop. 1′）+ defect-injection 离线审计 + 部署 go/no-go playbook。
- **主要结果**：false-pass 偏置越过 $(1-\tau)/2$ 阈值后真退休归零（跨 4 子集 2 域普遍）；严格 judge 近零 false-pass 故安全但易饿死合成；危害呈倒 U 型，峰值在半盲而非全盲。
- **研究意义**：把"奖励不可靠"的后果从噪声层面提升到**机制失效**层面，给出部署前可测的安全判据。

## 研究背景与动机

### 领域现状
- 冻结 LLM agent 靠累积**文本**制品（技能/蒸馏经验/手册/反思/工作流记忆）自进化，不更新权重。
- 第二波强化技能创建本身（轨迹归纳蒸馏、create-and-evolve、RL 耦合技能增长）。
- 共同弱点：技能库只增不减 → **library drift**；几乎所有工作假设驱动累积的结果信号**正确**。

### 现有方法的局限性
- Ratchet 是已知唯一带**非发散保证**的自进化技能方案：Critic 标失败、Synthesizer 把重复失败模式变技能、Router 每任务至多取一技能、Curator 在足够试验后退役贡献低于阈值的技能，并有硬上限。但该保证依赖"贡献估计无偏"。
- Ratchet 仅在干净 verifier（MBPP+ 单元测试、SWE-bench Docker）上验证；无 verifier 域其保证从未被测试。
- LLM judge 系统偏置（位置/冗长/自我增强、顺序依赖翻转判决、运行间不一致），误差**不对称**。

### 研究动机
当奖励是 fallible judge，治理所依赖的"诚实信号"假设崩塌。作者把这种不对称作为研究对象：**对称噪声** vs **false-pass 偏置**两个可分离旋钮，agent 对二者反应相反——容忍噪声，但在 false-pass 上撞"悬崖"。

## 研究问题

1. 失败驱动技能演化的治理（退休）何时在不可靠奖励下静默失效？
2. 机制失效与下游结果危害分别何时发生？
3. 能否在部署前廉价判定 judge 的危险性？

## 方法概述

### 核心思想
把 judge 建模为真结果 $y\in\{0,1\}$ 上的二元通道：$\Pr[\tilde y=1\mid y=0]=\rho_{F\to P}$（隐藏失败）、$\Pr[\tilde y=0\mid y=1]=\rho_{P\to F}$（幻影失败）。Curator 在观察到 pass rate 降到 $\pi_\tau:=(1-\tau)/2$ 时退役技能。推导两种腐败的相反作用，并用 defect-injection 审计离线测 $\rho_{F\to P}$。

### 方法框架

#### 测试床：无参考报告写作
- 任务：从冻结 evidence slice（cards/metric/cross-ref）组合一个报告段，仅引用 slice cards、标注每个数字、满足结构契约。
- 155 slices 来自 5 个完整深度研究生成；冻结使试验廉价（一次 LLM 调用）且 i.i.d. 可重放。
- 奖励：5 个 QC 检查（orphan citation/unregistered metric/bare number/broken xref/missing TL;DR）的确定性 grader，PASS=零违规。reference-free 但客观 → 当作 ground truth $y$，在其上叠加 corrupted channel。
- 失败子集：155×3 探测取 71 个至少一次失败（43 train / 28 eval）。

![[fig_blind_curator_v2_page1.png|800]]

> 图1：盲眼策展人失效模式。同一失败驱动循环（solve→judge→retire）在诚实奖励（左）与 false-pass judge（右）下：false pass 打断 Judge→Curator 证据链，退休静默停止而聚合结果看似正常。缺口在尖锐阈值处打开。

#### 通道代数与阈值（Prop. 1′）
技能 $s$ 真实 pass rate $\bar p(s)$，经通道后观察 pass rate 集中于 $\kappa\bar p(s)+\rho_{F\to P}$，$\kappa:=1-\rho_{F\to P}-\rho_{P\to F}$。

- **对称噪声只衰减**：$\rho_{F\to P}=\rho_{P\to F}=\rho$，统计向 $1/2$ 压缩（$\kappa=1-2\rho$），符号保留，有害技能仍越阈，代价仅有效阈值 $\tau/(1-2\rho)$ 与样本预算 $N_{\min}\propto(1-2\rho)^{-2}$。$\rho<1/2$ 时优雅退化。
- **false-pass 偏置位移**：$\rho_{F\to P}>0$（实验记 $q$），统计上移，最坏技能上移最多，退休仅在 $\bar p(s)\le(\pi_\tau-\rho_{F\to P})/(1-\rho_{F\to P})$ 触发。右侧在 $\rho_{F\to P}=\pi_\tau=(1-\tau)/2$ 归零——越过则**任何样本量下无技能被退役**。是悬崖不是斜坡。

三条设计规则：(i) 噪声可存活但偏置过悬崖不可；(ii) 抗偏置的杠杆是阈值 $\tau$ 不是更多数据；(iii) $\rho_{F\to P}$ 可离线测量 → 部署前可知身处悬崖哪侧。

#### Gate 审计：各信号能看见什么
向干净段注入一个已知缺陷，问每个 grader 是否察觉：
- 5 个 QC-visible 类（orphan/unregistered/broken xref/bare number/缺 TL;DR）：确定性 grader recall 1.0；held-out judge（不同模型族，Claude Sonnet 4.6）质量分几乎不动。
- 2 个 QC-invisible 类（claim negation 翻转引用方向、number swap 扰动数字但保留引用）：确定性 grader recall ~0；judge 高召回（number swap 98.5%、claim negation 92.7%）。
- 两信号互补：QC 看不见语义，judge 不可靠惩罚契约违规；二者并集即审计。

![[fig_gate_v2_page1.png|700]]

> 图2：注入缺陷的 flag rate（绿=确定性 QC，紫=held-out LLM judge）。QC 抓全 5 个 QC-visible 类但对 2 个语义类盲；judge 抓语义类但在结构缺陷上标量质量分几乎不动（p≈0.5）。语义区是本研究关注的 fallible-judge 域。

#### 部署 Playbook

![[fig_playbook_v2_page1.png|700]]

> 图5：部署 playbook。离线审计 judge 的 false-pass 率 $\rho_{F\to P}$；低于悬崖 $(1-\tau)/2$ 退休有效（严格 judge 可能饿死合成），高于则策展人盲眼，需降低有效阈值或推迟自进化。

### 关键创新

1. **盲眼策展人机制形式化**——把 LLM judge 的不对称误差建模为二元通道，证明 false-pass 偏置越过 $\pi_\tau=(1-\tau)/2$ 后永久关闭退休（悬崖，非斜坡），与对称噪声的优雅衰减形成对比。
2. **机制 vs 结果分离 + 普遍性证明**——区分"真贡献退休"与"上限驱逐 churn"，证明机制失效跨 4 子集 2 域普遍，但结果危害制度相关（仅合成饿死处退化），解释为何聚合指标看不见。
3. **defect-injection 离线审计 + go/no-go playbook**——把理论转化为部署前可操作的判据：测 $\rho_{F\to P}$ 即知身处悬崖哪侧。
4. **倒 U 型危害**——最危险的是**半盲** judge（喂合成同时解除策展人），而非全盲（全盲连合成也饿死）。

## 实验结果

### 设置
- 12 轮（$\tau=0.10$, $N_{\min}=24$, cap $C=12$），3 seeds（42/43/44）。
- 通道：clean QC / 对称噪声 $\rho\in\{0.1,0.2,0.3,0.4\}$ / false-pass bias $q\in\{0.2,0.45,0.7\}$ / 审计 LLM judge / no-skill floor。
- 腐败仅注入**训练**奖励，评估恒用真 grader。
- 子集：Report-main-71（near-ceiling）、Report-band-58（真 headroom）、Report-hard-133（abundant）、MBPP+ hard100（code, Opus 4.7, perfect verifier）。

### 主要结果（Table 1，Report-main-71）

| Condition | Tail eval | Δclean | Synth | Dep. | **True-ret.** | Evict | Div. |
|---|---|---|---|---|---|---|---|
| no-skill floor | 0.628 | +0.060 | 2 | 0 | 0 | 0 | 0.00 |
| clean QC | 0.568 | 0.000 | 22.0 | 9.7 | **1.3** | 8.7 | 0.00 |
| noise ρ=0.1 | 0.601 | +0.033 | 22.0 | 10.0 | **0.7** | 9.3 | 0.10 |
| noise ρ=0.4 | 0.628 | +0.060 | 24.0 | 12.0 | **1.0** | 11.0 | 0.38 |
| bias q=0.2 | 0.548 | −0.021 | 19.7 | 7.7 | **0.0** | 7.7 | 0.07 |
| bias q=0.45 | 0.503 | **−0.065** | 15.7 | 3.7 | **0.3** | 3.3 | 0.18 |
| bias q=0.7 | 0.607 | +0.039 | 15.0 | 3.0 | **0.0** | 3.0 | 0.31 |
| LLM judge | 0.592 | +0.024 | 19.0 | 10.3 | **10.3** | 0.0 | 0.59 |

**关键发现**：
- **机制（True-ret. 列）**：false-pass bias 在所有率下把真退休驱至零（0/0.3/0），对称噪声保持 clean 水平（0.7–1.0）。raw Dep. 掩盖机制——它在噪声与 judge 下都≈10，仅在偏置下温和下降，churn 填充。
- **严格 judge 行为如审计所测**：$\rho_{F\to P}\approx0.01$ → 真退休完全活着（10.3，远超 clean 1.3），尽管实现分歧最高（0.59，全幻影失败）。保守误差搅动但不解除策展人。
- **结果倒 U**：危害峰值在 $q=0.45$（−0.065，悬崖点 $(1-\tau)/2$）；$q=0.7$ 反而回到 +0.039（合成也饿死，库近惰性）。**最危险是半盲而非全盲**。
- **非发散保证成立**：无条件下落超 no-skill floor 固定 margin（0.125 内），即便退休失效——Prop. 1′ 保证。

### 复制（Report-band-58，真 headroom）
机制更锐：clean 真退役≈7/run，噪声保持，bias 在 $q=0.45$ 驱至零。同 noise-preserves/bias-kills 模式跨 composer 难度/奖励严格度/floor 复现 → 是治理机制属性非单一操作点。

### 普遍性（Sec. 8，3 子集）
![[fig_frontier_v2_page1.png|700]]

> 图4：跨 Report-band-58 / Report-hard-133 / MBPP+ hard100 的因果链。(a) 过悬崖后真退休在每个子集归零——策展人普遍死亡。(b) 合成在失败丰沛处存活，仅稀缺子集饿死。(c) 故 eval 在丰沛子集保持（尽管策展人死）仅饿死子集退化：策展人失效在失败丰沛处静默。

- **机制普遍**：真退休在 $q=0.7$ 于**每个**子集归零（含 MBPP+ hard100 的 0.3 与 abundant Report-hard-133 的 0.0）。
- **结果制度相关**：curator 死处，下游由**另一失败驱动阶段（合成）**是否存活决定。Report-band-58 失败从 20→6/轮饿死合成（20→11）；abundant 子集仍 12–16 失败、合成满速（≈22）。eval 跟踪此：abundant 处保持，仅 starved Report-band-58 退化（−0.036）。
- **危险轴是 judge 的 false-pass 率，非域**：代码域安全因 verifier 近零 false-pass，非因失败丰沛。最快扩张的部署（深度研究/多文档分析/开放式 agent 写作）构造性暴露：无参考答案→必须 LLM judge→false-pass 率真实且未测，且长自信制品读者罕复核，未检出 miss 代价高。

### 实验结果图

![[fig_replication_page1.png|700]]

> 图6：退休签名跨两子集复现（3 seeds）。noise 保留真退休，bias 驱至零；分解 deprecation 计数显示真退休（绿）塌缩而盲眼 cap-eviction churn（灰）撑起 raw 总数。

![[fig_generality_v2_page1.png|600]]

> 图：普遍性——跨域跨失败丰度的机制失效。

![[fig_heatmap_page1.png|600]]

> 图：奖励可靠性前沿热图，false-pass 偏置越过阈值的悬崖可视化。

![[fig_demo_page1.png|600]]

> 图：一个 QC-invisible 缺陷案例 verbatim 展示——引用解析正常但语义被翻转，QC 通过而 judge 可抓。

## 深度分析

### 研究价值评估

#### 理论贡献
- **盲眼策展人机制 + 阈值定理**：把 LLM judge 不对称误差的形式化推过自进化治理循环，证明 false-pass 悬崖（$\pi_\tau$）与噪声优雅衰减的本质差异。
- **机制 vs 结果分离**：揭示聚合指标为何看不见治理失效——skill 创建与退休共享同一腐败信号，危害倒 U 型。

#### 实际应用价值
- 任何依赖 LLM judge + 技能退休治理的自进化系统（深度研究 agent、长文写作 agent）部署前都应跑 defect-injection 审计。
- 给运营者可操作的 go/no-go 判据，避免在静默失效域盲目自进化。

#### 领域影响
- 短期：警示 verifier-free 自进化部署的盲眼策展人风险。
- 中期：defect-injection 审计可能成为 LLM judge 部署前标配。
- 长期：与 SEAL（外生门控）、KnowAct（技能进化软约束）共同构成自进化技能库安全闭环。

### 方法优势详解
1. **因果隔离干净**：在确定性奖励上**注入**腐败，而非声称某 judge 宽松——隔离 false-pass 的因果通道。
2. **机制与结果双层分析**：不混淆"治理失效"与"性能下降"，解释静默性。
3. **可操作审计**：把理论 $\rho_{F\to P}$ 测量落地为部署前 playbook。

### 局限性分析
1. **域与 composer 受限**：主域一个 + MBPP+ 一个控制；seed-stable 结果是行为（机制/阈值）非端到端 lift。
2. **腐败外生**：judge 的盲眼若可被技能库利用（学习型 judge）超出范围。
3. **QC 奖励覆盖引用纪律非洞察**：段可通过 QC 却空洞。
4. **lift 不可检测非零**：paired 重测 lift 仍 null（违例减少 0.26/段，p=0.63），声称 undetectable 非 provably zero。

### 适用性与场景分析
- **适用**：verifier-free 自进化（深度研究、长文报告、开放式 agent 写作）+ 技能退休治理。
- **不适用**：有完美 verifier 的域（代码单元测试）——false-pass 近零，安全。
- **危险区**：半盲 judge（能喂合成但解除策展人）+ 长自信制品。

## 与相关论文对比

### [[Self-Authored_Verification_Is_Unreliable_in_Heuristic_Self-Improving_Agents|SEAL]] - 互补
- **差异**：SEAL 关注自撰验证的 verifier-deployment gap，给外生封闭审计门控；本文关注 LLM judge 偏置对**技能退休**治理的静默失效，给离线审计判据。
- **互补**：SEAL 是部署时外生门控（accept/reject），本文是部署前 judge 审计（go/no-go）；二者一前一后构成自进化安全闭环。

### [[KnowAct-GUIClaw_Self-Evolving_Memory_and_Skill_GUI_Assistant|KnowAct-GUIClaw]] - 互补
- **差异**：KnowAct 的技能进化"修复优先、禁止破坏性替换"是软约束，无退休治理；本文正研究退休治理何时失效。
- **互补**：KnowAct 的技能库可引入 Ratchet 式退休 + 本文的 judge 审计，避免 library drift 与盲眼策展人。

### Ratchet - 直接基础
- 本文建立在 Ratchet 之上（唯一带非发散保证的自进化技能方案），把它移到其保证从未测试的 verifier-free 域，问保证何时存活。

### LLM-as-judge 可靠性工作 - 背景对比
- 已有工作列偏置目录；本文不新增可靠性研究，而把 judge 误差**不对称**通过特定学习机制（退休门控的闭环）传播，类比 class-conditional label noise 但 labels 门控生命周期决策，非对称噪声在闭环中复合。

### 对比总结
本文独特处：把 judge 偏置的后果从"噪声"提升到"机制失效"，证明 false-pass 悬崖 + 静默性 + 倒 U 危害，并给可操作部署前审计。

## 技术路线定位

### 所属技术路线
本文属于 **"自进化技能库治理的安全性"** 路线，子方向为 **不可靠奖励下的退休机制失效与审计**。

### 技术路线发展历程
```
技能库只增(library drift) → Ratchet(退休+上限, 非发散保证, 假设奖励无偏)
   → LLM-as-judge(系统偏置, 误差不对称) → 本文(盲眼策展人, false-pass悬崖, 部署前审计) → 可信自进化治理
```

### 本文位置
- **承上**：继承 Ratchet 治理机制与 LLM judge 偏置研究。
- **启下**：与 SEAL 外生门控、KnowAct 技能进化约束共同构成自进化技能库的安全闭环。

## 未来工作建议

1. **学习型 judge 的自适应盲眼**：judge 盲眼若被技能库利用（对抗耦合）超出本文外生腐败范围，需扩展。
2. **洞察级奖励**：QC 覆盖引用纪律非洞察，需研究洞察维度的 judge 审计。
3. **与 SEAL 集成**：部署前 defect-injection 审计 + 部署时 SEAL 外生门控的双层安全。
4. **跨更多域验证倒 U**：在多文档分析、开放式 agent 写作等扩张域复现半盲最危险的结论。

## 我的综合评价

### 价值评分
- **总体评分**：8.4/10 — 问题独特（治理机制失效而非性能），理论+审计+普遍性证据完整；域受限且端到端 lift 不可检测，但本文明确声明是行为安全结果。

| 评分维度 | 分数 | 评分理由 |
|---|---|---|
| 创新性 | 9/10 | 盲眼策展人机制 + false-pass 悬崖 + 倒 U 危害 + 机制/结果分离，方法论级新意 |
| 技术质量 | 8/10 | 通道代数 + Prop. 1′ 证明 + 因果注入隔离 + 机制/结果双层分析严谨 |
| 实验充分性 | 8/10 | 4 子集 2 域 3 seeds + 审计 + 复制；但主域一个、lift null |
| 写作质量 | 9/10 | 叙事极佳，"盲眼策展人"隐喻有力，机制/结果分离清晰 |
| 实用性 | 8/10 | defect-injection 审计 + playbook 可直接用；verifier-free 部署高度相关 |

### 突出亮点
- "盲眼策展人"机制形式化：false-pass 悬崖 $(1-\tau)/2$ 后永久失效，再多数据无用。
- 倒 U 危害：半盲 judge 最危险（喂合成 + 解除策展人）。
- 严格 judge 安全但易饿死合成的二律背反。

### 重点关注
- **机制 vs 结果分离**：聚合指标看不见治理失效——必须按过程信号审计而非结果指标。
- **杠杆是阈值 $\tau$ 不是数据**：抗 false-pass 偏置的设计含义。
- **危险轴是 false-pass 率非域**：代码安全因 verifier 近零 false-pass。

### 可借鉴点
- defect-injection 审计：向干净样本注入已知缺陷测 judge 召回，离线定位 $\rho_{F\to P}$。
- 区分"真贡献退休"与"cap-eviction churn"——raw deprecation 计数会掩盖机制。
- 在确定性奖励上注入腐败以干净隔离因果通道。

### 批判性思考
- 腐败外生，未覆盖 judge 盲眼被技能库利用的对抗情形。
- QC 奖励不覆盖洞察，"通过 QC 却空洞"未纳入失效。
- 端到端 lift 不可检测，但作者诚实声明是行为安全结果而非性能结果。

## 我的笔记

%% 用户阅读后手动补充 %%

## 相关论文

### 直接相关
- [[Self-Authored_Verification_Is_Unreliable_in_Heuristic_Self-Improving_Agents|SEAL]] — 部署前 judge 审计（本文）+ 部署时外生门控（SEAL）= 双层安全闭环
- [[KnowAct-GUIClaw_Self-Evolving_Memory_and_Skill_GUI_Assistant|KnowAct-GUIClaw]] — 技能进化软约束 + 退休治理审计

### 背景相关
- Ratchet — 退休+上限非发散保证的基础
- LLM-as-judge 偏置研究、class-conditional label noise

### 后续工作
- 学习型 judge 自适应盲眼、洞察级审计、与 SEAL 集成、扩张域复现

## 外部资源
- arXiv HTML：https://arxiv.org/html/2607.07436v1
- 关键引用：Ratchet (library drift / 非发散保证)

> [!tip] 关键启示
> 当奖励是 fallible LLM judge 时，false-pass 偏置越过 $(1-\tau)/2$ 阈值会**永久且静默**地关闭技能退休——聚合指标看不见，再多数据也救不回；抗偏置的杠杆是阈值 $\tau$，且最危险的是半盲 judge 而非全盲。部署前用 defect-injection 审计测 $\rho_{F\to P}$ 即可判定身处悬崖哪侧。

> [!warning] 注意事项
> - 危害呈倒 U，峰值在半盲（喂合成 + 解除策展人）
> - 严格 judge 安全但易饿死合成（信号坍缩非 reward hacking）
> - 必须按过程信号审计治理，聚合结果指标看不见失效

> [!success] 推荐指数
> ⭐⭐⭐⭐⭐ 强烈推荐。任何依赖 LLM judge + 技能库自进化的系统都应读——它是技能库治理安全性的奠基性诊断。
