#!/usr/bin/env python3
"""
Phase 1 Direct Verification Test
Tests the Neighbor Selection algorithm using direct Python processes (no Docker)
"""

import subprocess
import time
import json
import sys
import os
import shutil

def kill_python_processes():
    """Kill all Python processes"""
    print("🔍 Checking for existing Python processes...")
    # Don't kill all python processes as it would kill this script
    # subprocess.run("taskkill /F /IM python.exe", shell=True, capture_output=True)
    # time.sleep(2)
    print("  ✅ Skipping process cleanup (will start fresh nodes)")

def setup_scenario():
    """Setup 3-node scenario configuration"""
    print("📋 Setting up scenario configuration...")
    
    scenario_name = "phase1_direct_test"
    root_dir = os.path.abspath(os.getcwd())
    config_dir = os.path.join(root_dir, "app", "config", scenario_name)
    
    # Clean and create config directory
    if os.path.exists(config_dir):
        shutil.rmtree(config_dir)
    os.makedirs(config_dir, exist_ok=True)
    
    # Create configs for 3 nodes
    example_file = os.path.join(root_dir, 'fedstellar', 'webserver', 'config', 'participant.json.example')
    
    node_configs = []
    for i in range(3):
        participant_file = os.path.join(config_dir, f'participant_{i}.json')
        
        with open(example_file) as f:
            cfg = json.load(f)
        
        # Node 0: Aggregator with high loss (sabotaged)
        # Node 1: Trainer with normal loss
        # Node 2: Trainer with normal loss
        cfg['network_args']['ip'] = "127.0.0.1"
        cfg['network_args']['port'] = 6001 + i
        cfg['device_args']['idx'] = i
        cfg['device_args']['start'] = (i == 0)  # Only node 0 starts learning
        cfg['device_args']['role'] = 'aggregator' if i == 0 else 'trainer'
        cfg["scenario_args"]["name"] = scenario_name
        cfg["scenario_args"]["n_nodes"] = 3
        cfg["scenario_args"]["rounds"] = 2
        cfg["data_args"]["dataset"] = "MNIST"
        cfg["model_args"]["model"] = "MLP"
        cfg["training_args"]["epochs"] = 1
        
        # Set up neighbors (fully connected)
        neighbors = []
        for j in range(3):
            if j != i:
                neighbors.append(f"127.0.0.1:{6001 + j}")
        cfg['network_args']['neighbors'] = " ".join(neighbors)
        
        cfg['tracking_args']['log_dir'] = os.path.join(root_dir, "app", "logs")
        cfg['tracking_args']['config_dir'] = os.path.join(root_dir, "app", "config")
        
        with open(participant_file, 'w') as f:
            json.dump(cfg, f, indent=2)
        
        node_configs.append(participant_file)
        
        loss_type = "HIGH LOSS (SABOTAGED)" if i == 0 else "normal loss"
        role = "aggregator" if i == 0 else "trainer"
        print(f"  ✅ Node {i}: {role}, port {6001+i}, {loss_type}")
    
    return node_configs

def start_nodes(node_configs):
    """Start all nodes"""
    print("\n🚀 Starting nodes...")
    
    root_dir = os.path.abspath(os.getcwd())
    python_path = os.path.join(root_dir, 'venv', 'Scripts', 'python.exe')
    
    processes = []
    for i, config_file in enumerate(node_configs):
        log_file = open(f'node_{i}_output.log', 'w')
        
        proc = subprocess.Popen(
            [python_path, '-u', 'fedstellar/node_start.py', config_file],
            cwd=root_dir,
            stdout=log_file,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == 'win32' else 0
        )
        
        processes.append((proc, log_file))
        print(f"  ✅ Node {i} started (PID: {proc.pid})")
        time.sleep(2)  # Stagger starts
    
    print("  ⏳ Waiting 10 seconds for nodes to initialize...")
    time.sleep(10)
    
    return processes

