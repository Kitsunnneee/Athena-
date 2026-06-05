# Local Research Assistant - Architecture

## Vision
A completely local, open-source alternative to Noteweave for scientific research. Privacy-first, cost-free, and more powerful through multi-LLM orchestration.

## Core Principles
1. **Local-First**: All AI processing happens locally via Ollama
2. **Open Source**: MIT licensed, fully transparent
3. **Modular**: Swap components without breaking the system
4. **Reproducible**: Version all experiments, track everything
5. **Multi-LLM**: Right model for each task
6. **Memory-Enabled**: Multi-layered memory for context and learning

## System Architecture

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
└───────┬────────┘  └────────┬────────┘  └────────┬────────┘
        │                    │                     │
        └─────────────────────┼─────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                       Service Layer                          │
├─────────────────────────────────────────────────────────────┤
│ LLM Router │ Vector Store │ Paper APIs │ Code Runner │ Memory│
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                       Data Layer                             │
├─────────────────────────────────────────────────────────────┤
│  SQLite DB  │  Local Papers  │  Embeddings  │  Experiments  │
└─────────────────────────────────────────────────────────────┘
```

## Agent System

### 1. Scope Agent
**Purpose**: Refine research questions into searchable queries

**Model**: Fast reasoning model (Llama 3.2-3B or DeepSeek-Lite)

**Inputs**: User's research question

**Outputs**: 
- Structured search queries
- Key concepts to explore
- Constraints and scope boundaries

**Example**:
```
User: "How can I improve protein folding prediction?"
Output: 
- Search queries: ["protein folding neural networks", "AlphaFold improvements", "molecular dynamics simulation accuracy"]
- Concepts: [deep learning, molecular structure, computational biology]
- Constraints: [focus on ML methods post-2020]
```

### 2. Explore Agent
**Purpose**: Search and retrieve relevant papers

**Model**: Fast classification model + embeddings

**Data Sources**:
- Semantic Scholar API (214M papers, free)
- arXiv API (2.4M papers, free)
- PubMed API (35M papers, free)

**Process**:
1. Execute parallel searches across all sources
2. Rank by relevance using local embeddings
3. Download PDFs to local storage
4. Extract metadata and full text
5. Generate embeddings for semantic search

**Outputs**: Ranked list of papers with metadata + PDFs

### 3. Plan Agent
**Purpose**: Translate research into executable methodology

**Model**: Powerful reasoning model (DeepSeek R1 or Qwen 2.5-72B)

**Inputs**: Research question + relevant papers

**Process**:
1. Analyze methods from papers
2. Identify reproducibility issues
3. Design step-by-step experimental plan
4. List required resources
5. Estimate compute/time requirements

**Outputs**: 
- Detailed methodology
- Code templates
- Resource requirements
- Risk assessment

### 4. Execute Agent
**Purpose**: Run experiments and simulations

**Model**: Code-specialized model (CodeLlama or DeepSeek-Coder)

**Capabilities**:
- Generate experiment code (Python, R, Julia)
- Set up environments (conda, docker)
- Run simulations locally
- Monitor resource usage
- Handle errors and retry

**Outputs**: 
- Experiment results
- Logs and metrics
- Generated artifacts

### 5. Validate Agent
**Purpose**: Ground outputs in peer-reviewed evidence

**Model**: Fast retrieval model + reasoning model

**Process**:
1. Extract claims from results
2. Search papers for supporting evidence
3. Verify methodology alignment
4. Flag contradictions
5. Generate citations

**Outputs**:
- Evidence-backed claims
- Citation links
- Confidence scores
- Contradictions found

### 6. Critique Agent
**Purpose**: Adversarial review of methodology and results

**Model**: Powerful reasoning model (different from Plan Agent for diversity)

**Process**:
1. Identify assumptions
2. Find weak points in methodology
3. Suggest improvements
4. Compare against state-of-art
5. Assess reproducibility

**Outputs**:
- Critique report
- Improvement suggestions
- Reproducibility score

## Multi-LLM Strategy

### Model Allocation by Task

| Task | Model | Size | Reason |
|------|-------|------|--------|
| Search query generation | Llama 3.2-3B | 3B | Fast, cheap, simple task |
| Paper classification | Llama 3.2-3B | 3B | Classification is simple |
| Embeddings | nomic-embed-text | 137M | Optimized for embeddings |
| Reasoning/Planning | DeepSeek R1 | 70B | Best reasoning capability |
| Code generation | DeepSeek-Coder | 33B | Specialized for code |
| Validation | Qwen 2.5 | 32B | Strong factual accuracy |
| Critique | Llama 3.3 | 70B | Diversity in perspectives |

### Why Multiple Models?
1. **Cost Efficiency**: Small models for simple tasks (10x faster)
2. **Quality**: Large models only where needed
3. **Specialization**: Use best tool for each job
4. **Diversity**: Different models = different perspectives

## Data Sources

### 1. Semantic Scholar API
- **Coverage**: 214M papers across all fields
- **Cost**: Free
- **Rate Limit**: 1 req/sec with API key
- **Data**: Metadata, abstracts, citations, PDFs, embeddings

### 2. arXiv API
- **Coverage**: 2.4M papers (physics, CS, math, bio)
- **Cost**: Free
- **Rate Limit**: 3 req/sec
- **Data**: Full text, PDFs, metadata

### 3. PubMed API
- **Coverage**: 35M biomedical papers
- **Cost**: Free
- **Rate Limit**: 10 req/sec with API key
- **Data**: Metadata, abstracts, full text (PMC)

## Storage Architecture

### SQLite Database Schema

```sql
-- Papers table
CREATE TABLE papers (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    authors TEXT,
    abstract TEXT,
    year INTEGER,
    venue TEXT,
    doi TEXT,
    arxiv_id TEXT,
    pubmed_id TEXT,
    pdf_path TEXT,
    full_text_path TEXT,
    added_timestamp DATETIME,
    source TEXT -- 'semantic_scholar', 'arxiv', 'pubmed'
);

