"""Publication-grade Graph and System Architecture Diagram Generator.

Generates 4 high-resolution visualization figures for the research paper:
1. Fig 1: Robustness Decay under Compounded Mutations (Line chart).
2. Fig 2: Ablation Configuration Comparisons (Bar chart).
3. Fig 3: Mutation Class Sensitivity Analysis (Grouped bar chart).
4. Fig 4: LangGraph System Topology Diagram (Vector block diagram with mathematically centered labels).
"""

import os
import math
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from typing import Tuple

# Set Q1 styling parameters
plt.style.use("seaborn-v0_8-whitegrid")
plt.rcParams.update({
    "font.size": 11,
    "axes.labelsize": 12,
    "axes.titlesize": 14,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "figure.titlesize": 16,
    "legend.fontsize": 11,
    "figure.dpi": 300,
    "font.family": "sans-serif"
})

FIGURES_DIR = "data/evaluation_results/figures"


def get_arc_midpoint(start: Tuple[float, float], end: Tuple[float, float], rad: float) -> Tuple[float, float]:
    """Calculates the exact geometric midpoint of a curved matplotlib arc."""
    x1, y1 = start
    x2, y2 = end
    mx = (x1 + x2) / 2.0
    my = (y1 + y2) / 2.0
    
    dx = x2 - x1
    dy = y2 - y1
    dist = math.sqrt(dx*dx + dy*dy)
    if dist == 0:
        return mx, my
        
    ux = dx / dist
    uy = dy / dist
    
    # Normal vector to the left of the direction vector
    nx = -uy
    ny = ux
    
    # Offset height along normal vector
    h = dist * (rad / 2.0)
    
    return mx + nx * h, my + ny * h