def monitor_node_1():
    """Monitor Node 1 logs for evidence"""
    print("\n🔎 MONITORING NODE 1 LOGS FOR 90 SECONDS...")
    print("=" * 80)
    
    found_receiver = False
    found_sabotage = False
    found_brain = False
    
    log_file = 'node_1_output.log'
    start_time = time.time()
    last_position = 0
    
    while time.time() - start_time < 90:
        try:
            if os.path.exists(log_file):
                with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                    f.seek(last_position)
                    new_lines = f.readlines()
                    last_position = f.tell()
                    
                    for line in new_lines:
                        line = line.strip()
                        
                        # Check for connection evidence
                        if '[RECIEVER]' in line or '[RECEIVER]' in line:
                            print(f"🔗 CONNECTION: {line}")
                            found_receiver = True
                        
                        # Check for sabotage evidence
                        if 'Loss=0.95' in line or 'loss=0.95' in line or 'Loss=0.5' in line:
                            if '0.95' in line or '0.5' in line:
                                print(f"📊 LOSS REPORT: {line}")
                                if '0.95' in line:
                                    found_sabotage = True
                        
                        # Check for disconnection evidence
                        if '[BRAIN]' in line:
                            print(f"🧠 BRAIN EVENT: {line}")
                            if '✂️' in line or 'Cutting connection' in line:
                                found_brain = True
        
        except Exception as e:
            pass
        
        if found_brain:
            break
        
        time.sleep(2)
    
    print("=" * 80)
    
    # Print results
    print("\n📊 VERIFICATION RESULTS:")
    print(f"  {'✅' if found_receiver else '❌'} Connection Evidence ([RECIEVER])")
    print(f"  {'✅' if found_sabotage else '❌'} Sabotage Evidence (Loss=0.95)")
    print(f"  {'✅' if found_brain else '❌'} Disconnection Evidence ([BRAIN] ✂️)")
    
    if found_brain:
        print("\n" + "=" * 80)
        print("🎉 " * 20)
        print("SUCCESS: PHASE 1 COMPLETED".center(80))
        print("THE NEIGHBOR SELECTION ALGORITHM IS WORKING!".center(80))
        print("🎉 " * 20)
        print("=" * 80)
        return True
    else:
        print("\n⚠️  Phase 1 incomplete - disconnection not detected in 90 seconds")
        print("💡 The algorithm may need more time or higher loss threshold")
        return False

def cleanup(processes):
    """Cleanup all processes"""
    print("\n🧹 Cleaning up...")
    for proc, log_file in processes:
        try:
            proc.terminate()
            proc.wait(timeout=5)
        except:
            try:
                proc.kill()
            except:
                pass
        try:
            log_file.close()
        except:
            pass
    
    # Final cleanup
    subprocess.run("taskkill /F /IM python.exe", shell=True, capture_output=True)
    print("  ✅ Cleanup complete")

def main():
    """Main execution"""
    print("\n" + "=" * 80)
    print("PHASE 1 DIRECT VERIFICATION TEST".center(80))
    print("Testing Neighbor Selection Algorithm (No Docker)".center(80))
    print("=" * 80 + "\n")
    
    processes = []
    
    try:
        # Step 1: Clean
        print("STEP 1: FORCE CLEAN")
        print("-" * 80)
        kill_python_processes()
        print()
        
        # Step 2: Setup
        print("STEP 2: SETUP SCENARIO")
        print("-" * 80)
        node_configs = setup_scenario()
        print()
        
        # Step 3: Start Nodes
        print("STEP 3: START NODES")
        print("-" * 80)
        processes = start_nodes(node_configs)
        print()
        
        # Step 4: Monitor
        print("STEP 4: THE EVIDENCE HUNT")
        print("-" * 80)
        success = monitor_node_1()
        
        return success
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        return False
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        if processes:
            cleanup(processes)

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        sys.exit(1)
