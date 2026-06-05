# Memory System Design - Inspired by Claude & Cursor

## How Claude Handles Memory

**Prompt Caching** (5-minute TTL, extendable to 1 hour):
- Caches conversation history and static context
- 90% cost reduction on cached content
- Automatic forward progression in multi-turn conversations
- Cache moves with conversation (system + history cached, only new turns processed)
- Minimum 1024 tokens to cache

**Key Insight**: Cache entire conversation context + system prompt, only process new turns.

## How Cursor Handles Memory

Based on public information:
- **Codebase indexing**: Maintains semantic index of entire project
- **Conversation history**: Preserves multi-turn context
- **@-mentions**: Explicit inclusion of files/symbols in context
- **Smart retrieval**: Automatically pulls relevant code into context
- **Project-specific context**: Remembers project structure and patterns

**Key Insight**: Proactive context retrieval + explicit control over what's in memory.

## Our Memory System (Better for Research)

### Design Philosophy

**Combine best of both + add research-specific features:**

1. **Claude-style caching** for conversation efficiency (local equivalent)
2. **Cursor-style indexing** for paper library and code
3. **Research-specific memory** for experiments, findings, methodologies
4. **Learning memory** that improves over time

### Implementation Strategy

## 1. Short-Term Memory (Session Cache)

**Purpose**: Claude-style conversation caching, but local

**How it works**:
```python
class SessionMemory:
    def __init__(self):
        self.cache = {
            'system_prompt': None,
            'project_context': None,
            'conversation_history': [],
            'active_papers': [],
            'ttl': 3600  # 1 hour (local, so we can be generous)
        }
    
    def get_context_for_llm(self) -> str:
        """Build LLM context from cached state"""
        context = []
        
        # Static parts (rarely change)
        context.append(self.cache['system_prompt'])
        context.append(self.cache['project_context'])
        
        # Dynamic parts (updated each turn)
        context.append(self._format_history(self.cache['conversation_history'][-10:]))
        
        return '\n\n'.join(context)
    
    def add_turn(self, user_msg: str, assistant_msg: str):
        """Add conversation turn, maintaining cache"""
        self.cache['conversation_history'].append({
            'user': user_msg,
            'assistant': assistant_msg,
            'timestamp': datetime.now()
        })
        self._refresh_ttl()
```

**Benefits**:
- No repeated processing of system prompt and project context
- Conversation flows naturally across many turns
- Local = no cache read costs

## 2. Working Memory (Project Index)

**Purpose**: Cursor-style semantic index, but for research papers + code

**How it works**:
```python
class ProjectIndex:
    def __init__(self, project_id: str):
        self.project_id = project_id
        self.vector_store = ChromaDB(f"project_{project_id}")
        self.graph = nx.DiGraph()  # Citation + concept graph
        
    async def index_paper(self, paper: Paper):
        """Index paper with multiple strategies"""
        # 1. Semantic chunks (for retrieval)
        chunks = self._chunk_paper(paper.full_text, chunk_size=512)
        embeddings = await self._embed_chunks(chunks)
        self.vector_store.add(chunks, embeddings, metadata={'paper_id': paper.id})
        
        # 2. Citation graph (for relationship tracking)
        self.graph.add_node(paper.id, title=paper.title, year=paper.year)
        for cited in paper.citations:
            self.graph.add_edge(paper.id, cited.id, type='cites')
        
        # 3. Concept extraction (for thematic search)
        concepts = await self._extract_concepts(paper.abstract)
        for concept in concepts:
            self.graph.add_edge(paper.id, concept, type='discusses')
    
    async def smart_retrieve(self, query: str, n: int = 5) -> List[Paper]:
        """Cursor-style smart retrieval"""
        # Parallel retrieval strategies
        semantic_results = await self._semantic_search(query, n)
        graph_results = self._graph_walk(query, n)
        citation_results = self._citation_rank(semantic_results)
        
        # Merge and rank
        return self._merge_and_rank([semantic_results, graph_results, citation_results], n)
    
    def get_project_summary(self) -> str:
        """Generate project context (cached in session memory)"""
        return f"""
## Project: {self.project.name}

**Goal**: {self.project.goal}

**Key Papers** ({len(self.papers)} total):
{self._format_key_papers()}

**Current Findings**:
{self._format_findings()}

**Active Hypotheses**:
{self._format_hypotheses()}

**Methodology**:
{self._format_methodology()}
"""
```

