#!/usr/bin/env python3
"""
EXPENDABLE_SPYDER_BOT - Test Commands Suite
Author: Ian Carter Kulani
Version: 3.0.0

Comprehensive test suite for validating all bot commands and functionality.
"""

import unittest
import sys
import os
import json
import time
import socket
import threading
import subprocess
from unittest.mock import Mock, patch, MagicMock

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import the main bot components
try:
    from expendable_spyder_bot import (
        CommandHandler, DatabaseManager, ConfigManager,
        SSHManager, TrafficGeneratorEngine, NiktoScanner,
        DOSEngine, SpearPhishingEngine, AgentEngine,
        NetworkMonitor, KeyloggerEngine, SocialEngineeringTools,
        NetworkTools, Colors, VERSION, NAME
    )
    IMPORTS_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Import error: {e}")
    IMPORTS_AVAILABLE = False


class TestConfiguration(unittest.TestCase):
    """Test configuration management"""
    
    def setUp(self):
        self.config = ConfigManager()
    
    def test_config_loading(self):
        """Test config loads with defaults"""
        self.assertIsNotNone(self.config.config)
        self.assertIn('version', self.config.config)
        self.assertEqual(self.config.config['version'], VERSION)
    
    def test_config_get(self):
        """Test config get method"""
        self.assertEqual(self.config.get('version'), VERSION)
        self.assertEqual(self.config.get('nonexistent', 'default'), 'default')
    
    def test_config_set(self):
        """Test config set method"""
        self.config.set('test.key', 'value')
        self.assertEqual(self.config.get('test.key'), 'value')


class TestDatabase(unittest.TestCase):
    """Test database operations"""
    
    def setUp(self):
        self.db = DatabaseManager(':memory:')
    
    def test_table_creation(self):
        """Test tables are created"""
        tables = self.db.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        self.assertGreater(len(tables), 0)
    
    def test_log_command(self):
        """Test logging commands"""
        self.db.log_command('test command', 'test_source', 'test_platform', 
                           'test_user', True, 'test output', 1.5)
        
        result = self.db.conn.execute(
            "SELECT * FROM command_history"
        ).fetchone()
        self.assertIsNotNone(result)
        self.assertEqual(result['command'], 'test command')
    
    def test_log_threat(self):
        """Test logging threats"""
        self.db.log_threat('test_type', '192.168.1.1', 'high', 'test description')
        
        result = self.db.conn.execute(
            "SELECT * FROM threats"
        ).fetchone()
        self.assertIsNotNone(result)
        self.assertEqual(result['threat_type'], 'test_type')
    
    def test_add_managed_ip(self):
        """Test adding managed IP"""
        result = self.db.add_managed_ip('192.168.1.1', 'test_user', 'test note')
        self.assertTrue(result)
        
        ips = self.db.get_managed_ips()
        self.assertEqual(len(ips), 1)
        self.assertEqual(ips[0]['ip_address'], '192.168.1.1')
    
    def test_block_ip(self):
        """Test blocking IP"""
        self.db.add_managed_ip('192.168.1.1')
        result = self.db.block_ip('192.168.1.1', 'test reason')
        self.assertTrue(result)
        
        ips = self.db.get_managed_ips()
        self.assertTrue(ips[0]['is_blocked'])
    
    def test_get_statistics(self):
        """Test statistics gathering"""
        stats = self.db.get_statistics()
        self.assertIsInstance(stats, dict)
        self.assertIn('total_commands', stats)
    
    def tearDown(self):
        self.db.close()


class TestNetworkTools(unittest.TestCase):
    """Test network tools"""
    
    def setUp(self):
        self.tools = NetworkTools()
    
    def test_get_local_ip(self):
        """Test getting local IP"""
        ip = self.tools.get_local_ip()
        self.assertIsNotNone(ip)
        self.assertRegex(ip, r'\d+\.\d+\.\d+\.\d+')
    
    def test_ping(self):
        """Test ping functionality"""
        result = self.tools.ping('127.0.0.1', 2)
        self.assertIsNotNone(result)
        if result.success:
            self.assertIn('2 packets', result.output)
    
    def test_dns(self):
        """Test DNS lookup"""
        result = self.tools.dns('google.com', 'A')
        self.assertIsNotNone(result)
        # DNS may fail in some environments, so don't assert success
    
    def test_location(self):
        """Test IP location lookup"""
        result = self.tools.location('8.8.8.8')
        self.assertIsInstance(result, dict)
        if result.get('success'):
            self.assertIn('country', result)


