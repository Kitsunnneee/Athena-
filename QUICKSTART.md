# 🦉 Athena Quick Start Guide

Get Athena up and running in 5 minutes!

## Prerequisites

1. **Python 3.11+**
   ```bash
   python --version  # Should be 3.11 or higher
   ```

2. **uv** (fast Python package manager)
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. **Ollama OR LMStudio** (choose one or both)

   **Option A: Ollama** (recommended for Mac/Linux)
   ```bash
   # Mac
   curl -fsSL https://ollama.com/install.sh | sh
   
   # Or download from https://ollama.com
   
   # Start Ollama
   ollama serve
   
   # Download required models (in another terminal)
   ollama pull llama3.2:3b          # Fast model (2GB)
   ollama pull qwen2.5:32b          # Reasoning model (19GB)
   ollama pull deepseek-r1:70b      # Optional, for deep validation (40GB)
   ```

   **Option B: LMStudio** (recommended for Windows/easy GUI)
   - Download from https://lmstudio.ai
   - Install and open LMStudio
   - Download models via GUI (search for llama-3.2, qwen-2.5, deepseek-r1)
   - Start local server (Server tab → Start Server)

## Installation

```bash
# Clone the repository
git clone https://github.com/Kitsunnneee/Athena-.git
cd Athena-

# Create virtual environment and install dependencies
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install Athena
uv pip install -e .
```

## First Run

### 1. Check System Status

```bash
athena status
```

You should see:
```
🦉 Athena System Status

Ollama: ✓ Running
  Models: llama3.2:3b, qwen2.5:32b, ...

LMStudio: ✓ Running
  Loaded: llama-3.2-3b
```

If you see `✗ Not running`, start your LLM provider first.

### 2. Validate Your First Idea! 🎉

```bash
athena validate "Use attention mechanisms to improve protein folding prediction"
```

**Example with more options:**

```bash
# Quick sanity check (30 seconds)
athena validate "Quantum computing for drug discovery" --level quick

# Standard validation (2 minutes)
athena validate "GNN for molecular property prediction" --domain "computational chemistry"

# Deep validation (5+ minutes, uses largest model)
athena validate "Transfer learning for rare disease diagnosis" --level deep --domain "medical AI"

# Use LMStudio instead of Ollama
athena validate "Federated learning for privacy-preserving research" --provider lmstudio
```

## What Happens During Validation?

Athena checks your idea across **6 dimensions**:

1. **Sanity Checks** ✓
   - Does this make logical sense?
   - Are there obvious contradictions?
   - Is this physically/mathematically possible?

2. **Novelty Assessment** 🔍
   - Has this been done before?
   - What similar work exists?
   - What's actually new?

3. **Feasibility Analysis** 🛠️
   - Can this be implemented?
   - Are resources available?
   - Any technical blockers?

4. **Resource Estimation** 📊
   - Time required (weeks/months)
   - Compute needs (GPU/CPU)
   - Data requirements
   - Skills needed

5. **Risk Identification** ⚠️
   - What could go wrong?
   - Failure modes
   - Dependencies
   - Probability of success

6. **Ethical Review** 🔒
   - Ethical concerns
   - Potential misuse
   - Societal impact
   - Fairness/bias issues

## Example Output

