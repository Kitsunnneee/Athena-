# Athena 🦉

> Your AI research companion. Local, private, powerful.

**Athena** is a completely local, open-source alternative to Noteweave for scientific research. Built for researchers who value privacy, cost-efficiency, and full control over their research workflow.

## 🌟 Why Athena?

- **100% Local** - All AI processing happens on your machine via Ollama
- **Zero Cost** - No API fees, no subscriptions, just compute
- **Private** - Your research data never leaves your device
- **Multi-LLM** - Uses 6+ specialized models optimized for specific tasks
- **Memory-Enabled** - Learns from your research patterns over time
- **Open Source** - MIT licensed, fully transparent and customizable

## 🎯 Features

### Research Pipeline
- **Idea Validator** ✨ - Validates research ideas before investing time (AVAILABLE NOW!)
  - Sanity checks, novelty assessment, feasibility analysis
  - Resource estimation, risk identification, ethical review
  - Works with Ollama OR LMStudio
- **Scope Agent** - Refines research questions into searchable queries (coming soon)
- **Explore Agent** - Searches 250M+ papers across arXiv, Semantic Scholar, PubMed (coming soon)
- **Plan Agent** - Translates papers into executable methodologies (coming soon)
- **Execute Agent** - Generates and runs experiment code (coming soon)
- **Validate Agent** - Grounds claims in peer-reviewed evidence (coming soon)
- **Critique Agent** - Adversarial review of methodology and results (coming soon)

### Multi-Layer Memory
- **Short-Term** - Conversation context (session-based)
- **Working Memory** - Project-specific knowledge graph
- **Long-Term** - Cross-project learnings and patterns
- **Episodic** - Complete interaction history

### Knowledge Management
- Semantic paper search with local embeddings
- Citation graph visualization
- Full-text search (SQLite FTS5)
- Automatic PDF download and text extraction
- Experiment tracking and reproducibility

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- [Ollama](https://ollama.com) installed and running
- 8GB+ RAM (16GB recommended)
- 10GB+ disk space for models

### Installation

```bash
# Clone the repository
git clone https://github.com/Kitsunnneee/Athena-.git
cd Athena-

# Install dependencies
pip install -e .

# Download required models (this may take a while)
ollama pull llama3.2:3b
ollama pull deepseek-r1:70b
ollama pull nomic-embed-text

# Initialize Athena
athena init
```

### First Steps

```bash
# Validate a research idea (NEW! ✨)
athena validate "Use attention mechanisms to improve protein folding prediction"

# Quick sanity check
athena validate "Your idea here" --level quick

# Deep validation with domain context
athena validate "Your idea here" --level deep --domain "computational biology"

# Check system status
athena status

# Coming soon:
# - Search for papers
# - Generate research plans
# - Run experiments
# - Memory system
```

## 📚 Documentation

- [Architecture](ARCHITECTURE.md) - System design and technical details
- [Memory System](MEMORY_DESIGN.md) - How Athena learns and remembers
- [API Reference](docs/api.md) - Coming soon
- [Agent Guide](docs/agents.md) - Coming soon

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        User Interface                        │
│              (CLI + Web UI + VS Code Extension)              │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                      Orchestrator Layer                      │
│              (Multi-Agent Coordinator + Task Queue)          │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
┌───────▼────────┐  ┌────────▼────────┐  ┌────────▼────────┐
│  Scope Agent   │  │  Explore Agent  │  │   Plan Agent    │
│  (Research Q)  │  │  (Literature)   │  │  (Methodology)  │
└───────┬────────┘  └────────┬────────┘  └────────┬────────┘
        │                    │                     │
┌───────▼────────┐  ┌────────▼────────┐  ┌────────▼────────┐
│ Execute Agent  │  │  Validate Agent │  │  Critique Agent │
│ (Experiments)  │  │  (Evidence)     │  │  (Review)       │
└────────────────┘  └─────────────────┘  └─────────────────┘
```

## 🎨 Multi-LLM Strategy

Athena uses different models optimized for specific tasks:

| Task | Model | Size | Reason |
|------|-------|------|--------|
| Search queries | Llama 3.2 | 3B | Fast, cheap, simple |
| Reasoning/Planning | DeepSeek R1 | 70B | Best reasoning |
| Code generation | DeepSeek-Coder | 33B | Code specialist |
| Validation | Qwen 2.5 | 32B | Factual accuracy |
| Embeddings | nomic-embed-text | 137M | Optimized for vectors |

## 🔬 Use Cases

- **Literature Review** - Search, organize, and synthesize papers
- **Methodology Design** - Translate papers into executable plans
- **Experiment Tracking** - Version and reproduce all experiments
- **Knowledge Building** - Build persistent knowledge graphs
- **Cross-Project Learning** - Learn from past successes and failures

## 🆚 Comparison

| Feature | Noteweave | Athena |
|---------|-----------|--------|
| **Privacy** | Cloud | 100% Local |
| **Cost** | Subscription | Free (compute only) |
| **Offline** | No | Yes |
| **Open Source** | No | Yes (MIT) |
| **Customizable** | No | Fully modular |
| **Memory** | Unknown | 4-layer system |
| **Data Sources** | Unknown | 250M+ papers (free APIs) |

## 🛣️ Roadmap

### Phase 1: Core Infrastructure ✅ (In Progress)
- [x] Project setup and architecture
- [ ] Database schema
- [ ] Ollama integration
- [ ] Memory system foundation
- [ ] Basic CLI

### Phase 2: Data Pipeline (Week 2-3)
- [ ] Paper search (arXiv, Semantic Scholar, PubMed)
- [ ] PDF download and text extraction
- [ ] Embedding generation
- [ ] Full-text search

### Phase 3: Agent System (Week 3-5)
- [ ] Scope Agent
- [ ] Explore Agent
- [ ] Plan Agent
- [ ] Execute Agent
- [ ] Validate Agent
- [ ] Critique Agent

### Phase 4: CLI Interface (Week 5-6)
- [ ] Project management
- [ ] Search commands
- [ ] Memory commands
- [ ] Experiment runner

### Phase 5: Web UI (Week 6-8)
- [ ] Paper library view
- [ ] Citation graph visualization
- [ ] Experiment dashboard
- [ ] Memory browser

### Phase 6: Advanced Features (Week 8+)
- [ ] VS Code extension
- [ ] LaTeX/Word export
- [ ] Zotero integration
- [ ] Collaborative features

## 🤝 Contributing

Athena is in early development. Contributions are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

MIT License - see [LICENSE](LICENSE) for details

## 🙏 Acknowledgments

- Built with [Ollama](https://ollama.com) for local LLM inference
- Inspired by [Noteweave](https://noteweave.io)
- Data from [Semantic Scholar](https://semanticscholar.org), [arXiv](https://arxiv.org), [PubMed](https://pubmed.ncbi.nlm.nih.gov)

## 📧 Contact

- GitHub: [@Kitsunnneee](https://github.com/Kitsunnneee)
- Issues: [GitHub Issues](https://github.com/Kitsunnneee/Athena-/issues)

---

**Built with 🦉 by researchers, for researchers.**
