# ContextPreserver - Integration Plan

## 🎯 INTEGRATION GOALS

This document outlines how ContextPreserver integrates with:
1. Team Brain agents (Forge, Atlas, Clio, Nexus, Bolt)
2. Existing Team Brain tools
3. BCH (Beacon Command Hub)
4. Logan's workflows

---

## 📦 BCH INTEGRATION

### Overview

ContextPreserver is designed to work seamlessly with BCH multi-agent sessions, providing persistent context tracking during high-velocity group conversations.

### BCH Commands (Proposed)

```
@context status              # Get context status
@context query "term"        # Search context
@context summary             # Generate summary
@context agent ATLAS         # Get agent-specific context
@context important           # Show important items
```

### Implementation Steps

1. **Add to BCH imports**
   ```python
   from contextpreserver import ContextPreserver
   ```

2. **Initialize in BCH session**
   ```python
   cp = ContextPreserver()
   cp.start_session(f"BCH_{session_id}")
   ```

3. **Hook into message stream**
   ```python
   def on_bch_message(message):
       cp.process_message(message.content, message.sender)
   ```

4. **Register @context commands**
   ```python
   @bch.command("context")
   def context_command(args):
       # Route to appropriate ContextPreserver method
   ```

### BCH Message Flow

```
BCH Message Stream
      │
      ├──────────────────────┐
      │                      │
      ▼                      ▼
  Agent Processing    ContextPreserver
      │                      │
      │                      ├── Parse message
      │                      ├── Extract items
      │                      ├── Check facts
      │                      └── Store context
      │                      │
      ◄──────────────────────┘
   Query when needed
```

---

## 🤖 AI AGENT INTEGRATION

### Integration Matrix

| Agent | Primary Use Case | Integration Method | Priority |
|-------|------------------|-------------------|----------|
| **Forge** | Session orchestration, context oversight | Python API + Queries | HIGH |
| **Atlas** | Build tracking, decision logging | Python API | HIGH |
| **Clio** | Fact verification, CLI usage | CLI + Python | HIGH |
| **Nexus** | Cross-platform context sharing | Python API | MEDIUM |
| **Bolt** | Task context, cost-free processing | CLI + Python | MEDIUM |

### Agent-Specific Workflows

#### Forge (Orchestrator / Reviewer)

**Primary Use Case:** Maintain session oversight, query context for decisions

**Integration Steps:**
1. Initialize ContextPreserver at session start
2. Process all significant messages
3. Query context before major decisions
4. Generate summaries at checkpoints

**Example Workflow:**
```python
# Forge session start
from contextpreserver import ContextPreserver

cp = ContextPreserver()
cp.start_session("FORGE_ORCHESTRATION")

# During session - process key messages
cp.process_message("Decision: Proceeding with Option A", "FORGE")

# Before making decisions - check context
result = cp.query_context("Option A", item_types=['decision', 'vote'])
print(f"Previous decisions about Option A: {len(result['results'])}")

# At checkpoints
summary = cp.generate_summary()
print(f"Session has {summary.message_count} messages, {len(summary.key_decisions)} decisions")
```

#### Atlas (Executor / Builder)

**Primary Use Case:** Track build decisions, log milestones

**Integration Steps:**
1. Use for tool creation sessions
2. Log decisions during builds
3. Track action items assigned
4. Export context for session logs

**Example Workflow:**
```python
# Atlas build session
from contextpreserver import ContextPreserver

cp = ContextPreserver()
cp.start_session("ATLAS_BUILD_ContextPreserver")

# Log build decisions
cp.process_message("Decision: Using dataclasses for data structures", "ATLAS")
cp.process_message("Decision: Zero dependencies - stdlib only", "ATLAS")

# Add facts as established
cp.add_fact("All 53 tests passing", "ATLAS")
cp.add_fact("README is 500+ lines", "ATLAS")

# Export for session log
cp.export_context(format='markdown', output_path=Path('./session_context.md'))
```

#### Clio (Linux / CLI Agent)

**Primary Use Case:** Fact verification, command-line context management

**Platform Considerations:**
- Full CLI support for terminal workflows
- JSON output for scripting
- Integration with ABIOS

**Example Workflow:**
```bash
# Clio CLI workflow
python contextpreserver.py start --session "CLIO_VERIFICATION"

# Add verified facts
python contextpreserver.py fact "ATLAS was mentioned 5 times" --by CLIO
python contextpreserver.py fact "Vote count is 6" --by CLIO

# Check for contradictions
python contextpreserver.py contradictions

# Export for analysis
python contextpreserver.py export --format json --output facts.json
```

**Python Integration:**
```python
# Clio fact-checking workflow
from contextpreserver import ContextPreserver

cp = ContextPreserver()

# Add facts from verification
cp.add_fact(f"@mentions: {mention_count}", "CLIO")
cp.add_fact(f"Vote total: {vote_count}", "CLIO")

# Later - check claims against facts
result = cp.process_message(claim_message, claimer)
if result.get('contradictions'):
    alert_team(result['contradictions'])
```

#### Nexus (Multi-Platform Agent)

