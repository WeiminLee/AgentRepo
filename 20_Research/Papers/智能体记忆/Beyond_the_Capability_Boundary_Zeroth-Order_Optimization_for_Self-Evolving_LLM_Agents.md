---
date: "2026-08-18"
paper_id: "arXiv:2608.09292"
title: "Beyond the Capability Boundary: Zeroth-Order Optimization for Self-Evolving LLM Agents"
authors: "Bingzhen Liu, Xiaomeng Fan, Yuwei Wu, Zhi Gao, Mingyang Gao, Chuanhao Li, Yunde Jia"
domain: "智能体记忆"
tags:
  - 论文笔记
  - 智能体记忆
  - self-evolution
  - zeroth-order-optimization
  - capability-boundary
  - trajectory-discovery
  - LoRA
  - deep-research
  - 能力边界
quality_score: "8.4/10"
pdf_path: "2608.09292.pdf"
related_papers:
  - "COVE_Memory-Parameter_Coordination_LLM_Self-Evolution"
  - "ContinualSkillBench_Can_LLM_Agents_Truly_Evolve_Their_Capabilities"
  - "Teaching_LLMs_to_Self-Evolve_Cultivating_Core_Meta-Skills_with_Reinforcement_Learning"
created: "2026-08-18"
updated: "2026-08-18"
status: analyzed
---

# Beyond the Capability Boundary: Zeroth-Order Optimization for Self-Evolving LLM Agents