-- Citations table
CREATE TABLE citations (
    citing_paper_id TEXT,
    cited_paper_id TEXT,
    context TEXT,
    FOREIGN KEY(citing_paper_id) REFERENCES papers(id),
    FOREIGN KEY(cited_paper_id) REFERENCES papers(id),
    PRIMARY KEY(citing_paper_id, cited_paper_id)
);

-- Embeddings table
CREATE TABLE embeddings (
    paper_id TEXT PRIMARY KEY,
    embedding BLOB, -- serialized numpy array
    model TEXT, -- embedding model used
    FOREIGN KEY(paper_id) REFERENCES papers(id)
);

-- Research projects
CREATE TABLE projects (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    created_timestamp DATETIME,
    updated_timestamp DATETIME
);

-- Experiments
CREATE TABLE experiments (
    id TEXT PRIMARY KEY,
    project_id TEXT,
    name TEXT,
    methodology TEXT,
    code_path TEXT,
    status TEXT, -- 'planned', 'running', 'completed', 'failed'
    results TEXT,
    created_timestamp DATETIME,
    completed_timestamp DATETIME,
    FOREIGN KEY(project_id) REFERENCES projects(id)
);

-- Project-Paper associations
CREATE TABLE project_papers (
    project_id TEXT,
    paper_id TEXT,
    relevance_score REAL,
    notes TEXT,
    FOREIGN KEY(project_id) REFERENCES projects(id),
    FOREIGN KEY(paper_id) REFERENCES papers(id),
    PRIMARY KEY(project_id, paper_id)
);

-- Agent interactions (for reproducibility)
CREATE TABLE agent_logs (
    id TEXT PRIMARY KEY,
    timestamp DATETIME,
    agent_type TEXT,
    project_id TEXT,
    input TEXT,
    output TEXT,
    model_used TEXT,
    tokens_used INTEGER,
    duration_ms INTEGER,
    FOREIGN KEY(project_id) REFERENCES projects(id)
);
```

### File Structure

```
~/ai_research_assistant/
├── data/
│   ├── database.db              # SQLite database
│   ├── papers/                  # Downloaded PDFs
│   │   ├── arxiv/
│   │   ├── semantic_scholar/
│   │   └── pubmed/
│   ├── full_text/              # Extracted text
│   ├── embeddings/             # Vector store
│   └── experiments/            # Experiment outputs
│       ├── {project_id}/
│       │   ├── {experiment_id}/
│       │   │   ├── code/
│       │   │   ├── results/
│       │   │   ├── logs/
│       │   │   └── metadata.json
├── cache/                      # API response cache
├── models/                     # Downloaded Ollama models
└── config/
    ├── config.yaml            # User configuration
    └── models.yaml            # Model routing config