class TestCommandHandler(unittest.TestCase):
    """Test command handler"""
    
    def setUp(self):
        self.db = DatabaseManager(':memory:')
        self.handler = CommandHandler(self.db)
    
    def test_help_command(self):
        """Test help command"""
        result = self.handler.execute('help')
        self.assertTrue(result['success'])
        self.assertIn('EXPENDABLE_SPYDER_BOT', result['output'])
    
    def test_ping_command(self):
        """Test ping command"""
        result = self.handler.execute('ping 127.0.0.1 2')
        self.assertIsNotNone(result)
    
    def test_status_command(self):
        """Test status command"""
        result = self.handler.execute('status')
        self.assertTrue(result['success'])
        self.assertIn('EXPENDABLE_SPYDER_BOT', result['output'])
    
    def test_add_ip_command(self):
        """Test add IP command"""
        result = self.handler.execute('add_ip 192.168.1.1 test')
        self.assertTrue(result['success'])
        self.assertIn('added', result['output'])
    
    def test_list_ips_command(self):
        """Test list IPs command"""
        self.handler.execute('add_ip 192.168.1.1')
        result = self.handler.execute('list_ips')
        self.assertTrue(result['success'])
        self.assertIn('192.168.1.1', result['output'])
    
    def test_history_command(self):
        """Test history command"""
        self.handler.execute('help')
        result = self.handler.execute('history 2')
        self.assertTrue(result['success'])
        self.assertIn('help', result['output'])
    
    def test_invalid_command(self):
        """Test invalid command handling"""
        result = self.handler.execute('invalid_command_xyz')
        # Should not crash, may return error
        self.assertIsNotNone(result)
    
    def test_empty_command(self):
        """Test empty command"""
        result = self.handler.execute('')
        self.assertFalse(result['success'])
    
    def test_traffic_types(self):
        """Test traffic types listing"""
        result = self.handler.execute('traffic_types')
        self.assertIsNotNone(result)
    
    def test_clear_command(self):
        """Test clear command"""
        result = self.handler.execute('clear')
        self.assertTrue(result['success'])
    
    def tearDown(self):
        self.db.close()


@unittest.skipIf(not IMPORTS_AVAILABLE, "Main bot modules not available")
class TestSSHManager(unittest.TestCase):
    """Test SSH manager"""
    
    def setUp(self):
        self.db = DatabaseManager(':memory:')
        self.ssh = SSHManager(self.db)
    
    def test_add_connection(self):
        """Test adding SSH connection"""
        conn = self.ssh.add_connection('test', '127.0.0.1', 'testuser', 'password')
        self.assertIsNotNone(conn)
        self.assertEqual(conn.name, 'test')
    
    def test_get_connections(self):
        """Test getting connections"""
        self.ssh.add_connection('test1', '127.0.0.1', 'user1')
        self.ssh.add_connection('test2', '127.0.0.1', 'user2')
        conns = self.ssh.get_connections()
        self.assertEqual(len(conns), 2)
    
    def tearDown(self):
        self.db.close()


@unittest.skipIf(not IMPORTS_AVAILABLE, "Main bot modules not available")
class TestSocialEngineering(unittest.TestCase):
    """Test social engineering tools"""
    
    def setUp(self):
        self.db = DatabaseManager(':memory:')
        self.social = SocialEngineeringTools(self.db)
    
    def test_generate_phishing_link(self):
        """Test generating phishing link"""
        result = self.social.generate_phishing_link('facebook')
        self.assertTrue(result['success'])
        self.assertIn('link_id', result)
    
    def test_get_captured_credentials(self):
        """Test getting captured credentials"""
        creds = self.social.get_captured_credentials()
        self.assertIsInstance(creds, list)
    
    def tearDown(self):
        self.db.close()


@unittest.skipIf(not IMPORTS_AVAILABLE, "Main bot modules not available")
class TestTrafficGenerator(unittest.TestCase):
    """Test traffic generator"""
    
    def setUp(self):
        self.db = DatabaseManager(':memory:')
        self.traffic = TrafficGeneratorEngine(self.db)
    
    def test_get_available_types(self):
        """Test getting available traffic types"""
        types = self.traffic.get_available_types()
        self.assertIsInstance(types, list)
        self.assertGreater(len(types), 0)
    
    def test_generate_traffic(self):
        """Test traffic generation"""
        # Use localhost for testing
        gen = self.traffic.generate('icmp', '127.0.0.1', 2, 80, 10)
        self.assertIsNotNone(gen)
        self.assertEqual(gen.target_ip, '127.0.0.1')
        time.sleep(1)
        self.traffic.stop(gen.id)
    
    def test_get_active(self):
        """Test getting active generators"""
        active = self.traffic.get_active()
        self.assertIsInstance(active, list)
    
    def tearDown(self):
        self.db.close()
        self.traffic.stop()


