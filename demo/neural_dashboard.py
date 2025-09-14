"""
Real-Time Neural Activity Dashboard
Interactive visualization of neural spikes, memory retrieval, and decision-making processes
"""

import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
import pandas as pd
import networkx as nx
import asyncio
import websockets
import json
import threading
import time
from collections import deque
from dataclasses import dataclass, asdict
from typing import Dict, List, Tuple, Optional, Any
import logging
import h5py

@dataclass
class NeuralActivityData:
    """Container for neural activity data"""
    spike_times: np.ndarray
    neuron_ids: np.ndarray
    membrane_potentials: np.ndarray
    synaptic_currents: np.ndarray
    region_activities: Dict[str, np.ndarray]
    timestamp: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'spike_times': self.spike_times.tolist() if isinstance(self.spike_times, np.ndarray) else self.spike_times,
            'neuron_ids': self.neuron_ids.tolist() if isinstance(self.neuron_ids, np.ndarray) else self.neuron_ids,
            'membrane_potentials': self.membrane_potentials.tolist() if isinstance(self.membrane_potentials, np.ndarray) else self.membrane_potentials,
            'synaptic_currents': self.synaptic_currents.tolist() if isinstance(self.synaptic_currents, np.ndarray) else self.synaptic_currents,
            'region_activities': {k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in self.region_activities.items()},
            'timestamp': self.timestamp
        }

@dataclass
class DecisionMakingState:
    """State of decision-making process"""
    options: List[str]
    option_values: List[float]
    confidence: float
    decision_time: float
    neural_evidence: Dict[str, float]
    final_choice: Optional[str] = None