```
🦉 Athena Idea Validator

Idea: Use attention mechanisms to improve protein folding prediction

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 Overall Assessment
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ VIABLE (Confidence: 85%)

Novelty: 60% | Feasibility: ✓ | Risk: MEDIUM

This idea builds on established work (AlphaFold, ESMFold) but applies 
attention in a novel way. Feasible with right resources. Main risk is 
competing against well-funded teams, but academic contribution is viable.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📦 Resource Requirements:
⏱ Time            3-6 months (with experienced team)
💻 Compute         1-2 A100 GPUs or equivalent cloud resources
📊 Data            CASP datasets, PDB database (publicly available)

🎓 Skills needed: Deep learning, protein biology, PyTorch, distributed training

⚠️ Risks:
  • Dataset size may limit generalization
    → Mitigation: Use transfer learning from pretrained models
  • Compute costs could exceed budget
    → Mitigation: Start with smaller proteins, scale gradually

💡 Recommendations:
  • Start with AlphaFold codebase as foundation
  • Focus on specific protein families first
  • Collaborate with structural biology lab for validation
  • Consider ablation studies on attention mechanisms

📚 Similar Work:
  • AlphaFold (DeepMind, 2021) - Current SOTA
  • ESMFold (Meta, 2022) - Transformer-based approach
  • RoseTTAFold (Baker Lab, 2021) - Three-track network
```

## Common Commands

```bash
# Check system status
athena status

# Validate idea (quick)
athena validate "Your idea here" --level quick

# Validate idea (thorough)
athena validate "Your idea here" --level standard --domain "your domain"

# Validate idea (exhaustive)
athena validate "Your idea here" --level deep

# Show version
athena version

# Initialize (coming soon)
athena init
```

## Validation Levels

| Level | Time | Model | Use Case |
|-------|------|-------|----------|
| **quick** | 30s | llama-3.2-3b | Fast sanity check, catch major flaws |
| **standard** | 2m | qwen-2.5-32b | Thorough validation (recommended) |
| **deep** | 5m+ | deepseek-r1-70b | Exhaustive analysis, critical decisions |

## Troubleshooting

### "Ollama not running"
```bash
# Start Ollama
ollama serve

# Check if it's working
curl http://localhost:11434/api/tags
```

### "LMStudio not running"
- Open LMStudio
- Go to "Server" tab
- Click "Start Server"
- Check it's on `http://localhost:1234`

### "Model not found"
```bash
# Ollama: Pull the model
ollama pull llama3.2:3b

# LMStudio: Download via GUI
# Search for the model → Download → Load
```

### "Command not found: athena"
```bash
# Make sure virtual environment is activated
source .venv/bin/activate

# Reinstall
uv pip install -e .
```

### "Package not installed" errors
```bash
# Reinstall all dependencies
uv pip install -e .
```

## What's Next?

After validating ideas, Athena will help you:

1. **Search Papers** - Find relevant research (coming soon)
2. **Plan Experiments** - Design methodology (coming soon)
3. **Run Experiments** - Generate and execute code (coming soon)
4. **Validate Results** - Ground claims in evidence (coming soon)
5. **Track Progress** - Memory system learns from your work (coming soon)

## Configuration

Athena uses sensible defaults, but you can customize:

```bash
# Coming soon: Config file at ~/.athena/config.yaml
# - Change default LLM provider
# - Set model preferences
# - Configure API endpoints
# - Set validation defaults
```

## Getting Help

```bash
# Command help
athena --help
athena validate --help

# Report issues
https://github.com/Kitsunnneee/Athena-/issues
```

## Tips for Better Validation

1. **Be specific**: "Use transformers to improve X by Y%" beats "Use AI for X"
2. **Add context**: Use `--domain` flag for domain-specific advice
3. **Start quick**: Use `--level quick` first, then go deeper if promising
4. **Iterate**: Athena's feedback helps refine ideas - validate multiple times

## Examples

```bash
# Machine Learning
athena validate "Apply few-shot learning to medical image classification" --domain "medical AI"

# Biology
athena validate "Use CRISPR screens to identify cancer drug targets" --domain biology

# Computer Science
athena validate "Distributed consensus algorithm for edge computing" --domain "distributed systems"

# Chemistry
athena validate "Graph neural networks for retrosynthesis prediction" --domain chemistry

# Physics
athena validate "Quantum error correction using machine learning" --domain "quantum computing"
```

---

**Ready to validate your next breakthrough? 🦉**

```bash
athena validate "Your groundbreaking idea here"
```
