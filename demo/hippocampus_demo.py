"""
Hippocampus Memory System Demo
Demonstrates memory encoding, consolidation, and retrieval in a simulated hippocampal circuit
"""

import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import networkx as nx
import brian2 as b2
from brian2 import *
import h5py
import json
import time
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional, Any
import logging
import asyncio
import websockets
from concurrent.futures import ThreadPoolExecutor

@dataclass
class MemoryTrace:
    """Represents a memory trace in the hippocampus"""
    memory_id: str
    content: Dict[str, Any]
    encoding_pattern: np.ndarray
    consolidation_strength: float = 0.0
    retrieval_count: int = 0
    timestamp: float = 0.0
    
    def __post_init__(self):
        if self.timestamp == 0.0:
            self.timestamp = time.time()

class HippocampalRegion:
    """Simulates a specific hippocampal region (CA1, CA3, DG)"""
    
    def __init__(self, region_name: str, n_neurons: int, connectivity: float = 0.1):
        self.region_name = region_name
        self.n_neurons = n_neurons
        self.connectivity = connectivity
        
        # Create Brian2 neural population
        self.setup_neural_population()
        
        # Synaptic plasticity parameters
        self.plasticity_enabled = True
        self.learning_rate = 0.01
        
        # Activity monitoring
        self.activity_history = []
        self.spike_patterns = {}
        
    def setup_neural_population(self):
        """Setup Brian2 neural population for this region"""
        # Hippocampal neuron model (simplified)
        eqs = '''
        dv/dt = (-(v-E_L) + g_exc*(E_exc-v) + g_inh*(E_inh-v) + I_ext)/tau_m : volt
        dg_exc/dt = -g_exc/tau_exc : siemens
        dg_inh/dt = -g_inh/tau_inh : siemens
        I_ext : amp
        '''
        
        self.neurons = b2.NeuronGroup(self.n_neurons, eqs,
                                     threshold='v > V_th',
                                     reset='v = V_reset',
                                     method='euler')
        
        # Set hippocampal-specific parameters
        self.neurons.tau_m = 20*b2.ms
        self.neurons.E_L = -70*b2.mV
        self.neurons.V_th = -50*b2.mV
        self.neurons.V_reset = -60*b2.mV
        self.neurons.tau_exc = 5*b2.ms
        self.neurons.tau_inh = 10*b2.ms
        self.neurons.E_exc = 0*b2.mV
        self.neurons.E_inh = -80*b2.mV
        
        # Initialize membrane potentials
        self.neurons.v = 'E_L + (V_th-E_L)*rand()'
        self.neurons.I_ext = 0*b2.nA
        
        # Create internal connectivity
        self.setup_internal_connectivity()
        
    def setup_internal_connectivity(self):
        """Setup internal synaptic connections within region"""
        # Excitatory connections (80% of neurons)
        n_exc = int(0.8 * self.n_neurons)
        exc_neurons = self.neurons[:n_exc]
        
        self.exc_synapses = b2.Synapses(exc_neurons, self.neurons,
                                       on_pre='g_exc += w',
                                       delay=1*b2.ms)
        self.exc_synapses.connect(p=self.connectivity)
        self.exc_synapses.w = 0.1*b2.nS
        
        # Inhibitory connections (20% of neurons)
        inh_neurons = self.neurons[n_exc:]
        
        self.inh_synapses = b2.Synapses(inh_neurons, self.neurons,
                                       on_pre='g_inh += w',
                                       delay=1*b2.ms)
        self.inh_synapses.connect(p=self.connectivity * 2)  # Higher inhibitory connectivity
        self.inh_synapses.w = 0.5*b2.nS
        
    def inject_pattern(self, pattern: np.ndarray, intensity: float = 10.0):
        """Inject a specific activity pattern into the region"""
        if len(pattern) != self.n_neurons:
            # Resize pattern to match neuron count
            pattern = np.resize(pattern, self.n_neurons)
            
        # Convert pattern to current injection
        self.neurons.I_ext = pattern * intensity * b2.nA
        
    def get_activity_pattern(self) -> np.ndarray:
        """Get current activity pattern of the region"""
        # Return membrane potentials as activity measure
        return np.array(self.neurons.v / b2.mV)
    
    def apply_plasticity(self, pre_pattern: np.ndarray, post_pattern: np.ndarray):
        """Apply Hebbian plasticity based on pre/post activity patterns"""
        if not self.plasticity_enabled:
            return
            
        # Simplified Hebbian learning
        correlation = np.outer(pre_pattern, post_pattern)
        
        # Update synaptic weights (simplified)
        # In practice, this would modify Brian2 synapse weights
        plasticity_change = self.learning_rate * correlation
        
        # Store plasticity information
        self.activity_history.append({
            'timestamp': time.time(),
            'pre_pattern': pre_pattern.copy(),
            'post_pattern': post_pattern.copy(),
            'plasticity_change': plasticity_change
        })