class NeuralDataGenerator:
    """Generate realistic neural activity data for demonstration"""
    
    def __init__(self, n_neurons: int = 10000, n_regions: int = 8):
        self.n_neurons = n_neurons
        self.n_regions = n_regions
        
        # Define brain regions
        self.regions = {
            'Prefrontal Cortex': {'neurons': list(range(0, 1500)), 'color': '#FF6B6B'},
            'Motor Cortex': {'neurons': list(range(1500, 2500)), 'color': '#4ECDC4'},
            'Somatosensory': {'neurons': list(range(2500, 3500)), 'color': '#45B7D1'},
            'Visual Cortex': {'neurons': list(range(3500, 5000)), 'color': '#96CEB4'},
            'Auditory Cortex': {'neurons': list(range(5000, 6000)), 'color': '#FFEAA7'},
            'Hippocampus': {'neurons': list(range(6000, 7500)), 'color': '#DDA0DD'},
            'Amygdala': {'neurons': list(range(7500, 8000)), 'color': '#FFB6C1'},
            'Thalamus': {'neurons': list(range(8000, 10000)), 'color': '#F0E68C'}
        }
        
        # Neural parameters
        self.firing_rates = np.random.gamma(2, 5, n_neurons)  # 2-50 Hz range
        self.membrane_potentials = np.random.normal(-65, 5, n_neurons)  # mV
        
        # Activity patterns
        self.activity_patterns = {
            'resting': np.ones(n_neurons) * 0.1,
            'attention': np.zeros(n_neurons),
            'memory_encoding': np.zeros(n_neurons),
            'decision_making': np.zeros(n_neurons),
            'motor_planning': np.zeros(n_neurons)
        }
        
        # Set region-specific activity patterns
        self._setup_activity_patterns()
        
        # Current state
        self.current_pattern = 'resting'
        self.pattern_start_time = time.time()
        
    def _setup_activity_patterns(self):
        """Setup region-specific activity patterns"""
        # Attention pattern - enhanced PFC and parietal
        self.activity_patterns['attention'][0:1500] = 2.0  # PFC
        self.activity_patterns['attention'][2500:3500] = 1.5  # Somatosensory
        
        # Memory encoding - enhanced hippocampus and PFC
        self.activity_patterns['memory_encoding'][6000:7500] = 3.0  # Hippocampus
        self.activity_patterns['memory_encoding'][0:1500] = 1.8  # PFC
        
        # Decision making - enhanced PFC and anterior cingulate
        self.activity_patterns['decision_making'][0:1500] = 2.5  # PFC
        self.activity_patterns['decision_making'][8000:8500] = 2.0  # Thalamus
        
        # Motor planning - enhanced motor cortex
        self.activity_patterns['motor_planning'][1500:2500] = 3.0  # Motor cortex
        self.activity_patterns['motor_planning'][0:500] = 1.5  # PFC motor areas
    
    def set_activity_pattern(self, pattern_name: str):
        """Set current activity pattern"""
        if pattern_name in self.activity_patterns:
            self.current_pattern = pattern_name
            self.pattern_start_time = time.time()
    
    def generate_activity_frame(self, dt: float = 0.1) -> NeuralActivityData:
        """Generate one frame of neural activity"""
        current_time = time.time()
        
        # Get current activity multiplier
        pattern_multiplier = self.activity_patterns[self.current_pattern]
        
        # Add temporal dynamics
        time_since_start = current_time - self.pattern_start_time
        temporal_modulation = 1.0 + 0.3 * np.sin(2 * np.pi * 0.1 * time_since_start)  # 0.1 Hz oscillation
        
        # Generate spikes based on Poisson process
        effective_rates = self.firing_rates * pattern_multiplier * temporal_modulation
        spike_probabilities = effective_rates * dt / 1000.0  # Convert to probability
        
        spikes = np.random.random(self.n_neurons) < spike_probabilities
        spike_neurons = np.where(spikes)[0]
        spike_times = np.full(len(spike_neurons), current_time)
        
        # Update membrane potentials
        self.membrane_potentials += np.random.normal(0, 1, self.n_neurons)  # Noise
        
        # Spike effects on membrane potential
        self.membrane_potentials[spikes] = -50  # Spike peak
        
        # Decay towards resting potential
        self.membrane_potentials += 0.1 * (-65 - self.membrane_potentials)
        
        # Generate synaptic currents
        synaptic_currents = np.random.exponential(1.0, self.n_neurons) * pattern_multiplier
        
        # Compute region activities
        region_activities = {}
        for region_name, region_info in self.regions.items():
            region_neurons = region_info['neurons']
            region_spikes = spikes[region_neurons]
            region_activities[region_name] = np.sum(region_spikes) / len(region_neurons)
        
        return NeuralActivityData(
            spike_times=spike_times,
            neuron_ids=spike_neurons,
            membrane_potentials=self.membrane_potentials.copy(),
            synaptic_currents=synaptic_currents,
            region_activities=region_activities,
            timestamp=current_time
        )