```

## Technology Stack

### Backend
- **Language**: Python 3.11+
- **LLM Interface**: Ollama (local models)
- **Web Framework**: FastAPI (for API/UI backend)
- **Database**: SQLite with FTS5 (full-text search)
- **Vector Store**: ChromaDB (local, embedded)
- **PDF Processing**: PyMuPDF, pdfplumber
- **Async**: asyncio, aiohttp

### Frontend
- **CLI**: Typer (beautiful CLI)
- **TUI**: Textual (terminal UI)
- **Web UI**: React + TailwindCSS
- **Visualization**: D3.js (citation graphs)

### Agent Orchestration
- **Framework**: LangGraph (state machines for agents)
- **Message Queue**: Redis (optional, for multi-process)
- **Scheduler**: APScheduler (for long-running tasks)

### APIs
- **Semantic Scholar**: `semanticscholar` Python package
- **arXiv**: `arxiv` Python package
- **PubMed**: `biopython` or direct API

## Key Differentiators from Noteweave

| Feature | Noteweave | Our System |
|---------|-----------|------------|
| **Privacy** | Cloud-based | 100% local |
| **Cost** | Subscription (unknown) | Free (just compute) |
| **Offline** | No | Yes |
| **Open Source** | No | Yes (MIT) |
| **Customizable** | No | Fully modular |
| **Multi-LLM** | Unknown | Yes, optimized per task |
| **Data Sources** | Unknown | 3 free APIs (250M+ papers) |
| **Reproducibility** | Track experiments | Version everything |
| **Speed** | Cloud latency | Local (faster for small tasks) |

## Workflow Example

### User: "How can I improve protein folding prediction accuracy?"

**Step 1: Scope Agent** (2 seconds, Llama 3.2-3B)
```
Refined queries:
- "protein folding deep learning accuracy"
- "AlphaFold improvements 2023-2025"
- "attention mechanisms protein structure"

