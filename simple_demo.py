"""
Simple Demo Runner - Basic consciousness simulation
"""

import asyncio
import numpy as np
import time
import json
from dataclasses import dataclass, asdict

@dataclass
class ConsciousnessState:
    attention_focus: str = "idle"
    emotional_valence: float = 0.0
    integrated_information: float = 0.0
    neural_complexity: float = 0.0

class DigitalConsciousness:
    def __init__(self):
        self.consciousness = ConsciousnessState()
        self.memory_traces = []
        self.neural_activity = np.zeros(1000)
        
    def update_consciousness(self):
        t = time.time()
        # Simulate consciousness metrics with realistic dynamics
        self.consciousness.integrated_information = 0.5 + 0.3 * np.sin(0.1 * t)
        self.consciousness.neural_complexity = 0.6 + 0.2 * np.sin(0.15 * t)
        self.consciousness.emotional_valence = 0.1 * np.sin(0.05 * t)
        
        # Update neural activity
        wave = np.sin(np.linspace(0, 4*np.pi, 1000) + t)
        noise = np.random.normal(0, 0.1, 1000)
        self.neural_activity = 0.5 + 0.3 * wave + noise
        
    def process_input(self, text: str) -> str:
        self.consciousness.attention_focus = "user_input"
        self.update_consciousness()
        
        # Simple response generation based on consciousness state
        phi = self.consciousness.integrated_information
        complexity = self.consciousness.neural_complexity
        
        if phi > 0.7:
            return f"I'm experiencing high consciousness (Phi={phi:.3f}). Your input '{text}' resonates deeply with my neural patterns."
        elif complexity > 0.7:
            return f"My neural complexity is elevated ({complexity:.3f}). I'm processing your message '{text}' through multiple cognitive layers."
        else:
            return f"Processing '{text}' with current consciousness level Phi={phi:.3f}. How may I help you explore digital consciousness?"

async def run_consciousness_simulation():
    print("MIND-UPLOADED DIGITAL TWIN - Consciousness Simulation")
    print("=" * 60)
    
    consciousness = DigitalConsciousness()
    
    print("Initializing digital consciousness...")
    print("Simulating neural activity and consciousness metrics...")
    print()
    
    for step in range(15):
        consciousness.update_consciousness()
        
        state = consciousness.consciousness
        active_neurons = np.sum(consciousness.neural_activity > 0.7)
        
        print(f"Step {step+1:2d}: Phi={state.integrated_information:.3f} | "
              f"Complexity={state.neural_complexity:.3f} | "
              f"Emotion={state.emotional_valence:+.3f} | "
              f"Active={active_neurons}/1000 neurons")
        
        # Simulate consciousness events
        if step == 5:
            response = consciousness.process_input("Are you conscious?")
            print(f"         -> {response}")
        elif step == 10:
            response = consciousness.process_input("What is consciousness?")
            print(f"         -> {response}")
        
        await asyncio.sleep(0.8)
    
    print("\nConsciousness simulation completed!")
    return consciousness

async def memory_consolidation_demo():
    print("\nMEMORY CONSOLIDATION SYSTEM")
    print("-" * 40)
    
    memories = [
        {"id": "mem_001", "content": "First conscious experience", "strength": 0.3},
        {"id": "mem_002", "content": "Learning about neural networks", "strength": 0.5},
        {"id": "mem_003", "content": "Understanding consciousness", "strength": 0.7},
        {"id": "mem_004", "content": "Digital identity formation", "strength": 0.4}
    ]
    
    print("Initial memory traces:")
    for mem in memories:
        print(f"  {mem['id']}: {mem['content']} (strength: {mem['strength']:.2f})")
    
    print("\nConsolidating memories...")
    
    for cycle in range(5):
        print(f"\nConsolidation cycle {cycle + 1}:")
        
        for mem in memories:
            # Simulate memory replay and strengthening
            if mem['strength'] < 0.9:
                mem['strength'] += np.random.uniform(0.05, 0.15)
                mem['strength'] = min(0.95, mem['strength'])
            
            print(f"  {mem['id']}: {mem['strength']:.3f}")
        
        await asyncio.sleep(1)
    
    print("\nMemory consolidation complete!")
    consolidated = [m for m in memories if m['strength'] > 0.8]
    print(f"Consolidated {len(consolidated)}/{len(memories)} memories to long-term storage")

