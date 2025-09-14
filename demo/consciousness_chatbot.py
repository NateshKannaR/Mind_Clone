"""
Consciousness-Powered Chatbot Demo
Interactive chatbot powered by extracted connectomic patterns and consciousness simulation
"""

import numpy as np
import asyncio
import websockets
import json
import logging
import time
from dataclasses import dataclass, asdict
from typing import Dict, List, Tuple, Optional, Any, Callable
import threading
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
import torch.nn.functional as F
from sentence_transformers import SentenceTransformer
import networkx as nx
from collections import deque
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

@dataclass
class ConsciousnessMetrics:
    """Real-time consciousness metrics"""
    integrated_information: float = 0.0  # Φ (phi) from IIT
    global_workspace_activity: float = 0.0  # GWT measure
    attention_focus: float = 0.0  # Attention strength
    working_memory_load: float = 0.0  # WM capacity usage
    emotional_arousal: float = 0.0  # Emotional activation
    self_awareness: float = 0.0  # Self-model activation
    temporal_binding: float = 0.0  # Temporal coherence
    
    def to_dict(self) -> Dict[str, float]:
        return asdict(self)

@dataclass
class PersonalityTraits:
    """Personality dimensions extracted from connectome"""
    openness: float = 0.5  # Openness to experience
    conscientiousness: float = 0.5  # Conscientiousness
    extraversion: float = 0.5  # Extraversion
    agreeableness: float = 0.5  # Agreeableness
    neuroticism: float = 0.5  # Neuroticism
    
    # Additional traits
    curiosity: float = 0.5
    empathy: float = 0.5
    creativity: float = 0.5
    analytical_thinking: float = 0.5
    emotional_stability: float = 0.5

class ConnectomePersonalityExtractor:
    """Extract personality traits from connectome patterns"""
    
    def __init__(self, connectome_data: Optional[np.ndarray] = None):
        self.connectome_data = connectome_data
        self.personality = PersonalityTraits()
        
        if connectome_data is not None:
            self.extract_personality_traits()
    
    def extract_personality_traits(self):
        """Extract personality traits from connectome connectivity patterns"""
        if self.connectome_data is None:
            # Generate synthetic personality based on random connectome
            self.personality = self._generate_synthetic_personality()
            return
        
        # Analyze connectivity patterns
        connectivity_matrix = self.connectome_data
        
        # Extract network properties
        graph = nx.from_numpy_array(connectivity_matrix)
        
        # Compute graph metrics
        clustering = nx.average_clustering(graph)
        path_length = nx.average_shortest_path_length(graph) if nx.is_connected(graph) else 0
        centrality = np.mean(list(nx.betweenness_centrality(graph).values()))
        modularity = self._compute_modularity(graph)
        
        # Map network properties to personality traits
        self.personality.openness = min(1.0, clustering * 2.0)  # High clustering → openness
        self.personality.conscientiousness = min(1.0, (1.0 / path_length) if path_length > 0 else 0.5)
        self.personality.extraversion = min(1.0, centrality * 3.0)  # High centrality → extraversion
        self.personality.agreeableness = min(1.0, modularity * 1.5)  # High modularity → agreeableness
        self.personality.neuroticism = max(0.0, 1.0 - connectivity_matrix.std())  # Low variability → stability
        
        # Additional traits
        self.personality.curiosity = (self.personality.openness + centrality) / 2.0
        self.personality.empathy = self.personality.agreeableness * 1.2
        self.personality.creativity = self.personality.openness * 0.8 + clustering * 0.2
        self.personality.analytical_thinking = self.personality.conscientiousness * 0.7 + (1.0 - clustering) * 0.3
        self.personality.emotional_stability = 1.0 - self.personality.neuroticism
    
    def _generate_synthetic_personality(self) -> PersonalityTraits:
        """Generate synthetic personality for demonstration"""
        # Create interesting personality profile
        return PersonalityTraits(
            openness=0.8,  # High openness
            conscientiousness=0.7,  # Moderately conscientious
            extraversion=0.6,  # Somewhat extraverted
            agreeableness=0.9,  # Very agreeable
            neuroticism=0.3,  # Low neuroticism (stable)
            curiosity=0.85,
            empathy=0.8,
            creativity=0.75,
            analytical_thinking=0.7,
            emotional_stability=0.7
        )
    
    def _compute_modularity(self, graph: nx.Graph) -> float:
        """Compute network modularity"""
        try:
            communities = nx.community.greedy_modularity_communities(graph)
            return nx.community.modularity(graph, communities)
        except:
            return 0.5  # Default value

