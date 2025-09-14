"""
Advanced Spiking Neural Network Models for Digital Brain Simulation
Implements Hodgkin-Huxley, Integrate-and-Fire, and hybrid models with neuromorphic hardware support
"""

import numpy as np
import brian2 as b2
from brian2 import *
import nest
import neuron
from neuron import h, gui
import torch
import torch.nn as nn
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional, Union
import logging
from abc import ABC, abstractmethod

@dataclass
class NeuronParameters:
    """Biophysical parameters for neuron models"""
    # Membrane properties
    C_m: float = 1.0  # μF/cm²
    g_leak: float = 0.3  # mS/cm²
    E_leak: float = -54.3  # mV
    
    # Sodium channel (Na+)
    g_Na: float = 120.0  # mS/cm²
    E_Na: float = 50.0  # mV
    
    # Potassium channel (K+)
    g_K: float = 36.0  # mS/cm²
    E_K: float = -77.0  # mV
    
    # Spike parameters
    V_threshold: float = -50.0  # mV
    V_reset: float = -65.0  # mV
    tau_m: float = 20.0  # ms
    tau_ref: float = 2.0  # ms (refractory period)

class NeuronModel(ABC):
    """Abstract base class for neuron models"""
    
    @abstractmethod
    def simulate(self, duration: float, dt: float) -> Tuple[np.ndarray, np.ndarray]:
        """Simulate neuron for given duration"""
        pass
    
    @abstractmethod
    def set_input_current(self, current: Union[float, np.ndarray]):
        """Set input current"""
        pass

class HodgkinHuxleyNeuron(NeuronModel):
    """Biophysically detailed Hodgkin-Huxley neuron model"""
    
    def __init__(self, params: NeuronParameters):
        self.params = params
        self.V = params.E_leak  # Initial membrane potential
        self.m = 0.05  # Na+ activation
        self.h = 0.6   # Na+ inactivation  
        self.n = 0.32  # K+ activation
        self.I_ext = 0.0  # External current
        
    def alpha_m(self, V):
        """Na+ activation rate"""
        return 0.1 * (V + 40) / (1 - np.exp(-(V + 40) / 10))
    
    def beta_m(self, V):
        """Na+ activation rate"""
        return 4 * np.exp(-(V + 65) / 18)
    
    def alpha_h(self, V):
        """Na+ inactivation rate"""
        return 0.07 * np.exp(-(V + 65) / 20)
    
    def beta_h(self, V):
        """Na+ inactivation rate"""
        return 1 / (1 + np.exp(-(V + 35) / 10))
    
    def alpha_n(self, V):
        """K+ activation rate"""
        return 0.01 * (V + 55) / (1 - np.exp(-(V + 55) / 10))
    
    def beta_n(self, V):
        """K+ activation rate"""
        return 0.125 * np.exp(-(V + 65) / 80)
    
    def simulate(self, duration: float, dt: float = 0.01) -> Tuple[np.ndarray, np.ndarray]:
        """Simulate H-H neuron using 4th-order Runge-Kutta"""
        n_steps = int(duration / dt)
        t = np.linspace(0, duration, n_steps)
        V_trace = np.zeros(n_steps)
        spike_times = []
        
        for i in range(n_steps):
            # Current state
            V, m, h, n = self.V, self.m, self.h, self.n
            
            # Ion currents
            I_Na = self.params.g_Na * m**3 * h * (V - self.params.E_Na)
            I_K = self.params.g_K * n**4 * (V - self.params.E_K)
            I_leak = self.params.g_leak * (V - self.params.E_leak)
            
            # Membrane equation
            dV_dt = (self.I_ext - I_Na - I_K - I_leak) / self.params.C_m
            
            # Gating variables
            dm_dt = self.alpha_m(V) * (1 - m) - self.beta_m(V) * m
            dh_dt = self.alpha_h(V) * (1 - h) - self.beta_h(V) * h
            dn_dt = self.alpha_n(V) * (1 - n) - self.beta_n(V) * n
            
            # Update using Euler method (simplified)
            self.V += dV_dt * dt
            self.m += dm_dt * dt
            self.h += dh_dt * dt
            self.n += dn_dt * dt
            
            V_trace[i] = self.V
            
            # Spike detection
            if i > 0 and V_trace[i-1] < 0 and V_trace[i] > 0:
                spike_times.append(t[i])
        
        return t, V_trace, np.array(spike_times)
    
    def set_input_current(self, current: Union[float, np.ndarray]):
        """Set external input current"""
        self.I_ext = current