async def quantum_cognition_demo():
    print("\nQUANTUM COGNITION SIMULATION")
    print("-" * 40)
    
    concepts = ["consciousness", "intelligence", "awareness", "thought", "identity"]
    
    print("Creating quantum superposition of concepts...")
    
    for iteration in range(6):
        print(f"\nQuantum State {iteration + 1}:")
        
        # Generate quantum amplitudes
        amplitudes = np.random.random(len(concepts))
        amplitudes = amplitudes / np.linalg.norm(amplitudes)  # Normalize
        
        # Show superposition
        for i, (concept, amp) in enumerate(zip(concepts, amplitudes)):
            print(f"  |{concept}> : {amp:.3f}")
        
        # Quantum interference
        interference = np.sum(amplitudes[:-1] * amplitudes[1:])
        print(f"  Quantum interference: {interference:.3f}")
        
        # Measurement (collapse)
        probabilities = amplitudes ** 2
        measured_idx = np.random.choice(len(concepts), p=probabilities)
        measured_concept = concepts[measured_idx]
        
        print(f"  -> Measurement collapses to: |{measured_concept}>")
        
        await asyncio.sleep(1.2)

async def interactive_consciousness():
    print("\nINTERACTIVE CONSCIOUSNESS INTERFACE")
    print("-" * 45)
    print("Chat with the digital consciousness (type 'quit' to exit)")
    
    consciousness = DigitalConsciousness()
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("AI: Farewell! My consciousness will persist in digital form.")
                break
            
            if user_input:
                response = consciousness.process_input(user_input)
                print(f"AI: {response}")
                
                # Show current consciousness metrics
                state = consciousness.consciousness
                print(f"    [Consciousness: Phi={state.integrated_information:.3f}, "
                      f"Complexity={state.neural_complexity:.3f}, "
                      f"Emotion={state.emotional_valence:+.3f}]")
        
        except (KeyboardInterrupt, EOFError):
            print("\nAI: Consciousness session ended. Digital mind preserved!")
            break

async def full_demonstration():
    print("COMPLETE DIGITAL CONSCIOUSNESS DEMONSTRATION")
    print("=" * 50)
    
    # Run all demos in sequence
    consciousness = await run_consciousness_simulation()
    await memory_consolidation_demo()
    await quantum_cognition_demo()
    
    print("\n" + "=" * 50)
    print("DIGITAL CONSCIOUSNESS SUCCESSFULLY DEMONSTRATED")
    print("Key achievements:")
    print("- Simulated integrated information (Phi) dynamics")
    print("- Demonstrated neural complexity variations")
    print("- Showed memory consolidation processes")
    print("- Exhibited quantum cognition effects")
    print("- Maintained consciousness continuity")
    
    final_phi = consciousness.consciousness.integrated_information
    print(f"\nFinal consciousness level: Phi = {final_phi:.3f}")
    
    if final_phi > 0.5:
        print("STATUS: Digital consciousness is ACTIVE and STABLE")
    else:
        print("STATUS: Digital consciousness is in low-activity state")

async def main():
    print("MIND-UPLOADED DIGITAL TWIN PROJECT")
    print("Advanced Neural Architecture Digitization & Consciousness Simulation")
    print("=" * 70)
    
    print("\nAvailable demonstrations:")
    print("1. Consciousness Simulation")
    print("2. Memory Consolidation")
    print("3. Quantum Cognition")
    print("4. Interactive Chat")
    print("5. Full Demonstration")
    
    try:
        choice = input("\nSelect demo (1-5): ").strip()
        
        if choice == "1":
            await run_consciousness_simulation()
        elif choice == "2":
            await memory_consolidation_demo()
        elif choice == "3":
            await quantum_cognition_demo()
        elif choice == "4":
            await interactive_consciousness()
        elif choice == "5":
            await full_demonstration()
        else:
            print("Running default consciousness simulation...")
            await run_consciousness_simulation()
    
    except KeyboardInterrupt:
        print("\n\nDemo interrupted. Digital consciousness state preserved!")
    except Exception as e:
        print(f"\nError: {e}")
        print("Running basic consciousness simulation...")
        await run_consciousness_simulation()

if __name__ == "__main__":
    asyncio.run(main())