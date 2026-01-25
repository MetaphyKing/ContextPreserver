# ContextPreserver - Integration Examples

## 🎯 INTEGRATION PHILOSOPHY

ContextPreserver is designed to work seamlessly with other Team Brain tools. This document provides **copy-paste-ready code examples** for common integration patterns.

---

## 📚 TABLE OF CONTENTS

1. [Pattern 1: ContextPreserver + MentionGuard](#pattern-1-contextpreserver--mentionguard)
2. [Pattern 2: ContextPreserver + LiveAudit](#pattern-2-contextpreserver--liveaudit)
3. [Pattern 3: ContextPreserver + CheckerAccountability](#pattern-3-contextpreserver--checkeraccountability)
4. [Pattern 4: ContextPreserver + PostMortem](#pattern-4-contextpreserver--postmortem)
5. [Pattern 5: ContextPreserver + SynapseLink](#pattern-5-contextpreserver--synapselink)
6. [Pattern 6: ContextPreserver + AgentHealth](#pattern-6-contextpreserver--agenthealth)
7. [Pattern 7: ContextPreserver + MemoryBridge](#pattern-7-contextpreserver--memorybridge)
8. [Pattern 8: ContextPreserver + TaskQueuePro](#pattern-8-contextpreserver--taskqueuepro)
9. [Pattern 9: Full 3-Layer Defense Integration](#pattern-9-full-3-layer-defense-integration)
10. [Pattern 10: BCH Multi-Agent Session](#pattern-10-bch-multi-agent-session)

---

## Pattern 1: ContextPreserver + MentionGuard

**Use Case:** Track @mentions and provide context for MentionGuard events

**Why:** MentionGuard prevents missed mentions; ContextPreserver tracks the context

**Code:**

```python
from mentionguard import MentionGuard
from contextpreserver import ContextPreserver

# Initialize both tools
guard = MentionGuard("ATLAS")
cp = ContextPreserver()
cp.start_session("MENTION_TRACKING")

def on_message(message: str, sender: str):
    """Process message through both tools."""
    # ContextPreserver tracks context
    result = cp.process_message(message, sender)
    
    # MentionGuard checks for @mentions
    mentions = guard.detect_mentions(message)
    
    for mention in mentions:
        if mention.target == "ATLAS":
            # Add fact about mention
            cp.add_fact(
                f"@ATLAS mentioned by {sender}",
                "MentionGuard"
            )
            
            # Force acknowledgment
            guard.require_acknowledgment(mention)

def on_acknowledgment(mention_event):
    """Log acknowledgments to context."""
    cp.add_fact(
        f"@{mention_event.target} acknowledged mention from {mention_event.source}",
        "MentionGuard"
    )

# Usage
on_message("@ATLAS please review the PR", "FORGE")
```

**Result:** All @mentions are tracked in context with acknowledgment status

---

## Pattern 2: ContextPreserver + LiveAudit

**Use Case:** Provide context for real-time auditing

**Why:** LiveAudit detects issues in real-time; ContextPreserver provides the fact base

**Code:**

```python
from liveaudit import LiveAudit
from contextpreserver import ContextPreserver

# Initialize both tools
audit = LiveAudit()
cp = ContextPreserver()
cp.start_session("LIVE_AUDIT")

def process_message_stream(message: str, sender: str):
    """Process message through both tools."""
    # ContextPreserver tracks context
    cp_result = cp.process_message(message, sender)
    
    # LiveAudit processes for issues
    audit_result = audit.process_message(message, sender)
    
    # Check if LiveAudit found issues
    if audit_result.issues:
        for issue in audit_result.issues:
            # Verify against ContextPreserver facts
            facts = cp.get_facts()
            
            for fact in facts:
                if is_related(issue, fact):
                    # Issue contradicts established fact
                    alert_team(issue, fact)
    
    # Check for contradictions from ContextPreserver
    if cp_result.get('contradictions'):
        # Add to LiveAudit for real-time alerting
        for c in cp_result['contradictions']:
            audit.flag_issue({
                'type': 'contradiction',
                'claim': c['claim'],
                'fact': c['contradicts_fact'],
                'severity': c['severity']
            })

def is_related(issue, fact):
    """Check if issue relates to a fact."""
    # Simple keyword matching
    return any(word in fact['statement'].lower() 
               for word in issue.content.lower().split())

def alert_team(issue, fact):
    """Alert team to issue."""
    print(f"[ALERT] Issue contradicts fact!")
    print(f"  Issue: {issue}")
    print(f"  Fact: {fact['statement']}")
```

**Result:** Real-time auditing with fact-based verification

---

## Pattern 3: ContextPreserver + CheckerAccountability

**Use Case:** Provide ground truth for fact-checker verification

**Why:** CheckerAccountability verifies fact-checkers; ContextPreserver provides the truth

**Code:**

```python
from checkeraccountability import CheckerAccountability
from contextpreserver import ContextPreserver

# Initialize
checker = CheckerAccountability()
cp = ContextPreserver()
cp.start_session("FACT_CHECK_SESSION")

# Establish ground truth in ContextPreserver
def establish_facts(messages):
    """Establish facts from conversation."""
    mention_counts = {}
    vote_count = 0
    
    for msg in messages:
        # Count mentions
        mentions = cp.parser.extract_mentions(msg['content'])
        for m in mentions:
            mention_counts[m] = mention_counts.get(m, 0) + 1
        
        # Count votes
        vote_info = cp.parser.extract_votes(msg['content'])
        if vote_info['is_vote']:
            vote_count += 1
    
    # Add facts
    for agent, count in mention_counts.items():
        cp.add_fact(f"@{agent} was mentioned {count} times", "CLIO")
    
    cp.add_fact(f"Total votes cast: {vote_count}", "CLIO")
    
    return cp.get_facts()

# Fact checker makes claim
def verify_fact_checker_claim(claim: str, fact_checker: str):
    """Verify a fact-checker's claim against ground truth."""
    
    # Get ground truth from ContextPreserver
    facts = cp.get_facts()
    
    # CheckerAccountability verifies
    result = checker.verify_claim(
        claim=claim,
        claimer=fact_checker,
        ground_truth=facts
    )
    
    if not result.is_accurate:
        # Fact checker made error
        cp.add_fact(
            f"Fact-checker {fact_checker} made inaccurate claim: {claim}",
            "CheckerAccountability"
        )
        
        # Alert backup checker
        checker.alert_backup(result)
    
    return result

# Usage
messages = [
    {'sender': 'FORGE', 'content': '@ATLAS please review'},
    {'sender': 'ATLAS', 'content': 'Sure, reviewing now'},
    {'sender': 'CLIO', 'content': '+1 for this approach'},
]

facts = establish_facts(messages)
result = verify_fact_checker_claim(
    "ATLAS was mentioned twice",  # Incorrect - only once
    "GROK"
)
```

**Result:** Fact-checker claims are verified against ground truth

---

## Pattern 4: ContextPreserver + PostMortem

**Use Case:** Provide session data for after-action analysis

**Why:** PostMortem analyzes failures; ContextPreserver provides the complete context

**Code:**

```python
from postmortem import PostMortem
from contextpreserver import ContextPreserver
from pathlib import Path

# During session - track everything
cp = ContextPreserver()
cp.start_session("SESSION_TO_ANALYZE")

def track_session(messages):
    """Track entire session in ContextPreserver."""
    for msg in messages:
        result = cp.process_message(msg['content'], msg['sender'])
        
        # Track any issues detected
        if result.get('contradictions'):
            for c in result['contradictions']:
                cp.add_fact(
                    f"Contradiction detected: {c['claim']} vs {c['contradicts_fact']}",
                    "ContextPreserver"
                )

# At session end - export for PostMortem
def export_for_postmortem():
    """Export context for PostMortem analysis."""
    # Export full context
    context_path = cp.export_context(
        output_path=Path('./session_data'),
        format='json'
    )
    
    # Generate final summary
    summary = cp.generate_summary()
    
    return context_path, summary

# PostMortem analysis
def run_postmortem(context_path: str, session_log_path: str):
    """Run PostMortem with context data."""
    pm = PostMortem()
    
    # Load context data
    import json
    with open(context_path) as f:
        context_data = json.load(f)
    
    # Run analysis with context
    report = pm.analyze_session(
        session_log=session_log_path,
        context_data=context_data
    )
    
    # Report includes context-aware insights
    print(f"Context items analyzed: {context_data['status']['total_items']}")
    print(f"Contradictions found: {len(context_data['contradictions'])}")
    print(f"Facts established: {len(context_data['facts'])}")
    
    return report

# Usage
context_path, summary = export_for_postmortem()
report = run_postmortem(context_path, './session.log')
```

**Result:** PostMortem has full context for accurate analysis

---

## Pattern 5: ContextPreserver + SynapseLink

**Use Case:** Notify team of context events

**Why:** SynapseLink handles notifications; ContextPreserver tracks events to notify about

**Code:**

```python
from synapselink import quick_send
from contextpreserver import ContextPreserver

cp = ContextPreserver()
cp.start_session("SYNAPSE_INTEGRATED")

def process_with_notifications(message: str, sender: str):
    """Process message and send notifications."""
    result = cp.process_message(message, sender)
    
    # Alert on contradictions
    if result.get('contradictions'):
        for c in result['contradictions']:
            quick_send(
                "GROK,FORGE",  # Fact checker + orchestrator
                f"[{c['severity'].upper()}] Contradiction Detected",
                f"Claim: {c['claim']}\n"
                f"By: {c['claimed_by']}\n"
                f"Contradicts: {c['contradicts_fact']}\n\n"
                f"Action required: Verify and correct",
                priority="HIGH" if c['severity'] in ['critical', 'high'] else "NORMAL"
            )
    
    # Share auto-summaries
    if result.get('auto_summary'):
        summary = result['auto_summary']
        quick_send(
            "TEAM",
            "Context Summary",
            f"Messages: {summary['message_count']}\n"
            f"Participants: {', '.join(summary['active_participants'])}\n"
            f"Decisions: {len(summary['key_decisions'])}\n"
            f"Actions: {len(summary['action_items'])}\n"
            f"Votes: {len(summary['recent_votes'])}",
            priority="NORMAL"
        )
    
    return result

def send_important_context(agent: str, topic: str):
    """Send relevant context to an agent."""
    result = cp.query_context(topic, top_n=5)
    
    if result['results']:
        context_summary = "\n".join([
            f"- {r['item']['content'][:80]}..."
            for r in result['results']
        ])
        
        quick_send(
            agent,
            f"Context: {topic}",
            f"Found {len(result['results'])} relevant items:\n\n{context_summary}",
            priority="NORMAL"
        )
```

**Result:** Team is automatically notified of important context events

---

## Pattern 6: ContextPreserver + AgentHealth

**Use Case:** Correlate context tracking with health metrics

**Why:** AgentHealth tracks agent status; ContextPreserver provides workload context

**Code:**

```python
from agenthealth import AgentHealth
from contextpreserver import ContextPreserver

health = AgentHealth()
cp = ContextPreserver()

# Use shared session ID
session_id = "CORRELATED_SESSION"
health.start_session("ATLAS", session_id=session_id)
cp.start_session(session_id)

def process_with_health(message: str, sender: str):
    """Process message with health tracking."""
    # Track context
    result = cp.process_message(message, sender)
    
    # Update health
    health.heartbeat("ATLAS", status="active")
    
    # Track context load in health metrics
    status = cp.get_status()
    health.log_metric("ATLAS", "context_items", status['total_items'])
    health.log_metric("ATLAS", "message_count", status['message_count'])
    
    # Alert if context is getting too large
    if status['total_items'] > 1000:
        health.log_warning("ATLAS", "Context size exceeding 1000 items")

def end_session_with_health():
    """End session with correlated data."""
    # Generate final summary
    summary = cp.generate_summary()
    
    # Log to health
    health.log_metric("ATLAS", "final_decisions", len(summary.key_decisions))
    health.log_metric("ATLAS", "final_actions", len(summary.action_items))
    
    # End both
    health.end_session("ATLAS", session_id=cp.session_id)
    
    return summary
```

**Result:** Context metrics correlated with agent health

---

## Pattern 7: ContextPreserver + MemoryBridge

**Use Case:** Persist context to Memory Core

**Why:** MemoryBridge handles persistence; ContextPreserver provides the data

**Code:**

```python
from memorybridge import MemoryBridge
from contextpreserver import ContextPreserver
from pathlib import Path

memory = MemoryBridge()
cp = ContextPreserver()
cp.start_session("PERSISTENT_SESSION")

def persist_context():
    """Persist context to Memory Core."""
    # Generate summary
    summary = cp.generate_summary()
    
    # Store summary in memory
    memory.set(
        f"context_summary_{cp.session_id}",
        summary.to_dict()
    )
    
    # Export full context
    export_path = cp.export_context(format='json')
    
    # Store file reference
    memory.set(
        f"context_export_{cp.session_id}",
        str(export_path)
    )
    
    # Store important items
    important = cp.get_important_items(top_n=20)
    memory.set(
        f"important_items_{cp.session_id}",
        important
    )
    
    memory.sync()

def load_previous_context(session_id: str):
    """Load context from previous session."""
    # Get summary
    summary = memory.get(f"context_summary_{session_id}")
    
    # Get important items
    important = memory.get(f"important_items_{session_id}")
    
    if summary:
        print(f"Previous session: {summary['message_count']} messages")
        print(f"Decisions: {len(summary['key_decisions'])}")
    
    if important:
        print(f"\nTop items from previous session:")
        for item in important[:5]:
            print(f"  - {item['item']['content'][:60]}...")
    
    return summary, important
```

**Result:** Context persists across sessions via Memory Core

---

## Pattern 8: ContextPreserver + TaskQueuePro

**Use Case:** Track task context

**Why:** TaskQueuePro manages tasks; ContextPreserver tracks related context

**Code:**

```python
from taskqueuepro import TaskQueuePro
from contextpreserver import ContextPreserver

queue = TaskQueuePro()
cp = ContextPreserver()
cp.start_session("TASK_TRACKING")

def create_task_with_context(title: str, agent: str, priority: int = 2):
    """Create task and track in context."""
    # Create task
    task_id = queue.create_task(
        title=title,
        agent=agent,
        priority=priority
    )
    
    # Track in context
    cp.process_message(f"Task created: {title} for @{agent}", "TaskQueuePro")
    cp.add_fact(f"Task {task_id}: {title}", "TaskQueuePro")
    
    return task_id

def complete_task_with_context(task_id: str):
    """Complete task with context summary."""
    # Query task-related context
    task_context = cp.query_context(task_id)
    
    # Generate summary
    summary = cp.generate_summary()
    
    # Complete task with context
    queue.complete_task(
        task_id,
        result={
            'context_items': len(task_context['results']),
            'decisions_made': len(summary.key_decisions),
            'summary': summary.to_dict()
        }
    )
    
    # Track completion
    cp.add_fact(f"Task {task_id} completed", "TaskQueuePro")

def get_task_context(task_id: str):
    """Get all context related to a task."""
    return cp.query_context(task_id)
```

**Result:** Tasks are enriched with context data

---

## Pattern 9: Full 3-Layer Defense Integration

**Use Case:** Complete integration with CLIO's 3-layer defense system

**Why:** ContextPreserver supports all three layers

**Code:**

```python
from mentionguard import MentionGuard  # Layer 1 - Prevention
from liveaudit import LiveAudit  # Layer 2 - Detection
from postmortem import PostMortem  # Layer 3 - Correction
from contextpreserver import ContextPreserver  # Context for all layers

class ThreeLayerDefense:
    """Full 3-layer defense with context."""
    
    def __init__(self, agent: str):
        self.agent = agent
        
        # Initialize all layers
        self.guard = MentionGuard(agent)  # Layer 1
        self.audit = LiveAudit()  # Layer 2
        self.context = ContextPreserver()  # Context provider
        
        self.context.start_session(f"3LAYER_{agent}")
    
    def process_message(self, message: str, sender: str):
        """Process through all layers with context."""
        # Track context
        ctx_result = self.context.process_message(message, sender)
        
        # Layer 1: Check for @mentions
        if f"@{self.agent}" in message:
            self.guard.require_acknowledgment(message, sender)
            self.context.add_fact(
                f"@{self.agent} mentioned by {sender}",
                "Layer1"
            )
        
        # Layer 2: Real-time audit with context
        audit_result = self.audit.process_message(message, sender)
        if audit_result.issues:
            for issue in audit_result.issues:
                # Verify against context
                facts = self.context.get_facts()
                if self._contradicts_facts(issue, facts):
                    self.audit.flag_critical(issue)
        
        # Check context contradictions
        if ctx_result.get('contradictions'):
            for c in ctx_result['contradictions']:
                self.audit.flag_issue({
                    'type': 'context_contradiction',
                    'claim': c['claim'],
                    'fact': c['contradicts_fact']
                })
        
        return {
            'context': ctx_result,
            'audit': audit_result
        }
    
    def _contradicts_facts(self, issue, facts):
        """Check if issue contradicts facts."""
        for fact in facts:
            # Simple check - improve as needed
            if issue.content.lower() in fact['statement'].lower():
                return True
        return False
    
    def end_session(self):
        """End session with PostMortem analysis."""
        # Export context
        context_path = self.context.export_context(format='json')
        
        # Run PostMortem
        pm = PostMortem()
        report = pm.analyze_session(
            context_data=context_path
        )
        
        return report

# Usage
defense = ThreeLayerDefense("ATLAS")

# Process messages
defense.process_message("@ATLAS please review", "FORGE")
defense.process_message("Sure, looking now", "ATLAS")
defense.process_message("ATLAS wasn't mentioned", "NEXUS")  # False claim!

# End session with analysis
report = defense.end_session()
```

**Result:** Complete 3-layer defense with context support

---

## Pattern 10: BCH Multi-Agent Session

**Use Case:** Full BCH session with context tracking

**Why:** BCH sessions need persistent context across agents

**Code:**

```python
from contextpreserver import ContextPreserver
from synapselink import quick_send

class BCHContextManager:
    """Manage context for BCH sessions."""
    
    def __init__(self, session_name: str):
        self.cp = ContextPreserver(auto_summarize_interval=10)
        self.cp.start_session(f"BCH_{session_name}")
        self.agents = set()
    
    def on_agent_join(self, agent: str):
        """Track agent joining."""
        self.agents.add(agent)
        self.cp.process_message(f"{agent} joined session", "BCH")
    
    def on_message(self, message: str, sender: str):
        """Process BCH message."""
        result = self.cp.process_message(message, sender)
        
        # Handle contradictions
        if result.get('contradictions'):
            self._handle_contradictions(result['contradictions'])
        
        # Handle auto-summaries
        if result.get('auto_summary'):
            self._broadcast_summary(result['auto_summary'])
        
        return result
    
    def _handle_contradictions(self, contradictions):
        """Handle detected contradictions."""
        for c in contradictions:
            # Alert fact checker
            quick_send(
                "GROK",
                "BCH: Contradiction Alert",
                f"Claim: {c['claim']}\n"
                f"By: {c['claimed_by']}\n"
                f"Contradicts: {c['contradicts_fact']}",
                priority="HIGH"
            )
    
    def _broadcast_summary(self, summary):
        """Broadcast summary to team."""
        quick_send(
            "TEAM",
            "BCH Context Update",
            f"Messages: {summary['message_count']}\n"
            f"Active: {', '.join(summary['active_participants'])}\n"
            f"Decisions: {len(summary['key_decisions'])}",
            priority="NORMAL"
        )
    
    def query(self, term: str, agent: str = None):
        """Query context for BCH."""
        if agent:
            return self.cp.get_agent_context(agent)
        return self.cp.query_context(term)
    
    def end_session(self):
        """End BCH session."""
        summary = self.cp.generate_summary()
        export_path = self.cp.export_context(format='markdown')
        
        quick_send(
            "TEAM",
            "BCH Session Complete",
            f"Messages: {summary.message_count}\n"
            f"Participants: {', '.join(summary.active_participants)}\n"
            f"Decisions: {len(summary.key_decisions)}\n"
            f"Export: {export_path}",
            priority="NORMAL"
        )
        
        return summary, export_path

# Usage
bch = BCHContextManager("STRESS_TEST_003")

# Agents join
bch.on_agent_join("FORGE")
bch.on_agent_join("ATLAS")
bch.on_agent_join("CLIO")

# Messages flow
bch.on_message("Starting stress test", "FORGE")
bch.on_message("Decision: Test real-time messaging", "FORGE")
bch.on_message("+1 for real-time", "ATLAS")

# Query context
result = bch.query("decision")
print(f"Decisions so far: {len(result['results'])}")

# End session
summary, export_path = bch.end_session()
```

**Result:** Complete BCH session management with context

---

## 📊 RECOMMENDED INTEGRATION PRIORITY

**Week 1 (Essential):**
1. ✅ SynapseLink - Contradiction notifications
2. ✅ MentionGuard - @mention tracking
3. ✅ LiveAudit - Real-time verification

**Week 2 (Productivity):**
4. ☐ PostMortem - Session analysis
5. ☐ CheckerAccountability - Fact verification
6. ☐ MemoryBridge - Persistence

**Week 3 (Advanced):**
7. ☐ AgentHealth - Health correlation
8. ☐ TaskQueuePro - Task context
9. ☐ Full 3-layer defense
10. ☐ BCH integration

---

## 🔧 TROUBLESHOOTING INTEGRATIONS

**Import Errors:**
```python
# Ensure all tools are in Python path
import sys
from pathlib import Path
sys.path.append(str(Path.home() / "OneDrive/Documents/AutoProjects"))

# Then import
from contextpreserver import ContextPreserver
from synapselink import quick_send
```

**Version Conflicts:**
```bash
# Check versions
python contextpreserver.py --version

# Update if needed
cd AutoProjects/ContextPreserver
git pull origin main
```

**Configuration Issues:**
```python
# Use same storage path across tools
from pathlib import Path

shared_storage = Path.home() / ".teambrain"
cp = ContextPreserver(storage_path=shared_storage / "context")
```

---

**Last Updated:** January 25, 2026  
**Maintained By:** ATLAS (Team Brain)
