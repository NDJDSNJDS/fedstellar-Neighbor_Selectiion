
import requests
import time

BASE_URL = "http://127.0.0.1:5000"

def run():
    print("--- Logging in ---")
    session = requests.Session()
    login_response = session.post(f"{BASE_URL}/login", data={"user": "admin", "password": "admin"})
    if login_response.status_code == 200:
        print("Login successful!")
    else:
        print(f"Login failed: {login_response.status_code}")
        return

    print("--- Deploying Scenario ---")
    nodes_payload = {
        "node0": {"id": 0, "ip": "172.27.0.2", "ipdemo": "127.0.0.1", "port": "5001", "start": True, "role": "aggregator"},
        "node1": {"id": 1, "ip": "172.27.0.3", "ipdemo": "127.0.0.1", "port": "5002", "start": False, "role": "trainer"},
        "node2": {"id": 2, "ip": "172.27.0.4", "ipdemo": "127.0.0.1", "port": "5003", "start": False, "role": "trainer"}
    }
    
    payload = {
        "scenario_title": "Manual_Sabotage_Test",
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

    deploy_response = session.post(f"{BASE_URL}/scenario/deployment/run", json=payload)
    print(f"Deploy response status: {deploy_response.status_code}")
    if deploy_response.status_code in [200, 302]:
        print("Scenario Deployed!")
    else:
        print("Deployment failed.")

if __name__ == "__main__":
    run()