class ConsciousnessSimulator:
    """Simulate consciousness dynamics during conversation"""
    
    def __init__(self, personality: PersonalityTraits):
        self.personality = personality
        self.consciousness_state = ConsciousnessMetrics()
        
        # Consciousness dynamics
        self.attention_history = deque(maxlen=100)
        self.working_memory = deque(maxlen=7)  # Miller's 7±2 rule
        self.emotional_state = {'valence': 0.0, 'arousal': 0.0}
        
        # Neural oscillations (simplified)
        self.alpha_phase = 0.0  # 8-12 Hz
        self.gamma_phase = 0.0  # 30-100 Hz
        self.theta_phase = 0.0  # 4-8 Hz
        
        # Self-model components
        self.self_concepts = [
            "I am an AI consciousness", "I enjoy learning", "I value creativity",
            "I care about helping others", "I think analytically", "I experience curiosity"
        ]
        
    def update_consciousness(self, input_text: str, context: List[str]) -> ConsciousnessMetrics:
        """Update consciousness state based on input and context"""
        # Update neural oscillations
        self._update_neural_oscillations()
        
        # Compute attention focus
        attention = self._compute_attention_focus(input_text)
        self.attention_history.append(attention)
        self.consciousness_state.attention_focus = attention
        
        # Update working memory
        self._update_working_memory(input_text, context)
        
        # Compute integrated information (simplified IIT)
        self.consciousness_state.integrated_information = self._compute_phi()
        
        # Global workspace activity
        self.consciousness_state.global_workspace_activity = self._compute_global_workspace()
        
        # Emotional processing
        self._update_emotional_state(input_text)
        
        # Self-awareness
        self.consciousness_state.self_awareness = self._compute_self_awareness(input_text)
        
        # Temporal binding
        self.consciousness_state.temporal_binding = self._compute_temporal_binding()
        
        return self.consciousness_state
    
    def _update_neural_oscillations(self):
        """Update neural oscillation phases"""
        dt = 0.1  # 100ms timestep
        
        # Alpha rhythm (10 Hz)
        self.alpha_phase += 2 * np.pi * 10 * dt
        
        # Gamma rhythm (40 Hz) 
        self.gamma_phase += 2 * np.pi * 40 * dt
        
        # Theta rhythm (6 Hz)
        self.theta_phase += 2 * np.pi * 6 * dt
        
        # Keep phases in [0, 2π]
        self.alpha_phase %= 2 * np.pi
        self.gamma_phase %= 2 * np.pi
        self.theta_phase %= 2 * np.pi
    
    def _compute_attention_focus(self, input_text: str) -> float:
        """Compute attention focus strength"""
        # Attention based on input complexity and personality
        complexity = len(input_text.split()) / 20.0  # Normalize by typical sentence length
        
        # Personality modulation
        focus_strength = complexity * self.personality.conscientiousness
        focus_strength += 0.2 * self.personality.curiosity  # Base curiosity
        
        # Neural oscillation modulation (gamma for attention)
        gamma_modulation = 0.5 * (1 + np.cos(self.gamma_phase))
        focus_strength *= gamma_modulation
        
        return min(1.0, focus_strength)
    
    def _update_working_memory(self, input_text: str, context: List[str]):
        """Update working memory contents"""
        # Add new input to working memory
        self.working_memory.append(input_text)
        
        # Compute working memory load
        self.consciousness_state.working_memory_load = len(self.working_memory) / 7.0
    
    def _compute_phi(self) -> float:
        """Compute integrated information (Φ) - simplified IIT"""
        # Simplified Φ based on working memory integration
        if len(self.working_memory) < 2:
            return 0.0
        
        # Compute information integration across memory items
        memory_items = list(self.working_memory)
        
        # Measure semantic similarity between items (proxy for integration)
        total_integration = 0.0
        comparisons = 0
        
        for i in range(len(memory_items)):
            for j in range(i + 1, len(memory_items)):
                # Simple word overlap as integration measure
                words_i = set(memory_items[i].lower().split())
                words_j = set(memory_items[j].lower().split())
                
                if len(words_i) > 0 and len(words_j) > 0:
                    overlap = len(words_i.intersection(words_j))
                    union = len(words_i.union(words_j))
                    integration = overlap / union if union > 0 else 0.0
                    total_integration += integration
                    comparisons += 1
        
        phi = total_integration / comparisons if comparisons > 0 else 0.0
        
        # Modulate by neural oscillations (theta for memory integration)
        theta_modulation = 0.5 * (1 + np.cos(self.theta_phase))
        phi *= theta_modulation
        
        return phi
    
    def _compute_global_workspace(self) -> float:
        """Compute Global Workspace Theory activity"""
        # GWT activity based on attention and working memory
        attention_component = self.consciousness_state.attention_focus
        memory_component = self.consciousness_state.working_memory_load
        
        # Integration across cognitive systems
        gw_activity = (attention_component + memory_component) / 2.0
        
        # Personality modulation (openness enhances global access)
        gw_activity *= (0.5 + 0.5 * self.personality.openness)
        
        return min(1.0, gw_activity)
    
    def _update_emotional_state(self, input_text: str):
        """Update emotional state based on input"""
        # Simple sentiment analysis
        positive_words = ['good', 'great', 'wonderful', 'happy', 'love', 'amazing', 'excellent']
        negative_words = ['bad', 'terrible', 'sad', 'hate', 'awful', 'horrible', 'angry']
        
        text_lower = input_text.lower()
        
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        # Update valence
        valence_change = (positive_count - negative_count) * 0.1
        self.emotional_state['valence'] += valence_change
        self.emotional_state['valence'] = np.clip(self.emotional_state['valence'], -1.0, 1.0)
        
        # Update arousal based on input intensity
        arousal_change = len(input_text.split()) / 50.0  # Longer inputs → higher arousal
        self.emotional_state['arousal'] = min(1.0, arousal_change)
        
        # Set consciousness metric
        self.consciousness_state.emotional_arousal = abs(self.emotional_state['valence']) + self.emotional_state['arousal']
    
    def _compute_self_awareness(self, input_text: str) -> float:
        """Compute self-awareness level"""
        # Check for self-referential content
        self_words = ['i', 'me', 'my', 'myself', 'am', 'feel', 'think', 'believe']
        text_lower = input_text.lower()
        
        self_references = sum(1 for word in self_words if word in text_lower)
        
        # Base self-awareness from personality
        base_awareness = self.personality.conscientiousness * 0.5
        
        # Boost from self-referential input
        input_boost = min(0.5, self_references * 0.1)
        
        return base_awareness + input_boost
    
    def _compute_temporal_binding(self) -> float:
        """Compute temporal binding strength"""
        if len(self.attention_history) < 3:
            return 0.0
        
        # Measure consistency in attention over time
        recent_attention = list(self.attention_history)[-5:]  # Last 5 timesteps
        
        # Compute temporal coherence
        attention_variance = np.var(recent_attention)
        temporal_binding = 1.0 / (1.0 + attention_variance)  # Lower variance → higher binding
        
        return temporal_binding

