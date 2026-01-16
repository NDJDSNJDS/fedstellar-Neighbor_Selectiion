# Adaptive Neighbor Selection in Decentralized Federated Learning

![Status](https://img.shields.io/badge/Status-Phase%201%20Complete-success)
![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Focus](https://img.shields.io/badge/Focus-Decentralized%20AI-orange)

## 📖 Overview
This repository presents **Phase 1** of an ongoing research project focused on enhancing **Decentralized Federated Learning (DFL)** systems through adaptive intelligence.

The work extends the **Fedstellar** framework by introducing an **Adaptive Neighbor Selection mechanism**. This enables nodes to autonomously evaluate and prune unreliable peers during training, improving network stability, robustness, and learning reliability under realistic non-ideal conditions.

---

## 🚀 Motivation
In real-world decentralized federated learning environments:
* **Data is Heterogeneous:** Clients have non-IID data distributions.
* **Reliability Varies:** Some nodes may be slow, noisy, or faulty.
* **Conditions Fluctuate:** Network connectivity changes dynamically.

**The Problem:** Most existing DFL frameworks use static neighbor selection, assuming all nodes are equally reliable. This leads to training instability and sensitivity to poisoning attacks.

**🔍 Research Gap Addressed:**
> *The lack of autonomous, adaptive neighbor selection mechanisms in decentralized federated learning frameworks.*

---

## 💡 Contribution (Phase 1)
This phase implements and validates an **Adaptive Neighbor Selection module** with the following capabilities:

### ✅ Key Features Implemented
- [x] **Real-time Monitoring:** Nodes track neighbor performance metrics (e.g., Loss, CPU).
- [x] **Autonomous Pruning:** Automatically cuts connections to "bad" nodes (High Loss).
- [x] **Decentralized Logic:** No central server is required for decision-making.
- [x] **Privacy Preserving:** Decisions are made on metadata, not raw data.

### 🛠️ Technical Changes
* Extended node-level logic in `fedstellar/node.py` to evaluate peer quality.
* Introduced adaptive thresholds: `if neighbor_loss > threshold: disconnect()`.
* Integrated pruning actions directly into the heartbeat protocol.

---

## ⚙️ How It Works
The adaptive mechanism follows a continuous **Listen-Evaluate-Act** cycle:

1.  **Monitor:** Each node maintains a list of connected neighbors and receives periodic heartbeats.
2.  **Evaluate:** The node analyzes the `loss` metric reported by each neighbor.
3.  **Decide:**
    * **Good Neighbor:** Keep connection.
    * **Bad Neighbor:** If `loss > 0.8` (configurable), mark as unreliable.
4.  **Act:** The connection is autonomously **pruned**. The node continues training with a cleaner, more reliable neighborhood.

---

## 📂 Repository Structure
```text
.
├── docs/                 # Project and framework documentation
├── app/                  # Application layer and configuration
├── fedstellar/           # Core Fedstellar framework (Extended)
│   ├── node.py           # 🧠 ADAPTIVE LOGIC (Neighbor Selection)
│   └── ...
├── scripts/              # Deployment and automation scripts
├── verify_logic.py       # Unit test for adaptive algorithm verification
├── README.md             # Project documentation
└── LICENSE