class HippocampalCircuit:
    """Complete hippocampal circuit with CA1, CA3, and Dentate Gyrus"""
    
    def __init__(self):
        # Create hippocampal regions
        self.regions = {
            'DG': HippocampalRegion('Dentate Gyrus', 1000, 0.05),  # Sparse connectivity
            'CA3': HippocampalRegion('CA3', 500, 0.15),  # Recurrent connectivity
            'CA1': HippocampalRegion('CA1', 800, 0.08)   # Moderate connectivity
        }
        
        # Inter-regional connections
        self.setup_inter_regional_connections()
        
        # Memory storage
        self.stored_memories = {}
        self.memory_counter = 0
        
        # Monitoring
        self.setup_monitoring()
        
    def setup_inter_regional_connections(self):
        """Setup connections between hippocampal regions"""
        # Perforant path: Input → DG
        self.perforant_path = b2.Synapses(
            self.regions['DG'].neurons[:100],  # Input neurons
            self.regions['DG'].neurons,
            on_pre='g_exc += w',
            delay=2*b2.ms
        )
        self.perforant_path.connect(p=0.3)
        self.perforant_path.w = 0.2*b2.nS
        
        # Mossy fibers: DG → CA3
        self.mossy_fibers = b2.Synapses(
            self.regions['DG'].neurons,
            self.regions['CA3'].neurons,
            on_pre='g_exc += w',
            delay=3*b2.ms
        )
        self.mossy_fibers.connect(p=0.05)  # Very sparse but strong
        self.mossy_fibers.w = 2.0*b2.nS
        
        # Schaffer collaterals: CA3 → CA1
        self.schaffer_collaterals = b2.Synapses(
            self.regions['CA3'].neurons,
            self.regions['CA1'].neurons,
            on_pre='g_exc += w',
            delay=2*b2.ms
        )
        self.schaffer_collaterals.connect(p=0.2)
        self.schaffer_collaterals.w = 0.3*b2.nS
        
    def setup_monitoring(self):
        """Setup monitoring for all regions"""
        self.spike_monitors = {}
        self.state_monitors = {}
        
        for region_name, region in self.regions.items():
            # Spike monitoring
            self.spike_monitors[region_name] = b2.SpikeMonitor(region.neurons)
            
            # State monitoring (sample of neurons)
            sample_size = min(50, region.n_neurons)
            self.state_monitors[region_name] = b2.StateMonitor(
                region.neurons, ['v', 'g_exc', 'g_inh'], 
                record=range(sample_size)
            )
    
    def encode_memory(self, memory_content: Dict[str, Any], 
                     encoding_duration: float = 100.0) -> str:
        """Encode a new memory in the hippocampal circuit"""
        memory_id = f"memory_{self.memory_counter}"
        self.memory_counter += 1
        
        # Convert memory content to neural pattern
        encoding_pattern = self._content_to_pattern(memory_content)
        
        # Create memory trace
        memory_trace = MemoryTrace(
            memory_id=memory_id,
            content=memory_content,
            encoding_pattern=encoding_pattern
        )
        
        # Simulate encoding process
        self._simulate_encoding(encoding_pattern, encoding_duration)
        
        # Store memory
        self.stored_memories[memory_id] = memory_trace
        
        logging.info(f"Encoded memory {memory_id}: {memory_content}")
        return memory_id
    
    def retrieve_memory(self, retrieval_cue: Dict[str, Any], 
                       similarity_threshold: float = 0.7) -> Optional[MemoryTrace]:
        """Retrieve memory based on partial cue"""
        cue_pattern = self._content_to_pattern(retrieval_cue)
        
        # Find best matching memory
        best_match = None
        best_similarity = 0.0
        
        for memory_id, memory_trace in self.stored_memories.items():
            similarity = self._compute_pattern_similarity(
                cue_pattern, memory_trace.encoding_pattern
            )
            
            if similarity > best_similarity and similarity > similarity_threshold:
                best_similarity = similarity
                best_match = memory_trace
        
        if best_match:
            # Simulate retrieval process
            self._simulate_retrieval(best_match.encoding_pattern)
            
            # Update retrieval count
            best_match.retrieval_count += 1
            
            logging.info(f"Retrieved memory {best_match.memory_id} "
                        f"(similarity: {best_similarity:.3f})")
            
        return best_match
    
    def consolidate_memories(self, consolidation_duration: float = 500.0):
        """Simulate memory consolidation process"""
        logging.info("Starting memory consolidation...")
        
        # Replay stored memories with reduced intensity
        for memory_trace in self.stored_memories.values():
            if memory_trace.consolidation_strength < 1.0:
                # Replay memory pattern
                replay_pattern = memory_trace.encoding_pattern * 0.3  # Reduced intensity
                self._simulate_encoding(replay_pattern, consolidation_duration / 10)
                
                # Increase consolidation strength
                memory_trace.consolidation_strength += 0.1
                memory_trace.consolidation_strength = min(1.0, memory_trace.consolidation_strength)
        
        logging.info("Memory consolidation completed")
    
    def _content_to_pattern(self, content: Dict[str, Any]) -> np.ndarray:
        """Convert memory content to neural activity pattern"""
        # Simple hash-based encoding
        content_str = json.dumps(content, sort_keys=True)
        
        # Create pseudo-random but deterministic pattern
        np.random.seed(hash(content_str) % (2**32))
        pattern = np.random.random(1000)  # Base pattern size
        
        # Add content-specific features
        if 'type' in content:
            if content['type'] == 'episodic':
                pattern[:200] *= 2.0  # Enhance episodic regions
            elif content['type'] == 'semantic':
                pattern[200:400] *= 2.0  # Enhance semantic regions
                
        if 'emotional_valence' in content:
            valence = content['emotional_valence']
            pattern[400:600] *= (1.0 + valence)  # Emotional modulation
            
        # Normalize pattern
        pattern = pattern / np.linalg.norm(pattern)
        
        return pattern
    
    def _compute_pattern_similarity(self, pattern1: np.ndarray, 
                                  pattern2: np.ndarray) -> float:
        """Compute similarity between two neural patterns"""
        # Ensure same length
        min_len = min(len(pattern1), len(pattern2))
        p1 = pattern1[:min_len]
        p2 = pattern2[:min_len]
        
        # Compute cosine similarity
        dot_product = np.dot(p1, p2)
        norms = np.linalg.norm(p1) * np.linalg.norm(p2)
        
        if norms == 0:
            return 0.0
            
        similarity = dot_product / norms
        return max(0.0, similarity)  # Ensure non-negative
    
    def _simulate_encoding(self, pattern: np.ndarray, duration: float):
        """Simulate neural activity during memory encoding"""
        # Inject pattern into DG (entry point)
        dg_pattern = pattern[:self.regions['DG'].n_neurons]
        self.regions['DG'].inject_pattern(dg_pattern, intensity=15.0)
        
        # Create Brian2 network
        net = self._create_network()
        
        # Run encoding simulation
        net.run(duration * b2.ms)
        
        # Apply plasticity based on activity
        self._apply_encoding_plasticity()
    
    def _simulate_retrieval(self, pattern: np.ndarray):
        """Simulate neural activity during memory retrieval"""
        # Partial cue injection (weaker signal)
        partial_pattern = pattern * 0.5  # Reduced intensity for retrieval
        
        # Inject into CA3 (pattern completion)
        ca3_pattern = partial_pattern[:self.regions['CA3'].n_neurons]
        self.regions['CA3'].inject_pattern(ca3_pattern, intensity=8.0)
        
        # Create network and run retrieval
        net = self._create_network()
        net.run(50 * b2.ms)  # Shorter retrieval time
    
    def _create_network(self) -> b2.Network:
        """Create complete Brian2 network"""
        network_objects = []
        
        # Add all regions
        for region in self.regions.values():
            network_objects.extend([
                region.neurons, region.exc_synapses, region.inh_synapses
            ])
        
        # Add inter-regional connections
        network_objects.extend([
            self.perforant_path, self.mossy_fibers, self.schaffer_collaterals
        ])
        
        # Add monitors
        network_objects.extend(self.spike_monitors.values())
        network_objects.extend(self.state_monitors.values())
        
        return b2.Network(*network_objects)
    
    def _apply_encoding_plasticity(self):
        """Apply synaptic plasticity during encoding"""
        # Get activity patterns from each region
        for region_name, region in self.regions.items():
            activity = region.get_activity_pattern()
            
            # Apply plasticity within region
            region.apply_plasticity(activity, activity)  # Auto-associative
    
    def get_network_state(self) -> Dict[str, Any]:
        """Get current state of the hippocampal network"""
        state = {
            'regions': {},
            'connections': {},
            'memories': len(self.stored_memories)
        }
        
        # Region states
        for region_name, region in self.regions.items():
            state['regions'][region_name] = {
                'activity': region.get_activity_pattern().tolist(),
                'n_neurons': region.n_neurons,
                'spike_count': len(self.spike_monitors[region_name].t) if region_name in self.spike_monitors else 0
            }
        
        return state