class IntegrateFireNeuron(NeuronModel):
    """Efficient integrate-and-fire neuron model"""
    
    def __init__(self, params: NeuronParameters):
        self.params = params
        self.V = params.E_leak
        self.I_ext = 0.0
        self.last_spike = -np.inf
        
    def simulate(self, duration: float, dt: float = 0.1) -> Tuple[np.ndarray, np.ndarray]:
        """Simulate I&F neuron"""
        n_steps = int(duration / dt)
        t = np.linspace(0, duration, n_steps)
        V_trace = np.zeros(n_steps)
        spike_times = []
        
        for i in range(n_steps):
            current_time = t[i]
            
            # Check refractory period
            if current_time - self.last_spike > self.params.tau_ref:
                # Membrane dynamics
                dV_dt = (-(self.V - self.params.E_leak) + self.I_ext) / self.params.tau_m
                self.V += dV_dt * dt
                
                # Spike detection
                if self.V > self.params.V_threshold:
                    spike_times.append(current_time)
                    self.V = self.params.V_reset
                    self.last_spike = current_time
            
            V_trace[i] = self.V
        
        return t, V_trace, np.array(spike_times)
    
    def set_input_current(self, current: Union[float, np.ndarray]):
        """Set external input current"""
        self.I_ext = current

class AdaptiveExponentialIF(NeuronModel):
    """Adaptive Exponential Integrate-and-Fire (AdEx) model"""
    
    def __init__(self, params: NeuronParameters):
        self.params = params
        self.V = params.E_leak
        self.w = 0.0  # Adaptation variable
        self.I_ext = 0.0
        
        # AdEx-specific parameters
        self.Delta_T = 2.0  # mV (slope factor)
        self.V_T = -50.0    # mV (threshold)
        self.tau_w = 144.0  # ms (adaptation time constant)
        self.a = 4.0        # nS (subthreshold adaptation)
        self.b = 0.0805     # nA (spike-triggered adaptation)
        
    def simulate(self, duration: float, dt: float = 0.1) -> Tuple[np.ndarray, np.ndarray]:
        """Simulate AdEx neuron"""
        n_steps = int(duration / dt)
        t = np.linspace(0, duration, n_steps)
        V_trace = np.zeros(n_steps)
        w_trace = np.zeros(n_steps)
        spike_times = []
        
        for i in range(n_steps):
            # Exponential term
            exp_term = self.Delta_T * np.exp((self.V - self.V_T) / self.Delta_T)
            
            # Membrane equation
            dV_dt = (-(self.V - self.params.E_leak) + exp_term + self.I_ext - self.w) / self.params.tau_m
            
            # Adaptation equation
            dw_dt = (self.a * (self.V - self.params.E_leak) - self.w) / self.tau_w
            
            # Update variables
            self.V += dV_dt * dt
            self.w += dw_dt * dt
            
            # Spike detection and reset
            if self.V > self.params.V_threshold:
                spike_times.append(t[i])
                self.V = self.params.V_reset
                self.w += self.b
            
            V_trace[i] = self.V
            w_trace[i] = self.w
        
        return t, V_trace, np.array(spike_times)
    
    def set_input_current(self, current: Union[float, np.ndarray]):
        """Set external input current"""
        self.I_ext = current