## Basic Information
- **Paper ID**: arXiv:2608.09292
- **Authors**: Bingzhen Liu*, Xiaomeng Fan*, Yuwei Wu, Zhi Gao, Mingyang Gao, Chuanhao Li, Yunde Jia (* equal contribution)
- **Affiliations**: Beijing Key Laboratory of Intelligent Information Technology, School of Computer Science & Technology, Beijing Institute of Technology; Guangdong Laboratory of Machine Perception and Intelligent Computing, Shenzhen MSU-BIT University; Alaya Lab
- **Published**: 2026-08 (arXiv)
- **Code**: [github.com/hidk1911/ZOForLLMAgents](https://github.com/hidk1911/ZOForLLMAgents)
- **Links**: [arXiv](https://arxiv.org/abs/2608.09292) | [PDF](https://arxiv.org/pdf/2608.09292) | [Local PDF](2608.09292.pdf)

## Abstract

### Original Abstract
Self-evolving methods improve the capabilities of LLM agents by sampling trajectories from the underlying LLMs and learning from these trajectories. However, these methods struggle to learn beyond the inherent capability boundary of the agents, since the agents cannot sample correct trajectories on difficult examples for further improvements. In this paper, we propose a zeroth-order self-evolution framework that enables agents to learn beyond their capability boundary by perturbing LLM parameters to adapt to difficult examples without any trajectory annotations. Specifically, we perturb LoRA parameters of LLMs, run the agent, compute the losses under the perturbed and original parameters, and use the loss difference to estimate gradients and further update the LoRA parameters. We sample trajectories using the updated LLMs for supervised fine-tuning to break through the capability boundary of the agents, forming a closed self-evolution loop. We introduce a parallel perturbation inference mechanism and an adaptive lookup mechanism to reduce time consumption in zeroth-order optimization, with an answer perplexity loss that provides smooth and stable zeroth-order loss values. Experiments on multiple deep research benchmarks show that our method obtains substantially more successful trajectories and consistently outperforms strong baselines, especially on difficult examples.

### Chinese Translation（中文翻译）
自进化方法通过让 LLM 智能体从自身采样轨迹并从中学习来提升能力。但这些方法难以突破智能体固有的能力边界——因为在困难样本上，智能体自己采样不到正确轨迹，也就没有进一步改进的信号。本文提出一个零阶自进化框架：不依赖任何轨迹标注，通过扰动 LLM 参数来适配困难样本。具体地，扰动模型的 LoRA 参数、让智能体跑完整 rollout，对比扰动前后参数下的损失，用损失差估计梯度并更新 LoRA 参数。再用更新后的 LLM 采样轨迹做监督微调（SFT），突破智能体的能力边界，形成闭环自演化。为了实用化，论文引入并行扰动推理机制（共享主干、并行 LoRA 分支）与自适应查询复用机制来降低时间开销，并用答案困惑度（answer perplexity）损失提供平滑稳定的零阶损失值。在多个 deep research 基准上，该方法采到显著更多的成功轨迹，持续优于强基线，尤其在困难样本上。

## 1. What Problem Does It Solve?

### Background
"Self-evolving" LLM agents learn by *doing*: the agent samples its own reasoning-and-tool-use trajectories on a task, keeps the ones that lead to the correct answer, and trains on them with SFT or RL. No human annotator, no expert demonstration — just query-answer (QA) pairs. This is how agents like WebDancer, SimpleDeepSearcher, and the Reflexion/CRITIC lineage improve in deployment.

Deep research is the canonical testbed: the agent must decompose a query, run multiple `search`/`visit`/`code` tool calls, inspect evidence, and synthesize a final answer. Success requires a *long, multi-step trajectory*, not a one-pass answer.

### The Problem
Everything hinges on a hidden assumption: **the current policy can sample at least one correct trajectory to learn from.** On difficult examples this assumption breaks.

- SFT on self-sampled trajectories: if your policy only ever samples failed trajectories, treating them as positive supervision *reinforces* wrong reasoning, bad query formulation, and bad tool use.
- RL: if all sampled trajectories fail with the same outcome reward $R(\tau_i) = b$, the REINFORCE-style gradient $\hat{g}_{RL} = \frac{1}{M}\sum_i (R(\tau_i)-b)\nabla\log p_\theta(\tau_i)$ collapses to $\mathbf{0}$ — no update at all.
- Fixed-trajectory first-order (FO) fine-tuning: backpropagating the answer loss through a *fixed failed context* only raises the likelihood of the reference answer given that already-bad context — it never asks "what new trajectory should I discover?"

So conventional self-evolution *strengthens what the model can already do* but cannot escape the model's **capability boundary**: the frontier separating trajectories the policy can sample from trajectories it cannot. This is precisely the bottleneck this paper attacks: **when the agent cannot sample the correct trajectory, how can it still learn (under QA-only supervision)?**

## 2. How Does It Work?

### Core Idea
Instead of *passively waiting* for the policy to sample a correct trajectory, **actively move the sampling distribution** on difficult examples. Attach an instance-specific LoRA adapter, "poke" the parameters with random LoRA-space perturbations, run complete rollouts under each perturbed policy, compare final-answer losses, and use the loss *difference* to build a zeroth-order gradient estimate that pushes the parameters toward the direction of lower answer loss. Once the optimized LoRA lets the agent sample successful trajectories, those trajectories become high-quality SFT data — distilling the per-example parameter search back into a single deployable policy.

### Architecture

![[2608.09292_main_method.png|800]]

> **Fig. 2 (main pipeline).** Overview of the zeroth-order self-evolution pipeline. The method actively searches for successful agent trajectories around the current policy by perturbing LoRA parameters and evaluating complete rollouts with answer-only supervision. Four stages: (1) difficulty filtering (easy examples pass through directly as successful traces; hard examples go to ZO trajectory discovery), (2) zeroth-order trajectory discovery around the current policy via LoRA perturbation, (3) trajectory selection into a high-quality buffer (correct or sufficiently low answer loss), (4) downstream supervised fine-tuning that returns an evolved general agent.

![[2608.09292_evolution_comparison_page1.png|700]]

> **Fig. 1.** Comparison between existing self-evolving methods and our zeroth-order self-evolving method. Left: existing methods sample trajectories passively from the fixed initial policy — bounded by the capability boundary, hard examples yield no usable trajectory. Right: our method shifts the sampling distribution by parameter perturbation, so the agent can reach trajectories that lie beyond the capability boundary.

### Method Formulation

For each difficult instance $(q_i, y_i)$, an instance-specific LoRA module $\boldsymbol{w}_i = [\boldsymbol{A}_i, \boldsymbol{B}_i]$ is attached. In each optimization round:

1. **Baseline rollout**: the current policy runs a complete rollout $\tau_i^0 \sim p_{\boldsymbol{\theta}}(\cdot \mid q_i, \mathcal{T})$ and its answer loss is computed as $\ell_i^0 = \ell_{\mathrm{ans}}(\boldsymbol{\theta}; q_i, \tau_i^0, y_i)$.
2. **Perturbed rollouts**: sample $K$ random perturbation directions in LoRA space; the $k$-th perturbed parameters are
$$\boldsymbol{\theta}_{i,k}^{p} = \boldsymbol{\theta} + (\boldsymbol{B}_i + \sigma\boldsymbol{\epsilon}^{B}_{i,k})(\boldsymbol{A}_i + \sigma\boldsymbol{\epsilon}^{A}_{i,k}),$$
where $\sigma$ is the perturbation scale and $\boldsymbol{\epsilon}$ directions are random. Each perturbed policy generates a complete trajectory $\tau_{i,k}^{+} \sim p_{\boldsymbol{\theta}_{i,k}^{p}}(\cdot \mid q_i, \mathcal{T})$; the corresponding loss is $\ell_{i,k}^{+} = \ell_{\mathrm{ans}}(\boldsymbol{\theta}_{i,k}^{p}; q_i, \tau_{i,k}^{+}, y_i)$.
3. **Zeroth-order gradient estimate** from the loss difference:
$$\hat{g}(\boldsymbol{A}_{i}) = \frac{1}{BK}\sum_{i=1}^{B}\sum_{k=1}^{K}\frac{\ell_{i,k}^{+} - \ell_i^{0}}{\sigma}\boldsymbol{\epsilon}_{i,k}^{A}, \qquad \hat{g}(\boldsymbol{B}_{i}) = \frac{1}{BK}\sum_{i=1}^{B}\sum_{k=1}^{K}\frac{\ell_{i,k}^{+} - \ell_i^{0}}{\sigma}\boldsymbol{\epsilon}_{i,k}^{B}.$$
If a perturbation lowers the answer loss, the update moves *toward* it; if it raises the loss, the update moves away. LoRA weights are updated with Adam, backbone frozen.
4. **Trajectory buffer → SFT**: trajectories with correct final answers, or with sufficiently low answer loss, are added to a high-quality buffer. This buffer supervises the downstream SFT so the per-example improvements transfer to a general policy (only agent-generated tokens are supervised; user queries and tool observations are masked). The trained agent can re-enter trajectory discovery for the next round — a closed self-evolution loop.

### Key Innovations

1. **Zeroth-order trajectory discovery as a self-evolution operator** — the first use of ZO for *LLM agents* (prior ZO-for-LLM work, MeZO / ZO-LLM / LOZO, was limited to standard fine-tuning). Perturbing LoRA parameters and estimating gradients from final-answer loss differences actively reshapes the sampling distribution on hard examples, attacking the capability boundary at its root rather than accepting its limitation.
2. **Answer perplexity (APL) loss** — a dense, process-free surrogate computed only on ground-truth answer tokens:
$$\ell_{\mathrm{ans}}(\boldsymbol{\theta};q,\tau,y) = -\frac{1}{M}\sum_{j=1}^{M}\log \boldsymbol{\pi_{\theta}}(y_j \mid q, \tau_{\setminus \mathrm{ans}}, y_{<j}).$$
A lower loss means the trajectory context $\tau_{\setminus\mathrm{ans}}$ makes the reference answer *less surprising*. Unlike binary correctness or BERT-similarity losses, it gives even a partially-useful (wrong-answer) rollout credit if it retrieved evidence that raises the likelihood of the ground truth — crucial because on hard examples virtually *all* early rollouts are wrong. This yields smooth, stable ZO loss surfaces.
3. **Parallel perturbation inference** — since perturbations live only in the low-rank LoRA branch, the expensive backbone output $\boldsymbol{\theta x}$ is computed **once** and shared, while $K$ lightweight LoRA branches $(\boldsymbol{B}+\boldsymbol{\epsilon}_k^B)(\boldsymbol{A}+\boldsymbol{\epsilon}_k^A)\boldsymbol{x}$ run in parallel. Cuts rollout sampling cost dramatically (29.3% / 53.5% wall-clock reduction at $K=2/4$), making multi-perturbation ZO feasible for multi-turn tool-using agents.

![[2608.09292_lora_parallel_page1.png|700]]

> **Fig. 3.** Illustration of parallel perturbation inference. The backbone output is computed once and shared across perturbation branches, while multiple LoRA perturbation branches are computed in parallel. Because the perturbation only touches the low-rank LoRA branch, per-branch extra cost is far below a full forward pass.
4. **Adaptive lookup mechanism** — different perturbation branches issue similar `search` queries and visit overlapping pages. A shared pool of recent tool calls reuses observations: semantic query matching for `search`, strict URL+goal matching for `visit`. Reduces redundant external interaction (e.g., 150 search hits + 84 visit hits, ~1290 s saved at $K=4$, 30 rounds) while preserving exploration.

### Mathematical Formulas (Markdown LaTeX)

- Trajectory distribution induced jointly by policy and tool environment:
$$p_{\boldsymbol{\theta}}(\tau\mid q,\mathcal{T}) = \prod_{t=1}^{T} \boldsymbol{\pi_{\theta}}(r_t,a_t\mid h_t)\, p_{\mathcal{T}}(o_t\mid a_t,h_t)$$
- Overall self-evolution (black-box) objective:
$$F(\boldsymbol{\theta}) = \mathbb{E}_{(q,y)\sim\mathcal{D}}\, \mathbb{E}_{\tau\sim p_{\boldsymbol{\theta}}(\cdot\mid q,\mathcal{T})}\left[\ell(\boldsymbol{\theta};q,\tau,y)\right]$$
- Parallel-perturbation forward for one linear layer:
$$\boldsymbol{h}_k = \boldsymbol{\theta x} + (\boldsymbol{B}+\boldsymbol{\epsilon}_k^B)(\boldsymbol{A}+\boldsymbol{\epsilon}_k^A)\boldsymbol{x}$$
- Answer perplexity: $\mathrm{PPL}_{\mathrm{ans}} = \exp(\ell_{\mathrm{ans}})$ (the log-space form is what is optimized, for numerical stability).
- Why existing methods stall at the boundary: the full gradient decomposes into $\boldsymbol{g}_{\mathrm{fixed}} + \boldsymbol{g}_{\mathrm{traj}}$; fixed-trajectory FO only estimates $\boldsymbol{g}_{\mathrm{fixed}}$, and RL's $\hat{g}_{RL}$ vanishes when every sampled trajectory fails.

## 3. How Were the Experiments Designed?

### Datasets
- **Training**: 500 QA pairs from the open-source WebShaper data, filtered to **304 high-quality QA pairs** for self-evolution training.
- **Evaluation**: **GAIA** (reasoning + browsing + multimodal + tool use) and **WebWalkerQA** (multi-page website traversal and information extraction) as the two deep-research benchmarks; **BrowseComp-en / BrowseComp-zh** as harder transfer benchmarks.

### Baselines
- **ReAct** (same backbone family, same search API / parser / decoding / tool budget — the controlled comparison).
- **Paper-reported deep-research agents** (training-based; note many are trained on **GPT-annotated trajectories** with larger backbones): Search-o1, WebThinker, WebDancer, SimpleDeepSearcher, WebSailor, GRPO, ARPO.
- Internal ablations: SFT on initial-policy trajectories; fixed-trajectory FO baseline; RL baseline with outcome reward; random LoRA perturbation (no gradient / no update); answer-conditioned trajectory search; two-sided SPSA estimator.

### Evaluation Metrics
- Answer accuracy under the official evaluation protocol (GAIA Levels 1–3, WebWalkerQA Easy/Medium/Hard).
- **Pass@N** and **Best-of-N trajectory-discovery success rate** under matched rollout budgets — the headline capability-boundary metrics.
- Efficiency metrics: wall-clock time, cache hit rate, saved time from the lookup pool; GPU memory and wall-time vs FO.

### Main Results

| Setting | GAIA Avg | WebWalkerQA Avg |
|---|---|---|
| Qwen-3-4B ReAct (controlled) | 19.6 | 19.5 |
| **Qwen-3-4B Ours-SFT** | **28.3** | **28.2** |
| Qwen-3-8B ReAct (controlled) | 23.3 | 15.5 |
| **Qwen-3-8B Ours-SFT** | **47.5** | **34.8** |

Contextual paper-reported references (training-based, mostly GPT-annotated trajectories, often larger backbones): WebDancer (Qwen-2.5-7B) 31.0; GRPO (Qwen-3-8B) 32.0; ARPO (Qwen-3-8B) 38.8 on GAIA. **Ours (Qwen-3-8B) reaches 47.5 — surpassing all of them without any external trajectory annotation**, which the paper reads as direct evidence of breaking through the capability boundary of self-evolving agents.

**Breakthrough on the training set itself**: base policy answers only **67 / 304 (22.0%)** under Pass@1; after ZO trajectory discovery + SFT the agent answers **164 / 304 (53.9%)** (+31.9 points). On GAIA (Qwen-3-4B): no training 19.6 → SFT on initial-policy trajectories 20.4 → **SFT on our discovered trajectories 28.3**.

**Trajectory discovery under matched rollout budgets (Best-of-$N$, %)**: at $N=8$, initial policy 32.23, random LoRA perturbation 33.55, answer-conditioned trajectory search 37.82, **ZO (ours) 53.61** — and the gap widens as the budget grows, showing loss-guided iterative updates beat brute-force sampling and unguided perturbation.

**Pass@$N$ scaling**: on the training set, ours 53.9 / 58.5 / 61.5 / 63.1 / 63.8 at Pass@1/2/4/6/8 vs initial 22.0 / 26.9 / 30.2 / 32.5 / 33.5; on GAIA, ours 28.3 → 41.7 at Pass@8 (RL baseline 39.8). **Matched full budget $N_{total}=45$**: initial policy solves 102 examples, ours 194; of the 97 examples our method newly solves beyond initial Pass@1, only 35 (36.1%) are recoverable by Best-of-45 sampling from the *initial* policy, which already plateaus at Pass@8 — additional sampling alone cannot explain the discovered trajectories.

**Generalization**: GAIA non-retrieval subset (56): initial 8.93, RL 19.64, **ours 28.57**; GAIA non-verbatim subset (68): initial 10.29, **ours 30.88**; BrowseComp-en (Pass@8) 2.29 → **4.11**; BrowseComp-zh 17.64 → **23.53** — improvement is not limited to "copy the answer from retrieved text."

**Multi-seed robustness**: GAIA 19.1±1.9 → **28.6±0.6**; WebWalkerQA 19.7±1.9 → **28.3±0.8** (5 seeds, mean ± std with 95% CI); train Pass@8 63.5±0.4%, validation Pass@8 41.9±0.8%.

## 4. Ablation Studies & Conclusions

### Ablation Design
1. **Loss functions**: answer perplexity (ours) vs BERT-similarity loss vs LLM-as-a-judge loss, on an easy and a hard example under identical ZO settings (normalized 0–1 for comparability).
2. **First-order alternatives**: fixed-trajectory FO (backprop answer loss on the stuck failed trajectory) vs RL (regenerate + outcome reward) vs ours, on 50 difficult examples with matched backbone, tools, rollout budget.
3. **Estimator (one-sided vs two-sided SPSA)**: same 4-rollout budget per round.
4. **Hyperparameter sensitivity**: $K$ (perturbation count), $\sigma$ (scale), $r$ (LoRA rank), $\eta$ (LR), varied one at a time on 50 difficult examples.
5. **Optimization trajectory (PCA) analysis**: shared-2D-PCA projection of LoRA checkpoints (ours vs matched-budget random perturbation), plus aggregate diagnostics over 50 examples.
6. **Best-of-$N$** and **matched $N_{total}=45$** sampling budgets (isolate "more sampling" from "better sampling").
7. **Efficiency**: parallel perturbation wall-clock; adaptive-lookup cache hits / saved time.

### Key Conclusions
- **Answer perplexity loss is the right ZO surface.** On the easy example all three losses decrease but ours reaches lower loss with smoother dynamics; on the **hard** example, BERT-based and LLM-judge losses *fail to decrease at all* while ours converges normally — binary/rough losses produce oscillating, non-convergent ZO updates, exactly why a dense answer-likelihood surrogate is needed.

![[2608.09292_loss_curves_easy.png|600]]&nbsp;&nbsp;![[2608.09292_loss_curves_hard.png|600]]

> **Fig. 4.** Convergence comparison of different loss functions on easy (left) and hard (right) examples (values normalized to 0–1). Left: on the easy sample all three losses decrease, but the answer perplexity loss reaches a lower final value with a smoother, more stable curve. Right: on the hard sample the LLM-as-judge and BERT-similarity losses fail to decrease (oscillating/non-convergent), while the answer perplexity loss still converges normally — the key evidence that a dense answer-likelihood surrogate is required for ZO optimization on difficult examples.
- **The capability-boundary claim is a *sampling-distribution* claim, not a fine-tuning artifact.** Fixed-trajectory FO solves only 7/50 (just +1 over direct sampling, 6/50) — backprop through the stuck failed trajectory gives no trajectory-level signal. RL solves 16/50. **Ours solves 23/50.** The ZO loss-difference over *regenerated complete rollouts* is what carries trajectory-level signal.
- **Loss-guided parameter search ≠ random exploration.** PCA on a representative example: our loss drops 4.333 → 0.024 while the random-perturbation baseline ends *higher* than it started (5.197 after 15 rounds). Across 50 examples: mean loss decrease 74.8% vs 13.4%; consecutive-update cosine similarity 0.85 vs 0.02; trajectory efficiency 0.64 vs 0.27; 23 vs 5 successful. The updates trace a consistent, purposeful direction — not luck.
- **Estimator choice barely matters under a fixed budget** (one-sided 23/50, two-sided SPSA 24/50); one-sided is used because it frees budget for more perturbation directions with a shared baseline rollout.
- **Robust to hyperparameters**: success ranges 19–24/50 across $K \in \{1,2,4,6\}$, $\sigma \in \{5\times10^{-4}, 10^{-3}, 5\times10^{-3}\}$, $r \in \{8,16,64\}$, $\eta \in \{5\times10^{-7}..5\times10^{-6}\}$ — not a narrowly-tuned setting.
- **Qualitative trajectory evidence**: on cases where the baseline agent misinterprets evidence (picks "Markov model" from prior belief over the retrieved "beta geometric" clues) or fails to reformulate weak queries (guesses "The Others" instead of searching for Valentina Re's metalepsis chapter), the evolved agent makes more purposeful tool calls, reformulates queries, verifies candidates before answering, and grounds answers in retrieved evidence — improvement at the trajectory-competence level, not just answer distribution.
- **ZO is cheaper than FO at this scale**: 12–15 GB GPU memory and 1.7–2.4 h wall time vs 21–24 GB and 2.5–3.5 h for fixed-trajectory FO (Qwen-3-4B), by avoiding backpropagation through multi-turn agent traces.

## 5. Takeaways

### Contribution to the Field
- **Imports zeroth-order optimization into agent self-evolution** (beyond standard LLM fine-tuning), turning "hard examples I cannot solve" into *the* optimization target instead of a dead end — the first work to directly attack the capability-boundary bottleneck in QA-only self-evolution.
- **Diagnoses *why* existing self-evolution stalls at the boundary**: SFT reinforces failed behaviors, RL gradient vanishes ($\hat g_{RL} = 0$) when all rollouts fail, fixed-trajectory FO lacks trajectory-level signal. The ZO loss-difference estimator fires exactly in the regime where all three fail.
- Practical package (parallel perturbation inference + adaptive lookup + APL loss) makes ZO-for-agentic-rollouts affordable, and releases discovered trajectories + trained agents for the community.

### Cross-Comparison
- **vs MeZO / ZO-LLM / LOZO**: these optimize *ordinary LLM fine-tuning* objectives over token losses; the object here is a *black-box, multi-turn tool-using agent rollout* — a non-differentiable stochastic function where trajectory generation and sparse final-answer supervision make ZO much harder. The parallel-perturbation and adaptive-lookup mechanisms are agent-specific solutions.
- **vs WebDancer / SimpleDeepSearcher / WebEvolver**: trajectory-based deep-search agents assume the initial policy's trajectories (or strong-teacher annotations) are available; this paper studies the stricter *stricter QA-only setup with no expert traces* and shows the discovered trajectories can feed those downstream SFT pipelines.
- **vs Reflexion / CRITIC / ExpeL**: non-parametric (inference-time) self-improvement keeps the policy fixed and edits context; this paper edits *parameters*, at instance level first, then distills to the shared policy.

### Limitations
- Zeroth-order estimation is sample-hungry: the full pipeline spends 15 rounds × $K$ rollouts per difficult example — expensive even with the efficiency machinery (the paper runs on 8×RTX 3090 + 4×A40).
- Instance-specific LoRA optimization is per-example; the SFT distillation step is essential and its sample-efficiency / distillation loss is not deeply analyzed.
- Main controlled comparison is against the ReAct baseline only; other deep-search agents appear as paper-reported (potentially non-comparable) references. Benchmark scope centers on deep research; agentic coding / web-navigation aren't covered.
- No analysis of catastrophic forgetting as the agent iterates, or of drift in the answer-perplexity surrogate across rounds (e.g., reward-style hacking of the likelihood).
- The paper does not discuss combining ZO-discovered trajectories with *preference or RL* downstream stages (only SFT is demonstrated), leaving an open question about orthogonal gains.

## 6. Comparison with Existing Vault Notes

**Focus**: (a) how zeroth-order parameter perturbation differs from trajectory-sampling self-evolution on the capability-boundary problem; (b) why this paper escapes the "cannot sample a correct trajectory → no progress" bottleneck; (c) complementarity of *parameter-level* self-evolution with *non-parametric skill* evolution.

### Existing Notes in the Same Domain

| 对比维度 | 本文 (ZOForLLMAgents, 2608.09292) | COVE (2608.01234) | ContinualSkillBench (2608.03874) | MetaEvolve (2607.21971) |
|----------|-----------------------------------|-------------------|----------------------------------|--------------------------|
| 核心问题 | 采不到正确轨迹时如何继续进化（突破能力边界） | 经验该走记忆通道还是参数通道、何时切换 | "技能进化"的效果真的是进化吗？ | 如何让模型自己学会"自我进化"的元技能 |
| 方法范式 | **参数级零阶轨迹发现**：扰动 LoRA 估梯度，QA-only 监督 | 记忆/参数双通道协调（路由+调度+挥发性） | 动态评测框架（显式技能维护 vs 隐式上下文） | RL 显式训练自我进化元技能（GRPO + 进化搜索） |
| 更新对象 | 实例级 LoRA 参数 → SFT 蒸馏进共享策略 | 记忆库 + 参数（按挥发性分流） | 不更新（评测） | 共享策略权重（RL） |
| 监督信号 | 最终答案 NLL（answer perplexity），无过程监督 | 任务反馈 + volatile 标注 | 任务成功 | 程序执行适应度（正确性×效率），连续 |
| 能力边界 | **主动重塑采样分布**，直接攻破 | 路由判据把稳定知识内化（间接越过"记忆造不出能力"） | 质疑现有进化机制是否真突破（多属上下文适应） | 进化发生在推理时（搜索），训练让它更会进化 |
| 关键证据 | Best-of-N / matched-budget 下显著更多成功轨迹；PCA 显示有向优化 | hybrid 子集 24.1% 拉开；反背诵保 volatile | 显式≈隐式；弱模型技能碎片化 | OOD +24.12%，AlgoTune +46.9% |

### 深度对比 A：零阶参数扰动 vs 轨迹采样式自演化（能力边界问题）

在所有轨迹采样式自演化中，"能力边界"是**结构性死结**：边界就是"当前策略能采样出正确轨迹的区域"。本文从理论上拆解了三种既有范式为什么卡住——SFT 在失败轨迹上做正监督会强化错误行为；RL 在全部 rollout 失败时 $\hat{g}_{RL}=0$；固定轨迹 FO 只提高"给定坏上下文下参考答案的似然"，完全没有轨迹级信号（只估计 $\boldsymbol{g}_{\mathrm{fixed}}$，丢掉了 $\boldsymbol{g}_{\mathrm{traj}}$）。

对比三篇 vault 已有笔记：

- **vs COVE 的"记忆造不出执行能力"**：COVE 用 Lean 定理证明的实验（记忆 2→8 条成功率提升<3%）证明 harness 记忆**造不出**操作能力——但这只是说非参数通道有天花板，COVE 的解是在"稳定知识"上启用参数内化。本文给出另一种越过同一天花板的方式：不靠"把更多记忆喂进去"，而靠**参数级搜索把采样分布顶开**，让原本采不到的轨迹变成可采样本，从而给后续 SFT 造出训练数据。两者对"能力边界在哪"的回答不同：COVE 认为边界取决于知识挥发性（volatile 留外部、stable 进参数），本文认为边界取决于"采样分布能否覆盖成功轨迹"（可优化）。
- **vs ContinualSkillBench 的"进化≈上下文适应"**：CSB 的对照实验（显式技能维护 ≈ 隐式上下文学习）对**非参数**技能进化提出强烈质疑——大部分增益来自对先前上下文的适应而非可复用技能抽象。本文恰好用**对照组隔离了参数更新的贡献**：同样算力预算下，Best-of-$N$ 初始策略（32.23%）、随机 LoRA 扰动（33.55%）、answer-conditioned 轨迹搜索（37.82%）全都被显著压制（53.61%），且 PCA 显示连续更新方向余弦相似度 0.85（随机基线 0.02）——说明当进化被实现在**参数空间的损失引导更新**（而非上下文/技能库编辑）时，增益可以被严格归结为"优化本身"，而不是采样运气或上下文假象。因此本文是对 CSB 怀疑论的一个**反例/补充**：CSB 证伪的是"把经验写进文本技能库"这类机制，本文证成的是"把反馈转化为梯度"这类机制。
- **vs MetaEvolve 的元技能 RL**：MetaEvolve 同样意识到"模型要真正会自我进化"，但它训练的是**在已有候选程序上的迭代改进**元技能（执行给出连续适应度），进化搜索仍发生在推理时，且种子程序必须已经存在（80:20 正确/错误种子混合才能训练）。本文处理的是 MetaEvolve 的边界情形：**种子轨迹根本不存在**时（困难问题 zero correct rollouts），元技能训练无米下炊。而且两者监督的粗细不同——MetaEvolve 用执行适应度（代码世界天然连续），本文用答案困惑度（在 QA-only、无执行信号的世界里人为构造的稠密信号）。两者互补：MetaEvolve 让模型更会"从已有方案改进"，本文让模型"在没有方案时自己造出方案"。

### 深度对比 B：为什么这篇能解决「采样不到正确轨迹就无法进步」的瓶颈

核心机制是把"探索"从 **token 级解码噪声**搬到 **参数空间策略扰动**。

1. 每条扰动方向 $\boldsymbol{\epsilon}_k$ 都是**策略级试探**：在 LoRA 空间里换一个"略有不同的身位"去跑完整 rollout，而不是在同一策略下反复丢硬币。
2. 反馈不依赖"这次轨迹对不对"这个二元事件，而依赖"参考答案在本轨迹上下文下的困惑度"这个**连续量**——即使轨迹全错，只要它检索到了把参考答案似然抬高的证据，也会获得有用梯度。这是本文能工作的关键：hard 样本早期 rollout 几乎全错，二元奖励无法区分它们，APL 可以。
3. 因此**采样分布被主动移动**：loss 差分让参数沿"答案更可预测"的方向走，越走越容易采到成功轨迹——等价于把"能力边界"本身作为优化目标往外推。

对照验证（Table: first-order alternatives）：初始策略直接采样 6/50 → 固定轨迹 FO 7/50（几乎没有用）→ RL 16/50（部分有用）→ **本文 23/50**；且 matched budget 下 ZO 多解出的 97 个新样本里只有 36.1% 能被"多采样"解释。这一证据链（PCA + best-of-N + first-order 对照 + 预算匹配）正是三篇对比笔记各自缺的一环：COVE 没有回答"参数通道的训练数据从哪来"，本文回答"参数搜索自己造"；CSB 的尺度无法区分"参数进化"与"上下文适应"，本文的 controlled 对照把参数更新单独拎出来；MetaEvolve 的进化历史合成假设池子里已经有高分/低分候选，本文把"池子为空"的情形直接变成优化问题。

### 深度对比 C：参数级自演化与非参数 skill 演化的互补性

- **COVE 的教训**：非参数（记忆/技能）演化"快、好改、可审计"但**造不出操作能力**；参数演化"深"但**贵、慢、易碎**（API 改名后 40.5%→16.5%）。COVE 的答案是**挥发性路由**。本文的答案可以看作参数通道的"供给端"升级：让参数通道在**没有成功轨迹时也能启动**（ZOTD 是参数内化的数据制造机），并给出"样例级适配 + 全局蒸馏（SFT）"的折中——既不像全参 RL 那样脆，又比纯技能库更深入。两者并非竞争而是**两段流水线**：COVE 决定哪些知识该走参数通道 → 本文的 ZO 轨迹发现负责在通道内把不可采样的能力边界外推 → 之后无论走 COVE 的 KnowledgePO 还是本文的 SFT，都是"把阶段成果巩固进权重"。
- **ContinualSkillBench 的教训**：显式技能库只在需要"可重用过程/精确输出"的任务上有选择性优势，且弱模型会积累碎片化技能。本文在 4B/8B 这种"模型能力较弱"的设定里获得大幅增益（Qwen-3-8B GAIA 23.3→47.5），提示**参数级路径对弱模型可能比技能库维护更稳**——弱模型写不好可复用技能，但梯度仍然工作。互补使用方式：技能库负责"跨任务选择性复用"（精确输出类任务），ZO 参数进化负责"单任务深挖能力边界"，两者各按其位。
- **MetaEvolve 的启示**：元技能是"会进化"的能力本身，本文是"能造出进化所需数据"的能力——把两者串起来就是一个更完整的自进化栈：ZO 轨迹发现（造数据）→ 元技能 RL/SFT（学会改进）→ 推理时进化搜索（OpenEvolve/AlphaEvolve 式利用）。此外本文的 answer perplexity 也可以作为 MetaEvolve 在非代码、无执行信号领域的奖励替代品，值得交叉验证。

### Position in the Field
- **位置**：新方向的开创者——把零阶优化作为 agent 自进化的核心算子，落点是"能力边界"这个此前所有自进化方法回避的死结。
- **演进关系**：`MeZO/ZO-LLM/LOZO（ZO 用于 LLM 微调）` × `WebDancer/SimpleDeepSearcher/SE-Agent（agent 自进化）` → **本文（ZO 用于 agent 自进化）**；同时是 `MetaEvolve（教模型会进化）` 的数据供给补丁；是对 `ContinualSkillBench（质疑进化）` 的参数级应答；与 `COVE（选通道）` 构成"通道内如何外推能力边界"的下一环。
- **后续研究方向**：ZO 发现的轨迹 + RL/preference 后段（论文只做了 SFT）；APL 损失在非检索任务（代码/数学）上的复用；与 COVE 的挥发性路由叠加（易变 API 知识的 ZO 防护）；把 ZO 迭代与 [[SkillRevise_Improving_LLM-Authored_Agent_Skills_via_Trace-Conditioned_Skill_Revision|SkillRevise 式技能修订]] 结合，让技能写入也享受 "loss-guided 参数试探"带来的高信噪比轨迹。

## My Assessment

**8.4/10** — 一篇真正瞄准"能力边界"这一自进化死结的原创工作：用零阶优化在 LoRA 空间主动外推采样分布，配 answer perplexity 稠密损失与并行扰动/查询复用两个工程机制，把"采不到正确轨迹"从无解变成可优化，并对第一性原因（SFT/RL/fixed-FO 为何卡死）给出了数学上清晰的解剖。局限在于按样本的 ZO 开销大、受控对比面窄（主要对 ReAct），以及只演示了 SFT 蒸馏一条下游路径。与 vault 内轨迹采样式自演化、非参数技能演化的笔记并读，能拼出"数据制造→通道路由→元技能"的完整自进化地图。

## Related Papers
- [[COVE_Memory-Parameter_Coordination_LLM_Self-Evolution|COVE: Memory-Parameter Coordination]] — 互补：参数通道的"数据供给端"升级；挥发性路由 × 能力边界外推
- [[ContinualSkillBench_Can_LLM_Agents_Truly_Evolve_Their_Capabilities|ContinualSkillBench]] — 反例补充：CSB 质疑非参数技能进化，本文以参数级对照（PCA/best-of-N）证成"真正的进化"
- [[Teaching_LLMs_to_Self-Evolve_Cultivating_Core_Meta-Skills_with_Reinforcement_Learning|MetaEvolve]] — 互补：元技能教会模型"会进化"，本文教会"无数据时造出进化的数据"
- [[Parametric_Skills|Parametric Skills]] — 相关：参数化技能的持续深化，本文是"参数内化前的数据发现"
- [[AutoSkill_Experience-Driven_Lifelong_Learning_via_Skill_Self-Evolution|AutoSkill]] — 相关：trajectory → skill 自进化的非参数侧对照
- [[Search2Skill_Skill_Distillation_Beyond_Knowledge_Boundaries_Via_Rubric-Based_Reinforcement_Learning|Search2Skill]] — 相关：同样针对"超越知识边界"，rubric-RL 路径 vs 零阶路径

## External Resources
- [arXiv](https://arxiv.org/abs/2608.09292)
- [PDF](https://arxiv.org/pdf/2608.09292)
- [Code (GitHub)](https://github.com/hidk1911/ZOForLLMAgents)
- [Local PDF](2608.09292.pdf)