class HippocampusVisualization:
    """Real-time visualization of hippocampal activity"""
    
    def __init__(self, hippocampus: HippocampalCircuit):
        self.hippocampus = hippocampus
        self.fig = None
        
    def create_dashboard(self) -> go.Figure:
        """Create interactive dashboard for hippocampal activity"""
        # Create subplots
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=['DG Activity', 'CA3 Activity', 'CA1 Activity', 
                          'Spike Raster', 'Memory Traces', 'Network Graph'],
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Initialize empty traces
        for i, region in enumerate(['DG', 'CA3', 'CA1']):
            fig.add_trace(
                go.Scatter(x=[], y=[], name=f'{region} Voltage', 
                          line=dict(color=px.colors.qualitative.Set1[i])),
                row=i+1, col=1
            )
        
        # Spike raster plot
        fig.add_trace(
            go.Scatter(x=[], y=[], mode='markers', name='Spikes',
                      marker=dict(size=2, color='red')),
            row=2, col=2
        )
        
        # Memory trace visualization
        fig.add_trace(
            go.Heatmap(z=[[]], colorscale='Viridis', name='Memory Patterns'),
            row=3, col=1
        )
        
        # Network connectivity graph
        fig.add_trace(
            go.Scatter(x=[], y=[], mode='markers+lines', name='Network'),
            row=3, col=2
        )
        
        # Update layout
        fig.update_layout(
            title="Hippocampal Circuit Real-Time Activity",
            height=800,
            showlegend=True
        )
        
        self.fig = fig
        return fig
    
    def update_activity_plots(self, time_window: float = 100.0):
        """Update activity plots with current neural data"""
        if self.fig is None:
            return
            
        # Get current network state
        state = self.hippocampus.get_network_state()
        
        # Update voltage traces for each region
        for i, (region_name, region_data) in enumerate(state['regions'].items()):
            activity = region_data['activity'][:50]  # Sample first 50 neurons
            
            # Create time axis
            t = np.linspace(0, time_window, len(activity))
            
            # Update trace
            with self.fig.batch_update():
                self.fig.data[i].x = t
                self.fig.data[i].y = activity
    
    def update_spike_raster(self):
        """Update spike raster plot"""
        spike_times = []
        neuron_ids = []
        
        for region_name, spike_monitor in self.hippocampus.spike_monitors.items():
            if len(spike_monitor.t) > 0:
                times = np.array(spike_monitor.t / b2.ms)
                neurons = np.array(spike_monitor.i)
                
                spike_times.extend(times)
                neuron_ids.extend(neurons)
        
        # Update spike raster
        if spike_times:
            with self.fig.batch_update():
                self.fig.data[3].x = spike_times
                self.fig.data[3].y = neuron_ids
    
    def update_memory_heatmap(self):
        """Update memory pattern heatmap"""
        if not self.hippocampus.stored_memories:
            return
            
        # Create matrix of memory patterns
        patterns = []
        for memory in self.hippocampus.stored_memories.values():
            pattern = memory.encoding_pattern[:100]  # First 100 elements
            patterns.append(pattern)
        
        if patterns:
            pattern_matrix = np.array(patterns)
            
            with self.fig.batch_update():
                self.fig.data[4].z = pattern_matrix

