import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

CIRCUITS = ['QFT', 'QAOA Ansatz', 'Random Circuit']
DEPTH_REDUCTION_3Q = [71.429, 73.684, 75.926]
DEPTH_REDUCTION_4Q = [70.968, 69.565, 71.111]
DEPTH_REDUCTION_5Q = [70.732, 66.667, 76.087]

FIDELITY_3Q = [1.840, 1.769, 4.303]
FIDELITY_4Q = [2.787, 2.077, 3.506]
FIDELITY_5Q = [3.783, 2.373, 3.868]

def generate_publication_chart():
    x = np.arange(len(CIRCUITS))
    width = 0.23

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), dpi=300)
    
    colors = ['#003366', '#336699', '#6699CC']

    ax1.bar(x - width, DEPTH_REDUCTION_3Q, width, label='3 Qubits', color=colors[0])
    ax1.bar(x,         DEPTH_REDUCTION_4Q, width, label='4 Qubits', color=colors[1])
    ax1.bar(x + width, DEPTH_REDUCTION_5Q, width, label='5 Qubits', color=colors[2])

    ax1.set_ylabel('Circuit Depth Reduction (%)', fontsize=10, fontweight='bold')
    ax1.set_title('(a) Transpiler Depth Contraction', fontsize=11, fontweight='bold', pad=10)
    ax1.set_xticks(x)
    ax1.set_xticklabels(CIRCUITS, fontsize=9, fontweight='bold')
    ax1.set_ylim(0, 100)
    ax1.grid(axis='y', linestyle='--', alpha=0.4)
    ax1.legend(frameon=True, facecolor='white', edgecolor='none', loc='upper right')

    ax2.bar(x - width, FIDELITY_3Q, width, label='3 Qubits', color=colors[0])
    ax2.bar(x,         FIDELITY_4Q, width, label='4 Qubits', color=colors[1])
    ax2.bar(x + width, FIDELITY_5Q, width, label='5 Qubits', color=colors[2])

    ax2.set_ylabel('Absolute Fidelity Gain (%)', fontsize=10, fontweight='bold')
    ax2.set_title('(b) Hardware-Aware Fidelity Optimization', fontsize=11, fontweight='bold', pad=10)
    ax2.set_xticks(x)
    ax2.set_xticklabels(CIRCUITS, fontsize=9, fontweight='bold')
    ax2.set_ylim(0, 6)
    ax2.grid(axis='y', linestyle='--', alpha=0.4)
    ax2.legend(frameon=True, facecolor='white', edgecolor='none', loc='upper left')

    plt.tight_layout()
    output_path = Path(__file__).resolve().parent.parent/'academic_paper/transpiler_metrics_plot.png'
    plt.savefig(output_path)
    print(f"Two-panel chart generated cleanly at: {output_path}")

if __name__ == '__main__':
    generate_publication_chart()