Concepts: neural networks, molecular dynamics, transformer models
```

**Step 2: Explore Agent** (30 seconds, parallel searches)
```
Found 143 papers:
1. "Improved Protein Structure Prediction..." (Nature, 2024) - 98% relevance
2. "Attention-based Folding Networks..." (Science, 2024) - 95% relevance
...
Downloaded 20 most relevant PDFs
Generated embeddings for semantic search
```

**Step 3: Plan Agent** (60 seconds, DeepSeek R1-70B)
```
Methodology:
1. Implement attention mechanism from Paper #1
2. Fine-tune on custom dataset (Papers #3, #7)
3. Compare against AlphaFold baseline
4. Validate on CASP15 benchmarks

Resources:
- 1x GPU (RTX 4090 or better)
- 50GB disk space
- 3-5 days compute time

Risks:
- Dataset size may limit generalization
- Hyperparameter sensitivity
```

**Step 4: Execute Agent** (3-5 days, DeepSeek-Coder)
```python
# Generated experiment code
# Sets up environment, runs training, logs metrics
```

**Step 5: Validate Agent** (10 seconds, Qwen 2.5)
```
Claim: "Attention improves accuracy by 12%"
Evidence: Paper #1 (Section 3.2), Paper #5 (Table 2)
Confidence: 94%
```

**Step 6: Critique Agent** (30 seconds, Llama 3.3-70B)
```
Strengths:
- Methodology aligns with current best practices
- Good baseline comparison

Weaknesses:
- Limited dataset diversity
- No ablation study on attention components
- Missing cross-validation

Suggestions:
- Add k-fold validation
- Test on OOD proteins
- Ablation on attention heads
```

## Implementation Phases

### Phase 1: Core Infrastructure (Week 1-2)
- [ ] Set up project structure
- [ ] Implement SQLite database with schema
- [ ] Create Ollama integration layer
- [ ] Build LLM router (model selection logic)
- [ ] Implement API clients (Semantic Scholar, arXiv, PubMed)

### Phase 2: Data Pipeline (Week 2-3)
- [ ] Paper search and download
- [ ] PDF processing and text extraction
- [ ] Embedding generation (ChromaDB)
- [ ] Full-text search (SQLite FTS5)
- [ ] Caching layer

### Phase 3: Agent System (Week 3-5)
- [ ] LangGraph orchestration framework
- [ ] Scope Agent
- [ ] Explore Agent
- [ ] Plan Agent
- [ ] Execute Agent
- [ ] Validate Agent
- [ ] Critique Agent

### Phase 4: CLI Interface (Week 5-6)
- [ ] Typer-based CLI
- [ ] Project management commands
- [ ] Search commands
- [ ] Experiment runner
- [ ] Progress tracking

### Phase 5: Web UI (Week 6-8)
- [ ] FastAPI backend
- [ ] React frontend
- [ ] Paper library view
- [ ] Citation graph visualization
- [ ] Experiment dashboard

### Phase 6: Advanced Features (Week 8+)
- [ ] VS Code extension
- [ ] Collaborative features (optional)
- [ ] Export to LaTeX/Word
- [ ] Integration with Zotero
- [ ] Batch experiment runner

## Success Metrics

1. **Paper Retrieval**: Find relevant papers in <30 seconds
2. **Planning**: Generate methodology in <2 minutes
3. **Validation**: Ground claims in <10 seconds
4. **Cost**: $0 API costs, only local compute
5. **Privacy**: 100% local, no data leaves machine
6. **Reproducibility**: All experiments versioned and repeatable

## Memory System

The system implements **4 layers of memory** for intelligent context retention and learning:

### 1. Short-Term Memory (Conversation Context)
**Purpose**: Track current research session and conversation flow

**Storage**: In-memory cache + SQLite session table

**What it stores**:
- Current conversation turns (last 10-20 exchanges)
- Active research question
- Papers being discussed
- Current experiment state

**Lifespan**: Current session only

**Example**:
```
User: "Search for papers on protein folding"
[Agent searches, finds papers]
User: "Focus on the AlphaFold ones"
→ Memory knows "AlphaFold papers" refers to subset from previous search
```

### 2. Working Memory (Project Context)
**Purpose**: Maintain context within a research project

**Storage**: SQLite + embeddings

**What it stores**:
- Project goals and constraints
- Key papers and findings
- Hypotheses being tested
- Methodology decisions and rationale
- Experiment results
- User preferences for this project

**Lifespan**: Project lifetime (weeks to months)

**Schema**:
```sql
CREATE TABLE project_memory (
    id TEXT PRIMARY KEY,
    project_id TEXT,
    memory_type TEXT, -- 'goal', 'finding', 'hypothesis', 'decision', 'preference'
    content TEXT,
    embedding BLOB,
    importance_score REAL, -- 0.0 to 1.0
    created_timestamp DATETIME,
    last_accessed DATETIME,
    access_count INTEGER,
    FOREIGN KEY(project_id) REFERENCES projects(id)
);
```

**Example**:
```
Project: "Improve protein folding accuracy"

Memory entries:
- Goal: "Beat AlphaFold by 5% on CASP15 benchmark"
- Finding: "Attention mechanisms work better than convolutions"
- Decision: "Using PyTorch instead of JAX for easier debugging"
- Preference: "User prefers detailed explanations with equations"
```

### 3. Long-Term Memory (Cross-Project Knowledge)
**Purpose**: Learn patterns and insights across all projects

**Storage**: Vector database (ChromaDB) + SQLite

**What it stores**:
- Research patterns that worked/failed
- Domain knowledge extracted from papers
- Methodological insights
- Tool preferences and workflows
- Common pitfalls and solutions

**Lifespan**: Permanent (grows over time)

**How it works**:
1. After each project completion, extract key learnings
2. Generate embeddings for semantic retrieval
3. When starting new project, retrieve similar past experiences
4. Surface relevant lessons learned

**Example**:
```
Query: "Starting new ML project for drug discovery"

Retrieved memories:
- "In Project X (2024), hyperparameter tuning took 2x longer than expected"
- "Chemistry papers often use non-standard notation, add glossary step"
- "User prefers conda over docker for bio projects"
```

### 4. Episodic Memory (Interaction History)
**Purpose**: Remember specific events and interactions

**Storage**: SQLite with full-text search

**What it stores**:
- All agent interactions (already in agent_logs table)
- User corrections and feedback
- Successful strategies
- Failed attempts and why

**Lifespan**: Permanent, with archival after 1 year

**Example**:
```
User: "No, don't use that dataset, it has label noise"

Stored as:
- Event: User rejected dataset X
- Reason: Label noise
- Context: Protein folding project
- Timestamp: 2026-06-05

Future behavior: Warn about dataset X in similar contexts
```

### Memory Integration with Agents

Each agent has access to relevant memory layers:

```python
class AgentMemoryContext:
    def __init__(self, project_id, session_id):
        self.short_term = ShortTermMemory(session_id)
        self.working = WorkingMemory(project_id)
        self.long_term = LongTermMemory()
        self.episodic = EpisodicMemory()
    
    def get_context(self, query: str) -> str:
        """Retrieve relevant memories for current query"""
        # 1. Check short-term for immediate context
        recent = self.short_term.get_recent(n=5)
        
        # 2. Search working memory for project-relevant info
        project_context = self.working.search(query, limit=10)
        
        # 3. Retrieve similar past experiences
        past_insights = self.long_term.semantic_search(query, limit=5)
        
        # 4. Check for relevant past failures/successes
        lessons = self.episodic.search(query, limit=3)
        
        return self._format_context(recent, project_context, past_insights, lessons)
```

### Memory-Augmented Agent Prompts

Example for Plan Agent with memory:

```
You are the Plan Agent. Design an experimental methodology.

## Current Context
User question: {user_query}
Papers found: {paper_summaries}

## Project Memory (Working Memory)
Goals: {project_goals}
Previous findings: {previous_findings}
Constraints: {constraints}

## Relevant Past Experience (Long-Term Memory)
Similar projects:
- {similar_project_1}: {key_lesson}
- {similar_project_2}: {key_lesson}

## Important Lessons (Episodic Memory)
- {past_failure_1} 
- {past_success_1}

Design a methodology that leverages these insights.
```

### Memory Consolidation

**Nightly consolidation process** (runs in background):

1. **Importance scoring**: Rank memories by access frequency and recency
2. **Duplicate detection**: Merge similar memories using embeddings
3. **Generalization**: Extract patterns from episodic → long-term
4. **Archival**: Move old, low-importance memories to archive
5. **Index optimization**: Rebuild embeddings and search indices

### Memory Privacy

Since everything is local:
- **No cloud sync** - all memories stay on device
- **Encrypted storage** - SQLite database can be encrypted
- **Selective deletion** - user can delete any memory
- **Export control** - memories not included in exports unless requested

### Memory UI

**CLI Commands**:
```bash
# View memories
researchai memory list --project protein-folding
researchai memory search "attention mechanisms"
researchai memory stats

# Manage memories
researchai memory delete <memory_id>
researchai memory edit <memory_id>
researchai memory archive --older-than 1year

# Export/Import
researchai memory export --output memories.json
researchai memory import --input memories.json
```

**Web UI**:
- Memory browser (searchable, filterable)
- Memory graph (connections between memories)
- Memory timeline (chronological view)
- Importance heatmap

## Open Questions

1. **Model Selection**: Should we auto-download models or require manual setup?
2. **Compute Requirements**: What's minimum hardware (8GB RAM? 16GB?)
3. **Paper Limits**: How many papers to store locally before archiving?
4. **Experiment Isolation**: Docker containers vs. conda envs?
5. **Multi-User**: Support collaboration or keep single-user?

## Next Steps

1. Review this architecture with you
2. Create detailed database schema
3. Set up project boilerplate
4. Implement Phase 1 (core infrastructure)
5. Build proof-of-concept with one agent

---

**This is better than Noteweave because it's:**
- Free and open source
- Completely private
- More transparent
- More customizable
- Uses multiple specialized LLMs for better quality
- Works offline
