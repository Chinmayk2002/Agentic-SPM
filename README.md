# Agentic-SPM

Official repository for the paper: **"Agentic-SPM: Overcoming Lexical Bias in LLM-Based Fault Localization via Adversarial Self-Healing and AST Contrastive Analysis"** by Chinmay Kamble and Pranali Sakpal.

---

## 🌟 Overview

Large Language Models (LLMs) have emerged as powerful engines for automated debugging and static fault localization. However, zero-shot LLMs exhibit high vulnerability to superficial textual shifts, relying on identifier names and formatting dead-code to localize faults—a limitation known as **lexical bias**.

**Agentic-SPM** is an adversarial self-healing framework designed to evaluate and mitigate lexical bias in LLM-based fault localization (LLM-FL) setups:
1. **Adversarial Mutator**: Applies Abstract Syntax Tree (AST) mutations—Variable Scope Renaming ($\tau_{Id}$) and Structural Dead-Code Injections ($\tau_{Str}$)—verifying semantic preservation.
2. **Self-Healing Loop**: Deploys a cyclic multi-agent graph topology (Debugger $\to$ Critic $\to$ Reviewer) where a Critic detects lexical prediction divergence and outputs contrastive AST difference prompts to correct the Debugger.
3. **Dynamic Coverage Fallback**: If the agent loop oscillates or exceeds iteration limits, the controller falls back to a custom statement-level Spectrum-Based Fault Localization (SBFL) engine tracing execution using `sys.settrace`.

Our framework raises localization accuracy under mutations from **16.7% to 100.0%** ($p = 0.001953$ under Wilcoxon and McNemar tests, $p < 0.01$).

---

## 📂 Repository Structure

```
.
├── configs/
│   └── config.yaml             # Hyperparameters, model settings, and execution bounds
├── data/
│   ├── baseline_samples/       # Clean & mutated buggy Python programs and paired test suites
│   └── evaluation_results/     # Output logs, metrics JSON, and generated plots
├── scripts/
│   ├── generate_samples.py     # Script compiling the 12-bug benchmark
│   ├── generate_plots.py       # Compiles Q1-grade manuscript vector plots
│   ├── run_baseline.py         # Runs evaluation on zero-shot LLM debbuger baselines
│   └── run_evaluation.py       # Runs the complete Agentic-SPM self-healing evaluations
├── src/
│   ├── agents/                 # Multi-agent implementations (Debugger, Critic, Reviewer)
│   ├── environments/           # Sys.settrace dynamic execution trackers
│   └── spm_generator/          # AST scope variable mapper and mutation generator
├── requirements.txt            # Project dependencies
└── README.md                   # This documentation
```

---

## ⚙️ Installation & Setup

We recommend running in an isolated Conda or Virtual Environment:

```bash
# Create and activate environment
conda create -n agentic_spm python=3.11 -y
conda activate agentic_spm

# Install dependencies
pip install -r requirements.txt
```

Ensure your base LLM (e.g., `Qwen2.5-Coder-7B-Instruct`) is hosted on an OpenAI-compatible SDK endpoint (such as vLLM or Ollama) and configure the base URL in `configs/config.yaml`.

---

## 🚀 Running Experiments

### 1. Compile Dataset & Baseline Samples
Generate the clean and mutated code variants for the 12-bug benchmark:
```bash
python scripts/generate_samples.py
```

### 2. Run Zero-Shot Baseline (RQ1)
Evaluate the zero-shot baseline debugger to observe the lexical bias decay:
```bash
python scripts/run_baseline.py
```

### 3. Run Agentic-SPM Self-Healing Evaluation (RQ2)
Run the complete multi-agent Critic-Reviewer loop along with the coverage fallback tracker:
```bash
python scripts/run_evaluation.py
```

### 4. Regenerate Manuscript Figures
Generate the vectorized print figures (decay curve, sensitivity bar chart, topology flowchart) used in the paper:
```bash
python scripts/generate_plots.py
```

---

## 📊 Experimental Results

| Configuration | Localization Accuracy (%) | Mean Reciprocal Rank (MRR) |
| :--- | :---: | :---: |
| **Clean Baseline** | 100.0% | 1.00 |
| **Mutated Baseline** | 16.7% | 0.17 |
| **Agentic-SPM (Self-Healing)** | **100.0%** | **1.00** |

*Non-parametric significance tests confirm accuracy recovery ($p = 0.001953$, McNemar's exact binomial test & Wilcoxon paired signed-rank test).*

---

## 📖 Citation

If you use this work, please cite our manuscript:

```bibtex
@article{kamble2026agentic,
  author    = {Kamble, Chinmay and Sakpal, Pranali},
  title     = {Agentic-SPM: Overcoming Lexical Bias in LLM-Based Fault Localization via Adversarial Self-Healing and AST Contrastive Analysis},
  journal   = {Preprint},
  year      = {2026}
}
```