class HippocampusDemo:
    """Interactive demonstration of hippocampal memory system"""
    
    def __init__(self):
        self.hippocampus = HippocampalCircuit()
        self.visualization = HippocampusVisualization(self.hippocampus)
        self.demo_memories = self._create_demo_memories()
        
        # WebSocket server for real-time updates
        self.websocket_server = None
        self.clients = set()
        
    def _create_demo_memories(self) -> List[Dict[str, Any]]:
        """Create demonstration memories"""
        return [
            {
                'type': 'episodic',
                'content': 'Walking in the park on a sunny day',
                'location': 'Central Park',
                'time': 'afternoon',
                'emotional_valence': 0.8,
                'people': ['friend', 'dog walker'],
                'sensory': ['birds chirping', 'warm sunlight', 'fresh air']
            },
            {
                'type': 'episodic', 
                'content': 'Birthday party celebration',
                'location': 'home',
                'time': 'evening',
                'emotional_valence': 0.9,
                'people': ['family', 'friends'],
                'sensory': ['cake', 'music', 'laughter']
            },
            {
                'type': 'semantic',
                'content': 'Paris is the capital of France',
                'category': 'geography',
                'confidence': 1.0,
                'emotional_valence': 0.0
            },
            {
                'type': 'semantic',
                'content': 'Photosynthesis converts light to energy',
                'category': 'biology',
                'confidence': 0.9,
                'emotional_valence': 0.1
            },
            {
                'type': 'episodic',
                'content': 'First day at new job',
                'location': 'office building',
                'time': 'morning',
                'emotional_valence': 0.3,  # Slightly anxious
                'people': ['colleagues', 'manager'],
                'sensory': ['coffee smell', 'keyboard sounds', 'air conditioning']
            }
        ]
    
    async def run_demo(self):
        """Run interactive hippocampus demonstration"""
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger(__name__)
        
        logger.info("Starting Hippocampus Memory Demo...")
        
        # Phase 1: Memory Encoding
        logger.info("Phase 1: Encoding memories...")
        memory_ids = []
        
        for i, memory in enumerate(self.demo_memories):
            logger.info(f"Encoding memory {i+1}: {memory['content']}")
            memory_id = self.hippocampus.encode_memory(memory)
            memory_ids.append(memory_id)
            
            # Wait between encodings
            await asyncio.sleep(1.0)
        
        # Phase 2: Memory Consolidation
        logger.info("Phase 2: Memory consolidation...")
        self.hippocampus.consolidate_memories()
        await asyncio.sleep(2.0)
        
        # Phase 3: Memory Retrieval
        logger.info("Phase 3: Testing memory retrieval...")
        
        # Test retrieval with partial cues
        test_cues = [
            {'content': 'park', 'emotional_valence': 0.5},
            {'type': 'semantic', 'category': 'geography'},
            {'location': 'home', 'people': ['family']},
            {'content': 'photosynthesis'},
            {'emotional_valence': 0.3, 'time': 'morning'}
        ]
        
        for i, cue in enumerate(test_cues):
            logger.info(f"Retrieval test {i+1}: {cue}")
            retrieved = self.hippocampus.retrieve_memory(cue)
            
            if retrieved:
                logger.info(f"  → Retrieved: {retrieved.content['content']}")
                logger.info(f"  → Retrieval count: {retrieved.retrieval_count}")
            else:
                logger.info("  → No matching memory found")
            
            await asyncio.sleep(1.0)
        
        # Phase 4: Real-time visualization
        logger.info("Phase 4: Starting real-time visualization...")
        await self.start_visualization_server()
    
    async def start_visualization_server(self, port: int = 8766):
        """Start WebSocket server for real-time visualization"""
        async def handle_client(websocket, path):
            self.clients.add(websocket)
            try:
                # Send initial dashboard
                dashboard = self.visualization.create_dashboard()
                await websocket.send(json.dumps({
                    'type': 'dashboard',
                    'data': dashboard.to_json()
                }))
                
                # Keep connection alive and send updates
                while True:
                    # Update visualizations
                    self.visualization.update_activity_plots()
                    self.visualization.update_spike_raster()
                    self.visualization.update_memory_heatmap()
                    
                    # Send network state
                    state = self.hippocampus.get_network_state()
                    await websocket.send(json.dumps({
                        'type': 'state_update',
                        'data': state
                    }))
                    
                    await asyncio.sleep(0.1)  # 10 Hz updates
                    
            except websockets.exceptions.ConnectionClosed:
                pass
            finally:
                self.clients.remove(websocket)
        
        self.websocket_server = await websockets.serve(handle_client, "localhost", port)
        logging.info(f"Visualization server started on ws://localhost:{port}")
        
        # Keep server running
        await self.websocket_server.wait_closed()
    
    def create_memory_network_graph(self) -> nx.Graph:
        """Create network graph of memory associations"""
        G = nx.Graph()
        
        # Add memory nodes
        for memory_id, memory in self.hippocampus.stored_memories.items():
            G.add_node(memory_id, 
                      content=memory.content['content'][:30],
                      type=memory.content.get('type', 'unknown'),
                      consolidation=memory.consolidation_strength)
        
        # Add edges based on content similarity
        memory_items = list(self.hippocampus.stored_memories.items())
        for i, (id1, mem1) in enumerate(memory_items):
            for id2, mem2 in memory_items[i+1:]:
                similarity = self.hippocampus._compute_pattern_similarity(
                    mem1.encoding_pattern, mem2.encoding_pattern
                )
                
                if similarity > 0.5:  # Threshold for connection
                    G.add_edge(id1, id2, weight=similarity)
        
        return G
    
    def save_demo_results(self, filename: str = "hippocampus_demo_results.h5"):
        """Save demonstration results to file"""
        with h5py.File(filename, 'w') as f:
            # Save network state
            state = self.hippocampus.get_network_state()
            f.attrs['network_state'] = json.dumps(state)
            
            # Save memories
            memories_group = f.create_group('memories')
            for memory_id, memory in self.hippocampus.stored_memories.items():
                mem_group = memories_group.create_group(memory_id)
                mem_group.attrs['content'] = json.dumps(memory.content)
                mem_group.create_dataset('encoding_pattern', data=memory.encoding_pattern)
                mem_group.attrs['consolidation_strength'] = memory.consolidation_strength
                mem_group.attrs['retrieval_count'] = memory.retrieval_count
                mem_group.attrs['timestamp'] = memory.timestamp
            
            # Save spike data
            spikes_group = f.create_group('spike_data')
            for region_name, monitor in self.hippocampus.spike_monitors.items():
                if len(monitor.t) > 0:
                    region_group = spikes_group.create_group(region_name)
                    region_group.create_dataset('spike_times', data=np.array(monitor.t))
                    region_group.create_dataset('neuron_ids', data=np.array(monitor.i))
        
        logging.info(f"Demo results saved to {filename}")

# Main execution
async def main():
    """Run the hippocampus demonstration"""
    demo = HippocampusDemo()
    
    try:
        await demo.run_demo()
    except KeyboardInterrupt:
        logging.info("Demo interrupted by user")
    finally:
        # Save results
        demo.save_demo_results()
        logging.info("Hippocampus demo completed")

if __name__ == "__main__":
    # Set Brian2 preferences for faster simulation
    b2.prefs.codegen.target = 'numpy'  # Use numpy backend
    
    # Run demo
    asyncio.run(main())