**Key Features**:
- **Semantic search**: Find papers by meaning, not keywords
- **Citation walking**: Discover related papers through citation graph
- **Concept clustering**: Group papers by themes
- **Auto-context**: Relevant papers pulled into LLM context automatically

## 3. Long-Term Memory (Cross-Project Learning)

**Purpose**: Learn from past projects to improve future ones

**How it works**:
```python
class LongTermMemory:
    def __init__(self):
        self.db = sqlite3.connect('long_term_memory.db')
        self.vector_store = ChromaDB('long_term_memory')
        
    def consolidate_project_learnings(self, project_id: str):
        """Extract generalizable insights after project completion"""
        project = self._get_project(project_id)
        
        # Extract patterns
        learnings = []
        
        # 1. Successful methodologies
        if project.status == 'completed':
            learnings.append({
                'type': 'methodology',
                'pattern': self._extract_methodology_pattern(project),
                'context': project.domain,
                'success_metrics': project.results
            })
        
        # 2. Common pitfalls
        for experiment in project.experiments:
            if experiment.status == 'failed':
                learnings.append({
                    'type': 'pitfall',
                    'mistake': experiment.error_reason,
                    'context': experiment.methodology,
                    'how_to_avoid': self._generate_advice(experiment)
                })
        
        # 3. Domain knowledge
        concepts = self._extract_domain_concepts(project.papers)
        for concept in concepts:
            learnings.append({
                'type': 'domain_knowledge',
                'concept': concept.name,
                'definition': concept.definition,
                'related_papers': concept.papers
            })
        
        # Store with embeddings for retrieval
        for learning in learnings:
            embedding = self._embed(learning['pattern'])
            self.vector_store.add(learning, embedding)
    
    async def get_relevant_experience(self, new_project: Project) -> List[Dict]:
        """Retrieve relevant past experiences for new project"""
        query = f"{new_project.goal} in {new_project.domain}"
        
        # Find similar past projects
        similar = await self.vector_store.search(query, n=5)
        
        # Extract actionable insights
        insights = []
        for learning in similar:
            if learning['type'] == 'methodology':
                insights.append(f"✓ In similar project, {learning['pattern']} achieved {learning['success_metrics']}")
            elif learning['type'] == 'pitfall':
                insights.append(f"⚠ Common mistake: {learning['mistake']}. To avoid: {learning['how_to_avoid']}")
            elif learning['type'] == 'domain_knowledge':
                insights.append(f"ℹ {learning['concept']}: {learning['definition']}")
        
        return insights
```

**What gets learned**:
- Successful research strategies
- Common failure modes
- Domain-specific knowledge
- Tool and method preferences
- Time/cost estimates accuracy

## 4. Episodic Memory (Interaction History)

**Purpose**: Remember specific events and user corrections

**How it works**:
```python
class EpisodicMemory:
    def record_interaction(self, event: Dict):
        """Record every significant interaction"""
        self.db.execute("""
            INSERT INTO episodes (
                timestamp, agent_type, project_id,
                input, output, outcome, user_feedback
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            event['timestamp'],
            event['agent_type'],
            event['project_id'],
            event['input'],
            event['output'],
            event['outcome'],  # 'success', 'failure', 'corrected'
            event['user_feedback']
        ))
    
    def learn_from_corrections(self, project_id: str):
        """Extract patterns from user corrections"""
        corrections = self.db.execute("""
            SELECT input, output, user_feedback
            FROM episodes
            WHERE project_id = ? AND outcome = 'corrected'
        """, (project_id,)).fetchall()
        
        patterns = []
        for correction in corrections:
            patterns.append({
                'what_went_wrong': correction['output'],
                'what_user_wanted': correction['user_feedback'],
                'context': correction['input']
            })
        
        return patterns
    
    def get_similar_past_attempts(self, current_input: str) -> List[Dict]:
        """Find similar past attempts (successes and failures)"""
        embedding = self._embed(current_input)
        similar = self.vector_store.search(embedding, n=3)
        
        return [{
            'what_we_tried': ep['output'],
            'outcome': ep['outcome'],
            'lesson': ep['user_feedback'] if ep['outcome'] == 'corrected' else 'It worked!'
        } for ep in similar]
```

**Use cases**:
- User: "No, use this dataset instead" → Remember for future
- Agent fails to find paper → Remember search terms don't work
- Experiment takes longer than estimated → Improve future estimates

## Memory Integration Example

**User**: "Start a new project on improving drug discovery with ML"

**System flow**:

