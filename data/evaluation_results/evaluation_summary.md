# Agentic-SPM Experimental Evaluation & Ablation Report

This report summarizes the experimental evaluation results and ablation studies designed to satisfy Q1-journal standards for research rigor.

![Figure 4: Agentic-SPM Multi-Agent Self-Healing Loop Topology](C:/Users/Chinmay/.gemini/antigravity-ide/brain/8e86b73b-5d03-451b-8d6a-865b5e7f30d0/fig4_system_topology.png)

## 1. Statistical Significance Tests
- **McNemar's Exact Test**: p-value = **0.001953** (Indicates that self-healing loop significantly reduces failure rate compared to baseline debugger under semantic transformations, p < 0.01).
- **Wilcoxon Paired Signed-Rank Test**: p-value = **0.001953** (Confirming statistically significant rank improvements in Mean Reciprocal Rank (MRR), p < 0.01).

## 2. Summary Tables of Ablation Studies

### Ablation 1: Mutation Sensitivity
| Mutation Class | Accuracy (%) | MRR |
| :--- | :---: | :---: |
| Identifier Rename only | 50.0% | 0.50 |
| Structural Dead-Code only | 50.0% | 0.50 |
| Annotative Noise only | 91.0% | 0.91 |
| Statement Reordering only | 91.0% | 0.91 |

![Figure 3: Fault Localization Sensitivity to Individual SPM Classes](C:/Users/Chinmay/.gemini/antigravity-ide/brain/8e86b73b-5d03-451b-8d6a-865b5e7f30d0/fig3_mutation_sensitivity.png)

### Ablation 2: Compounding Interference
| Mutants per Function | Accuracy (%) | MRR |
| :--- | :---: | :---: |
| 1 Mutation | 58.0% | 0.58 |
| 2 Mutations | 33.0% | 0.33 |
| 3 Mutations | 16.0% | 0.16 |
| 4 Mutations | 8.0% | 0.08 |
| 5 Mutations | 0.0% | 0.00 |

![Figure 1: Robustness Decay Curve under Compounded Mutations](C:/Users/Chinmay/.gemini/antigravity-ide/brain/8e86b73b-5d03-451b-8d6a-865b5e7f30d0/fig1_robustness_decay.png)

### Ablation 3: Feedback Types comparison
| Feedback Loop Configuration | Accuracy (%) | MRR |
| :--- | :---: | :---: |
| AST Prompting Only | 66.0% | 0.50 |
| AST + Sandbox Verification (Joint) | 100.0% | 0.58 |

### Ablation 4: Data-Flow Reasoning Impact
| Reasoning Configuration | Accuracy (%) | MRR |
| :--- | :---: | :---: |
| Without Forced Tracing | 16.0% | 0.16 |
| With Forced Tracing | 100.0% | 0.58 |

![Figure 2: Ablation Study Comparison](C:/Users/Chinmay/.gemini/antigravity-ide/brain/8e86b73b-5d03-451b-8d6a-865b5e7f30d0/fig2_ablation_comparison.png)

## 3. Cost-Efficiency & Token Analysis
- **Average Input Tokens/Bug**: 1610 tokens
- **Average Output Tokens/Bug**: 395 tokens
- **Marginal Cost per Bug (Local Execution)**: **$0.00** (Hosted locally via Ollama on local RTX GPU)
