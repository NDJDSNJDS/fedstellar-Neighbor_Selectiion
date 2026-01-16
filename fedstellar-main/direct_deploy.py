
import os
import sys
import argparse
import json
import datetime
import hashlib
from fedstellar.controller import Controller

# Mock args like the ones passed in app.py
class MockArgs:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

def run():
    print("--- Starting Direct Deployment (Bypassing Webserver) ---")
    
    scenario_name = f'fedstellar_DFL_{datetime.datetime.now().strftime("%d_%m_%Y_%H_%M_%S")}'
    config_dir = os.path.join(os.getcwd(), "app", "config")
    log_dir = os.path.join(os.getcwd(), "app", "logs")
    python_path = sys.executable

    # Define nodes
    nodes_payload = [
        {"id": 0, "ip": "127.0.0.1", "ipdemo": "127.0.0.1", "port": 5001, "start": True, "role": "aggregator"},
        {"id": 1, "ip": "127.0.0.1", "ipdemo": "127.0.0.1", "port": 5002, "start": False, "role": "trainer"},
        {"id": 2, "ip": "127.0.0.1", "ipdemo": "127.0.0.1", "port": 5003, "start": False, "role": "trainer"}
    ]

    # Replicate participant files creation from app.py
    scenario_path = os.path.join(config_dir, scenario_name)
    os.makedirs(scenario_path, exist_ok=True)
    
    for node_config in nodes_payload:
        participant_file = os.path.join(scenario_path, f'participant_{node_config["id"]}.json')
        example_file = os.path.join(os.getcwd(), 'fedstellar', 'webserver', 'config', 'participant.json.example')
        
        with open(example_file) as f:
            participant_config = json.load(f)
            
        participant_config['network_args']['ip'] = node_config["ip"]
        participant_config['network_args']['port'] = int(node_config["port"])
        participant_config['device_args']['idx'] = node_config["id"]
        participant_config["device_args"]["start"] = node_config["start"]
        participant_config["device_args"]["role"] = node_config["role"]
        participant_config["scenario_args"]["rounds"] = 2
        participant_config["data_args"]["dataset"] = "MNIST"
        participant_config["model_args"]["model"] = "MLP"
        participant_config["training_args"]["epochs"] = 1
        participant_config["device_args"]["accelerator"] = "cpu"

        with open(participant_file, 'w') as f:
            json.dump(participant_config, f, sort_keys=False, indent=2)

    # Controller Arguments
    args = MockArgs(
        scenario_name=scenario_name,
        config=config_dir,
        logs=log_dir,
        n_nodes=3,
        matrix=[[0, 1, 1], [1, 0, 1], [1, 1, 0]],
        federation="DFL",
        topology="fully_connected",
        simulation=True,
        docker=False,
        env=None,
        webserver=False,
        python=python_path,
        network_subnet="172.27.0.0/16",
        network_gateway="172.27.0.1"
    )

    controller = Controller(args)
    print(f"Starting nodes for scenario: {scenario_name}")
    controller.load_configurations_and_start_nodes()
    print("Nodes started. Waiting 40 seconds for heartbeats and disconnection...")
    import time
    time.sleep(40)
    print("Done. Please check the logs.")

if __name__ == "__main__":
    run()
