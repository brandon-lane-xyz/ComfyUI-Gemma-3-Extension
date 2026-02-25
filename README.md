# ComfyUI Gemma 3 "Neural Link" Extension 🚀🌌

An advanced suite of nodes for ComfyUI that integrates Google's **Gemma 3** model for reasoning, vision, logic, and mathematical rendering.

## 🧠 Core Features

- **Gemma 3 Neural Link**: Direct interface with the `gemma-3-27b-it` model.
- **Neural Cache**: Persistent local memory for multi-turn conversations and iterative generation.
- **Neural Vision**: Image-to-text analysis and critique loop.
- **Neural Context Nodes**: Real-time integration of Weather, Time, Geo-location, and News.
- **Neural Control Hub**: Autonomous parameter optimization (FLOAT, INT, BOOL) for sampler control.
- **Neural Math Artist**: Seamless synthesis of 150+ graphics algorithms into visual art.
- **Neural Algorithmic Renderer**: Direct pixel generation via NumPy/AI-generated code.
- **Neural Quantum Observer**: Expert physics-based analysis with the persona of Sir Roger Penrose.

## 🛠️ Installation

1. Navigate to your ComfyUI `custom_nodes` folder:
   ```bash
   cd custom_nodes
   git clone https://github.com/brandon-lane-xyz/ComfyUI-Gemma3-Extension
   cd ComfyUI-Gemma3-Extension
   ```
2. Install dependencies:
   ```bash
   python install.py
   ```
3. Configure your API key:
   - Create a `.env` file in the extension folder.
   - Add your Google API key: `GOOGLE_API_KEY=your_key_here`.

## 🎨 Advanced Mathematical Library (150+ Algos)
The suite includes a live reference to 150+ algorithms, including:
- **SDFs**: Signed Distance Fields for primitive 3D math.
- **Minimal Surfaces**: Gyroids, Schwarz P, and Neovius.
- **Fractals & Chaos**: Mandelbrot, Julia, and Reaction-Diffusion.
- **Tiling**: Penrose Tilings and Islamic Star Patterns.

## ⚛️ Quantum Awareness
The **Quantum Observer** node implements Sir Roger Penrose's persona to analyze quantum phenomena and provide state vector descriptions for prompt engineering.

## 🔗 Node Synergy
Chaining nodes like `NeuralVision` -> `NeuralControlHub` -> `NeuralMathArtist` allows for fully autonomous AI-driven art creation loops.

---
*Created for the visionary artist and the logical scientist. 🌌🔗⚛️*