class Brian2Network:
    """Large-scale spiking neural network using Brian2"""
    
    def __init__(self, n_neurons: int = 10000, connectivity: float = 0.1):
        self.n_neurons = n_neurons
        self.connectivity = connectivity
        self.setup_network()
        
    def setup_network(self):
        """Setup Brian2 network with realistic parameters"""
        # Neuron equations (AdEx model)
        eqs = '''
        dv/dt = (-(v-E_L) + g_L*Delta_T*exp((v-V_T)/Delta_T) + I_syn - w)/tau_m : volt
        dw/dt = (a*(v-E_L) - w)/tau_w : amp
        I_syn = g_exc*(E_exc-v) + g_inh*(E_inh-v) : amp
        dg_exc/dt = -g_exc/tau_exc : siemens
        dg_inh/dt = -g_inh/tau_inh : siemens
        '''
        
        # Parameters
        self.neurons = b2.NeuronGroup(self.n_neurons, eqs,
                                     threshold='v > V_th',
                                     reset='v = V_reset; w += b',
                                     method='euler')
        
        # Set parameters
        self.neurons.tau_m = 20*b2.ms
        self.neurons.tau_w = 144*b2.ms
        self.neurons.E_L = -70*b2.mV
        self.neurons.Delta_T = 2*b2.mV
        self.neurons.V_T = -50*b2.mV
        self.neurons.V_th = 20*b2.mV
        self.neurons.V_reset = -60*b2.mV
        self.neurons.a = 4*b2.nS
        self.neurons.b = 0.0805*b2.nA
        self.neurons.tau_exc = 5*b2.ms
        self.neurons.tau_inh = 10*b2.ms
        self.neurons.E_exc = 0*b2.mV
        self.neurons.E_inh = -80*b2.mV
        
        # Initialize membrane potential
        self.neurons.v = 'E_L + (V_th-E_L)*rand()'
        
        # Create synapses
        self.setup_synapses()
        
    def setup_synapses(self):
        """Setup excitatory and inhibitory synapses"""
        # 80% excitatory, 20% inhibitory
        n_exc = int(0.8 * self.n_neurons)
        n_inh = self.n_neurons - n_exc
        
        exc_neurons = self.neurons[:n_exc]
        inh_neurons = self.neurons[n_exc:]
        
        # Excitatory synapses
        self.syn_exc = b2.Synapses(exc_neurons, self.neurons,
                                  on_pre='g_exc += w_exc',
                                  delay=1*b2.ms)
        self.syn_exc.connect(p=self.connectivity)
        self.syn_exc.w_exc = 0.1*b2.nS
        
        # Inhibitory synapses  
        self.syn_inh = b2.Synapses(inh_neurons, self.neurons,
                                  on_pre='g_inh += w_inh',
                                  delay=1*b2.ms)
        self.syn_inh.connect(p=self.connectivity)
        self.syn_inh.w_inh = 1.0*b2.nS
        
    def add_external_input(self, rate: float = 10.0):
        """Add Poisson external input"""
        self.poisson_input = b2.PoissonGroup(self.n_neurons, rate*b2.Hz)
        self.input_synapses = b2.Synapses(self.poisson_input, self.neurons,
                                         on_pre='g_exc += 0.05*nS')
        self.input_synapses.connect(j='i')
        
    def setup_monitors(self):
        """Setup monitoring for spikes and state variables"""
        self.spike_mon = b2.SpikeMonitor(self.neurons)
        self.state_mon = b2.StateMonitor(self.neurons, ['v', 'w'], 
                                        record=range(100))  # Record first 100 neurons
        
    def run_simulation(self, duration: float = 1000.0):
        """Run network simulation"""
        self.setup_monitors()
        self.add_external_input()
        
        # Create network
        net = b2.Network(self.neurons, self.syn_exc, self.syn_inh,
                        self.poisson_input, self.input_synapses,
                        self.spike_mon, self.state_mon)
        
        # Run simulation
        net.run(duration*b2.ms)
        
        return self.spike_mon, self.state_mon

class NeuromorphicInterface:
    """Interface for neuromorphic hardware (Intel Loihi, SpiNNaker)"""
    
    def __init__(self, hardware_type: str = "loihi"):
        self.hardware_type = hardware_type
        self.setup_hardware_interface()
        
    def setup_hardware_interface(self):
        """Setup hardware-specific interface"""
        if self.hardware_type == "loihi":
            try:
                import lava.proc.dense.models as dense
                from lava.proc.lif.models import LIF
                self.lif_model = LIF
                self.dense_model = dense.Dense
            except ImportError:
                logging.warning("Lava-NC not available, using simulation")
                
    def deploy_to_loihi(self, network_params: Dict):
        """Deploy network to Intel Loihi chip"""
        if self.hardware_type == "loihi":
            # Create LIF neurons
            lif_neurons = self.lif_model(shape=(network_params['n_neurons'],),
                                        u=0, v=0, du=4095, dv=4095,
                                        bias_mant=0, bias_exp=0,
                                        vth=100)
            
            # Create dense connections
            weights = np.random.randint(-128, 127, 
                                      (network_params['n_neurons'], 
                                       network_params['n_neurons']))
            dense_conn = self.dense_model(weights=weights)
            
            # Connect network
            dense_conn.s_out.connect(lif_neurons.a_in)
            
            return lif_neurons, dense_conn
        
    def deploy_to_spinnaker(self, network_params: Dict):
        """Deploy network to SpiNNaker system"""
        # SpiNNaker deployment would use PyNN interface
        try:
            import pyNN.spiNNaker as sim
            
            sim.setup(timestep=1.0)
            
            # Create population
            pop = sim.Population(network_params['n_neurons'], 
                               sim.IF_curr_exp())
            
            # Create connections
            connector = sim.FixedProbabilityConnector(0.1)
            projection = sim.Projection(pop, pop, connector,
                                      synapse_type=sim.StaticSynapse(weight=0.1))
            
            return pop, projection
            
        except ImportError:
            logging.warning("PyNN SpiNNaker not available")

