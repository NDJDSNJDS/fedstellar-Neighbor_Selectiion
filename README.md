Adaptive Neighbor Selection in Decentralized Federated Learning
Overview

This repository presents Phase 1 of an ongoing research project focused on enhancing Decentralized Federated Learning (DFL) systems through adaptive intelligence at the framework level.

The work extends the Fedstellar decentralized federated learning framework by introducing an Adaptive Neighbor Selection mechanism, which enables nodes to autonomously evaluate and prune unreliable peers during training. This improves network stability, robustness, and learning reliability under realistic non-ideal conditions.

Motivation

In real-world decentralized federated learning environments:

Clients have heterogeneous data distributions (non-IID data)

Some nodes may be unreliable, slow, noisy, or faulty

Network conditions vary dynamically

However, most existing DFL frameworks:

Use static neighbor selection

Assume all nodes are equally reliable

Lack adaptive decision-making during training

This can lead to:

Instability in training

Degraded model performance

Sensitivity to faulty or malicious nodes

🔍 Research Gap Addressed (Phase 1)

Lack of adaptive neighbor selection mechanisms in decentralized federated learning frameworks.

Contribution (Phase 1)

This phase implements and validates an Adaptive Neighbor Selection module with the following features:

✅ Key Features Implemented

Real-time monitoring of neighbor performance metrics (e.g., loss)

Automatic identification of underperforming / unreliable nodes

Autonomous pruning of bad neighbors without centralized control

Fully decentralized decision-making

No access to raw data (privacy preserved)

✅ What Changed in Fedstellar

Extended node-level logic to evaluate peer quality

Introduced decision thresholds based on observed loss

Integrated pruning actions directly into node behavior

Added verification through logs and isolated logic testing

This work extends Fedstellar — it does not replace it.

How Adaptive Neighbor Selection Works

Each node maintains a list of connected neighbors

During training, nodes receive periodic signals (e.g., heartbeats / updates)

Each signal is evaluated using performance metrics such as:

Training loss

If a neighbor’s loss exceeds a predefined threshold:

The neighbor is marked as unreliable

The connection is pruned autonomously

Training continues with a more stable and reliable neighborhood

This allows the system to self-organize and adapt to changing conditions.

Why This Matters

Improves robustness in decentralized FL

Mitigates the impact of noisy or faulty clients

Handles realistic non-IID and heterogeneous environments

Maintains privacy by avoiding raw data sharing

Provides a foundation for further adaptive mechanisms

Repository Structure (Phase 1)
.
├── docs/                # Project and framework documentation
├── app/                 # Application layer and configuration
├── fedstellar/          # Core Fedstellar framework (extended)
│   └── node.py          # Adaptive neighbor selection logic integrated here
├── scripts/             # Deployment and verification scripts
├── experiments/         # Logs and validation outputs
├── README.md
└── LICENSE

Validation

The adaptive logic was verified using:

Controlled experiments with unreliable (high-loss) nodes

Log-based evidence showing automatic pruning behavior

Isolated logic testing independent of network conditions

This confirms that:

If the system observes high loss from a neighbor, the adaptive logic will reliably cut the connection.

Current Status

✅ Phase 1 complete: Adaptive Neighbor Selection

🔄 Phase 2 (planned): Adaptive aggregation frequency

🔄 Phase 3 (planned): Adaptive aggregation strategy

Future Work

Quantifying data heterogeneity severity

Adaptive aggregation strategies (weighted aggregation)

Resource-aware aggregation frequency

Full adaptive decentralized FL framework

Experimental evaluation on heterogeneous datasets

Acknowledgements

This work is based on the Fedstellar decentralized federated learning framework and is developed as part of a research internship under academic guidance. Contributions are made with the goal of extending the framework toward adaptive and robust decentralized learning.

Keywords

Federated Learning, Decentralized Federated Learning, Adaptive Systems, Non-IID Data, Robust Learning, Distributed Machine Learning, Fedstellar
