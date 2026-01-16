#!/usr/bin/env python3
"""
Phase 1 Verification Test
Tests the Neighbor Selection algorithm by:
1. Cleaning up stuck processes and containers
2. Starting fresh Controller
3. Deploying 3-node fully connected scenario
4. Monitoring for connection/disconnection evidence
"""

import subprocess
import time
import requests
import json
import sys
import os

def run_command(cmd, shell=True, capture=True):
    """Run a command and return output"""
    try:
        if capture:
            result = subprocess.run(cmd, shell=shell, capture_output=True, text=True, timeout=30)
            return result.returncode, result.stdout, result.stderr
        else:
            result = subprocess.run(cmd, shell=shell, timeout=30)
            return result.returncode, "", ""
    except subprocess.TimeoutExpired:
        return -1, "", "Command timed out"
    except Exception as e:
        return -1, "", str(e)

def kill_port_5000():
    """Kill any process listening on port 5000"""
    print("🔍 Checking for processes on port 5000...")
    code, stdout, stderr = run_command("netstat -ano | findstr :5000")
    
    if code == 0 and stdout:
        lines = stdout.strip().split('\n')
        pids = set()
        for line in lines:
            parts = line.split()
            if len(parts) >= 5:
                pid = parts[-1]
                if pid.isdigit():
                    pids.add(pid)
        
        for pid in pids:
            print(f"  💀 Killing PID {pid} on port 5000...")
            run_command(f"taskkill /F /PID {pid}", capture=False)
    else:
        print("  ✅ Port 5000 is free")

def kill_docker_containers():
    """Kill any fedstellar_node_* containers"""
    print("🔍 Checking for fedstellar Docker containers...")
    code, stdout, stderr = run_command("docker ps -a --filter name=fedstellar_node_ --format {{.Names}}")
    
    if code == 0 and stdout.strip():
        containers = stdout.strip().split('\n')
        for container in containers:
            if container:
                print(f"  💀 Removing container {container}...")
                run_command(f"docker rm -f {container}", capture=False)
    else:
        print("  ✅ No fedstellar containers found")

def start_controller():
    """Start the Controller"""
    print("🚀 Starting Controller...")
    
    # Start controller in background using Popen
    cwd = os.path.abspath(os.getcwd())
    python_path = os.path.join(cwd, 'venv', 'Scripts', 'python.exe')
    
    log_file = open('controller_log.txt', 'w')
    controller_process = subprocess.Popen(
        [python_path, 'app/main.py', '--webserver'],
        cwd=cwd,
        stdout=log_file,
        stderr=subprocess.STDOUT,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == 'win32' else 0
    )
    
    print(f"  📝 Controller PID: {controller_process.pid}")
    print("  ⏳ Waiting 15 seconds for Controller to initialize...")
    time.sleep(15)
    
    # Verify controller is running
    try:
        response = requests.get("http://127.0.0.1:5000", timeout=5)
        print(f"  ✅ Controller is running (status: {response.status_code})")
        return True, controller_process
    except Exception as e:
        print(f"  ❌ Controller failed to start: {e}")
        return False, None

def deploy_scenario():
    """Deploy 3-node fully connected scenario"""
    print("📡 Deploying 3-node fully connected scenario...")
    
    scenario_config = {
        "scenario_name": "phase1_test",
        "simulation": True,
        "federation": "DFL",
        "topology": "fully_connected",
        "nodes": [
            {
                "id": "node_0",
                "ip": "127.0.0.1",
                "port": 6001,
                "role": "aggregator",
                "malicious": False,
                "loss": 0.5
            },
            {
                "id": "node_1",
                "ip": "127.0.0.1",
                "port": 6002,
                "role": "trainer",
                "malicious": False,
                "loss": 0.5
            },
            {
                "id": "node_2",
                "ip": "127.0.0.1",
                "port": 6003,
                "role": "trainer",
                "malicious": True,
                "loss": 0.95
            }
        ],
        "rounds": 2,
        "epochs": 1,
        "dataset": "MNIST",
        "model": "MLP"
    }
    
    try:
        response = requests.post(
            "http://127.0.0.1:5000/scenario/deploy",
            json=scenario_config,
            timeout=30
        )
        
        if response.status_code == 200:
            print(f"  ✅ Scenario deployed successfully")
            print(f"  📋 Response: {response.json()}")
            return True
        else:
            print(f"  ❌ Deployment failed: {response.status_code}")
            print(f"  📋 Response: {response.text}")
            return False
    except Exception as e:
        print(f"  ❌ Deployment error: {e}")
        return False

def monitor_logs():
    """Monitor node_1 logs for evidence"""
    print("\n🔎 MONITORING NODE 1 LOGS FOR 90 SECONDS...")
    print("=" * 80)
    
    start_time = time.time()
    found_brain = False
    found_receiver = False
    found_sabotage = False
    
    # Wait a bit for containers to start
    time.sleep(10)
    
    # Try to get docker logs
    while time.time() - start_time < 90:
        code, stdout, stderr = run_command("docker logs fedstellar_node_1 2>&1")
        
        if code == 0 and stdout:
            lines = stdout.split('\n')
            for line in lines:
                # Check for evidence
                if '[RECIEVER]' in line or '[RECEIVER]' in line:
                    print(f"🔗 CONNECTION: {line.strip()}")
                    found_receiver = True
                
                if '[BRAIN]' in line and '✂️' in line:
                    print(f"✂️  DISCONNECTION: {line.strip()}")
                    found_brain = True
                
                if 'Loss=0.95' in line or 'loss=0.95' in line:
                    print(f"🎯 SABOTAGE DETECTED: {line.strip()}")
                    found_sabotage = True
        
        if found_brain:
            break
        
        time.sleep(5)
    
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
        print("\n⚠️  Phase 1 incomplete - disconnection not detected yet")
        return False

def main():
    """Main execution"""
    print("\n" + "=" * 80)
    print("PHASE 1 VERIFICATION TEST".center(80))
    print("Testing Neighbor Selection Algorithm".center(80))
    print("=" * 80 + "\n")
    
    # Step 1: Force Clean
    print("STEP 1: FORCE CLEAN")
    print("-" * 80)
    kill_port_5000()
    kill_docker_containers()
    print()
    
    # Step 2: Start Fresh
    print("STEP 2: START FRESH")
    print("-" * 80)
    controller_ok, controller_process = start_controller()
    if not controller_ok:
        print("\n❌ Failed to start controller. Exiting.")
        return False
    print()
    
    # Step 3: Deploy Scenario
    print("STEP 3: DEPLOY SCENARIO")
    print("-" * 80)
    if not deploy_scenario():
        print("\n❌ Failed to deploy scenario. Exiting.")
        return False
    print()
    
    # Step 4: Monitor Logs
    print("STEP 4: THE EVIDENCE HUNT")
    print("-" * 80)
    success = monitor_logs()
    
    return success

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
