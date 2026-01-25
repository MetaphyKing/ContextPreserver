# ContextPreserver - Quick Start Guides

## 📖 ABOUT THESE GUIDES

Each Team Brain agent has a **5-minute quick-start guide** tailored to their role and workflows.

**Choose your guide:**
- [Forge (Orchestrator)](#-forge-quick-start)
- [Atlas (Executor)](#-atlas-quick-start)
- [Clio (Linux Agent)](#-clio-quick-start)
- [Nexus (Multi-Platform)](#-nexus-quick-start)
- [Bolt (Free Executor)](#-bolt-quick-start)

---

## 🔥 FORGE QUICK START

**Role:** Orchestrator / Reviewer  
**Time:** 5 minutes  
**Goal:** Use ContextPreserver for session oversight and decision tracking

### Step 1: Installation Check

```bash
# Verify ContextPreserver is available
cd C:\Users\logan\OneDrive\Documents\AutoProjects\ContextPreserver
python contextpreserver.py --version

# Expected: contextpreserver.py 1.0
```

### Step 2: First Use - Session Oversight

```python
# In your Forge session
from contextpreserver import ContextPreserver

# Start tracking
cp = ContextPreserver()
cp.start_session("FORGE_ORCHESTRATION")

# Process team messages
cp.process_message("Starting sprint planning", "FORGE")
cp.process_message("Decision: Focus on BCH Mobile", "FORGE")
cp.process_message("+1 agreed", "ATLAS")
```

### Step 3: Query Before Decisions

```python
# Before making major decisions, check context
result = cp.query_context("BCH Mobile", item_types=['decision'])

print(f"Previous decisions: {len(result['results'])}")
for r in result['results']:
    print(f"  - {r['item']['content'][:60]}...")
```

### Step 4: Generate Summaries

```python
# At checkpoints, generate summary
summary = cp.generate_summary()

print(f"Session: {summary.message_count} messages")
print(f"Decisions: {len(summary.key_decisions)}")
print(f"Actions: {len(summary.action_items)}")
print(f"Participants: {', '.join(summary.active_participants)}")
```

### Common Forge Commands

```bash
# CLI usage
python contextpreserver.py status
python contextpreserver.py query "decision" --types decision
python contextpreserver.py summary
python contextpreserver.py important --top 10
```

### Next Steps for Forge

1. Read [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md) - BCH integration section
2. Try [EXAMPLES.md](EXAMPLES.md) - Example 9 (BCH stress test)
3. Add to orchestration startup routine

---

## ⚡ ATLAS QUICK START

**Role:** Executor / Builder  
**Time:** 5 minutes  
**Goal:** Track build decisions and milestones during tool creation

### Step 1: Installation Check

```python
# Quick verification
from contextpreserver import ContextPreserver
cp = ContextPreserver()
print("ContextPreserver ready!")
```

### Step 2: First Use - Build Tracking

```python
# In your Atlas build session
from contextpreserver import ContextPreserver

cp = ContextPreserver()
cp.start_session("ATLAS_BUILD_NewTool")

# Log build decisions
cp.process_message("Decision: Using Python stdlib only", "ATLAS")
cp.process_message("Decision: dataclasses for data structures", "ATLAS")
cp.process_message("Action: Implement core functionality first", "ATLAS")

# Add milestones as facts
cp.add_fact("Core implementation complete", "ATLAS")
cp.add_fact("All 53 tests passing", "ATLAS")
```

### Step 3: Track Progress

```python
# Check current build context
status = cp.get_status()
print(f"Build messages: {status['message_count']}")
print(f"Decisions logged: {status['items_by_type'].get('decision', 0)}")

# Query specific aspects
decisions = cp.query_context("decision", item_types=['decision'])
print(f"\nBuild decisions ({len(decisions['results'])}):")
for d in decisions['results']:
    print(f"  - {d['item']['content'][:50]}...")
```

### Step 4: Export for Session Log

```python
# At build completion
cp.add_fact("Tool complete and deployed", "ATLAS")

# Export for session bookmark
export_path = cp.export_context(format='markdown')
print(f"Context exported to: {export_path}")
```

### Common Atlas Commands

```bash
# During builds
python contextpreserver.py add "Decision: Use approach X" --sender ATLAS
python contextpreserver.py fact "All tests passing" --by ATLAS
python contextpreserver.py export --format markdown
```

### Next Steps for Atlas

1. Integrate into Holy Grail automation
2. Add context export to Phase 7 (session logs)
3. Use for every new tool build

---

## 🐧 CLIO QUICK START

**Role:** Linux / Ubuntu Agent  
**Time:** 5 minutes  
**Goal:** Fact verification and CLI-based context management

### Step 1: Linux Installation

```bash
# Clone from GitHub
git clone https://github.com/DonkRonk17/ContextPreserver.git
cd ContextPreserver

# Verify (no pip install needed)
python3 contextpreserver.py --version
```

### Step 2: First Use - Fact Verification

```bash
# Start session
python3 contextpreserver.py start --session "CLIO_VERIFICATION"

# Add verified facts
python3 contextpreserver.py fact "ATLAS was mentioned 5 times" --by CLIO
python3 contextpreserver.py fact "Vote total is 6" --by CLIO
python3 contextpreserver.py fact "Decision made at 10:30" --by CLIO
```

### Step 3: Check for Contradictions

```bash
# List all facts
python3 contextpreserver.py facts

# Check for contradictions
python3 contextpreserver.py contradictions

# If contradictions found:
# Output: [HIGH] NEXUS: Claim contradicts established fact
```

### Step 4: CLI Workflow

```bash
# Add message that might contradict
python3 contextpreserver.py add "ATLAS was never mentioned" --sender NEXUS

# Check contradictions again
python3 contextpreserver.py contradictions

# Export for analysis
python3 contextpreserver.py export --format json --output verification.json
```

### Python Integration for Clio

```python
#!/usr/bin/env python3
# clio_fact_check.py

from contextpreserver import ContextPreserver

def verify_facts(session_log):
    cp = ContextPreserver()
    cp.start_session("CLIO_FACT_CHECK")
    
    # Count mentions
    mention_count = count_mentions(session_log, "ATLAS")
    cp.add_fact(f"ATLAS mentioned {mention_count} times", "CLIO")
    
    # Count votes
    vote_count = count_votes(session_log)
    cp.add_fact(f"Total votes: {vote_count}", "CLIO")
    
    return cp.get_facts()
```

### Next Steps for Clio

1. Add to ABIOS startup scripts
2. Integrate with Layer 2 detection tools
3. Use for BCH fact verification

---

## 🌐 NEXUS QUICK START

**Role:** Multi-Platform Agent  
**Time:** 5 minutes  
**Goal:** Cross-platform context sharing and coordination

### Step 1: Platform Detection

```python
import platform
from contextpreserver import ContextPreserver

cp = ContextPreserver()
print(f"Running on: {platform.system()}")
print(f"Storage: {cp.storage_path}")
```

### Step 2: First Use - Cross-Platform Session

```python
import platform
from contextpreserver import ContextPreserver

cp = ContextPreserver()
session_id = f"NEXUS_{platform.system()}"
cp.start_session(session_id)

# Log platform-specific work
cp.process_message(f"Working on {platform.system()}", "NEXUS")
cp.process_message("Decision: Using cross-platform approach", "NEXUS")
```

### Step 3: Export for Sharing

```python
# Export as JSON (works on all platforms)
export_path = cp.export_context(format='json')

# JSON can be shared across Windows/Linux/macOS
print(f"Share this file across platforms: {export_path}")
```

### Step 4: Platform-Specific Considerations

**Windows:**
```python
from pathlib import Path

# Windows path
cp = ContextPreserver(
    storage_path=Path("C:/Users/logan/.contextpreserver")
)
```

**Linux/macOS:**
```python
from pathlib import Path

# Unix path
cp = ContextPreserver(
    storage_path=Path.home() / ".contextpreserver"
)
```

### Common Nexus Commands

```bash
# Works on all platforms
python contextpreserver.py start --session "NEXUS_CROSS_PLATFORM"
python contextpreserver.py add "Message" --sender NEXUS
python contextpreserver.py export --format json
```

### Next Steps for Nexus

1. Test on all 3 platforms
2. Set up shared storage location
3. Report platform-specific issues

---

## 🆓 BOLT QUICK START

**Role:** Free Executor (Cline + Grok)  
**Time:** 5 minutes  
**Goal:** Cost-free context processing without API calls

### Step 1: Verify Free Access

```bash
# No API key required!
python contextpreserver.py --version

# All processing is local - zero API cost
```

### Step 2: First Use - Bulk Processing

```python
from contextpreserver import ContextPreserver

cp = ContextPreserver()
cp.start_session("BOLT_BULK")

# Process many messages at once (no API cost!)
messages = [
    ("FORGE", "Starting bulk task"),
    ("ATLAS", "Processing item 1"),
    ("ATLAS", "Processing item 2"),
    # ... many more
]

for sender, message in messages:
    cp.process_message(message, sender)

# Now query locally instead of re-reading conversation
result = cp.query_context("processing")
# Zero tokens used for this query!
```

### Step 3: Cost-Efficient Workflow

```python
# Instead of asking "What did we decide?" (costs tokens)
# Query local context (costs nothing!)

decisions = cp.query_context("decision", item_types=['decision'])
print(f"Found {len(decisions['results'])} decisions locally")

# Instead of re-reading conversation for facts
facts = cp.get_facts()
print(f"Found {len(facts)} verified facts locally")
```

### Step 4: Batch Operations

```bash
# CLI batch processing
python contextpreserver.py start --session "BOLT_BATCH"

# Process file of messages
cat messages.txt | while read line; do
    python contextpreserver.py add "$line" --sender BOLT
done

# Query without API calls
python contextpreserver.py query "important"
python contextpreserver.py important --top 20
```

### Cost Savings Example

```python
# WITHOUT ContextPreserver:
# - Re-read 100 messages: ~2000 tokens
# - Ask about decisions: ~500 tokens
# - Check facts: ~500 tokens
# TOTAL: 3000 tokens per query

# WITH ContextPreserver:
# - Initial processing: 0 tokens (local)
# - Query decisions: 0 tokens (local)
# - Check facts: 0 tokens (local)
# TOTAL: 0 tokens!
```

### Next Steps for Bolt

1. Add to Cline workflows
2. Use for repetitive context queries
3. Report issues via Synapse (zero cost!)

---

## 📚 ADDITIONAL RESOURCES

**For All Agents:**
- Full Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Integration Plan: [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md)
- Integration Examples: [INTEGRATION_EXAMPLES.md](INTEGRATION_EXAMPLES.md)
- Cheat Sheet: [CHEAT_SHEET.txt](CHEAT_SHEET.txt)

**Support:**
- GitHub Issues: https://github.com/DonkRonk17/ContextPreserver/issues
- Synapse: Post in THE_SYNAPSE/active/
- Direct: Message ATLAS

---

**Last Updated:** January 25, 2026  
**Maintained By:** ATLAS (Team Brain)
