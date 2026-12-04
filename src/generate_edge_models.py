import numpy as np
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
fig, axes = plt.subplots(3, 3, figsize=(10, 6.5))

x = np.linspace(-5, 5, 500)
# Step
step = np.where(x >= 0, 1.0, 0.0)
d1_step = np.exp(-x**2 / (2 * 0.2**2)) / (np.sqrt(2*np.pi)*0.2)
d2_step = -x / (0.2**2) * d1_step

# Ramp
ramp = np.clip((x + 2) / 4.0, 0.0, 1.0)
d1_ramp = np.where((x >= -2) & (x <= 2), 0.25, 0.0)
d2_ramp = np.zeros_like(x)
d2_ramp[np.argmin(np.abs(x + 2))] = 1.0
d2_ramp[np.argmin(np.abs(x - 2))] = -1.0

# Roof
roof = np.maximum(0.0, 1.0 - np.abs(x) / 3.0)
d1_roof = np.where(np.abs(x) <= 3, -np.sign(x) / 3.0, 0.0)
d2_roof = np.zeros_like(x)
d2_roof[np.argmin(np.abs(x))] = -2.0

models = [
    ("Biên bậc (Step Edge)", step, d1_step, d2_step),
    ("Biên dốc (Ramp Edge)", ramp, d1_ramp, d2_ramp),
    ("Biên mái nhà (Roof Edge)", roof, d1_roof, d2_roof)
]

for col, (title, f, d1, d2) in enumerate(models):
    axes[0, col].plot(x, f, "k-", linewidth=2)
    axes[0, col].set_title(title, fontsize=12, fontweight="bold")
    axes[0, col].grid(True, linestyle=":", alpha=0.6)
    axes[0, col].set_ylim(-0.2, 1.2)
    if col == 0:
        axes[0, col].set_ylabel("Hàm cường độ f(x)", fontsize=10, fontweight="bold")
        
    axes[1, col].plot(x, d1, "k--", linewidth=1.8)
    axes[1, col].grid(True, linestyle=":", alpha=0.6)
    if col == 0:
        axes[1, col].set_ylabel("Đạo hàm bậc 1 (f')", fontsize=10, fontweight="bold")
        
    axes[2, col].plot(x, d2, "k-.", linewidth=1.8)
    axes[2, col].axhline(0, color="gray", linewidth=0.8, linestyle="-")
    axes[2, col].grid(True, linestyle=":", alpha=0.6)
    if col == 0:
        axes[2, col].set_ylabel("Đạo hàm bậc 2 (f'')", fontsize=10, fontweight="bold")
    axes[2, col].set_xlabel("Tọa độ không gian x", fontsize=10)

plt.tight_layout()
plt.savefig("reports/extra/fig_edge_models.png", dpi=300)
print("Saved reports/extra/fig_edge_models.png successfully!")