@unittest.skipIf(not IMPORTS_AVAILABLE, "Main bot modules not available")
class TestDOSEngine(unittest.TestCase):
    """Test DOS engine"""
    
    def setUp(self):
        self.db = DatabaseManager(':memory:')
        config = ConfigManager()
        self.dos = DOSEngine(self.db, config)
    
    def test_get_active(self):
        """Test getting active attacks"""
        active = self.dos.get_active()
        self.assertIsInstance(active, list)
    
    def test_syn_flood(self):
        """Test SYN flood attack (short duration)"""
        result = self.dos.syn_flood('127.0.0.1', 80, 2, 10)
        self.assertTrue(result['success'])
        time.sleep(1)
        self.dos.stop(result['attack_id'])
    
    def test_stop_all(self):
        """Test stopping all attacks"""
        result = self.dos.stop()
        self.assertTrue(result)
    
    def tearDown(self):
        self.db.close()
        self.dos.stop()


@unittest.skipIf(not IMPORTS_AVAILABLE, "Main bot modules not available")
class TestAgentEngine(unittest.TestCase):
    """Test agent engine"""
    
    def setUp(self):
        self.db = DatabaseManager(':memory:')
        config = ConfigManager()
        self.agent = AgentEngine(self.db, config)
    
    def test_register_agent(self):
        """Test registering an agent"""
        result = self.agent.register_agent('test_agent', '127.0.0.1')
        self.assertTrue(result['success'])
        self.assertIn('agent_id', result)
    
    def test_get_agents(self):
        """Test getting agents"""
        self.agent.register_agent('test1', '127.0.0.1')
        self.agent.register_agent('test2', '127.0.0.1')
        agents = self.agent.get_agents()
        self.assertEqual(len(agents), 2)
    
    def test_send_command(self):
        """Test sending command to agent"""
        result = self.agent.register_agent('test', '127.0.0.1')
        agent_id = result['agent_id']
        success = self.agent.send_command(agent_id, 'ping 8.8.8.8')
        self.assertTrue(success)
    
    def tearDown(self):
        self.db.close()
        self.agent.stop_heartbeat()


@unittest.skipIf(not IMPORTS_AVAILABLE, "Main bot modules not available")
class TestKeylogger(unittest.TestCase):
    """Test keylogger engine"""
    
    def setUp(self):
        self.db = DatabaseManager(':memory:')
        config = ConfigManager()
        self.keylogger = KeyloggerEngine(self.db, config)
    
    def test_keylogger_status(self):
        """Test keylogger status"""
        status = self.keylogger.running
        self.assertIsInstance(status, bool)
    
    def test_get_keylogs(self):
        """Test getting keylogs"""
        logs = self.keylogger.get_keylogs(10)
        self.assertIsInstance(logs, list)
    
    def tearDown(self):
        if self.keylogger.running:
            self.keylogger.stop()
        self.db.close()


@unittest.skipIf(not IMPORTS_AVAILABLE, "Main bot modules not available")
class TestNiktoScanner(unittest.TestCase):
    """Test Nikto scanner"""
    
    def setUp(self):
        self.db = DatabaseManager(':memory:')
        self.nikto = NiktoScanner(self.db)
    
    def test_availability(self):
        """Test Nikto availability check"""
        available = self.nikto.available
        self.assertIsInstance(available, bool)
    
    def test_scan_types(self):
        """Test available scan types"""
        types = self.nikto.get_available_scan_types()
        self.assertIsInstance(types, list)
        self.assertGreater(len(types), 0)
    
    def tearDown(self):
        self.db.close()


@unittest.skipIf(not IMPORTS_AVAILABLE, "Main bot modules not available")
class TestSpearPhishing(unittest.TestCase):
    """Test spear phishing engine"""
    
    def setUp(self):
        self.db = DatabaseManager(':memory:')
        config = ConfigManager()
        self.spear = SpearPhishingEngine(self.db, config)
    
    def test_create_campaign(self):
        """Test creating a campaign"""
        targets = [{'email': 'test@test.com', 'name': 'Test User'}]
        campaign = self.spear.create_campaign(
            'Test Campaign',
            'Hello {{name}}',
            'Test Subject',
            'test@test.com',
            targets
        )
        self.assertIsNotNone(campaign)
        self.assertEqual(campaign.name, 'Test Campaign')
    
    def test_get_campaigns(self):
        """Test getting campaigns"""
        targets = [{'email': 'test@test.com'}]
        self.spear.create_campaign('Test1', 'Template1', 'Subject1', 'from@test.com', targets)
        campaigns = self.spear.get_campaigns()
        self.assertEqual(len(campaigns), 1)
    
    def tearDown(self):
        self.db.close()