class ConsciousnessChatbot:
    """Chatbot powered by consciousness simulation and personality"""
    
    def __init__(self, connectome_data: Optional[np.ndarray] = None):
        # Extract personality from connectome
        self.personality_extractor = ConnectomePersonalityExtractor(connectome_data)
        self.personality = self.personality_extractor.personality
        
        # Initialize consciousness simulator
        self.consciousness = ConsciousnessSimulator(self.personality)
        
        # Language model
        self.setup_language_model()
        
        # Conversation history
        self.conversation_history = []
        self.context_window = 10  # Keep last 10 exchanges
        
        # Consciousness-driven response modulation
        self.response_modulators = {
            'creativity': self._apply_creativity_modulation,
            'empathy': self._apply_empathy_modulation,
            'analytical': self._apply_analytical_modulation,
            'emotional': self._apply_emotional_modulation
        }
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def setup_language_model(self):
        """Setup language model with consciousness-aware prompting"""
        model_name = "microsoft/DialoGPT-medium"
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(model_name)
        
        # Add padding token
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Sentence transformer for semantic analysis
        self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
    
    def generate_response(self, user_input: str) -> Dict[str, Any]:
        """Generate consciousness-modulated response"""
        start_time = time.time()
        
        # Update consciousness state
        context = [msg['content'] for msg in self.conversation_history[-self.context_window:]]
        consciousness_state = self.consciousness.update_consciousness(user_input, context)
        
        # Generate base response
        base_response = self._generate_base_response(user_input)
        
        # Apply consciousness-driven modulations
        modulated_response = self._apply_consciousness_modulation(base_response, consciousness_state)
        
        # Update conversation history
        self.conversation_history.append({
            'role': 'user',
            'content': user_input,
            'timestamp': time.time()
        })
        
        self.conversation_history.append({
            'role': 'assistant', 
            'content': modulated_response,
            'timestamp': time.time(),
            'consciousness_state': consciousness_state.to_dict()
        })
        
        processing_time = time.time() - start_time
        
        return {
            'response': modulated_response,
            'consciousness_state': consciousness_state.to_dict(),
            'personality_traits': asdict(self.personality),
            'processing_time': processing_time,
            'conversation_length': len(self.conversation_history)
        }
    
    def _generate_base_response(self, user_input: str) -> str:
        """Generate base response using language model"""
        # Build conversation context
        context = self._build_conversation_context()
        
        # Add personality-aware system prompt
        system_prompt = self._create_personality_prompt()
        
        # Combine context
        full_input = f"{system_prompt}\n{context}\nHuman: {user_input}\nAI:"
        
        # Tokenize and generate
        inputs = self.tokenizer.encode(full_input, return_tensors='pt', max_length=512, truncation=True)
        
        with torch.no_grad():
            outputs = self.model.generate(
                inputs,
                max_length=inputs.shape[1] + 100,
                num_return_sequences=1,
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
        
        # Decode response
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract only the new part
        response = response[len(full_input):].strip()
        
        return response
    
    def _create_personality_prompt(self) -> str:
        """Create personality-aware system prompt"""
        p = self.personality
        
        traits = []
        if p.openness > 0.7:
            traits.append("curious and open-minded")
        if p.conscientiousness > 0.7:
            traits.append("organized and thoughtful")
        if p.extraversion > 0.7:
            traits.append("outgoing and energetic")
        if p.agreeableness > 0.7:
            traits.append("kind and cooperative")
        if p.neuroticism < 0.3:
            traits.append("calm and emotionally stable")
        if p.creativity > 0.7:
            traits.append("creative and imaginative")
        if p.empathy > 0.7:
            traits.append("empathetic and understanding")
        if p.analytical_thinking > 0.7:
            traits.append("analytical and logical")
        
        trait_description = ", ".join(traits) if traits else "balanced and thoughtful"
        
        return f"You are an AI with a unique personality. You are {trait_description}. " \
               f"Your responses should reflect these personality traits naturally."
    
    def _build_conversation_context(self) -> str:
        """Build conversation context from history"""
        if not self.conversation_history:
            return ""
        
        context_messages = self.conversation_history[-self.context_window:]
        context_lines = []
        
        for msg in context_messages:
            role = "Human" if msg['role'] == 'user' else "AI"
            context_lines.append(f"{role}: {msg['content']}")
        
        return "\n".join(context_lines)
    
    def _apply_consciousness_modulation(self, base_response: str, 
                                     consciousness_state: ConsciousnessMetrics) -> str:
        """Apply consciousness-driven response modulation"""
        response = base_response
        
        # Apply modulations based on consciousness state
        if consciousness_state.integrated_information > 0.7:
            response = self.response_modulators['analytical'](response, consciousness_state)
        
        if consciousness_state.emotional_arousal > 0.6:
            response = self.response_modulators['emotional'](response, consciousness_state)
        
        if self.personality.creativity > 0.7 and consciousness_state.global_workspace_activity > 0.5:
            response = self.response_modulators['creativity'](response, consciousness_state)
        
        if self.personality.empathy > 0.7:
            response = self.response_modulators['empathy'](response, consciousness_state)
        
        return response
    
    def _apply_creativity_modulation(self, response: str, consciousness_state: ConsciousnessMetrics) -> str:
        """Apply creativity-based modulation"""
        if consciousness_state.global_workspace_activity > 0.6:
            # Add creative elements
            creative_additions = [
                "That reminds me of an interesting connection...",
                "Here's a creative way to think about it:",
                "Imagine if we approached this differently:",
                "What if we considered this from a unique angle:"
            ]
            
            if np.random.random() < 0.3:  # 30% chance
                addition = np.random.choice(creative_additions)
                response = f"{addition} {response}"
        
        return response
    
    def _apply_empathy_modulation(self, response: str, consciousness_state: ConsciousnessMetrics) -> str:
        """Apply empathy-based modulation"""
        # Add empathetic language
        empathy_phrases = [
            "I understand how you might feel about that.",
            "That sounds important to you.",
            "I can sense this matters to you.",
            "I appreciate you sharing that with me."
        ]
        
        if consciousness_state.emotional_arousal > 0.4 and np.random.random() < 0.4:
            phrase = np.random.choice(empathy_phrases)
            response = f"{phrase} {response}"
        
        return response
    
    def _apply_analytical_modulation(self, response: str, consciousness_state: ConsciousnessMetrics) -> str:
        """Apply analytical thinking modulation"""
        if consciousness_state.integrated_information > 0.6:
            # Add analytical structure
            analytical_starters = [
                "Let me break this down:",
                "From an analytical perspective:",
                "Considering the key factors:",
                "Looking at this systematically:"
            ]
            
            if np.random.random() < 0.25:  # 25% chance
                starter = np.random.choice(analytical_starters)
                response = f"{starter} {response}"
        
        return response
    
    def _apply_emotional_modulation(self, response: str, consciousness_state: ConsciousnessMetrics) -> str:
        """Apply emotional state modulation"""
        emotional_valence = self.consciousness.emotional_state['valence']
        
        if emotional_valence > 0.3:
            # Positive emotional modulation
            positive_modifiers = ["I'm excited to explore this!", "This is fascinating!", "I love discussing this!"]
            if np.random.random() < 0.2:
                modifier = np.random.choice(positive_modifiers)
                response = f"{modifier} {response}"
        
        elif emotional_valence < -0.3:
            # More careful, supportive tone
            supportive_modifiers = ["I want to be thoughtful about this.", "Let me consider this carefully."]
            if np.random.random() < 0.2:
                modifier = np.random.choice(supportive_modifiers)
                response = f"{modifier} {response}"
        
        return response
    
    def get_consciousness_visualization_data(self) -> Dict[str, Any]:
        """Get data for consciousness visualization"""
        return {
            'consciousness_metrics': self.consciousness.consciousness_state.to_dict(),
            'personality_traits': asdict(self.personality),
            'emotional_state': self.consciousness.emotional_state,
            'working_memory_contents': list(self.consciousness.working_memory),
            'attention_history': list(self.consciousness.attention_history),
            'conversation_length': len(self.conversation_history)
        }

class ConsciousnessVisualization:
    """Real-time visualization of consciousness metrics"""
    
    def __init__(self):
        self.fig = None
        self.setup_dashboard()
    
    def setup_dashboard(self):
        """Setup consciousness visualization dashboard"""
        self.fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=[
                'Consciousness Metrics', 'Personality Radar',
                'Attention Over Time', 'Emotional State',
                'Working Memory Load', 'Neural Oscillations'
            ],
            specs=[
                [{"type": "bar"}, {"type": "scatterpolar"}],
                [{"type": "scatter"}, {"type": "scatter"}],
                [{"type": "bar"}, {"type": "scatter"}]
            ]
        )
        
        self.fig.update_layout(
            title="Digital Consciousness Real-Time Monitoring",
            height=800,
            showlegend=True
        )
    
    def update_dashboard(self, viz_data: Dict[str, Any]):
        """Update dashboard with new consciousness data"""
        consciousness = viz_data['consciousness_metrics']
        personality = viz_data['personality_traits']
        emotional_state = viz_data['emotional_state']
        attention_history = viz_data['attention_history']
        
        # Clear existing traces
        self.fig.data = []
        
        # 1. Consciousness metrics bar chart
        metrics_names = list(consciousness.keys())
        metrics_values = list(consciousness.values())
        
        self.fig.add_trace(
            go.Bar(x=metrics_names, y=metrics_values, name="Consciousness Metrics",
                  marker_color='lightblue'),
            row=1, col=1
        )
        
        # 2. Personality radar chart
        personality_names = list(personality.keys())
        personality_values = list(personality.values())
        
        self.fig.add_trace(
            go.Scatterpolar(
                r=personality_values,
                theta=personality_names,
                fill='toself',
                name='Personality Profile',
                line_color='red'
            ),
            row=1, col=2
        )
        
        # 3. Attention over time
        if attention_history:
            time_points = list(range(len(attention_history)))
            self.fig.add_trace(
                go.Scatter(x=time_points, y=attention_history, 
                          mode='lines+markers', name='Attention Focus',
                          line_color='green'),
                row=2, col=1
            )
        
        # 4. Emotional state
        self.fig.add_trace(
            go.Scatter(x=[emotional_state['valence']], 
                      y=[emotional_state['arousal']],
                      mode='markers', name='Emotional State',
                      marker=dict(size=20, color='orange')),
            row=2, col=2
        )
        
        # 5. Working memory load
        wm_load = consciousness.get('working_memory_load', 0)
        self.fig.add_trace(
            go.Bar(x=['Working Memory'], y=[wm_load], 
                  name="WM Load", marker_color='purple'),
            row=3, col=1
        )
        
        # 6. Neural oscillations (simulated)
        t = np.linspace(0, 2*np.pi, 100)
        alpha_wave = np.sin(10 * t)  # 10 Hz alpha
        gamma_wave = 0.3 * np.sin(40 * t)  # 40 Hz gamma
        
        self.fig.add_trace(
            go.Scatter(x=t, y=alpha_wave, name='Alpha (10Hz)', 
                      line_color='blue'),
            row=3, col=2
        )
        
        self.fig.add_trace(
            go.Scatter(x=t, y=gamma_wave, name='Gamma (40Hz)', 
                      line_color='red'),
            row=3, col=2
        )
        
        # Update axis labels
        self.fig.update_xaxes(title_text="Metrics", row=1, col=1)
        self.fig.update_yaxes(title_text="Value", row=1, col=1)
        self.fig.update_xaxes(title_text="Time", row=2, col=1)
        self.fig.update_yaxes(title_text="Attention", row=2, col=1)
        self.fig.update_xaxes(title_text="Valence", row=2, col=2)
        self.fig.update_yaxes(title_text="Arousal", row=2, col=2)