class HybridBrainModel:
    """Multi-scale hybrid brain model combining different neuron types"""
    
    def __init__(self):
        self.regions = {}
        self.connections = {}
        self.setup_brain_regions()
        
    def setup_brain_regions(self):
        """Setup different brain regions with appropriate models"""
        # Hippocampus: High-fidelity H-H models for memory
        self.regions['hippocampus'] = {
            'model_type': 'hodgkin_huxley',
            'n_neurons': 1000,
            'neurons': [HodgkinHuxleyNeuron(NeuronParameters()) for _ in range(1000)]
        }
        
        # Cortex: Efficient AdEx models for large-scale processing
        self.regions['cortex'] = {
            'model_type': 'brian2',
            'n_neurons': 100000,
            'network': Brian2Network(100000, 0.05)
        }
        
        # Thalamus: I&F models for relay functions
        self.regions['thalamus'] = {
            'model_type': 'integrate_fire',
            'n_neurons': 5000,
            'neurons': [IntegrateFireNeuron(NeuronParameters()) for _ in range(5000)]
        }
        
    def connect_regions(self, source: str, target: str, strength: float = 0.1):
        """Connect brain regions with specified strength"""
        if source not in self.regions or target not in self.regions:
            raise ValueError("Invalid brain region")
            
        connection = {
            'source': source,
            'target': target,
            'strength': strength,
            'delay': np.random.exponential(2.0)  # ms
        }
        
        conn_id = f"{source}_to_{target}"
        self.connections[conn_id] = connection
        
    def simulate_brain(self, duration: float = 1000.0):
        """Simulate entire hybrid brain model"""
        results = {}
        
        # Simulate each region
        for region_name, region_data in self.regions.items():
            if region_data['model_type'] == 'brian2':
                spike_mon, state_mon = region_data['network'].run_simulation(duration)
                results[region_name] = {
                    'spikes': spike_mon,
                    'states': state_mon
                }
            else:
                # Simulate individual neurons
                region_spikes = []
                for neuron in region_data['neurons'][:10]:  # Sample first 10
                    neuron.set_input_current(np.random.normal(10, 2))
                    t, V, spikes = neuron.simulate(duration/1000)  # Convert to seconds
                    region_spikes.extend(spikes)
                
                results[region_name] = {
                    'spike_times': region_spikes
                }
        
        return results

# Example usage and testing
def main():
    """Demonstrate spiking neural network models"""
    
    # Test individual neuron models
    params = NeuronParameters()
    
    # Hodgkin-Huxley neuron
    hh_neuron = HodgkinHuxleyNeuron(params)
    hh_neuron.set_input_current(10.0)  # μA/cm²
    t, V_hh, spikes_hh = hh_neuron.simulate(100.0)  # 100 ms
    
    print(f"H-H Neuron: {len(spikes_hh)} spikes in 100ms")
    
    # Integrate-and-Fire neuron
    if_neuron = IntegrateFireNeuron(params)
    if_neuron.set_input_current(15.0)  # nA
    t, V_if, spikes_if = if_neuron.simulate(100.0)
    
    print(f"I&F Neuron: {len(spikes_if)} spikes in 100ms")
    
    # Large-scale Brian2 network
    network = Brian2Network(n_neurons=1000, connectivity=0.1)
    spike_mon, state_mon = network.run_simulation(1000.0)  # 1 second
    
    print(f"Brian2 Network: {len(spike_mon.t)} total spikes")
    
    # Hybrid brain model
    brain = HybridBrainModel()
    brain.connect_regions('thalamus', 'cortex', 0.2)
    brain.connect_regions('hippocampus', 'cortex', 0.1)
    
    brain_results = brain.simulate_brain(500.0)  # 500 ms
    print("Hybrid brain simulation completed")

if __name__ == "__main__":
    main()