class MemoryRetrievalSimulator:
    """Simulate memory retrieval process"""
    
    def __init__(self):
        self.memories = [
            {'id': 'mem_001', 'content': 'Walking in the park', 'strength': 0.8, 'type': 'episodic'},
            {'id': 'mem_002', 'content': 'Birthday celebration', 'strength': 0.9, 'type': 'episodic'},
            {'id': 'mem_003', 'content': 'Learning to ride a bike', 'strength': 0.7, 'type': 'episodic'},
            {'id': 'mem_004', 'content': 'Paris is capital of France', 'strength': 1.0, 'type': 'semantic'},
            {'id': 'mem_005', 'content': 'Water boils at 100°C', 'strength': 0.95, 'type': 'semantic'}
        ]
        
        self.retrieval_active = False
        self.current_retrieval = None
        self.retrieval_progress = 0.0
        
    def start_retrieval(self, cue: str) -> Dict[str, Any]:
        """Start memory retrieval process"""
        # Find best matching memory
        best_match = None
        best_score = 0.0
        
        for memory in self.memories:
            # Simple word overlap scoring
            cue_words = set(cue.lower().split())
            memory_words = set(memory['content'].lower().split())
            
            if len(cue_words) > 0 and len(memory_words) > 0:
                overlap = len(cue_words.intersection(memory_words))
                score = overlap / len(cue_words.union(memory_words))
                
                if score > best_score:
                    best_score = score
                    best_match = memory
        
        if best_match and best_score > 0.1:
            self.retrieval_active = True
            self.current_retrieval = {
                'memory': best_match,
                'cue': cue,
                'similarity': best_score,
                'start_time': time.time()
            }
            self.retrieval_progress = 0.0
            
            return self.current_retrieval
        
        return None
    
    def update_retrieval(self) -> Optional[Dict[str, Any]]:
        """Update retrieval process"""
        if not self.retrieval_active or not self.current_retrieval:
            return None
        
        # Update progress
        elapsed = time.time() - self.current_retrieval['start_time']
        retrieval_duration = 2.0  # 2 seconds for retrieval
        
        self.retrieval_progress = min(1.0, elapsed / retrieval_duration)
        
        # Complete retrieval
        if self.retrieval_progress >= 1.0:
            self.retrieval_active = False
            completed_retrieval = self.current_retrieval.copy()
            completed_retrieval['completed'] = True
            completed_retrieval['progress'] = 1.0
            return completed_retrieval
        
        # Return current progress
        current_state = self.current_retrieval.copy()
        current_state['progress'] = self.retrieval_progress
        current_state['completed'] = False
        
        return current_state

class DecisionMakingSimulator:
    """Simulate decision-making process"""
    
    def __init__(self):
        self.decision_active = False
        self.current_decision = None
        self.evidence_accumulation = {}
        
    def start_decision(self, options: List[str]) -> DecisionMakingState:
        """Start decision-making process"""
        self.decision_active = True
        
        # Initialize evidence accumulation
        self.evidence_accumulation = {option: 0.0 for option in options}
        
        # Random initial values and drift rates
        option_values = np.random.random(len(options))
        
        self.current_decision = DecisionMakingState(
            options=options,
            option_values=option_values.tolist(),
            confidence=0.0,
            decision_time=time.time(),
            neural_evidence=self.evidence_accumulation.copy()
        )
        
        return self.current_decision
    
    def update_decision(self) -> Optional[DecisionMakingState]:
        """Update decision-making process using drift-diffusion model"""
        if not self.decision_active or not self.current_decision:
            return None
        
        # Drift-diffusion dynamics
        dt = 0.1
        drift_rates = np.random.normal(0, 1, len(self.current_decision.options))
        noise = np.random.normal(0, 0.5, len(self.current_decision.options))
        
        # Update evidence
        for i, option in enumerate(self.current_decision.options):
            self.evidence_accumulation[option] += drift_rates[i] * dt + noise[i] * np.sqrt(dt)
            
        # Update option values
        evidence_values = list(self.evidence_accumulation.values())
        max_evidence = max(evidence_values)
        
        # Softmax transformation for probabilities
        exp_values = np.exp(np.array(evidence_values) - max_evidence)
        probabilities = exp_values / np.sum(exp_values)
        
        self.current_decision.option_values = probabilities.tolist()
        self.current_decision.neural_evidence = self.evidence_accumulation.copy()
        
        # Check for decision threshold
        max_prob = max(probabilities)
        self.current_decision.confidence = max_prob
        
        if max_prob > 0.8:  # Decision threshold
            winner_idx = np.argmax(probabilities)
            self.current_decision.final_choice = self.current_decision.options[winner_idx]
            self.decision_active = False
        
        return self.current_decision

