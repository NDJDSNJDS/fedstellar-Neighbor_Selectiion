
import subprocess
import time
import os
import sys
import json
import shutil
import datetime
from threading import Thread

def monitor_stream(stream, prefix, stop_event):
    for line in iter(stream.readline, ''):
        if stop_event[0]: break
        l = line.strip()
        if l:
            print(f"[{prefix}] {l}")
            if "[BRAIN]" in l:
                print(f"\n!!! SUCCESS: DISCONNECTION DETECTED IN {prefix} !!!\n")
                stop_event[0] = True

def run():
    print("--- Starting STRESS TEST Verification ---")
    scenario_name = "stress_test"
    root_dir = os.path.abspath(os.getcwd())
    config_dir = os.path.join(root_dir, "app", "config", scenario_name)
    python_path = sys.executable

    if os.path.exists(config_dir):
        shutil.rmtree(config_dir)
    os.makedirs(config_dir, exist_ok=True)
    
    node_configs = []
    for i in range(2):
        participant_file = os.path.join(config_dir, f'participant_{i}.json')
        example_file = os.path.join(root_dir, 'fedstellar', 'webserver', 'config', 'participant.json.example')
        with open(example_file) as f:
            cfg = json.load(f)
        cfg['network_args']['ip'] = "127.0.0.1"
        cfg['network_args']['port'] = 6001 + i
        cfg['device_args']['idx'] = i
        cfg["device_args"]["start"] = (i == 0)
        cfg["scenario_args"]["name"] = scenario_name
        cfg["scenario_args"]["n_nodes"] = 2
        cfg["scenario_args"]["rounds"] = 1
        cfg["data_args"]["dataset"] = "MNIST"
        cfg["model_args"]["model"] = "MLP"
        cfg["training_args"]["epochs"] = 1
        cfg['network_args']['neighbors'] = f"127.0.0.1:{6001 + (1-i)}"
        cfg['tracking_args']['log_dir'] = os.path.join(root_dir, "app", "logs")
        cfg['tracking_args']['config_dir'] = os.path.join(root_dir, "app", "config")
        with open(participant_file, 'w') as f:
            json.dump(cfg, f, indent=2)
        node_configs.append(participant_file)

    os.environ["FEDSTELLAR_ROOT"] = root_dir
    os.environ["PYTHONUNBUFFERED"] = "1"
    
    procs = []
    stop_event = [False]
    
    print("Starting Node 0...")
    p0 = subprocess.Popen([python_path, "-u", "fedstellar/node_start.py", node_configs[0]], 
                         cwd=root_dir, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    procs.append(p0)
    
    print("Starting Node 1...")
    p1 = subprocess.Popen([python_path, "-u", "fedstellar/node_start.py", node_configs[1]], 
                         cwd=root_dir, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    procs.append(p1)

    t0 = Thread(target=monitor_stream, args=(p0.stdout, "NODE_0", stop_event))
    t1 = Thread(target=monitor_stream, args=(p1.stdout, "NODE_1", stop_event))
    t0.start()
    t1.start()

    print("\nMonitoring... (Timeout 180s)")
    start_time = time.time()
    while time.time() - start_time < 180 and not stop_event[0]:
        time.sleep(1)

    print("\nFinal Cleanup...")
    stop_event[0] = True
    for p in procs:
        p.terminate()
    print("Test finished.")

if __name__ == "__main__":
    run()
