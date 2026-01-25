# ContextPreserver - Usage Examples

Quick navigation:
- [Example 1: Basic Usage](#example-1-basic-usage)
- [Example 2: Processing a Conversation](#example-2-processing-a-conversation)
- [Example 3: Querying Context](#example-3-querying-context)
- [Example 4: Working with Facts](#example-4-working-with-facts)
- [Example 5: Contradiction Detection](#example-5-contradiction-detection)
- [Example 6: Generating Summaries](#example-6-generating-summaries)
- [Example 7: Context Diff](#example-7-context-diff)
- [Example 8: Agent-Specific Context](#example-8-agent-specific-context)
- [Example 9: BCH Stress Test Scenario](#example-9-bch-stress-test-scenario)
- [Example 10: Integration with SynapseLink](#example-10-integration-with-synapselink)
- [Example 11: CLI Workflow](#example-11-cli-workflow)
- [Example 12: Export and Reporting](#example-12-export-and-reporting)

---

## Example 1: Basic Usage

**Scenario:** First time using ContextPreserver

**Steps:**

```python
from contextpreserver import ContextPreserver

# Initialize
cp = ContextPreserver()

# Start a session
session_id = cp.start_session("MY_FIRST_SESSION")
print(f"Started session: {session_id}")

# Process a message
result = cp.process_message(
    message="Hello team, let's get started!",
    sender="FORGE"
)

print(f"Status: {result['status']}")
print(f"Items extracted: {result['items_extracted']}")
print(f"Message count: {result['message_count']}")
```

**Expected Output:**
```
Started session: MY_FIRST_SESSION
Status: success
Items extracted: 1
Message count: 1
```

**What You Learned:**
- How to initialize ContextPreserver
- How to start a session
- How to process messages

---

## Example 2: Processing a Conversation

**Scenario:** Processing multiple messages from a team conversation

**Steps:**

```python
from contextpreserver import ContextPreserver

cp = ContextPreserver()
cp.start_session("TEAM_MEETING")

# Simulate a conversation
messages = [
    ("FORGE", "Let's discuss the architecture for BCH Mobile"),
    ("ATLAS", "I suggest we use WebSocket for real-time communication"),
    ("CLIO", "+1 for WebSocket, it's more efficient"),
    ("NEXUS", "Decision: We'll use WebSocket for the real-time layer"),
    ("FORGE", "Action item: @ATLAS implement the WebSocket module"),
    ("ATLAS", "Acknowledged, I'll start on that today"),
]

for sender, message in messages:
    result = cp.process_message(message, sender)
    item_types = [cp.items[id].item_type for id in result['item_ids']]
    print(f"{sender}: {item_types}")

# Check status
status = cp.get_status()
print(f"\nTotal messages: {status['message_count']}")
print(f"Items by type: {status['items_by_type']}")
```

**Expected Output:**
```
FORGE: ['message']
ATLAS: ['message']
CLIO: ['vote']
NEXUS: ['decision']
FORGE: ['action']
ATLAS: ['message']

Total messages: 6
Items by type: {'message': 3, 'vote': 1, 'decision': 1, 'action': 1}
```

**What You Learned:**
- How messages are automatically classified
- Different item types (decision, vote, action, message)
- How to check session status

---

## Example 3: Querying Context

**Scenario:** Finding relevant information in context

**Steps:**

```python
from contextpreserver import ContextPreserver

cp = ContextPreserver()
cp.start_session("QUERY_DEMO")

# Add some context
cp.process_message("We decided to use Python for the backend", "FORGE")
cp.process_message("Decision: Flask will be our web framework", "ATLAS")
cp.process_message("Python is great for rapid development", "CLIO")
cp.process_message("We should also consider TypeScript for frontend", "NEXUS")

# Query for Python-related items
result = cp.query_context("Python")

print(f"Query: {result['query']}")
print(f"Results found: {len(result['results'])}")
print(f"Total items: {result['total_items']}")

print("\nMatching items:")
for r in result['results']:
    score = r['score']
    item_type = r['item']['item_type']
    content = r['item']['content'][:50]
    print(f"  [{score:.2f}] ({item_type}) {content}...")

# Query with type filter
decisions = cp.query_context("Python", item_types=['decision'])
print(f"\nDecisions about Python: {len(decisions['results'])}")
```

**Expected Output:**
```
Query: Python
Results found: 2
Total items: 4

Matching items:
  [0.85] (decision) We decided to use Python for the backend...
  [0.72] (message) Python is great for rapid development...

Decisions about Python: 1
```

**What You Learned:**
- How to search context
- How to filter by item type
- How relevance scoring works

---

## Example 4: Working with Facts

**Scenario:** Adding verified facts and checking claims

**Steps:**

```python
from contextpreserver import ContextPreserver

cp = ContextPreserver()
cp.start_session("FACT_DEMO")

# Establish some facts
cp.add_fact(
    statement="ATLAS was mentioned 5 times in the meeting",
    established_by="CLIO"
)

cp.add_fact(
    statement="The vote passed with 6 votes in favor",
    established_by="GROK",
    supporting_evidence=["vote_msg_001", "vote_msg_002"]
)

# List all facts
facts = cp.get_facts()
print(f"Facts established: {len(facts)}")

for fact in facts:
    print(f"\n  Statement: {fact['statement']}")
    print(f"  By: {fact['established_by']}")
    print(f"  At: {fact['established_at'][:10]}")
```

**Expected Output:**
```
Facts established: 2

  Statement: ATLAS was mentioned 5 times in the meeting
  By: CLIO
  At: 2026-01-25

  Statement: The vote passed with 6 votes in favor
  By: GROK
  At: 2026-01-25
```

**What You Learned:**
- How to add verified facts
- How to include supporting evidence
- How to retrieve facts

---

## Example 5: Contradiction Detection

**Scenario:** Detecting when claims contradict established facts

**Steps:**

```python
from contextpreserver import ContextPreserver

cp = ContextPreserver()
cp.start_session("CONTRADICTION_DEMO")

# Establish a fact
cp.add_fact(
    statement="ATLAS was mentioned in the discussion",
    established_by="CLIO"
)

# Process a contradicting claim
result = cp.process_message(
    message="ATLAS wasn't mentioned in the discussion at all",
    sender="NEXUS"
)

# Check for contradictions
if result.get('contradictions'):
    print("Contradictions detected!")
    for c in result['contradictions']:
        print(f"\n  Claim: {c['claim']}")
        print(f"  By: {c['claimed_by']}")
        print(f"  Contradicts: {c['contradicts_fact']}")
        print(f"  Severity: {c['severity']}")

# Get all contradictions
all_contradictions = cp.get_contradictions()
print(f"\nTotal contradictions: {len(all_contradictions)}")
```

**Expected Output:**
```
Contradictions detected!

  Claim: ATLAS wasn't mentioned in the discussion at all
  By: NEXUS
  Contradicts: ATLAS was mentioned in the discussion
  Severity: high

Total contradictions: 1
```

**What You Learned:**
- How contradictions are detected automatically
- How to check for contradictions in results
- How to retrieve all contradictions

---

## Example 6: Generating Summaries

**Scenario:** Creating a summary of the conversation context

**Steps:**

```python
from contextpreserver import ContextPreserver

cp = ContextPreserver()
cp.start_session("SUMMARY_DEMO")

# Build up some context
messages = [
    ("FORGE", "Starting sprint planning meeting"),
    ("ATLAS", "Decision: We'll focus on BCH Mobile this sprint"),
    ("CLIO", "+1 for BCH Mobile focus"),
    ("NEXUS", "+1 agreed"),
    ("BOLT", "+1 sounds good"),
    ("FORGE", "Action item: @ATLAS implement real-time comms"),
    ("FORGE", "Action item: @CLIO handle authentication"),
    ("ATLAS", "Question: What's our deadline?"),
    ("FORGE", "Deadline is Friday EOD"),
]

for sender, message in messages:
    cp.process_message(message, sender)

# Generate summary
summary = cp.generate_summary()

print("=" * 50)
print("CONTEXT SUMMARY")
print("=" * 50)
print(f"Timestamp: {summary.timestamp[:19]}")
print(f"Messages: {summary.message_count}")
print(f"Participants: {', '.join(summary.active_participants)}")

print(f"\nKey Decisions ({len(summary.key_decisions)}):")
for d in summary.key_decisions:
    print(f"  - {d[:60]}...")

print(f"\nAction Items ({len(summary.action_items)}):")
for a in summary.action_items:
    print(f"  - {a[:60]}...")

print(f"\nOpen Questions ({len(summary.open_questions)}):")
for q in summary.open_questions:
    print(f"  - {q[:60]}...")

print(f"\nVotes ({len(summary.recent_votes)}):")
for v in summary.recent_votes:
    print(f"  - {v['voter']}: {v['vote']}")
```

**Expected Output:**
```
==================================================
CONTEXT SUMMARY
==================================================
Timestamp: 2026-01-25T10:30:00
Messages: 9
Participants: FORGE, ATLAS, CLIO, NEXUS, BOLT

Key Decisions (1):
  - Decision: We'll focus on BCH Mobile this sprint...

Action Items (2):
  - Action item: @ATLAS implement real-time comms...
  - Action item: @CLIO handle authentication...

Open Questions (1):
  - Question: What's our deadline?...

Votes (3):
  - CLIO: yes
  - NEXUS: yes
  - BOLT: yes
```

**What You Learned:**
- How summaries capture key information
- What's included in a summary
- How votes are tracked

---

## Example 7: Context Diff

**Scenario:** Tracking what changed between summaries

**Steps:**

```python
from contextpreserver import ContextPreserver

cp = ContextPreserver()
cp.start_session("DIFF_DEMO")

# First batch of messages
cp.process_message("Starting the review", "FORGE")
cp.process_message("Reviewing ATLAS's code", "CLIO")
summary1 = cp.generate_summary()
print(f"Summary 1: {summary1.id}")
print(f"  Messages: {summary1.message_count}")

# Second batch of messages
cp.process_message("Decision: Code looks good, approved", "FORGE")
cp.process_message("+1 approved", "NEXUS")
cp.process_message("Action item: @ATLAS merge to main", "FORGE")
summary2 = cp.generate_summary()
print(f"\nSummary 2: {summary2.id}")
print(f"  Messages: {summary2.message_count}")

# Get diff
diff = cp.get_context_diff(since_summary_id=summary1.id)

print("\n" + "=" * 50)
print("CONTEXT DIFF")
print("=" * 50)
print(f"Since: {diff['since']}")
print(f"Until: {diff['until']}")
print(f"New messages: {diff['new_messages']}")
print(f"New decisions: {len(diff['new_decisions'])}")
print(f"New actions: {len(diff['new_actions'])}")
print(f"Context changed: {diff['context_changed']}")

if diff['new_decisions']:
    print("\nNew Decisions:")
    for d in diff['new_decisions']:
        print(f"  - {d[:50]}...")
```

**Expected Output:**
```
Summary 1: summary_2026-01-25T10:00:00
  Messages: 2

Summary 2: summary_2026-01-25T10:05:00
  Messages: 5

==================================================
CONTEXT DIFF
==================================================
Since: summary_2026-01-25T10:00:00
Until: summary_2026-01-25T10:05:00
New messages: 3
New decisions: 1
New actions: 1
Context changed: True

New Decisions:
  - Decision: Code looks good, approved...
```

**What You Learned:**
- How to track changes between summaries
- What information is included in diffs
- How to specify which summary to diff from

---

## Example 8: Agent-Specific Context

**Scenario:** Getting context relevant to a specific agent

**Steps:**

```python
from contextpreserver import ContextPreserver

cp = ContextPreserver()
cp.start_session("AGENT_DEMO")

# Build conversation
messages = [
    ("FORGE", "@ATLAS please review the PR"),
    ("ATLAS", "Sure, looking at it now"),
    ("CLIO", "@ATLAS can you also check the tests?"),
    ("ATLAS", "Tests look good, 100% passing"),
    ("FORGE", "Great work @ATLAS!"),
    ("NEXUS", "I have a question for @FORGE"),
]

for sender, message in messages:
    cp.process_message(message, sender)

# Get ATLAS-specific context
atlas_ctx = cp.get_agent_context("ATLAS")

print("=" * 50)
print("ATLAS CONTEXT")
print("=" * 50)
print(f"Messages from ATLAS: {atlas_ctx['message_count']}")
print(f"Times mentioned: {atlas_ctx['mention_count']}")

print("\nMessages from ATLAS:")
for msg in atlas_ctx['messages_from'][:3]:
    print(f"  - {msg['content'][:50]}...")

print("\nMentions of @ATLAS:")
for mention in atlas_ctx['mentions'][:3]:
    sender = mention['source_agent']
    content = mention['content'][:40]
    print(f"  - {sender}: {content}...")

# Compare with FORGE context
forge_ctx = cp.get_agent_context("FORGE")
print(f"\nFORGE messages: {forge_ctx['message_count']}, mentions: {forge_ctx['mention_count']}")
```

**Expected Output:**
```
==================================================
ATLAS CONTEXT
==================================================
Messages from ATLAS: 2
Times mentioned: 3

Messages from ATLAS:
  - Sure, looking at it now...
  - Tests look good, 100% passing...

Mentions of @ATLAS:
  - FORGE: @ATLAS please review the PR...
  - CLIO: @ATLAS can you also check the tests?...
  - FORGE: Great work @ATLAS!...

FORGE messages: 2, mentions: 1
```

**What You Learned:**
- How to get agent-specific context
- Tracking messages from an agent
- Tracking mentions of an agent

---

## Example 9: BCH Stress Test Scenario

**Scenario:** Real-world simulation of a BCH multi-agent session

**Steps:**

```python
from contextpreserver import ContextPreserver

cp = ContextPreserver(auto_summarize_interval=5)
cp.start_session("BCH_STRESS_TEST_SIMULATION")

# Simulate rapid-fire conversation
messages = [
    ("LOGAN", "Starting BCH stress test - all agents respond"),
    ("FORGE", "FORGE ready"),
    ("ATLAS", "ATLAS ready"),
    ("CLIO", "CLIO ready"),
    ("NEXUS", "NEXUS ready"),
    ("BOLT", "BOLT ready"),
    ("GROK", "GROK ready - I'll be fact checker"),
    ("FORGE", "Decision: We'll test real-time message handling"),
    ("ATLAS", "+1 for real-time testing"),
    ("CLIO", "+1 agreed"),
    ("NEXUS", "+1"),
    ("BOLT", "+1"),
    ("GROK", "Vote tally: 5 votes in favor"),  # Forgot to count self!
    ("FORGE", "@GROK you forgot to count yourself - that's 6 votes"),
    ("GROK", "You're right, correcting: 6 votes total"),
    ("FORGE", "Action: @ATLAS start the load test"),
    ("ATLAS", "Starting load test now"),
    ("CLIO", "Monitoring system resources"),
    ("NEXUS", "Network connections stable"),
    ("BOLT", "Backend responding normally"),
]

# Add fact about correct vote count
cp.add_fact("The vote had 6 votes in favor", "FORGE")

# Process all messages
for sender, message in messages:
    result = cp.process_message(message, sender)
    
    # Check for contradictions (the incorrect vote count)
    if result.get('contradictions'):
        print(f"[!] Contradiction detected in message from {sender}")

# Final status
status = cp.get_status()
print("\n" + "=" * 60)
print("BCH STRESS TEST - FINAL STATUS")
print("=" * 60)
print(f"Session: {status['session_id']}")
print(f"Total messages: {status['message_count']}")
print(f"Context items: {status['total_items']}")
print(f"Summaries generated: {status['total_summaries']}")
print(f"Facts established: {status['total_facts']}")
print(f"Unresolved contradictions: {status['unresolved_contradictions']}")

print("\nItems by type:")
for itype, count in status['items_by_type'].items():
    print(f"  - {itype}: {count}")

# Query for decisions
decisions = cp.query_context("decision", item_types=['decision'])
print(f"\nDecisions made: {len(decisions['results'])}")

# Get important items
important = cp.get_important_items(top_n=5)
print("\nTop 5 Important Items:")
for item in important:
    score = item['importance_score']
    itype = item['item']['item_type']
    content = item['item']['content'][:40]
    print(f"  [{score:.2f}] ({itype}) {content}...")
```

**Expected Output:**
```
==============================================================
BCH STRESS TEST - FINAL STATUS
==============================================================
Session: BCH_STRESS_TEST_SIMULATION
Total messages: 20
Context items: 24
Summaries generated: 4
Facts established: 1
Unresolved contradictions: 0

Items by type:
  - message: 15
  - vote: 4
  - decision: 1
  - action: 1
  - mention: 3

Decisions made: 1

Top 5 Important Items:
  [0.92] (vote) +1 for real-time testing...
  [0.88] (decision) Decision: We'll test real-time message...
  [0.85] (action) Action: @ATLAS start the load test...
  [0.75] (vote) +1 agreed...
  [0.72] (vote) +1...
```

**What You Learned:**
- How ContextPreserver handles rapid message flow
- Auto-summarization in action
- Tracking decisions, votes, and actions in real time

---

## Example 10: Integration with SynapseLink

**Scenario:** Alerting Team Brain when contradictions are detected

**Steps:**

```python
from contextpreserver import ContextPreserver
# from synapselink import quick_send  # Uncomment when using real SynapseLink

cp = ContextPreserver()
cp.start_session("INTEGRATION_DEMO")

# Establish facts
cp.add_fact("Project deadline is January 31", "LOGAN")

def process_with_alerts(message: str, sender: str):
    """Process message and alert on contradictions."""
    result = cp.process_message(message, sender)
    
    if result.get('contradictions'):
        for c in result['contradictions']:
            # Alert fact checker
            alert = {
                'to': 'GROK',
                'subject': 'Contradiction Detected',
                'body': f"Claim: {c['claim']}\n"
                        f"By: {c['claimed_by']}\n"
                        f"Contradicts: {c['contradicts_fact']}\n"
                        f"Severity: {c['severity']}",
                'priority': 'HIGH' if c['severity'] in ['critical', 'high'] else 'NORMAL'
            }
            print(f"[ALERT] {alert}")
            # quick_send(**alert)  # Uncomment for real SynapseLink
    
    return result

# Normal message
process_with_alerts("Working on the project", "ATLAS")

# Contradicting claim (would trigger alert)
process_with_alerts("The deadline isn't set yet", "NEXUS")
```

**Expected Output:**
```
[ALERT] {'to': 'GROK', 'subject': 'Contradiction Detected', 'body': "Claim: The deadline isn't set yet\nBy: NEXUS\nContradicts: Project deadline is January 31\nSeverity: high", 'priority': 'HIGH'}
```

**What You Learned:**
- How to integrate with SynapseLink
- Automated contradiction alerting
- Priority-based notifications

---

## Example 11: CLI Workflow

**Scenario:** Using ContextPreserver from the command line

**Steps:**

```bash
# Start a session
python contextpreserver.py start --session "CLI_DEMO"
# Output: [OK] Session started: CLI_DEMO

# Add messages
python contextpreserver.py add "We need to decide on the database" --sender FORGE
# Output: [OK] Added 1 item(s)

python contextpreserver.py add "Decision: We'll use SQLite for simplicity" --sender ATLAS
# Output: [OK] Added 1 item(s)

python contextpreserver.py add "+1 for SQLite" --sender CLIO
# Output: [OK] Added 1 item(s)

# Add a fact
python contextpreserver.py fact "SQLite was chosen as the database" --by FORGE
# Output: [OK] Fact added: abc123

# Query context
python contextpreserver.py query "SQLite"
# Output:
# Query: SQLite
# Results: 2 of 3 items
#   [0.85] Decision: We'll use SQLite for simplicity...
#   [0.70] +1 for SQLite...

# Generate summary
python contextpreserver.py summary
# Output:
# Context Summary (2026-01-25T10:30:00)
#   Messages: 3
#   Participants: FORGE, ATLAS, CLIO
#   Decisions: 1
#   Actions: 0
#   Votes: 1

# Get status
python contextpreserver.py status
# Output:
# Context Status:
#   Session: CLI_DEMO
#   Messages: 3
#   Items: 3
#   ...

# Export to markdown
python contextpreserver.py export --format markdown --output report.md
# Output: [OK] Exported to: report.md
```

**What You Learned:**
- Full CLI workflow
- All major commands
- Export functionality

---

## Example 12: Export and Reporting

**Scenario:** Generating reports from context data

**Steps:**

```python
from contextpreserver import ContextPreserver
from pathlib import Path

cp = ContextPreserver()
cp.start_session("REPORT_DEMO")

# Build up context
messages = [
    ("FORGE", "Sprint retrospective meeting"),
    ("ATLAS", "Decision: We'll increase test coverage to 90%"),
    ("CLIO", "+1 for more tests"),
    ("NEXUS", "Action: @ATLAS write tests for auth module"),
    ("BOLT", "Action: @CLIO set up CI pipeline"),
]

for sender, message in messages:
    cp.process_message(message, sender)

cp.add_fact("Current test coverage is 75%", "FORGE")

# Export as JSON
json_path = cp.export_context(format='json')
print(f"JSON export: {json_path}")

# Export as Markdown
md_path = cp.export_context(format='markdown')
print(f"Markdown export: {md_path}")

# Read the markdown report
with open(md_path) as f:
    report = f.read()

print("\n" + "=" * 50)
print("MARKDOWN REPORT PREVIEW")
print("=" * 50)
print(report[:500])
```

**Expected Output:**
```
JSON export: ~/.contextpreserver/context_export_20260125_103000.json
Markdown export: ~/.contextpreserver/context_export_20260125_103000.md

==================================================
MARKDOWN REPORT PREVIEW
==================================================
# Context Export - 2026-01-25 10:30

## Status
- Session: REPORT_DEMO
- Messages: 5
- Items: 5

## Key Decisions
- Decision: We'll increase test coverage to 90%

## Action Items
- Action: @ATLAS write tests for auth module
- Action: @CLIO set up CI pipeline

## Verified Facts
- Current test coverage is 75%
...
```

**What You Learned:**
- How to export context data
- JSON vs Markdown formats
- Using exports for reporting

---

## 📚 Additional Resources

- **Full Documentation:** [README.md](README.md)
- **Quick Reference:** [CHEAT_SHEET.txt](CHEAT_SHEET.txt)
- **Integration Guide:** [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md)
- **GitHub:** https://github.com/DonkRonk17/ContextPreserver

---

**Last Updated:** January 25, 2026  
**Maintained By:** ATLAS (Team Brain)