class NeuralDashboard:
    """Main neural activity dashboard"""
    
    def __init__(self):
        self.app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
        self.neural_generator = NeuralDataGenerator()
        self.memory_simulator = MemoryRetrievalSimulator()
        self.decision_simulator = DecisionMakingSimulator()
        
        # Data buffers
        self.spike_buffer = deque(maxlen=1000)
        self.voltage_buffer = deque(maxlen=500)
        self.region_activity_buffer = deque(maxlen=200)
        
        # Setup layout
        self.setup_layout()
        self.setup_callbacks()
        
        # Background data generation
        self.data_thread = None
        self.running = False
        
    def setup_layout(self):
        """Setup dashboard layout"""
        self.app.layout = dbc.Container([
            dbc.Row([
                dbc.Col([
                    html.H1("🧠 Neural Activity Dashboard", className="text-center mb-4"),
                    html.P("Real-time visualization of neural spikes, memory retrieval, and decision-making",
                          className="text-center text-muted")
                ])
            ]),
            
            # Control panel
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H5("Neural State Control"),
                            dbc.ButtonGroup([
                                dbc.Button("Resting", id="btn-resting", color="secondary", size="sm"),
                                dbc.Button("Attention", id="btn-attention", color="primary", size="sm"),
                                dbc.Button("Memory", id="btn-memory", color="success", size="sm"),
                                dbc.Button("Decision", id="btn-decision", color="warning", size="sm"),
                                dbc.Button("Motor", id="btn-motor", color="info", size="sm")
                            ], className="mb-3"),
                            
                            html.Div([
                                dbc.InputGroup([
                                    dbc.Input(id="memory-cue", placeholder="Enter memory cue...", type="text"),
                                    dbc.Button("Retrieve", id="btn-retrieve", color="success")
                                ], className="mb-2"),
                                
                                dbc.InputGroup([
                                    dbc.Input(id="decision-options", placeholder="Option1, Option2, Option3", type="text"),
                                    dbc.Button("Decide", id="btn-decide", color="warning")
                                ])
                            ])
                        ])
                    ])
                ], width=12)
            ], className="mb-4"),
            
            # Main visualizations
            dbc.Row([
                dbc.Col([
                    dcc.Graph(id="spike-raster", style={'height': '400px'})
                ], width=6),
                dbc.Col([
                    dcc.Graph(id="region-activity", style={'height': '400px'})
                ], width=6)
            ], className="mb-4"),
            
            dbc.Row([
                dbc.Col([
                    dcc.Graph(id="membrane-voltage", style={'height': '350px'})
                ], width=6),
                dbc.Col([
                    dcc.Graph(id="network-graph", style={'height': '350px'})
                ], width=6)
            ], className="mb-4"),
            
            # Memory and decision panels
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("Memory Retrieval"),
                        dbc.CardBody(id="memory-panel")
                    ])
                ], width=6),
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("Decision Making"),
                        dbc.CardBody(id="decision-panel")
                    ])
                ], width=6)
            ]),
            
            # Auto-refresh
            dcc.Interval(id="interval-component", interval=100, n_intervals=0),  # 100ms updates
            
            # Hidden divs for data storage
            html.Div(id="neural-data-store", style={'display': 'none'}),
            html.Div(id="memory-data-store", style={'display': 'none'}),
            html.Div(id="decision-data-store", style={'display': 'none'})
            
        ], fluid=True)
    
    def setup_callbacks(self):
        """Setup dashboard callbacks"""
        
        # Neural state control buttons
        @self.app.callback(
            Output("neural-data-store", "children"),
            [Input("btn-resting", "n_clicks"),
             Input("btn-attention", "n_clicks"),
             Input("btn-memory", "n_clicks"),
             Input("btn-decision", "n_clicks"),
             Input("btn-motor", "n_clicks"),
             Input("interval-component", "n_intervals")]
        )
        def update_neural_state(resting, attention, memory, decision, motor, n_intervals):
            ctx = dash.callback_context
            
            if ctx.triggered:
                button_id = ctx.triggered[0]['prop_id'].split('.')[0]
                
                if button_id == "btn-resting":
                    self.neural_generator.set_activity_pattern('resting')
                elif button_id == "btn-attention":
                    self.neural_generator.set_activity_pattern('attention')
                elif button_id == "btn-memory":
                    self.neural_generator.set_activity_pattern('memory_encoding')
                elif button_id == "btn-decision":
                    self.neural_generator.set_activity_pattern('decision_making')
                elif button_id == "btn-motor":
                    self.neural_generator.set_activity_pattern('motor_planning')
            
            # Generate new data frame
            activity_data = self.neural_generator.generate_activity_frame()
            
            # Store in buffers
            self.spike_buffer.extend(zip(activity_data.spike_times, activity_data.neuron_ids))
            
            # Sample neurons for voltage display
            sample_neurons = np.random.choice(len(activity_data.membrane_potentials), 50, replace=False)
            voltage_sample = activity_data.membrane_potentials[sample_neurons]
            self.voltage_buffer.append((activity_data.timestamp, voltage_sample))
            
            # Store region activities
            self.region_activity_buffer.append((activity_data.timestamp, activity_data.region_activities))
            
            return json.dumps(activity_data.to_dict())
        
        # Memory retrieval
        @self.app.callback(
            Output("memory-data-store", "children"),
            [Input("btn-retrieve", "n_clicks"),
             Input("interval-component", "n_intervals")],
            [State("memory-cue", "value")]
        )
        def handle_memory_retrieval(n_clicks, n_intervals, cue):
            ctx = dash.callback_context
            
            if ctx.triggered and ctx.triggered[0]['prop_id'] == "btn-retrieve.n_clicks" and cue:
                retrieval_result = self.memory_simulator.start_retrieval(cue)
                if retrieval_result:
                    return json.dumps(retrieval_result)
            
            # Update ongoing retrieval
            current_retrieval = self.memory_simulator.update_retrieval()
            if current_retrieval:
                return json.dumps(current_retrieval)
            
            return json.dumps({})
        
        # Decision making
        @self.app.callback(
            Output("decision-data-store", "children"),
            [Input("btn-decide", "n_clicks"),
             Input("interval-component", "n_intervals")],
            [State("decision-options", "value")]
        )
        def handle_decision_making(n_clicks, n_intervals, options_str):
            ctx = dash.callback_context
            
            if ctx.triggered and ctx.triggered[0]['prop_id'] == "btn-decide.n_clicks" and options_str:
                options = [opt.strip() for opt in options_str.split(',') if opt.strip()]
                if len(options) >= 2:
                    decision_state = self.decision_simulator.start_decision(options)
                    return json.dumps(asdict(decision_state))
            
            # Update ongoing decision
            current_decision = self.decision_simulator.update_decision()
            if current_decision:
                return json.dumps(asdict(current_decision))
            
            return json.dumps({})
        
        # Spike raster plot
        @self.app.callback(
            Output("spike-raster", "figure"),
            [Input("neural-data-store", "children")]
        )
        def update_spike_raster(neural_data_json):
            if not self.spike_buffer:
                return go.Figure()
            
            # Get recent spikes
            recent_spikes = list(self.spike_buffer)[-500:]  # Last 500 spikes
            
            if not recent_spikes:
                return go.Figure()
            
            spike_times, neuron_ids = zip(*recent_spikes)
            
            # Color by brain region
            colors = []
            for neuron_id in neuron_ids:
                region_color = '#888888'  # Default
                for region_name, region_info in self.neural_generator.regions.items():
                    if neuron_id in region_info['neurons']:
                        region_color = region_info['color']
                        break
                colors.append(region_color)
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=spike_times,
                y=neuron_ids,
                mode='markers',
                marker=dict(size=3, color=colors, opacity=0.7),
                name='Spikes'
            ))
            
            fig.update_layout(
                title="Neural Spike Raster",
                xaxis_title="Time (s)",
                yaxis_title="Neuron ID",
                height=400
            )
            
            return fig
        
        # Region activity plot
        @self.app.callback(
            Output("region-activity", "figure"),
            [Input("neural-data-store", "children")]
        )
        def update_region_activity(neural_data_json):
            if not self.region_activity_buffer:
                return go.Figure()
            
            # Extract time series for each region
            times = [item[0] for item in self.region_activity_buffer]
            
            fig = go.Figure()
            
            for region_name, region_info in self.neural_generator.regions.items():
                activities = [item[1].get(region_name, 0) for item in self.region_activity_buffer]
                
                fig.add_trace(go.Scatter(
                    x=times,
                    y=activities,
                    mode='lines',
                    name=region_name,
                    line=dict(color=region_info['color'])
                ))
            
            fig.update_layout(
                title="Brain Region Activity",
                xaxis_title="Time (s)",
                yaxis_title="Activity Level",
                height=400,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            
            return fig
        
        # Membrane voltage plot
        @self.app.callback(
            Output("membrane-voltage", "figure"),
            [Input("neural-data-store", "children")]
        )
        def update_membrane_voltage(neural_data_json):
            if not self.voltage_buffer:
                return go.Figure()
            
            # Get recent voltage data
            recent_data = list(self.voltage_buffer)[-100:]  # Last 100 timepoints
            
            if not recent_data:
                return go.Figure()
            
            times = [item[0] for item in recent_data]
            
            fig = go.Figure()
            
            # Plot sample of neurons
            for i in range(min(10, len(recent_data[0][1]))):  # First 10 neurons
                voltages = [item[1][i] for item in recent_data]
                
                fig.add_trace(go.Scatter(
                    x=times,
                    y=voltages,
                    mode='lines',
                    name=f'Neuron {i}',
                    opacity=0.7
                ))
            
            fig.update_layout(
                title="Membrane Potentials",
                xaxis_title="Time (s)",
                yaxis_title="Voltage (mV)",
                height=350,
                showlegend=False
            )
            
            return fig
        
        # Network connectivity graph
        @self.app.callback(
            Output("network-graph", "figure"),
            [Input("neural-data-store", "children")]
        )
        def update_network_graph(neural_data_json):
            # Create simplified network graph of brain regions
            G = nx.Graph()
            
            # Add nodes for brain regions
            regions = list(self.neural_generator.regions.keys())
            for region in regions:
                G.add_node(region)
            
            # Add edges (simplified connectivity)
            connections = [
                ('Prefrontal Cortex', 'Motor Cortex'),
                ('Prefrontal Cortex', 'Hippocampus'),
                ('Hippocampus', 'Amygdala'),
                ('Thalamus', 'Prefrontal Cortex'),
                ('Thalamus', 'Motor Cortex'),
                ('Visual Cortex', 'Prefrontal Cortex'),
                ('Auditory Cortex', 'Prefrontal Cortex'),
                ('Somatosensory', 'Motor Cortex')
            ]
            
            G.add_edges_from(connections)
            
            # Layout
            pos = nx.spring_layout(G, k=3, iterations=50)
            
            # Extract coordinates
            node_x = [pos[node][0] for node in G.nodes()]
            node_y = [pos[node][1] for node in G.nodes()]
            
            # Get current activity levels
            current_activities = {}
            if self.region_activity_buffer:
                current_activities = self.region_activity_buffer[-1][1]
            
            # Node colors based on activity
            node_colors = []
            for region in G.nodes():
                activity = current_activities.get(region, 0)
                # Scale activity to color intensity
                intensity = min(1.0, activity * 5)  # Scale factor
                node_colors.append(intensity)
            
            # Edge traces
            edge_x = []
            edge_y = []
            for edge in G.edges():
                x0, y0 = pos[edge[0]]
                x1, y1 = pos[edge[1]]
                edge_x.extend([x0, x1, None])
                edge_y.extend([y0, y1, None])
            
            fig = go.Figure()
            
            # Add edges
            fig.add_trace(go.Scatter(
                x=edge_x, y=edge_y,
                mode='lines',
                line=dict(width=2, color='lightgray'),
                hoverinfo='none',
                showlegend=False
            ))
            
            # Add nodes
            fig.add_trace(go.Scatter(
                x=node_x, y=node_y,
                mode='markers+text',
                marker=dict(
                    size=20,
                    color=node_colors,
                    colorscale='Reds',
                    cmin=0,
                    cmax=1,
                    colorbar=dict(title="Activity Level")
                ),
                text=list(G.nodes()),
                textposition="middle center",
                textfont=dict(size=8),
                hoverinfo='text',
                showlegend=False
            ))
            
            fig.update_layout(
                title="Brain Network Connectivity",
                showlegend=False,
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                height=350,
                margin=dict(l=0, r=0, t=30, b=0)
            )
            
            return fig
        
        # Memory panel
        @self.app.callback(
            Output("memory-panel", "children"),
            [Input("memory-data-store", "children")]
        )
        def update_memory_panel(memory_data_json):
            if not memory_data_json:
                return html.P("No active memory retrieval", className="text-muted")
            
            try:
                memory_data = json.loads(memory_data_json)
                
                if not memory_data:
                    return html.P("No active memory retrieval", className="text-muted")
                
                memory = memory_data.get('memory', {})
                progress = memory_data.get('progress', 0)
                completed = memory_data.get('completed', False)
                
                content = [
                    html.H6(f"Retrieving: {memory.get('content', 'Unknown')}", className="mb-2"),
                    html.P(f"Type: {memory.get('type', 'Unknown')}", className="small text-muted"),
                    html.P(f"Strength: {memory.get('strength', 0):.2f}", className="small text-muted"),
                    dbc.Progress(value=progress*100, className="mb-2")
                ]
                
                if completed:
                    content.append(dbc.Alert("Memory retrieved successfully!", color="success", className="mt-2"))
                else:
                    content.append(html.P(f"Progress: {progress*100:.1f}%", className="small"))
                
                return content
                
            except json.JSONDecodeError:
                return html.P("Error loading memory data", className="text-danger")
        
        # Decision panel
        @self.app.callback(
            Output("decision-panel", "children"),
            [Input("decision-data-store", "children")]
        )
        def update_decision_panel(decision_data_json):
            if not decision_data_json:
                return html.P("No active decision process", className="text-muted")
            
            try:
                decision_data = json.loads(decision_data_json)
                
                if not decision_data:
                    return html.P("No active decision process", className="text-muted")
                
                options = decision_data.get('options', [])
                option_values = decision_data.get('option_values', [])
                confidence = decision_data.get('confidence', 0)
                final_choice = decision_data.get('final_choice')
                
                content = [
                    html.H6("Decision Options:", className="mb-2")
                ]
                
                # Show option probabilities
                for i, (option, value) in enumerate(zip(options, option_values)):
                    content.extend([
                        html.P(f"{option}: {value:.3f}", className="small mb-1"),
                        dbc.Progress(value=value*100, color="primary" if i == 0 else "secondary", className="mb-2")
                    ])
                
                content.append(html.P(f"Confidence: {confidence:.3f}", className="small text-muted"))
                
                if final_choice:
                    content.append(dbc.Alert(f"Decision: {final_choice}", color="success", className="mt-2"))
                
                return content
                
            except json.JSONDecodeError:
                return html.P("Error loading decision data", className="text-danger")
    
    def run_server(self, host: str = "127.0.0.1", port: int = 8050, debug: bool = False):
        """Run the dashboard server"""
        self.running = True
        
        print(f"🧠 Neural Dashboard starting at http://{host}:{port}")
        print("Features:")
        print("  • Real-time neural spike visualization")
        print("  • Brain region activity monitoring")
        print("  • Memory retrieval simulation")
        print("  • Decision-making process visualization")
        print("  • Interactive neural state control")
        print("\nPress Ctrl+C to stop the server")
        
        try:
            self.app.run_server(host=host, port=port, debug=debug)
        except KeyboardInterrupt:
            print("\nShutting down Neural Dashboard...")
        finally:
            self.running = False

# Main execution
def main():
    """Run the neural dashboard"""
    dashboard = NeuralDashboard()
    dashboard.run_server(debug=False)

if __name__ == "__main__":
    main()