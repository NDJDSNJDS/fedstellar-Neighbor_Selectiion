# test_brain_logic.py

print("\n[TEST] Starting Adaptive Neighbor Selection Logic Test\n")

try:
    from fedstellar.node import Node
except ImportError as e:
    print("[ERROR] Could not import Node:", e)
    exit(1)

# 1. Create dummy node
node = Node(
    node_id="fedstellar_node_test",
    role="worker",
    neighbors={}
)

print("[TEST] Dummy node created")

# 2. Simulate a neighbor connection
fake_neighbor_id = "fedstellar_node_0"

node.neighbors[fake_neighbor_id] = {
    "loss": 0.1,
    "cpu": 10
}

print(f"[TEST] Fake neighbor '{fake_neighbor_id}' added")

# 3. Simulate bad heartbeat signal
heartbeat = {
    "id": fake_neighbor_id,
    "loss": 0.95,   # HIGH LOSS → should trigger pruning
    "cpu": 10
}

print("[TEST] Sending bad heartbeat signal:", heartbeat)

# This method name may vary slightly in your codebase
if hasattr(node, "update_neighbor_metrics"):
    node.update_neighbor_metrics(heartbeat)
elif hasattr(node, "process_heartbeat"):
    node.process_heartbeat(heartbeat)
else:
    print("[ERROR] No heartbeat processing method found in Node class")
    exit(1)

# 4. Verify result
if fake_neighbor_id not in node.neighbors:
    print("\nSUCCESS: LOGIC VERIFIED. ADAPTIVE SELECTION WORKS ✂️")
else:
    print("\nFAILURE: Neighbor was NOT pruned")