@unittest.skipIf(not IMPORTS_AVAILABLE, "Main bot modules not available")
class TestNetworkMonitor(unittest.TestCase):
    """Test network monitor"""
    
    def setUp(self):
        self.db = DatabaseManager(':memory:')
        config = ConfigManager()
        self.monitor = NetworkMonitor(self.db, config)
    
    def test_monitor_status(self):
        """Test monitor status"""
        status = self.monitor.running
        self.assertIsInstance(status, bool)
    
    def test_get_packets(self):
        """Test getting packets"""
        packets = self.monitor.get_packets(10)
        self.assertIsInstance(packets, list)
    
    def test_get_statistics(self):
        """Test getting statistics"""
        stats = self.monitor.get_statistics()
        self.assertIsInstance(stats, dict)
        self.assertIn('total_packets', stats)
    
    def tearDown(self):
        self.monitor.stop()
        self.db.close()


class TestPerformance(unittest.TestCase):
    """Performance tests"""
    
    def setUp(self):
        self.db = DatabaseManager(':memory:')
        self.handler = CommandHandler(self.db)
    
    def test_command_execution_speed(self):
        """Test command execution speed"""
        start = time.time()
        for _ in range(10):
            self.handler.execute('status')
        elapsed = time.time() - start
        self.assertLess(elapsed, 5.0, "Command execution too slow")
    
    def test_database_performance(self):
        """Test database performance"""
        start = time.time()
        for i in range(100):
            self.db.log_command(f'test_{i}', 'test', 'test', 'test', True, 'output', 0.1)
        elapsed = time.time() - start
        self.assertLess(elapsed, 1.0, "Database operations too slow")
    
    def tearDown(self):
        self.db.close()


class TestIntegration(unittest.TestCase):
    """Integration tests"""
    
    def setUp(self):
        self.db = DatabaseManager(':memory:')
        self.handler = CommandHandler(self.db)
    
    def test_full_command_flow(self):
        """Test complete command flow"""
        # Add IP
        result = self.handler.execute('add_ip 192.168.1.100 test')
        self.assertTrue(result['success'])
        
        # List IPs
        result = self.handler.execute('list_ips')
        self.assertTrue(result['success'])
        self.assertIn('192.168.1.100', result['output'])
        
        # Block IP
        result = self.handler.execute('block_ip 192.168.1.100')
        self.assertTrue(result['success'])
        
        # Check status
        result = self.handler.execute('status')
        self.assertTrue(result['success'])
    
    def test_command_history(self):
        """Test command history integration"""
        commands = ['help', 'status', 'add_ip 127.0.0.1', 'list_ips']
        for cmd in commands:
            self.handler.execute(cmd)
        
        result = self.handler.execute('history 10')
        self.assertTrue(result['success'])
        for cmd in commands:
            self.assertIn(cmd, result['output'])
    
    def tearDown(self):
        self.db.close()


def run_tests():
    """Run all tests with detailed output"""
    print(f"\n🕷️ EXPENDABLE_SPYDER_BOT Test Suite v{VERSION}")
    print("=" * 60)
    
    # Check imports
    if not IMPORTS_AVAILABLE:
        print("⚠️ WARNING: Main bot modules not available. Some tests will be skipped.")
    
    # Load tests
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestConfiguration))
    suite.addTests(loader.loadTestsFromTestCase(TestDatabase))
    suite.addTests(loader.loadTestsFromTestCase(TestNetworkTools))
    suite.addTests(loader.loadTestsFromTestCase(TestCommandHandler))
    suite.addTests(loader.loadTestsFromTestCase(TestSSHManager))
    suite.addTests(loader.loadTestsFromTestCase(TestSocialEngineering))
    suite.addTests(loader.loadTestsFromTestCase(TestTrafficGenerator))
    suite.addTests(loader.loadTestsFromTestCase(TestDOSEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestAgentEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestKeylogger))
    suite.addTests(loader.loadTestsFromTestCase(TestNiktoScanner))
    suite.addTests(loader.loadTestsFromTestCase(TestSpearPhishing))
    suite.addTests(loader.loadTestsFromTestCase(TestNetworkMonitor))
    suite.addTests(loader.loadTestsFromTestCase(TestPerformance))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Run tests with verbosity
    runner = unittest.TextTestRunner(verbosity=2, failfast=False)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 60)
    print(f"📊 Test Results Summary:")
    print(f"   ✅ Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"   ❌ Failures: {len(result.failures)}")
    print(f"   ⚠️ Errors: {len(result.errors)}")
    print(f"   📝 Total: {result.testsRun}")
    
    if result.wasSuccessful():
        print("\n🎉 ALL TESTS PASSED!")
        return 0
    else:
        print("\n❌ SOME TESTS FAILED!")
        return 1


if __name__ == "__main__":
    sys.exit(run_tests())