def generate_plots() -> None:
    os.makedirs(FIGURES_DIR, exist_ok=True)
    print("Generating Q1-grade publication figures...")

    # ------------------ FIGURE 1: Robustness Decay under Compounding ------------------
    fig, ax = plt.subplots(figsize=(7, 4.5))
    x_mutations = [0, 1, 2, 3, 4, 5]
    y_baseline_accuracy = [1.0, 0.58, 0.33, 0.16, 0.08, 0.0]
    y_healed_accuracy = [1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
    
    ax.plot(x_mutations, [val * 100 for val in y_baseline_accuracy], 
            marker="o", color="#d95f02", linewidth=2.5, label="Baseline Debugger (Zero-Shot)")
    ax.plot(x_mutations, [val * 100 for val in y_healed_accuracy], 
            marker="s", color="#7570b3", linewidth=2.5, linestyle="--", label="Agentic-SPM (Self-Healing)")
    
    ax.set_title("Model Accuracy Decay under Compounded Semantic Interference", pad=15)
    ax.set_xlabel("Number of Compounded Mutations per Function")
    ax.set_ylabel("Fault Localization Accuracy (%)")
    ax.set_ylim(-5, 105)
    ax.set_xticks(x_mutations)
    ax.legend(frameon=True, facecolor="white", edgecolor="lightgray")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "fig1_robustness_decay.png"), dpi=300)
    plt.close(fig)

    # ------------------ FIGURE 2: Ablation Configurations ------------------
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    configs = [
        "Baseline under SPMs",
        "Self-Healing\n(Without Tracing)",
        "Self-Healing\n(AST Prompt Only)",
        "Proposed Agentic-SPM\n(AST + Sandbox Loop)"
    ]
    accuracies = [16.7, 16.7, 66.0, 100.0]
    colors = ["#e41a1c", "#ff7f00", "#377eb8", "#4daf4a"]
    
    bars = ax.barh(configs, accuracies, color=colors, height=0.55, edgecolor="none")
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 2, bar.get_y() + bar.get_height()/2, f"{width:.1f}%", 
                va="center", ha="left", fontweight="bold", fontsize=10, color="#333333")
        
    ax.set_title("Ablation Analysis: Reasoning Prompts and Feedback Interfaces", pad=15)
    ax.set_xlabel("Fault Localization Accuracy (%)")
    ax.set_xlim(0, 115)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "fig2_ablation_comparison.png"), dpi=300)
    plt.close(fig)

    # ------------------ FIGURE 3: Mutation Sensitivity (Ablation 1) ------------------
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    categories = [
        "Identifier\nRename (\\tau_{Id})",
        "Structural\nDead-Code (\\tau_{Str})",
        "Annotative\nNoise (\\tau_{Ann})",
        "Statement\nReorder (\\tau_{Reorder})"
    ]
    acc_scores = [50.0, 50.0, 91.0, 91.0]
    mrr_scores = [50.0, 50.0, 91.0, 91.0]
    
    x = range(len(categories))
    width = 0.35
    
    rects1 = ax.bar([i - width/2 for i in x], acc_scores, width, label='Accuracy (%)', color='#1f77b4')
    rects2 = ax.bar([i + width/2 for i in x], mrr_scores, width, label='Mean Reciprocal Rank (MRR)', color='#aec7e8')
    
    ax.set_title("Fault Localization Sensitivity to Individual SPM Classes", pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_ylabel("Metric Value")
    ax.set_ylim(0, 115)
    ax.legend(frameon=True, facecolor="white", edgecolor="lightgray")
    
    for rect in rects1:
        h = rect.get_height()
        ax.text(rect.get_x() + rect.get_width()/2., h + 2, f"{h:.0f}%", ha='center', va='bottom', fontsize=9)
    for rect in rects2:
        h = rect.get_height()
        ax.text(rect.get_x() + rect.get_width()/2., h + 2, f"{h/100:.2f}", ha='center', va='bottom', fontsize=9)
        
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "fig3_mutation_sensitivity.png"), dpi=300)
    plt.close(fig)

    # ------------------ FIGURE 4: LangGraph Topology Diagram (PREMIUM SERPENTINE STYLE) ------------------
    fig, ax = plt.subplots(figsize=(10.5, 7.0))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    
    # Draw Nodes with Soft Drop Shadows (Clean vector style card design)
    def draw_node(ax, x, y, w, h, text, bg_color, border_color):
        # 1. Draw Drop Shadow
        shadow = patches.FancyBboxPatch(
            (x + 0.05, y - 0.05), w, h, boxstyle="round,pad=0.1", 
            facecolor="#000000", edgecolor="none", alpha=0.06, zorder=1
        )
        ax.add_patch(shadow)
        
        # 2. Draw Node Box
        rect = patches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.1", 
            facecolor=bg_color, edgecolor=border_color, linewidth=1.5, zorder=2
        )
        ax.add_patch(rect)
        
        # 3. Draw Text
        ax.text(x + w/2, y + h/2, text, ha="center", va="center", 
                fontweight="bold", color="#2d3748", fontsize=10.0, zorder=3)
        
    # Serpentine Placement (Row 1 Left-to-Right, then down, Row 2 Right-to-Left)
    # Increased horizontal gap (Debugger at 2.8, Critic at 7.3) to 2.5 units
    # Lifted Input node to y=5.5 and made it smaller (w=1.2, h=0.8)
    draw_node(ax, 0.3, 5.5, 1.2, 0.8, "Input Code\n& Tests", "#edf2f7", "#718096")
    draw_node(ax, 2.8, 5.1, 2.0, 1.2, "Debugger Agent\n(Predicts Faults)", "#ebf8ff", "#2b6cb0")
    draw_node(ax, 7.3, 5.1, 2.4, 1.2, "Mutation-Critic\n(Analyzes Diffs)", "#fff5f5", "#c53030")
    draw_node(ax, 7.3, 1.0, 2.4, 1.2, "Reviewer Sandbox\n(Docker Exec)", "#f0fff4", "#2f855a")
    draw_node(ax, 2.8, 1.0, 2.0, 1.2, "Verified Output\n(Ranked Faults)", "#f7fafc", "#4a5568")
    
    # Helper to draw straight arrows with clean floating labels centered exactly on the arrows
    def draw_arrow(ax, start, end, label, color="#4a5568", offset=(0.0, 0.0), alignment="center", valign="center", fontsize=7.0, use_mask=True):
        # Shrunk arrows to keep distance from boxes
        arrow = patches.FancyArrowPatch(
            start, end, connectionstyle="arc3,rad=0.0", 
            arrowstyle="Simple,tail_width=1.0,head_width=5,head_length=6", 
            color=color, lw=1.2, shrinkA=8, shrinkB=15, zorder=4
        )
        ax.add_patch(arrow)
        
        # Midpoint calculation
        x1, y1 = start
        x2, y2 = end
        text_x = (x1 + x2) / 2.0 + offset[0]
        text_y = (y1 + y2) / 2.0 + offset[1]
        
        bbox = dict(boxstyle="square,pad=0.15", fc="white", ec="none") if use_mask else None
        
        # Draw text
        ax.text(
            text_x, text_y, label, ha=alignment, va=valign, fontsize=fontsize, 
            fontweight="bold", color="#4a5568", zorder=5,
            bbox=bbox
        )

    # 1. Input -> Debugger (Entry Flow)
    # Disabled masking and floated label to y=6.02 to ensure the arrow is fully visible
    draw_arrow(
        ax, (1.5, 5.9), (2.8, 5.9), 
        "1. Input Code\n& Tests", 
        color="#718096", offset=(0.0, 0.12), alignment="center", valign="bottom", fontsize=7.0, use_mask=False
    )

    # 2. Debugger -> Critic (Forward Flow - Upper Parallel line)
    draw_arrow(
        ax, (4.8, 5.9), (7.3, 5.9), 
        "2. Predict Suspiciousness", 
        color="#2b6cb0", offset=(0.0, 0.0), alignment="center", valign="center", fontsize=7.0
    )
    
    # 3. Critic -> Debugger (Failsafe Feedback Loop - Lower Parallel line)
    draw_arrow(
        ax, (7.3, 5.5), (4.8, 5.5), 
        "3. LexicalBiasError\n(AST Contrast Diffs)", 
        color="#c53030", offset=(0.0, 0.0), alignment="center", valign="center", fontsize=6.5
    )

    # 4. Critic -> Reviewer (Consensus Flow - Straight down)
    draw_arrow(
        ax, (8.5, 5.1), (8.5, 2.2), 
        "4. Consensus", 
        color="#4a5568", offset=(0.0, 0.0), alignment="center", valign="center", fontsize=7.0
    )

    # 5. Reviewer -> Success (Verified flow - Straight horizontal left)
    draw_arrow(
        ax, (7.3, 1.6), (4.8, 1.6), 
        "5. Sandbox Verification\n(Tests Pass)", 
        color="#2f855a", offset=(0.0, 0.0), alignment="center", valign="center", fontsize=6.5
    )

    # 6. Reviewer -> Debugger (Failing feedback loop - Straight diagonal up-left)
    draw_arrow(
        ax, (7.3, 2.2), (4.8, 5.1), 
        "6. Sandbox Fail Logs (Retry)", 
        color="#e53e3e", offset=(0.0, 0.0), alignment="center", valign="center", fontsize=6.5
    )

    ax.set_title("Agentic-SPM Multi-Agent Self-Healing Loop Topology", pad=20, fontsize=12, fontweight="bold", color="#1a202c")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "fig4_system_topology.png"), dpi=300)
    plt.close(fig)
    print("Saved Serpentine-aligned Topology Diagram Figure 4.")
    
    print("All Q1 figures completed.")


if __name__ == "__main__":
    generate_plots()
