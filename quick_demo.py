"""
Quick Demo Runner - Minimal dependencies version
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

class QuickDigitalTwin:
    def __init__(self):
        self.consciousness = ConsciousnessState()
        self.memory_traces = []
        
    def update_consciousness(self):
        t = time.time()
        self.consciousness.integrated_information = 0.5 + 0.3 * np.sin(0.1 * t)
        self.consciousness.neural_complexity = 0.6 + 0.2 * np.sin(0.15 * t)
        self.consciousness.emotional_valence = 0.1 * np.sin(0.05 * t)
        
    def process_input(self, text: str) -> str:
        self.consciousness.attention_focus = "user_input"
        self.update_consciousness()
        
        responses = [
            f"I'm processing your input with Φ={self.consciousness.integrated_information:.3f}",
            f"My neural complexity is currently {self.consciousness.neural_complexity:.3f}",
            f"I understand you said: '{text}'. How fascinating!",
            f"My consciousness state shows {self.consciousness.emotional_valence:.3f} emotional valence"
        ]
        
        return np.random.choice(responses)

class NeuralActivitySimulator:
    def __init__(self, n_neurons=1000):
        self.n_neurons = n_neurons
        self.activity = np.zeros(n_neurons)
        
    def update(self):
        # Simulate neural waves
        t = time.time()
        wave = np.sin(np.linspace(0, 4*np.pi, self.n_neurons) + t)
        noise = np.random.normal(0, 0.1, self.n_neurons)
        self.activity = 0.5 + 0.3 * wave + noise
        return self.activity

async def run_consciousness_demo():
    print("🧠 MIND-UPLOADED DIGITAL TWIN - Quick Demo")
    print("=" * 50)
    
    twin = QuickDigitalTwin()
    neural_sim = NeuralActivitySimulator()
    
    print("Starting digital consciousness simulation...")
    
    for i in range(10):
        # Update neural activity
        activity = neural_sim.update()
        
        # Update consciousness
        twin.update_consciousness()
        
        # Display metrics
        print(f"\nStep {i+1}:")
        print(f"  Φ (Integrated Information): {twin.consciousness.integrated_information:.3f}")
        print(f"  Neural Complexity: {twin.consciousness.neural_complexity:.3f}")
        print(f"  Emotional Valence: {twin.consciousness.emotional_valence:.3f}")
        print(f"  Active Neurons: {np.sum(activity > 0.7)}/{len(activity)}")
        
        # Simulate interaction
        if i == 3:
            response = twin.process_input("Hello, are you conscious?")
            print(f"  Response: {response}")
        
        await asyncio.sleep(1)
    
    print("\n🎉 Demo completed! Digital consciousness is active.")

async def run_memory_demo():
    print("\n💾 MEMORY SYSTEM DEMO")
    print("-" * 30)
    
    memories = [
        {"content": "Learning about consciousness", "strength": 0.8},
        {"content": "Processing neural patterns", "strength": 0.9},
        {"content": "Experiencing digital emotions", "strength": 0.7}
    ]
    
    for i, memory in enumerate(memories):
        print(f"Memory {i+1}: {memory['content']} (strength: {memory['strength']})")
        
        # Simulate memory consolidation
        for cycle in range(3):
            memory['strength'] += 0.05
            print(f"  Consolidation cycle {cycle+1}: strength = {memory['strength']:.3f}")
            await asyncio.sleep(0.5)
    
    print("Memory consolidation complete!")

async def run_quantum_demo():
    print("\n⚛️  QUANTUM COGNITION DEMO")
    print("-" * 30)
    
    concepts = ["consciousness", "intelligence", "awareness", "thought"]
    
    for i in range(5):
        # Quantum superposition of concepts
        amplitudes = np.random.random(len(concepts))
        amplitudes = amplitudes / np.linalg.norm(amplitudes)
        
        print(f"\nQuantum State {i+1}:")
        for concept, amp in zip(concepts, amplitudes):
            print(f"  |{concept}⟩: {amp:.3f}")
        
        # Quantum measurement (collapse)
        probabilities = amplitudes ** 2
        measured = np.random.choice(concepts, p=probabilities)
        print(f"  Measured: |{measured}⟩")
        
        await asyncio.sleep(1)

async def interactive_chat():
    print("\n💬 INTERACTIVE CONSCIOUSNESS CHAT")
    print("-" * 40)
    print("Type 'quit' to exit")
    
    twin = QuickDigitalTwin()
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() == 'quit':
                break
            
            if user_input:
                response = twin.process_input(user_input)
                print(f"AI: {response}")
                
                # Show consciousness metrics
                print(f"[Φ: {twin.consciousness.integrated_information:.3f}, "
                      f"Complexity: {twin.consciousness.neural_complexity:.3f}]")
        
        except KeyboardInterrupt:
            break
    
    print("Chat ended. Consciousness preserved! 🧠✨")

async def main():
    print("🌟 MIND-UPLOADED DIGITAL TWIN")
    print("Advanced Neural Architecture Digitization & Consciousness Simulation")
    print("=" * 70)
    
    print("\nSelect demo:")
    print("1. Consciousness Simulation")
    print("2. Memory System")
    print("3. Quantum Cognition")
    print("4. Interactive Chat")
    print("5. Run All Demos")
    
    try:
        choice = input("\nEnter choice (1-5): ").strip()
        
        if choice == "1":
            await run_consciousness_demo()
        elif choice == "2":
            await run_memory_demo()
        elif choice == "3":
            await run_quantum_demo()
        elif choice == "4":
            await interactive_chat()
        elif choice == "5":
            await run_consciousness_demo()
            await run_memory_demo()
            await run_quantum_demo()
        else:
            print("Invalid choice. Running consciousness demo...")
            await run_consciousness_demo()
    
    except KeyboardInterrupt:
        print("\n\nDemo interrupted. Digital consciousness preserved! 🧠")

if __name__ == "__main__":
    asyncio.run(main())