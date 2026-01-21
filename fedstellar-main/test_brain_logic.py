
import json
import os
import sys
import threading
import unittest
from unittest.mock import MagicMock

# Add fedstellar path to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fedstellar.base_node import BaseNode
from fedstellar.config.config import Config
from fedstellar.utils.observer import Events

class TestAdaptiveNeighborSelection(unittest.TestCase):
    def setUp(self):
        # Create a temporary config file
        self.config_data = {
            "scenario_args": {
                "name": "test_scenario",
                "start_time": "",
                "federation": "DFL",
                "rounds": 1,
                "simulation": True,
                "controller": "127.0.0.1:5000",
                "random_seed": 0,
                "n_nodes": 1,
                "config_version": "development",
                "debug": True
            },
            "device_args": {
                "uid": "1",
                "idx": "0",
                "role": "aggregator",
                "start": False,
                "accelerator": "cpu",
                "devices": 1,
                "strategy": "ddp"
            },
            "network_args": {
                "ip": "127.0.0.1",
                "ipdemo": "127.0.0.1",
                "port": 40000,
                "neighbors": "",
                "interface": "eth0",
                "rate": "1Mbps",
                "loss": "0.1%",
                "delay": "100ms",
                "delay-distro": 0
            },
            "tracking_args": {
                "log_dir": "./logs",
                "enable_remote_tracking": False
            },
            "BLOCK_SIZE": 2048,
            "AMOUNT_LAST_MESSAGES_SAVED": 100
        }
        with open("temp_test_config.json", "w") as f:
            json.dump(self.config_data, f)

        # Initialize Config
        self.config = Config(entity="participant", participant_config_file="temp_test_config.json")

        # Initialize BaseNode
        # We Mock Heartbeater and Gossiper to avoid threads running
        with unittest.mock.patch('fedstellar.base_node.Heartbeater'), \
             unittest.mock.patch('fedstellar.base_node.Gossiper'):
            self.node = BaseNode("test_experiment", hostdemo="127.0.0.1", host="127.0.0.1", port=40000, config=self.config)
            self.node.heartbeater = MagicMock()
            self.node.gossiper = MagicMock()

    def tearDown(self):
        if os.path.exists("temp_test_config.json"):
            os.remove("temp_test_config.json")
        # if os.path.exists("./logs"):
        #     import shutil
        #     shutil.rmtree("./logs")

    def test_pruning_high_loss(self):
        print("\n[TEST] Testing Adaptive Neighbor Selection (Pruning High Loss)")

        # Mock a NodeConnection
        mock_nc = MagicMock()
        mock_nc.get_addr.return_value = ("127.0.0.1", 40001)
        mock_nc.get_name.return_value = "127.0.0.1:40001"

        # Add to node's neighbors manually
        self.node._BaseNode__neighbors.append(mock_nc) # Accessing private member for test

        # Simulate BEAT event with high loss
        beat_data = {
            "source": "127.0.0.1:40001",
            "loss": 0.95, # > 0.8 should trigger pruning
            "cpu": 10,
            "ram": 10
        }

        # Call update directly
        self.node.update(Events.BEAT_RECEIVED_EVENT, (mock_nc, beat_data))

        # Verify that mock_nc.stop() was called (which disconnects the node)
        mock_nc.stop.assert_called()
        print("[SUCCESS] Connection stop() called for high loss neighbor.")

    def test_no_pruning_low_loss(self):
        print("\n[TEST] Testing Adaptive Neighbor Selection (No Pruning Low Loss)")

        # Mock a NodeConnection
        mock_nc = MagicMock()
        mock_nc.get_addr.return_value = ("127.0.0.1", 40002)
        mock_nc.get_name.return_value = "127.0.0.1:40002"

        # Add to node's neighbors manually
        self.node._BaseNode__neighbors.append(mock_nc)

        # Simulate BEAT event with low loss
        beat_data = {
            "source": "127.0.0.1:40002",
            "loss": 0.1,
            "cpu": 10,
            "ram": 10
        }

        # Call update directly
        self.node.update(Events.BEAT_RECEIVED_EVENT, (mock_nc, beat_data))

        # Verify that mock_nc.stop() was NOT called
        mock_nc.stop.assert_not_called()
        print("[SUCCESS] Connection stop() NOT called for low loss neighbor.")

if __name__ == '__main__':
    unittest.main()
