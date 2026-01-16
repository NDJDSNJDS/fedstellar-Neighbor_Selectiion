
import subprocess
import json

# JSON data
nodes_payload = {
    "node0": {"id": 0, "ip": "127.0.0.1", "ipdemo": "127.0.0.1", "port": "5001", "start": True, "role": "aggregator"},
    "node1": {"id": 1, "ip": "127.0.0.1", "ipdemo": "127.0.0.1", "port": "5002", "start": False, "role": "trainer"},
    "node2": {"id": 2, "ip": "127.0.0.1", "ipdemo": "127.0.0.1", "port": "5003", "start": False, "role": "trainer"}
}

payload = {
    "scenario_title": "Curl_Sabotage_Test",
    "scenario_description": "Testing Node 0 Sabotage and Brain Disconnection",
    "federation": "DFL",
    "n_nodes": 3,
    "matrix": [[0, 1, 1], [1, 0, 1], [1, 1, 0]],
    "topology": "fully_connected",
    "simulation": True,
    "docker": False,
    "network_subnet": "172.27.0.0/16",
    "network_gateway": "172.27.0.1",
    "rounds": 2,
    "epochs": 1,
    "dataset": "MNIST",
    "model": "MLP",
    "accelerator": "cpu",
    "nodes": nodes_payload
}

with open("payload.json", "w") as f:
    json.dump(payload, f)

# We need to login first to get a cookie, or we might skip login if we edit app.py temporarily to allow all.
# Let's try to get a cookie with curl.
print("Attempting login and deployment with curl...")
subprocess.run(['curl.exe', '-c', 'cookies.txt', '-d', 'user=admin', '-d', 'password=admin', 'http://127.0.0.1:5000/login'])
subprocess.run(['curl.exe', '-b', 'cookies.txt', '-X', 'POST', '-H', 'Content-Type: application/json', '-d', '@payload.json', 'http://127.0.0.1:5000/scenario/deployment/run'])
print("Commands sent.")