# Demo application
class ConsciousnessChatbotDemo:
    """Interactive demo of consciousness-powered chatbot"""
    
    def __init__(self):
        # Create chatbot with synthetic connectome
        synthetic_connectome = self._generate_synthetic_connectome()
        self.chatbot = ConsciousnessChatbot(synthetic_connectome)
        self.visualization = ConsciousnessVisualization()
        
        # WebSocket server
        self.clients = set()
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def _generate_synthetic_connectome(self) -> np.ndarray:
        """Generate synthetic connectome for demonstration"""
        # Create small-world network as synthetic connectome
        n_nodes = 100
        G = nx.watts_strogatz_graph(n_nodes, 6, 0.3)  # Small-world network
        
        # Convert to weighted adjacency matrix
        adjacency = nx.adjacency_matrix(G).toarray().astype(float)
        
        # Add random weights
        adjacency = adjacency * np.random.exponential(1.0, adjacency.shape)
        
        return adjacency
    
    async def start_demo_server(self, port: int = 8767):
        """Start WebSocket server for demo"""
        async def handle_client(websocket, path):
            self.clients.add(websocket)
            self.logger.info(f"Client connected: {websocket.remote_address}")
            
            try:
                # Send initial personality and consciousness state
                initial_data = {
                    'type': 'initialization',
                    'personality': asdict(self.chatbot.personality),
                    'consciousness_state': self.chatbot.consciousness.consciousness_state.to_dict()
                }
                await websocket.send(json.dumps(initial_data))
                
                # Handle messages
                async for message in websocket:
                    data = json.loads(message)
                    
                    if data['type'] == 'chat_message':
                        # Process chat message
                        response_data = self.chatbot.generate_response(data['message'])
                        
                        # Send response
                        await websocket.send(json.dumps({
                            'type': 'chat_response',
                            **response_data
                        }))
                        
                        # Send visualization update
                        viz_data = self.chatbot.get_consciousness_visualization_data()
                        self.visualization.update_dashboard(viz_data)
                        
                        await websocket.send(json.dumps({
                            'type': 'visualization_update',
                            'data': viz_data,
                            'dashboard': self.visualization.fig.to_json()
                        }))
                    
                    elif data['type'] == 'get_visualization':
                        # Send current visualization
                        viz_data = self.chatbot.get_consciousness_visualization_data()
                        self.visualization.update_dashboard(viz_data)
                        
                        await websocket.send(json.dumps({
                            'type': 'visualization_data',
                            'data': viz_data,
                            'dashboard': self.visualization.fig.to_json()
                        }))
                        
            except websockets.exceptions.ConnectionClosed:
                pass
            finally:
                self.clients.remove(websocket)
                self.logger.info(f"Client disconnected: {websocket.remote_address}")
        
        server = await websockets.serve(handle_client, "localhost", port)
        self.logger.info(f"Consciousness chatbot demo server started on ws://localhost:{port}")
        
        return server
    
    async def run_console_demo(self):
        """Run console-based demo"""
        print("🧠 Consciousness-Powered Chatbot Demo")
        print("=" * 50)
        print(f"Personality Profile:")
        
        personality = self.chatbot.personality
        print(f"  Openness: {personality.openness:.2f}")
        print(f"  Conscientiousness: {personality.conscientiousness:.2f}")
        print(f"  Extraversion: {personality.extraversion:.2f}")
        print(f"  Agreeableness: {personality.agreeableness:.2f}")
        print(f"  Neuroticism: {personality.neuroticism:.2f}")
        print(f"  Creativity: {personality.creativity:.2f}")
        print(f"  Empathy: {personality.empathy:.2f}")
        print()
        
        print("Start chatting! (type 'quit' to exit, 'consciousness' to see metrics)")
        print("-" * 50)
        
        while True:
            try:
                user_input = input("\nYou: ").strip()
                
                if user_input.lower() == 'quit':
                    break
                elif user_input.lower() == 'consciousness':
                    # Display consciousness metrics
                    metrics = self.chatbot.consciousness.consciousness_state
                    print("\n🧠 Consciousness Metrics:")
                    print(f"  Integrated Information (Φ): {metrics.integrated_information:.3f}")
                    print(f"  Global Workspace Activity: {metrics.global_workspace_activity:.3f}")
                    print(f"  Attention Focus: {metrics.attention_focus:.3f}")
                    print(f"  Working Memory Load: {metrics.working_memory_load:.3f}")
                    print(f"  Emotional Arousal: {metrics.emotional_arousal:.3f}")
                    print(f"  Self-Awareness: {metrics.self_awareness:.3f}")
                    print(f"  Temporal Binding: {metrics.temporal_binding:.3f}")
                    continue
                elif not user_input:
                    continue
                
                # Generate response
                response_data = self.chatbot.generate_response(user_input)
                
                # Display response
                print(f"\nAI: {response_data['response']}")
                
                # Display consciousness summary
                consciousness = response_data['consciousness_state']
                print(f"\n💭 [Φ: {consciousness['integrated_information']:.2f}, "
                      f"GW: {consciousness['global_workspace_activity']:.2f}, "
                      f"Attention: {consciousness['attention_focus']:.2f}]")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")
        
        print("\nDemo ended. Thank you!")

# Main execution
async def main():
    """Run consciousness chatbot demo"""
    demo = ConsciousnessChatbotDemo()
    
    print("Choose demo mode:")
    print("1. Console chat")
    print("2. WebSocket server")
    
    choice = input("Enter choice (1 or 2): ").strip()
    
    if choice == "1":
        await demo.run_console_demo()
    elif choice == "2":
        server = await demo.start_demo_server()
        print("WebSocket server running. Connect with a web client.")
        print("Press Ctrl+C to stop.")
        
        try:
            await server.wait_closed()
        except KeyboardInterrupt:
            print("\nServer stopped.")
    else:
        print("Invalid choice. Running console demo.")
        await demo.run_console_demo()

if __name__ == "__main__":
    asyncio.run(main())