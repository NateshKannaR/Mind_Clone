"""
Setup script for Mind-Uploaded Digital Twin project
"""

from setuptools import setup, find_packages
import os

# Read README file
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="mind-uploaded-digital-twin",
    version="1.0.0",
    author="Digital Consciousness Research Team",
    author_email="research@digitalconsciousness.ai",
    description="Advanced Neural Architecture Digitization & Consciousness Simulation",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/digitalconsciousness/mind-uploaded-digital-twin",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Scientific/Engineering :: Medical Science Apps.",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "black>=23.0.0",
            "mypy>=1.0.0",
            "flake8>=6.0.0",
            "jupyter>=1.0.0",
            "notebook>=6.5.0",
        ],
        "gpu": [
            "cupy-cuda11x>=12.0.0",
            "torch[cuda]>=2.0.0",
        ],
        "quantum": [
            "qiskit[visualization]>=0.45.0",
            "cirq>=1.2.0",
            "pennylane>=0.32.0",
            "qiskit-aer>=0.12.0",
        ],
        "neuromorphic": [
            "lava-nc>=0.8.0",
            "rockpool>=2.7.0",
        ],
        "full": [
            "cupy-cuda11x>=12.0.0",
            "torch[cuda]>=2.0.0",
            "qiskit[visualization]>=0.45.0",
            "cirq>=1.2.0",
            "pennylane>=0.32.0",
            "lava-nc>=0.8.0",
            "rockpool>=2.7.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "mind-twin-demo=run_demo:main",
            "brain-scanner=core.brain_scanner:main",
            "neural-simulator=simulation.neural_engine:main",
            "digital-twin=interfaces.digital_twin:main",
            "consciousness-chatbot=demo.consciousness_chatbot:main",
            "neural-dashboard=demo.neural_dashboard:main",
            "hippocampus-demo=demo.hippocampus_demo:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.md", "*.txt", "*.yml", "*.yaml", "*.json"],
        "docs": ["*.md", "*.rst", "*.html"],
        "data": ["*.h5", "*.npy", "*.npz"],
    },
    project_urls={
        "Bug Reports": "https://github.com/digitalconsciousness/mind-uploaded-digital-twin/issues",
        "Source": "https://github.com/digitalconsciousness/mind-uploaded-digital-twin",
        "Documentation": "https://mind-uploaded-digital-twin.readthedocs.io/",
        "Research Papers": "https://digitalconsciousness.ai/papers",
    },
)