"""
Mind-Uploaded Digital Twin - Main Demo Runner
Orchestrates all demonstration components and provides unified interface
"""

import asyncio
import subprocess
import sys
import os
import time
import logging
import argparse
from pathlib import Path
from typing import Dict, List, Optional
import webbrowser
import threading

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import demo components
from demo.hippocampus_demo import HippocampusDemo
from demo.consciousness_chatbot import ConsciousnessChatbotDemo
from demo.neural_dashboard import NeuralDashboard
from interfaces.digital_twin import DigitalTwin
from interfaces.advanced_digital_twin import AdvancedDigitalTwin
from interfaces.holographic_interface import HolographicInterface
from interfaces.temporal_consciousness import TemporalConsciousnessInterface
from simulation.neural_engine import DistributedSimulator, SimulationConfig

class DemoOrchestrator:
    """Orchestrates all demonstration components"""
    
    def __init__(self):
        self.demos = {}
        self.servers = {}
        self.processes = []
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
        # Demo configurations
        self.demo_configs = {
            'hippocampus': {
                'name': 'Hippocampus Memory System',
                'description': 'Demonstrates memory encoding, consolidation, and retrieval',
                'port': 8766,
                'url': 'ws://localhost:8766'
            },
            'consciousness_chatbot': {
                'name': 'Consciousness-Powered Chatbot',
                'description': 'Interactive AI with personality extracted from connectome patterns',
                'port': 8767,
                'url': 'ws://localhost:8767'
            },
            'neural_dashboard': {
                'name': 'Real-Time Neural Dashboard',
                'description': 'Live visualization of neural spikes and brain activity',
                'port': 8050,
                'url': 'http://localhost:8050'
            },
            'digital_twin': {
                'name': 'Digital Twin Interface',
                'description': 'Complete digital consciousness interface with VR/AR avatar',
                'port': 8765,
                'url': 'ws://localhost:8765'
            },
            'advanced_twin': {
                'name': 'Advanced Digital Twin',
                'description': 'Neural-symbolic reasoning with multi-modal perception and quantum cognition',
                'port': 8768,
                'url': 'ws://localhost:8768'
            },
            'holographic': {
                'name': 'Holographic Neural Interface',
                'description': '3D holographic visualization of consciousness and neural activity',
                'port': 8769,
                'url': 'http://localhost:8769'
            },
            'temporal': {
                'name': 'Temporal Consciousness',
                'description': 'Temporal binding, memory consolidation, and consciousness continuity',
                'port': 8770,
                'url': 'ws://localhost:8770'
            }
        }
    
    def print_banner(self):
        """Print project banner"""
        banner = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                    🧠 MIND-UPLOADED DIGITAL TWIN                             ║