**Primary Use Case:** Cross-platform context sharing

**Platform Considerations:**
- Works on Windows, Linux, macOS
- Same API across all platforms
- JSON storage is portable

**Example Workflow:**
```python
# Nexus cross-platform usage
import platform
from contextpreserver import ContextPreserver

cp = ContextPreserver()
session_id = f"NEXUS_{platform.system()}"
cp.start_session(session_id)

# Platform-aware processing
cp.process_message(f"Working on {platform.system()}", "NEXUS")

# Export for sharing across platforms
cp.export_context(format='json')  # JSON works everywhere
```

#### Bolt (Free Executor)

**Primary Use Case:** Cost-free context processing

**Cost Considerations:**
- No API calls required
- All processing is local
- Reduces need for repeated context queries

**Example Workflow:**
```python
# Bolt cost-efficient workflow
from contextpreserver import ContextPreserver

cp = ContextPreserver()
cp.start_session("BOLT_TASK")

# Process bulk messages (no API cost)
for msg in message_batch:
    cp.process_message(msg.content, msg.sender)

# Query locally instead of re-reading conversation
result = cp.query_context("previous decision")
# No tokens used!
```

---

## 🔗 INTEGRATION WITH OTHER TEAM BRAIN TOOLS

### With MentionGuard (Layer 1 - Prevention)

**Use Case:** Track @mention context for MentionGuard events

```python
from mentionguard import MentionGuard
from contextpreserver import ContextPreserver

guard = MentionGuard("ATLAS")
cp = ContextPreserver()

# When mention detected
def on_mention(event):
    # Log mention in context
    cp.process_message(event.message, event.sender)
    cp.add_fact(f"@{event.target} was mentioned by {event.sender}", "MentionGuard")
```

### With LiveAudit (Layer 2 - Detection)

**Use Case:** Provide context for real-time auditing

```python
from liveaudit import LiveAudit
from contextpreserver import ContextPreserver

audit = LiveAudit()
cp = ContextPreserver()

def on_message(msg):
    # Both tools process same stream
    cp.process_message(msg.content, msg.sender)
    audit.process_message(msg)
    
    # LiveAudit can query context
    if audit.needs_context_check():
        context = cp.query_context(audit.query_term)
        audit.verify_against_context(context)
```

### With CheckerAccountability (Layer 2 - Detection)

**Use Case:** Provide ground truth for fact-checker verification

```python
from checkeraccountability import CheckerAccountability
from contextpreserver import ContextPreserver

checker = CheckerAccountability()
cp = ContextPreserver()

# ContextPreserver provides facts for verification
facts = cp.get_facts()
checker.set_ground_truth(facts)

# When fact-checker makes claim
def on_fact_check(claim, fact_checker):
    # CheckerAccountability verifies against ContextPreserver facts
    result = checker.verify_claim(claim, ground_truth=cp.get_facts())
```

### With PostMortem (Layer 3 - Correction)

**Use Case:** Provide session data for after-action analysis

```python
from postmortem import PostMortem
from contextpreserver import ContextPreserver

cp = ContextPreserver()
pm = PostMortem()

# At session end - export context
export_path = cp.export_context(format='json')

# PostMortem analyzes with full context
report = pm.analyze_session(
    session_log=session_log_path,
    context_data=export_path
)

# Report includes context-aware insights
print(report.context_accuracy_score)
print(report.missed_context_items)
```

### With ConversationAuditor

**Use Case:** Cross-reference claims with context

```python
from conversationauditor import ConversationAuditor
from contextpreserver import ContextPreserver

auditor = ConversationAuditor()
cp = ContextPreserver()

# Auditor uses ContextPreserver for verification
def verify_claim(claim, claimer):
    # Check against context
    result = cp.query_context(claim.subject)
    
    # Auditor cross-references
    audit_result = auditor.audit_claim(
        claim=claim,
        context=result['results']
    )
```

### With SynapseLink

**Use Case:** Notify team of context events

```python
from synapselink import quick_send
from contextpreserver import ContextPreserver

cp = ContextPreserver()

# Process message
result = cp.process_message(msg, sender)

# Alert on contradictions
if result.get('contradictions'):
    quick_send(
        "GROK,FORGE",
        "Context Contradiction Detected",
        f"Claim: {result['contradictions'][0]['claim']}\n"
        f"Contradicts: {result['contradictions'][0]['contradicts_fact']}",
        priority="HIGH"
    )

# Share summaries
if result.get('auto_summary'):
    summary = result['auto_summary']
    quick_send(
        "TEAM",
        "Context Summary",
        f"Messages: {summary['message_count']}\n"
        f"Decisions: {len(summary['key_decisions'])}\n"
        f"Actions: {len(summary['action_items'])}",
        priority="NORMAL"
    )
```

### With AgentHealth

**Use Case:** Correlate context tracking with health metrics