1. **Long-Term Memory retrieval**:
```
Found 2 similar past projects:
- "ML for protein binding" (2024): Used graph neural networks, achieved 85% accuracy
- "Drug toxicity prediction" (2023): Dataset curation was bottleneck, took 3 weeks

Lessons:
✓ GNNs work well for molecular data
⚠ Dataset quality is critical, allocate time for curation
```

2. **Create new project** with context:
```python
project = Project(
    name="Drug discovery ML",
    goal="Improve drug discovery with ML",
    domain="computational biology",
    prior_experience=[...],  # From long-term memory
)
```

3. **Session memory initialized**:
```
System prompt: You are a research assistant specialized in computational biology...

Project context:
- Goal: Improve drug discovery with ML
- Relevant past experience: [GNN success, dataset curation warning]
- Papers: (none yet)

Conversation: []
```

4. **Scope Agent** uses memory:
```
LLM receives context:
- System prompt (cached)
- Project context (cached)
- Long-term learnings (cached)
- User query: "Start a new project on improving drug discovery with ML"

LLM output:
"Based on past success with GNNs in molecular tasks, I recommend:
1. Search for recent GNN papers on drug discovery
2. Allocate 2-3 weeks for dataset curation (learned from past bottleneck)
3. Focus on binding affinity prediction as starting point
..."
```

5. **Working Memory updates** as project progresses:
- Papers found → Indexed semantically
- Hypotheses formed → Stored in project memory
- Experiments run → Results tracked

6. **Episodic Memory records** everything:
- Each agent interaction
- User feedback and corrections
- Experiment outcomes

7. **Consolidation** (after project ends):
- Extract generalizable patterns
- Move to long-term memory
- Archive detailed episodic memories

## Memory UI

### CLI
```bash
# View current session
researchai memory session

# Search project memory
researchai memory search "attention mechanisms" --project current

# Browse long-term learnings
researchai memory learnings --domain "computational biology"

# View episodic history
researchai memory history --last 7days --filter corrections

# Manual memory management
researchai memory add --type note "GNNs work better than CNNs for molecules"
researchai memory delete <memory_id>
```

### Web UI

**Memory Dashboard**:
- Timeline view (episodic memory)
- Knowledge graph (project + citation network)
- Learning insights (long-term memory highlights)
- Session state (current cache contents)

**Memory Search**:
- Semantic search across all memory types
- Filters: date, project, memory type, importance
- Export specific memories

## Privacy & Storage

**All memory is local**:
- SQLite database: `~/.researchai/memory.db`
- Vector store: `~/.researchai/embeddings/`
- Optional encryption: AES-256 for sensitive projects

**Storage estimates**:
- Short-term: ~1MB per session
- Working: ~100MB per project (with papers)
- Long-term: ~10MB per project (learnings only)
- Episodic: ~1GB per year (all interactions)

**Total**: ~10GB for heavy user after 1 year

## Advantages Over Claude/Cursor

| Feature | Claude (API) | Cursor | Our System |
|---------|-------------|--------|------------|
| **Cache duration** | 5 min - 1 hour | Unknown | Unlimited (local) |
| **Cost** | Per-token | Subscription | Free |
| **Learning** | No cross-conversation | Limited | Cross-project learning |
| **Research context** | Generic | Code-focused | Research-optimized |
| **Episodic memory** | No | No | Yes |
| **Privacy** | Cloud | Cloud | 100% local |
| **Citation graph** | No | No | Yes |
| **Experiment tracking** | No | No | Yes |

## Implementation Priority

**Phase 1** (Week 1-2):
- [ ] Short-term memory (session cache)
- [ ] Working memory (project context + paper indexing)

**Phase 2** (Week 3-4):
- [ ] Episodic memory (interaction logging)
- [ ] Memory retrieval for agent prompts

**Phase 3** (Week 5-6):
- [ ] Long-term memory (cross-project learning)
- [ ] Memory consolidation pipeline

**Phase 4** (Week 7-8):
- [ ] Memory UI (CLI + web)
- [ ] Memory analytics and insights

## Technical Stack

- **SQLite**: Structured memory (projects, episodes, learnings)
- **ChromaDB**: Vector embeddings for semantic search
- **NetworkX**: Citation and concept graphs
- **Redis** (optional): Session cache for multi-process setups
- **Embedding model**: nomic-embed-text (via Ollama, 137M params)

---

**This memory system makes our research assistant smarter over time, unlike Noteweave which starts fresh each time.**