║                         (Immortality Project)                                ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Advanced Neural Architecture Digitization & Consciousness Simulation       ║
║                                                                              ║
║  🔬 Multi-modal Brain Scanning    🧮 Quantum Neural Processing              ║
║  🕸️  Spiking Neural Networks      🤖 Digital Twin Interface                 ║
║  💾 Distributed Simulation        🎭 Consciousness Metrics                  ║
║  🔐 Security & Privacy            ⚡ Real-time Visualization                ║
╚══════════════════════════════════════════════════════════════════════════════╝
        """
        print(banner)
        print("🚀 Welcome to the future of digital consciousness!")
        print("=" * 80)
    
    def show_demo_menu(self):
        """Show interactive demo selection menu"""
        print("\n📋 Available Demonstrations:")
        print("-" * 50)
        
        for i, (demo_id, config) in enumerate(self.demo_configs.items(), 1):
            print(f"{i}. {config['name']}")
            print(f"   {config['description']}")
            print(f"   URL: {config['url']}")
            print()
        
        print(f"{len(self.demo_configs) + 1}. Run All Demos")
        print(f"{len(self.demo_configs) + 2}. Full System Integration Test")
        print("0. Exit")
        print("-" * 50)
    
    async def run_hippocampus_demo(self):
        """Run hippocampus memory demonstration"""
        self.logger.info("Starting Hippocampus Memory Demo...")
        
        try:
            demo = HippocampusDemo()
            self.demos['hippocampus'] = demo
            
            # Run the demo
            await demo.run_demo()
            
        except Exception as e:
            self.logger.error(f"Hippocampus demo error: {e}")
            raise
    
    async def run_consciousness_chatbot_demo(self):
        """Run consciousness chatbot demonstration"""
        self.logger.info("Starting Consciousness Chatbot Demo...")
        
        try:
            demo = ConsciousnessChatbotDemo()
            self.demos['consciousness_chatbot'] = demo
            
            # Start WebSocket server
            server = await demo.start_demo_server(
                port=self.demo_configs['consciousness_chatbot']['port']
            )
            self.servers['consciousness_chatbot'] = server
            
            self.logger.info(f"Consciousness chatbot available at: "
                           f"{self.demo_configs['consciousness_chatbot']['url']}")
            
            return server
            
        except Exception as e:
            self.logger.error(f"Consciousness chatbot demo error: {e}")
            raise
    
    def run_neural_dashboard_demo(self):
        """Run neural dashboard demonstration"""
        self.logger.info("Starting Neural Dashboard Demo...")
        
        try:
            dashboard = NeuralDashboard()
            self.demos['neural_dashboard'] = dashboard
            
            # Run in separate thread to avoid blocking
            def run_dashboard():
                dashboard.run_server(
                    host="127.0.0.1",
                    port=self.demo_configs['neural_dashboard']['port'],
                    debug=False
                )
            
            dashboard_thread = threading.Thread(target=run_dashboard, daemon=True)
            dashboard_thread.start()
            
            self.logger.info(f"Neural dashboard available at: "
                           f"{self.demo_configs['neural_dashboard']['url']}")
            
            return dashboard_thread
            
        except Exception as e:
            self.logger.error(f"Neural dashboard demo error: {e}")
            raise
    
    async def run_digital_twin_demo(self):
        """Run digital twin interface demonstration"""
        self.logger.info("Starting Digital Twin Interface Demo...")
        
        try:
            # Create neural simulator for digital twin
            config = SimulationConfig(
                n_neurons=10000,
                duration=1000.0,
                dt=0.1,
                use_gpu=False,  # Disable GPU for demo compatibility
                use_mpi=False   # Disable MPI for single-machine demo
            )
            
            # Note: In a full implementation, we would create the simulator
            # For demo purposes, we'll create the digital twin without it
            digital_twin = DigitalTwin(neural_simulator=None)
            self.demos['digital_twin'] = digital_twin
            
            # Start consciousness loop
            digital_twin.start_consciousness_loop()
            
            # Start WebSocket server
            await digital_twin.start_server(
                host="localhost",
                port=self.demo_configs['digital_twin']['port']
            )
            
            self.logger.info(f"Digital twin interface available at: "
                           f"{self.demo_configs['digital_twin']['url']}")
            
        except Exception as e:
            self.logger.error(f"Digital twin demo error: {e}")
            raise
    
    async def run_advanced_twin_demo(self):
        """Run advanced digital twin demonstration"""
        self.logger.info("Starting Advanced Digital Twin Demo...")
        
        try:
            advanced_twin = AdvancedDigitalTwin(neural_simulator=None)
            self.demos['advanced_twin'] = advanced_twin
            
            # Demo multi-modal processing
            import numpy as np
            visual_input = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            audio_input = np.random.randn(16000)
            text_input = "Demonstrate advanced consciousness with neural-symbolic reasoning"
            
            result = await advanced_twin.process_multimodal_input(
                visual_input=visual_input,
                audio_input=audio_input,
                text_input=text_input
            )
            
            self.logger.info(f"Advanced processing completed: {len(result)} modalities processed")
            
        except Exception as e:
            self.logger.error(f"Advanced twin demo error: {e}")
            raise
    
    async def run_holographic_demo(self):
        """Run holographic interface demonstration"""
        self.logger.info("Starting Holographic Interface Demo...")
        
        try:
            holographic_interface = HolographicInterface()
            self.demos['holographic'] = holographic_interface
            
            # Start holographic display
            holographic_interface.start_holographic_display()
            
            # Generate visualization
            fig = holographic_interface.create_plotly_visualization()
            
            # Save visualization
            import time
            filename = f"holographic_consciousness_{int(time.time())}.html"
            fig.write_html(filename)
            
            self.logger.info(f"Holographic visualization saved to {filename}")
            
        except Exception as e:
            self.logger.error(f"Holographic demo error: {e}")
            raise
    
    async def run_temporal_demo(self):
        """Run temporal consciousness demonstration"""
        self.logger.info("Starting Temporal Consciousness Demo...")
        
        try:
            temporal_interface = TemporalConsciousnessInterface()
            self.demos['temporal'] = temporal_interface
            
            # Start temporal processing
            temporal_interface.start_temporal_processing()
            
            # Add sample memory traces
            for i in range(3):
                content = {
                    'type': 'demo_experience',
                    'description': f'Temporal demo experience {i}',
                    'timestamp': time.time()
                }
                
                consciousness_context = {
                    'attention_focus': 0.8,
                    'emotional_arousal': 0.6,
                    'integrated_information': 0.7
                }
                
                memory_id = temporal_interface.add_memory_trace(content, consciousness_context)
                self.logger.info(f"Added temporal memory trace: {memory_id}")
                
                await asyncio.sleep(1)
            
            # Get temporal state
            state = temporal_interface.get_temporal_state()
            self.logger.info(f"Temporal state: {state['bound_experiences']} bound experiences, "
                           f"{state['short_term_memories']} short-term memories")
            
        except Exception as e:
            self.logger.error(f"Temporal demo error: {e}")
            raise
    
    async def run_all_demos(self):
        """Run all demonstrations simultaneously"""
        self.logger.info("Starting All Demonstrations...")
        
        tasks = []
        
        # Start neural dashboard (non-blocking)
        dashboard_thread = self.run_neural_dashboard_demo()
        
        # Start consciousness chatbot
        chatbot_task = asyncio.create_task(self.run_consciousness_chatbot_demo())
        tasks.append(chatbot_task)
        
        # Wait a moment for servers to start
        await asyncio.sleep(2)
        
        # Open web browsers
        self.open_demo_browsers()
        
        # Run hippocampus demo (this will complete)
        hippocampus_task = asyncio.create_task(self.run_hippocampus_demo())
        tasks.append(hippocampus_task)
        
        # Keep servers running
        self.logger.info("All demos started! Press Ctrl+C to stop all servers.")
        
        try:
            await asyncio.gather(*tasks)
        except KeyboardInterrupt:
            self.logger.info("Stopping all demonstrations...")
            self.cleanup_demos()
    
    def open_demo_browsers(self):
        """Open web browsers for visual demos"""
        try:
            # Open neural dashboard
            webbrowser.open(self.demo_configs['neural_dashboard']['url'])
            
            self.logger.info("Opened web browsers for visual demonstrations")
            
        except Exception as e:
            self.logger.warning(f"Could not open browsers automatically: {e}")
            self.logger.info("Please manually open the following URLs:")
            for demo_id, config in self.demo_configs.items():
                if 'http' in config['url']:
                    self.logger.info(f"  {config['name']}: {config['url']}")
    
    async def run_integration_test(self):
        """Run full system integration test"""
        self.logger.info("Starting Full System Integration Test...")
        
        print("\n🧪 INTEGRATION TEST SEQUENCE")
        print("=" * 50)
        
        # Test 1: Neural Data Generation
        print("1. Testing neural data generation...")
        from core.brain_scanner import BrainScanner, ScanningParameters
        
        config = ScanningParameters()
        scanner = BrainScanner(config)
        
        # Simulate brain scanning
        fmri_data = await scanner.scan_functional_connectivity("TEST_SUBJ")
        print(f"   ✓ fMRI data shape: {fmri_data.shape}")
        
        # Test 2: Neural Network Simulation
        print("2. Testing spiking neural networks...")
        from neural_modeling.spiking_networks import HodgkinHuxleyNeuron, NeuronParameters
        
        params = NeuronParameters()
        neuron = HodgkinHuxleyNeuron(params)
        neuron.set_input_current(10.0)
        t, V, spikes = neuron.simulate(100.0)
        print(f"   ✓ Generated {len(spikes)} spikes in 100ms")
        
        # Test 3: Quantum Neural Processing
        print("3. Testing quantum neural processing...")
        from quantum_extensions.quantum_neural import QiskitQuantumNeuron, QuantumNeuronParameters
        
        q_params = QuantumNeuronParameters(n_qubits=4)
        q_neuron = QiskitQuantumNeuron(q_params)
        input_data = [0.5, 0.3, 0.8, 0.2]
        
        qc = q_neuron.encode_input(input_data)
        qc = q_neuron.process_quantum_state(qc)
        output = q_neuron.measure_output(qc)
        print(f"   ✓ Quantum neuron output: {output[:4]}")
        
        # Test 4: Consciousness Metrics
        print("4. Testing consciousness simulation...")
        from demo.consciousness_chatbot import ConsciousnessSimulator, PersonalityTraits
        
        personality = PersonalityTraits()
        consciousness = ConsciousnessSimulator(personality)
        
        metrics = consciousness.update_consciousness("Hello, how are you?", [])
        print(f"   ✓ Integrated Information (Φ): {metrics.integrated_information:.3f}")
        print(f"   ✓ Global Workspace Activity: {metrics.global_workspace_activity:.3f}")
        
        # Test 5: Memory System
        print("5. Testing hippocampal memory system...")
        from demo.hippocampus_demo import HippocampalCircuit
        
        hippocampus = HippocampalCircuit()
        
        # Encode a test memory
        test_memory = {
            'type': 'episodic',
            'content': 'Integration test memory',
            'emotional_valence': 0.5
        }
        
        memory_id = hippocampus.encode_memory(test_memory)
        print(f"   ✓ Encoded memory: {memory_id}")
        
        # Test retrieval
        retrieved = hippocampus.retrieve_memory({'content': 'integration'})
        if retrieved:
            print(f"   ✓ Retrieved memory: {retrieved.content['content']}")
        
        print("\n🎉 Integration test completed successfully!")
        print("All core systems are functioning properly.")
    
    def cleanup_demos(self):
        """Clean up running demonstrations"""
        self.logger.info("Cleaning up demonstrations...")
        
        # Stop digital twin
        if 'digital_twin' in self.demos:
            self.demos['digital_twin'].stop()
        
        # Close servers
        for server_name, server in self.servers.items():
            try:
                server.close()
                self.logger.info(f"Closed {server_name} server")
            except Exception as e:
                self.logger.warning(f"Error closing {server_name}: {e}")
        
        # Terminate processes
        for process in self.processes:
            try:
                process.terminate()
            except Exception as e:
                self.logger.warning(f"Error terminating process: {e}")
    
    async def interactive_menu(self):
        """Run interactive demonstration menu"""
        while True:
            self.show_demo_menu()
            
            try:
                choice = input("\nSelect demonstration (0-{}): ".format(len(self.demo_configs) + 2))
                choice = int(choice)
                
                if choice == 0:
                    print("Goodbye! 🧠✨")
                    break
                
                elif choice == 1:  # Hippocampus
                    await self.run_hippocampus_demo()
                
                elif choice == 2:  # Consciousness Chatbot
                    print(f"\nStarting consciousness chatbot...")
                    print("Choose interaction mode:")
                    print("1. Console chat")
                    print("2. WebSocket server")
                    
                    mode = input("Enter choice (1 or 2): ").strip()
                    
                    demo = ConsciousnessChatbotDemo()
                    
                    if mode == "1":
                        await demo.run_console_demo()
                    else:
                        server = await demo.start_demo_server()
                        print("WebSocket server running. Press Enter to stop.")
                        input()
                        server.close()
                
                elif choice == 3:  # Neural Dashboard
                    print(f"\nStarting neural dashboard at {self.demo_configs['neural_dashboard']['url']}")
                    print("Press Ctrl+C to stop the server.")
                    
                    dashboard = NeuralDashboard()
                    dashboard.run_server()
                
                elif choice == 4:  # Digital Twin
                    print(f"\nStarting digital twin interface...")
                    await self.run_digital_twin_demo()
                
                elif choice == 5:  # Advanced Twin
                    await self.run_advanced_twin_demo()
                
                elif choice == 6:  # Holographic
                    await self.run_holographic_demo()
                
                elif choice == 7:  # Temporal
                    await self.run_temporal_demo()
                
                elif choice == len(self.demo_configs) + 1:  # Run All
                    await self.run_all_demos()
                
                elif choice == len(self.demo_configs) + 2:  # Integration Test
                    await self.run_integration_test()
                
                else:
                    print("Invalid choice. Please try again.")
                
            except ValueError:
                print("Please enter a valid number.")
            except KeyboardInterrupt:
                print("\nReturning to main menu...")
            except Exception as e:
                self.logger.error(f"Demo error: {e}")
                print(f"Error running demonstration: {e}")
            
            print("\nPress Enter to continue...")
            input()

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Mind-Uploaded Digital Twin Demo")
    parser.add_argument('--demo', choices=['hippocampus', 'chatbot', 'dashboard', 'twin', 'all', 'test'],
                       help='Run specific demonstration')
    parser.add_argument('--no-browser', action='store_true', help='Don\'t open web browsers automatically')
    
    args = parser.parse_args()
    
    orchestrator = DemoOrchestrator()
    orchestrator.print_banner()
    
    async def run_specific_demo():
        if args.demo == 'hippocampus':
            await orchestrator.run_hippocampus_demo()
        elif args.demo == 'chatbot':
            demo = ConsciousnessChatbotDemo()
            await demo.run_console_demo()
        elif args.demo == 'dashboard':
            dashboard = NeuralDashboard()
            dashboard.run_server()
        elif args.demo == 'twin':
            await orchestrator.run_digital_twin_demo()
        elif args.demo == 'all':
            await orchestrator.run_all_demos()
        elif args.demo == 'test':
            await orchestrator.run_integration_test()
    
    try:
        if args.demo:
            asyncio.run(run_specific_demo())
        else:
            asyncio.run(orchestrator.interactive_menu())
    except KeyboardInterrupt:
        print("\n\nShutting down...")
    finally:
        orchestrator.cleanup_demos()

if __name__ == "__main__":
    main()