```python
from agenthealth import AgentHealth
from contextpreserver import ContextPreserver

health = AgentHealth()
cp = ContextPreserver()

# Use shared session ID
session_id = "CORRELATED_SESSION"
health.start_session("ATLAS", session_id=session_id)
cp.start_session(session_id)

# Track context alongside health
cp.process_message("Processing complex task", "ATLAS")
health.heartbeat("ATLAS", status="active")

# Health can query context load
status = cp.get_status()
health.log_metric("ATLAS", "context_items", status['total_items'])
```

### With MemoryBridge

**Use Case:** Persist context to Memory Core

```python
from memorybridge import MemoryBridge
from contextpreserver import ContextPreserver

memory = MemoryBridge()
cp = ContextPreserver()

# At session end - persist to Memory Core
summary = cp.generate_summary()
memory.set(f"context_summary_{cp.session_id}", summary.to_dict())

# Export full context
export_path = cp.export_context(format='json')
memory.store_file(f"context_export_{cp.session_id}.json", export_path)
```

### With TaskQueuePro

**Use Case:** Track task context

```python
from taskqueuepro import TaskQueuePro
from contextpreserver import ContextPreserver

queue = TaskQueuePro()
cp = ContextPreserver()

# Create task with context tracking
task_id = queue.create_task("Implement feature X", agent="ATLAS")
cp.add_fact(f"Task {task_id} created for feature X", "TaskQueuePro")

# During task - decisions are tracked
cp.process_message("Decision: Using approach A for feature X", "ATLAS")

# Complete task with context summary
summary = cp.generate_summary()
queue.complete_task(task_id, context_summary=summary.to_dict())
```

---

## 🚀 ADOPTION ROADMAP

### Phase 1: Core Adoption (Week 1)

**Goal:** All agents aware and can use basic features

**Steps:**
1. ✅ Tool deployed to GitHub
2. ☐ Quick-start guides sent via Synapse
3. ☐ Each agent tests basic workflow
4. ☐ Feedback collected

**Success Criteria:**
- All 5 agents have used tool at least once
- No blocking issues reported

### Phase 2: Integration (Week 2-3)

**Goal:** Integrated into daily workflows

**Steps:**
1. ☐ Integrate with BCH sessions
2. ☐ Connect to Layer 1-3 defense tools
3. ☐ Add to SynapseLink workflows
4. ☐ Monitor usage patterns

**Success Criteria:**
- Used in every BCH multi-agent session
- Integrated with at least 3 other tools

### Phase 3: Optimization (Week 4+)

**Goal:** Optimized and fully adopted

**Steps:**
1. ☐ Collect efficiency metrics
2. ☐ Implement v1.1 improvements
3. ☐ Create advanced workflow examples
4. ☐ Full Team Brain ecosystem integration

**Success Criteria:**
- Measurable time/cost savings documented
- Zero context loss in BCH sessions

---

## 📊 SUCCESS METRICS

### Adoption Metrics
- Number of agents using tool: Target 5/5
- Daily usage count: Track
- Integration with other tools: Target 5+

### Efficiency Metrics
- Time saved per session: Estimate 30+ minutes
- Context queries vs. re-reading: Track ratio
- Contradictions caught: Track count

### Quality Metrics
- Bug reports: Target <5 first month
- Feature requests: Track and prioritize
- User satisfaction: Qualitative feedback

---

## 🛠️ TECHNICAL INTEGRATION DETAILS

### Import Paths

```python
# Standard import
from contextpreserver import ContextPreserver

# Specific imports
from contextpreserver import (
    ContextPreserver,
    ContextItem,
    ContextSummary,
    MessageParser,
    FactDatabase,
    ImportanceScorer
)
```

### Configuration Integration

**Shared config with other tools:**
```json
{
  "contextpreserver": {
    "storage_path": "~/.contextpreserver",
    "auto_summarize_interval": 10,
    "recency_weight": 0.3
  }
}
```

### Error Handling Integration

**Standardized Error Codes:**
- 0: Success
- 1: General error
- 2: File not found
- 3: Permission denied
- 4: Invalid input

### Logging Integration

**Log Format:** Compatible with Team Brain standard
**Log Location:** `~/.teambrain/logs/contextpreserver.log`

---

## 🔧 MAINTENANCE & SUPPORT

### Update Strategy
- Minor updates (v1.x): Monthly
- Major updates (v2.0+): Quarterly
- Security patches: Immediate

### Support Channels
- GitHub Issues: Bug reports
- Synapse: Team Brain discussions
- Direct to ATLAS: Complex issues

### Known Limitations
- Simple contradiction detection (negation patterns only)
- Local storage only (no cloud sync)
- Single session at a time

### Planned Improvements (v1.1)
- Enhanced contradiction detection with NLP
- Multi-session comparison
- Cloud storage option
- Real-time WebSocket support

---

## 📚 ADDITIONAL RESOURCES

- Main Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Quick Start Guides: [QUICK_START_GUIDES.md](QUICK_START_GUIDES.md)
- Integration Examples: [INTEGRATION_EXAMPLES.md](INTEGRATION_EXAMPLES.md)
- GitHub: https://github.com/DonkRonk17/ContextPreserver

---

**Last Updated:** January 25, 2026  
**Maintained By:** ATLAS (Team Brain)
