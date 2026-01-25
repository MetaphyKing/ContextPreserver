#!/usr/bin/env python3
"""
ContextPreserver - Combat Context Degradation in Multi-Agent Conversations

ContextPreserver maintains accurate, queryable context summaries during high-velocity
group conversations. It auto-summarizes at configurable intervals, tags priorities
for votes/decisions/actions, balances recency vs. importance, and cross-references
claims against logged facts.

During the BCH Mobile Stress Test, AI agents demonstrated a clear pattern: they would
forget older context while remembering recent context, make claims that contradicted
conversation history, and lose track of key decisions. ContextPreserver solves this
by maintaining a living context database that agents can query at any time.

Author: ATLAS (Team Brain)
For: Logan Smith / Metaphy LLC
Version: 1.0
Date: January 25, 2026
License: MIT
"""

import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ═══════════════════════════════════════════════════════════════════
# ENUMS AND CONSTANTS
# ═══════════════════════════════════════════════════════════════════

class Priority(Enum):
    """Priority levels for context items."""
    CRITICAL = 5  # Votes, final decisions
    HIGH = 4      # Key decisions, action items
    MEDIUM = 3    # Important discussions
    LOW = 2       # General conversation
    MINIMAL = 1   # Noise, acknowledgments


class ItemType(Enum):
    """Types of context items."""
    DECISION = "decision"
    VOTE = "vote"
    ACTION = "action"
    CLAIM = "claim"
    FACT = "fact"
    MENTION = "mention"
    QUESTION = "question"
    RESPONSE = "response"
    MESSAGE = "message"


# Patterns for detecting context items
PATTERNS = {
    'decision': [
        r'(?:we|I|team)\s+(?:decided|agreed|chose|will|going to)\s+(.+)',
        r'(?:decision|conclusion|verdict):\s*(.+)',
        r'(?:final|official)\s+(?:answer|decision|choice):\s*(.+)',
    ],
    'vote': [
        r'(?:vote|voting)\s+(?:for|against|yes|no|in favor)',
        r'(?:\+1|-1)\s*(?:for|to)?\s*(.+)?',
        r'(?:I vote|my vote is)\s+(.+)',
    ],
    'action': [
        r'(?:action item|todo|task):\s*(.+)',
        r'(?:will|should|must|need to)\s+(.+)',
        r'(?:assigned to|@\w+)\s+(?:will|to)\s+(.+)',
    ],
    'claim': [
        r'(?:I|we)\s+(?:claim|assert|state)\s+(?:that\s+)?(.+)',
        r'(?:the fact is|it\'s true that)\s+(.+)',
        r'(?:@\w+)\s+(?:was|wasn\'t|did|didn\'t)\s+(.+)',
    ],
    'mention': [
        r'@(\w+)',
    ],
    'question': [
        r'\?$',
        r'^(?:who|what|where|when|why|how|is|are|do|does|can|could|should|would)\s+',
    ],
}


# ═══════════════════════════════════════════════════════════════════
# DATA CLASSES
# ═══════════════════════════════════════════════════════════════════

@dataclass
class ContextItem:
    """A single item of context."""
    id: str
    item_type: str
    content: str
    priority: int
    timestamp: str
    source_agent: str
    tags: List[str] = field(default_factory=list)
    related_items: List[str] = field(default_factory=list)
    verified: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ContextItem':
        """Create from dictionary."""
        return cls(**data)


@dataclass
class ContextSummary:
    """A summary of context at a point in time."""
    id: str
    timestamp: str
    message_count: int
    key_decisions: List[str]
    open_questions: List[str]
    action_items: List[str]
    active_participants: List[str]
    important_facts: List[str]
    recent_votes: List[Dict[str, Any]]
    context_hash: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class Fact:
    """A verified fact from the conversation."""
    id: str
    statement: str
    established_at: str
    established_by: str
    supporting_evidence: List[str]
    contradicted_by: List[str] = field(default_factory=list)
    confidence: float = 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class Contradiction:
    """A detected contradiction in the conversation."""
    id: str
    claim: str
    claimed_by: str
    claimed_at: str
    contradicts_fact: str
    fact_id: str
    severity: str  # 'critical', 'high', 'medium', 'low'
    resolved: bool = False
    resolution: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


# ═══════════════════════════════════════════════════════════════════
# CORE CLASSES
# ═══════════════════════════════════════════════════════════════════

class MessageParser:
    """Parses messages to extract context items."""
    
    def __init__(self):
        """Initialize parser."""
        self.compiled_patterns = {}
        for item_type, patterns in PATTERNS.items():
            self.compiled_patterns[item_type] = [
                re.compile(p, re.IGNORECASE) for p in patterns
            ]
    
    def parse_message(
        self,
        message: str,
        sender: str,
        timestamp: Optional[str] = None
    ) -> List[ContextItem]:
        """
        Parse a message and extract context items.
        
        Args:
            message: The message content
            sender: Who sent the message
            timestamp: When the message was sent (ISO format)
            
        Returns:
            List of extracted ContextItems
        """
        if not message:
            return []
        
        timestamp = timestamp or datetime.now().isoformat()
        items = []
        
        # Detect item types
        for item_type, patterns in self.compiled_patterns.items():
            for pattern in patterns:
                matches = pattern.findall(message)
                if matches or pattern.search(message):
                    item = self._create_item(
                        item_type=item_type,
                        content=message,
                        sender=sender,
                        timestamp=timestamp,
                        match=matches[0] if matches else None
                    )
                    items.append(item)
                    break  # Only one item per type per message
        
        # If no specific type detected, create general message item
        if not items:
            items.append(self._create_item(
                item_type='message',
                content=message,
                sender=sender,
                timestamp=timestamp
            ))
        
        return items
    
    def _create_item(
        self,
        item_type: str,
        content: str,
        sender: str,
        timestamp: str,
        match: Optional[str] = None
    ) -> ContextItem:
        """Create a context item."""
        item_id = hashlib.md5(
            f"{timestamp}:{sender}:{content[:50]}".encode()
        ).hexdigest()[:12]
        
        # Determine priority based on type
        priority_map = {
            'decision': Priority.HIGH.value,
            'vote': Priority.CRITICAL.value,
            'action': Priority.HIGH.value,
            'claim': Priority.MEDIUM.value,
            'fact': Priority.HIGH.value,
            'mention': Priority.MEDIUM.value,
            'question': Priority.MEDIUM.value,
            'response': Priority.MEDIUM.value,
            'message': Priority.LOW.value,
        }
        
        priority = priority_map.get(item_type, Priority.LOW.value)
        
        # Extract tags
        tags = []
        if match:
            tags.append(match if isinstance(match, str) else str(match))
        
        # Extract mentions as tags
        mentions = re.findall(r'@(\w+)', content)
        tags.extend([f"@{m}" for m in mentions])
        
        return ContextItem(
            id=item_id,
            item_type=item_type,
            content=content,
            priority=priority,
            timestamp=timestamp,
            source_agent=sender,
            tags=tags,
            related_items=[],
            verified=(item_type == 'fact'),
            metadata={'match': match}
        )
    
    def extract_mentions(self, message: str) -> List[str]:
        """Extract @mentions from a message."""
        return re.findall(r'@(\w+)', message)
    
    def extract_votes(self, message: str) -> Dict[str, Any]:
        """Extract vote information from a message."""
        vote_info = {
            'is_vote': False,
            'vote_type': None,
            'vote_target': None
        }
        
        # Check for +1/-1 votes
        if re.search(r'\+1', message):
            vote_info['is_vote'] = True
            vote_info['vote_type'] = 'yes'
        elif re.search(r'-1', message):
            vote_info['is_vote'] = True
            vote_info['vote_type'] = 'no'
        
        # Check for explicit votes
        match = re.search(r'(?:I vote|voting)\s+(yes|no|for|against)', message, re.IGNORECASE)
        if match:
            vote_info['is_vote'] = True
            vote_type = match.group(1).lower()
            vote_info['vote_type'] = 'yes' if vote_type in ('yes', 'for') else 'no'
        
        return vote_info


class FactDatabase:
    """Manages verified facts and detects contradictions."""
    
    def __init__(self):
        """Initialize fact database."""
        self.facts: Dict[str, Fact] = {}
        self.contradictions: List[Contradiction] = []
    
    def add_fact(
        self,
        statement: str,
        established_by: str,
        supporting_evidence: List[str] = None,
        timestamp: Optional[str] = None
    ) -> Fact:
        """
        Add a verified fact to the database.
        
        Args:
            statement: The fact statement
            established_by: Who established this fact
            supporting_evidence: List of supporting message IDs
            timestamp: When the fact was established
            
        Returns:
            The created Fact object
        """
        timestamp = timestamp or datetime.now().isoformat()
        fact_id = hashlib.md5(statement.lower().encode()).hexdigest()[:12]
        
        fact = Fact(
            id=fact_id,
            statement=statement,
            established_at=timestamp,
            established_by=established_by,
            supporting_evidence=supporting_evidence or []
        )
        
        self.facts[fact_id] = fact
        return fact
    
    def check_claim(
        self,
        claim: str,
        claimed_by: str,
        timestamp: Optional[str] = None
    ) -> Optional[Contradiction]:
        """
        Check if a claim contradicts any known facts.
        
        Args:
            claim: The claim to check
            claimed_by: Who made the claim
            timestamp: When the claim was made
            
        Returns:
            Contradiction if found, None otherwise
        """
        timestamp = timestamp or datetime.now().isoformat()
        claim_lower = claim.lower()
        
        for fact_id, fact in self.facts.items():
            if self._is_contradiction(claim_lower, fact.statement.lower()):
                contradiction = Contradiction(
                    id=hashlib.md5(
                        f"{timestamp}:{claimed_by}:{claim[:30]}".encode()
                    ).hexdigest()[:12],
                    claim=claim,
                    claimed_by=claimed_by,
                    claimed_at=timestamp,
                    contradicts_fact=fact.statement,
                    fact_id=fact_id,
                    severity=self._assess_severity(claim, fact)
                )
                self.contradictions.append(contradiction)
                fact.contradicted_by.append(contradiction.id)
                return contradiction
        
        return None
    
    def _is_contradiction(self, claim: str, fact: str) -> bool:
        """Check if a claim contradicts a fact."""
        # Simple negation check
        negation_patterns = [
            (r"wasn't", r"was"),
            (r"didn't", r"did"),
            (r"not", r""),
            (r"never", r""),
            (r"no ", r""),
        ]
        
        for neg, pos in negation_patterns:
            if neg in claim and pos in fact:
                # Remove negation and check similarity
                claim_normalized = re.sub(neg, pos, claim)
                if self._text_similarity(claim_normalized, fact) > 0.7:
                    return True
        
        return False
    
    def _text_similarity(self, text1: str, text2: str) -> float:
        """Calculate simple text similarity."""
        words1 = set(text1.split())
        words2 = set(text2.split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1 & words2
        union = words1 | words2
        
        return len(intersection) / len(union)
    
    def _assess_severity(self, claim: str, fact: Fact) -> str:
        """Assess the severity of a contradiction."""
        # Higher confidence facts = higher severity contradictions
        if fact.confidence >= 0.9:
            return 'critical'
        elif fact.confidence >= 0.7:
            return 'high'
        elif fact.confidence >= 0.5:
            return 'medium'
        return 'low'
    
    def get_facts(self) -> List[Dict[str, Any]]:
        """Get all facts as dictionaries."""
        return [f.to_dict() for f in self.facts.values()]
    
    def get_contradictions(
        self,
        unresolved_only: bool = False
    ) -> List[Dict[str, Any]]:
        """Get contradictions."""
        contradictions = self.contradictions
        if unresolved_only:
            contradictions = [c for c in contradictions if not c.resolved]
        return [c.to_dict() for c in contradictions]


class ImportanceScorer:
    """Scores context items by importance."""
    
    def __init__(self, recency_weight: float = 0.3, priority_weight: float = 0.7):
        """
        Initialize scorer.
        
        Args:
            recency_weight: Weight for recency (0-1)
            priority_weight: Weight for priority (0-1)
        """
        self.recency_weight = recency_weight
        self.priority_weight = priority_weight
    
    def score_item(
        self,
        item: ContextItem,
        current_time: Optional[datetime] = None,
        max_age_hours: float = 24.0
    ) -> float:
        """
        Score a context item by importance.
        
        Args:
            item: The context item to score
            current_time: Current timestamp for recency calculation
            max_age_hours: Maximum age for recency scoring
            
        Returns:
            Importance score (0-1)
        """
        current_time = current_time or datetime.now()
        
        # Calculate recency score (1 for newest, 0 for oldest)
        try:
            item_time = datetime.fromisoformat(item.timestamp.replace('Z', '+00:00'))
            age_hours = (current_time - item_time.replace(tzinfo=None)).total_seconds() / 3600
            recency_score = max(0, 1 - (age_hours / max_age_hours))
        except (ValueError, AttributeError):
            recency_score = 0.5
        
        # Calculate priority score (normalized to 0-1)
        priority_score = item.priority / Priority.CRITICAL.value
        
        # Combine scores
        final_score = (
            self.recency_weight * recency_score +
            self.priority_weight * priority_score
        )
        
        return min(1.0, max(0.0, final_score))
    
    def rank_items(
        self,
        items: List[ContextItem],
        top_n: Optional[int] = None
    ) -> List[Tuple[ContextItem, float]]:
        """
        Rank items by importance.
        
        Args:
            items: List of context items
            top_n: Return only top N items
            
        Returns:
            List of (item, score) tuples, sorted by score descending
        """
        scored = [(item, self.score_item(item)) for item in items]
        scored.sort(key=lambda x: x[1], reverse=True)
        
        if top_n:
            scored = scored[:top_n]
        
        return scored


class ContextPreserver:
    """
    Main class for preserving and managing conversation context.
    
    Maintains a living context database that can be queried by AI agents
    to maintain accurate understanding during long conversations.
    """
    
    def __init__(
        self,
        storage_path: Optional[Path] = None,
        auto_summarize_interval: int = 10,
        recency_weight: float = 0.3
    ):
        """
        Initialize ContextPreserver.
        
        Args:
            storage_path: Path to store context data (default: ~/.contextpreserver)
            auto_summarize_interval: Messages between auto-summaries
            recency_weight: Weight for recency in importance scoring (0-1)
        """
        self.storage_path = storage_path or Path.home() / '.contextpreserver'
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.auto_summarize_interval = auto_summarize_interval
        
        # Initialize components
        self.parser = MessageParser()
        self.fact_db = FactDatabase()
        self.scorer = ImportanceScorer(recency_weight=recency_weight)
        
        # Context storage
        self.items: Dict[str, ContextItem] = {}
        self.summaries: List[ContextSummary] = []
        self.message_count = 0
        self.session_id: Optional[str] = None
        
        # Load existing data
        self._load_state()
    
    def start_session(self, session_id: Optional[str] = None) -> str:
        """
        Start a new context preservation session.
        
        Args:
            session_id: Optional session identifier
            
        Returns:
            Session ID
        """
        self.session_id = session_id or datetime.now().strftime('%Y%m%d_%H%M%S')
        self.items = {}
        self.summaries = []
        self.message_count = 0
        self.fact_db = FactDatabase()
        
        return self.session_id
    
    def process_message(
        self,
        message: str,
        sender: str,
        timestamp: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process a new message and update context.
        
        Args:
            message: The message content
            sender: Who sent the message
            timestamp: When the message was sent
            
        Returns:
            Dictionary with processing results
        """
        if not message or not sender:
            return {'status': 'error', 'reason': 'Message and sender required'}
        
        timestamp = timestamp or datetime.now().isoformat()
        self.message_count += 1
        
        # Parse message for context items
        items = self.parser.parse_message(message, sender, timestamp)
        
        # Store items
        for item in items:
            self.items[item.id] = item
        
        # Check for contradictions if item is a claim
        contradictions = []
        for item in items:
            if item.item_type == 'claim':
                contradiction = self.fact_db.check_claim(
                    item.content, sender, timestamp
                )
                if contradiction:
                    contradictions.append(contradiction.to_dict())
        
        # Auto-summarize if needed
        summary = None
        if self.message_count % self.auto_summarize_interval == 0:
            summary = self.generate_summary()
        
        result = {
            'status': 'success',
            'items_extracted': len(items),
            'item_ids': [i.id for i in items],
            'contradictions': contradictions,
            'message_count': self.message_count
        }
        
        if summary:
            result['auto_summary'] = summary.to_dict()
        
        return result
    
    def add_fact(
        self,
        statement: str,
        established_by: str,
        supporting_evidence: List[str] = None
    ) -> Dict[str, Any]:
        """
        Add a verified fact to the context.
        
        Args:
            statement: The fact statement
            established_by: Who established this fact
            supporting_evidence: List of supporting item IDs
            
        Returns:
            Dictionary with the created fact
        """
        fact = self.fact_db.add_fact(
            statement=statement,
            established_by=established_by,
            supporting_evidence=supporting_evidence
        )
        return {'status': 'success', 'fact': fact.to_dict()}
    
    def query_context(
        self,
        query: str,
        item_types: List[str] = None,
        top_n: int = 10,
        include_related: bool = True
    ) -> Dict[str, Any]:
        """
        Query the context for relevant information.
        
        Args:
            query: What to search for
            item_types: Filter by item types
            top_n: Maximum results to return
            include_related: Include related items
            
        Returns:
            Dictionary with query results
        """
        query_lower = query.lower()
        
        # Filter items
        items = list(self.items.values())
        
        if item_types:
            items = [i for i in items if i.item_type in item_types]
        
        # Score by relevance + importance
        scored_items = []
        for item in items:
            # Text relevance (simple keyword match)
            relevance = 0.0
            if query_lower in item.content.lower():
                relevance = 1.0
            elif any(word in item.content.lower() for word in query_lower.split()):
                relevance = 0.5
            
            # Combine with importance
            importance = self.scorer.score_item(item)
            final_score = 0.6 * relevance + 0.4 * importance
            
            if final_score > 0:
                scored_items.append((item, final_score))
        
        # Sort and limit
        scored_items.sort(key=lambda x: x[1], reverse=True)
        top_items = scored_items[:top_n]
        
        # Get related items if requested
        related = []
        if include_related:
            related_ids = set()
            for item, _ in top_items:
                related_ids.update(item.related_items)
            related = [
                self.items[rid].to_dict()
                for rid in related_ids
                if rid in self.items
            ]
        
        return {
            'query': query,
            'results': [
                {'item': item.to_dict(), 'score': score}
                for item, score in top_items
            ],
            'related_items': related,
            'total_items': len(self.items)
        }
    
    def generate_summary(self) -> ContextSummary:
        """
        Generate a summary of current context.
        
        Returns:
            ContextSummary object
        """
        timestamp = datetime.now().isoformat()
        
        # Collect by type
        decisions = []
        questions = []
        actions = []
        votes = []
        participants = set()
        facts = []
        
        for item in self.items.values():
            participants.add(item.source_agent)
            
            if item.item_type == 'decision':
                decisions.append(item.content[:200])
            elif item.item_type == 'question':
                # Check if question is still open
                questions.append(item.content[:200])
            elif item.item_type == 'action':
                actions.append(item.content[:200])
            elif item.item_type == 'vote':
                vote_info = self.parser.extract_votes(item.content)
                if vote_info['is_vote']:
                    votes.append({
                        'voter': item.source_agent,
                        'vote': vote_info['vote_type'],
                        'content': item.content[:100]
                    })
        
        # Get important facts
        facts = [f['statement'] for f in self.fact_db.get_facts()[:10]]
        
        # Create context hash for diff detection
        content_hash = hashlib.md5(
            json.dumps(list(self.items.keys()), sort_keys=True).encode()
        ).hexdigest()[:16]
        
        summary = ContextSummary(
            id=f"summary_{timestamp}",
            timestamp=timestamp,
            message_count=self.message_count,
            key_decisions=decisions[:10],
            open_questions=questions[:10],
            action_items=actions[:10],
            active_participants=list(participants),
            important_facts=facts,
            recent_votes=votes[-10:],
            context_hash=content_hash
        )
        
        self.summaries.append(summary)
        self._save_state()
        
        return summary
    
    def get_context_diff(
        self,
        since_summary_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get changes since a previous summary.
        
        Args:
            since_summary_id: ID of previous summary to compare against
            
        Returns:
            Dictionary with context changes
        """
        if not self.summaries:
            return {'error': 'No summaries available'}
        
        # Find the reference summary
        if since_summary_id:
            ref_summary = None
            for s in self.summaries:
                if s.id == since_summary_id:
                    ref_summary = s
                    break
            if not ref_summary:
                return {'error': f'Summary {since_summary_id} not found'}
        else:
            # Use previous summary
            if len(self.summaries) < 2:
                return {'error': 'Need at least 2 summaries for diff'}
            ref_summary = self.summaries[-2]
        
        current = self.generate_summary()
        
        # Calculate diff
        diff = {
            'since': ref_summary.id,
            'until': current.id,
            'new_messages': current.message_count - ref_summary.message_count,
            'new_decisions': [
                d for d in current.key_decisions
                if d not in ref_summary.key_decisions
            ],
            'new_actions': [
                a for a in current.action_items
                if a not in ref_summary.action_items
            ],
            'new_participants': [
                p for p in current.active_participants
                if p not in ref_summary.active_participants
            ],
            'new_votes': [
                v for v in current.recent_votes
                if v not in ref_summary.recent_votes
            ],
            'context_changed': current.context_hash != ref_summary.context_hash
        }
        
        return diff
    
    def get_agent_context(self, agent: str) -> Dict[str, Any]:
        """
        Get context specific to an agent.
        
        Args:
            agent: Agent name
            
        Returns:
            Dictionary with agent-specific context
        """
        # Find items mentioning this agent
        mentions = []
        messages_from = []
        responses_to = []
        
        for item in self.items.values():
            if item.source_agent.upper() == agent.upper():
                messages_from.append(item.to_dict())
            
            if f"@{agent.upper()}" in item.content.upper():
                mentions.append(item.to_dict())
            
            # Check if this is a response to the agent
            for tag in item.tags:
                if tag.upper() == f"@{agent.upper()}":
                    responses_to.append(item.to_dict())
        
        return {
            'agent': agent,
            'messages_from': messages_from[-20:],
            'mentions': mentions[-20:],
            'responses_to': responses_to[-20:],
            'message_count': len(messages_from),
            'mention_count': len(mentions)
        }
    
    def get_important_items(
        self,
        top_n: int = 20,
        item_types: List[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get the most important context items.
        
        Args:
            top_n: Number of items to return
            item_types: Filter by item types
            
        Returns:
            List of important items with scores
        """
        items = list(self.items.values())
        
        if item_types:
            items = [i for i in items if i.item_type in item_types]
        
        ranked = self.scorer.rank_items(items, top_n)
        
        return [
            {'item': item.to_dict(), 'importance_score': score}
            for item, score in ranked
        ]
    
    def get_contradictions(
        self,
        unresolved_only: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Get detected contradictions.
        
        Args:
            unresolved_only: Only return unresolved contradictions
            
        Returns:
            List of contradictions
        """
        return self.fact_db.get_contradictions(unresolved_only)
    
    def get_facts(self) -> List[Dict[str, Any]]:
        """Get all verified facts."""
        return self.fact_db.get_facts()
    
    def get_status(self) -> Dict[str, Any]:
        """Get current context status."""
        return {
            'session_id': self.session_id,
            'message_count': self.message_count,
            'total_items': len(self.items),
            'total_summaries': len(self.summaries),
            'total_facts': len(self.fact_db.facts),
            'unresolved_contradictions': len([
                c for c in self.fact_db.contradictions if not c.resolved
            ]),
            'items_by_type': self._count_by_type(),
            'storage_path': str(self.storage_path)
        }
    
    def _count_by_type(self) -> Dict[str, int]:
        """Count items by type."""
        counts = defaultdict(int)
        for item in self.items.values():
            counts[item.item_type] += 1
        return dict(counts)
    
    def _save_state(self) -> None:
        """Save current state to storage."""
        if not self.session_id:
            return
        
        state = {
            'session_id': self.session_id,
            'message_count': self.message_count,
            'items': {k: v.to_dict() for k, v in self.items.items()},
            'summaries': [s.to_dict() for s in self.summaries],
            'facts': self.fact_db.get_facts(),
            'contradictions': self.fact_db.get_contradictions()
        }
        
        state_file = self.storage_path / f'session_{self.session_id}.json'
        with open(state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2)
    
    def _load_state(self) -> None:
        """Load state from storage."""
        # Find most recent session
        session_files = list(self.storage_path.glob('session_*.json'))
        if not session_files:
            return
        
        latest = max(session_files, key=lambda p: p.stat().st_mtime)
        
        try:
            with open(latest, 'r', encoding='utf-8') as f:
                state = json.load(f)
            
            self.session_id = state.get('session_id')
            self.message_count = state.get('message_count', 0)
            self.items = {
                k: ContextItem.from_dict(v)
                for k, v in state.get('items', {}).items()
            }
            self.summaries = [
                ContextSummary(**s)
                for s in state.get('summaries', [])
            ]
            
            # Restore facts
            for fact_data in state.get('facts', []):
                fact = Fact(**fact_data)
                self.fact_db.facts[fact.id] = fact
            
        except (json.JSONDecodeError, KeyError, TypeError):
            pass  # Start fresh if load fails
    
    def export_context(
        self,
        output_path: Optional[Path] = None,
        format: str = 'json'
    ) -> str:
        """
        Export context to file.
        
        Args:
            output_path: Where to save (default: storage_path)
            format: 'json' or 'markdown'
            
        Returns:
            Path to exported file
        """
        output_path = output_path or self.storage_path
        if output_path.is_dir():
            ext = 'json' if format == 'json' else 'md'
            output_path = output_path / f'context_export_{datetime.now():%Y%m%d_%H%M%S}.{ext}'
        
        if format == 'json':
            content = json.dumps({
                'status': self.get_status(),
                'important_items': self.get_important_items(50),
                'facts': self.get_facts(),
                'contradictions': self.get_contradictions(),
                'summaries': [s.to_dict() for s in self.summaries[-5:]]
            }, indent=2)
        else:
            # Markdown format
            lines = [
                f"# Context Export - {datetime.now():%Y-%m-%d %H:%M}",
                "",
                "## Status",
                f"- Session: {self.session_id}",
                f"- Messages: {self.message_count}",
                f"- Items: {len(self.items)}",
                "",
                "## Key Decisions",
            ]
            
            for item in self.get_important_items(10, ['decision']):
                lines.append(f"- {item['item']['content'][:100]}")
            
            lines.extend(["", "## Action Items"])
            for item in self.get_important_items(10, ['action']):
                lines.append(f"- {item['item']['content'][:100]}")
            
            lines.extend(["", "## Verified Facts"])
            for fact in self.get_facts()[:10]:
                lines.append(f"- {fact['statement']}")
            
            lines.extend(["", "## Contradictions"])
            for c in self.get_contradictions():
                lines.append(f"- **{c['claimed_by']}**: {c['claim'][:80]}...")
                lines.append(f"  - Contradicts: {c['contradicts_fact'][:80]}")
            
            content = "\n".join(lines)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return str(output_path)


# ═══════════════════════════════════════════════════════════════════
# CLI INTERFACE
# ═══════════════════════════════════════════════════════════════════

def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description='ContextPreserver - Combat context degradation in conversations',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s start --session "BCH_STRESS_TEST"
  %(prog)s add "We decided to use WebSocket" --sender FORGE --type decision
  %(prog)s query "What was decided about WebSocket?"
  %(prog)s summary
  %(prog)s diff
  %(prog)s export --format markdown

For more information: https://github.com/DonkRonk17/ContextPreserver
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Start command
    start_parser = subparsers.add_parser('start', help='Start a new session')
    start_parser.add_argument('--session', '-s', help='Session ID')
    
    # Add message command
    add_parser = subparsers.add_parser('add', help='Add a message to context')
    add_parser.add_argument('message', help='Message content')
    add_parser.add_argument('--sender', '-s', required=True, help='Who sent the message')
    add_parser.add_argument('--type', '-t', help='Item type override')
    
    # Add fact command
    fact_parser = subparsers.add_parser('fact', help='Add a verified fact')
    fact_parser.add_argument('statement', help='Fact statement')
    fact_parser.add_argument('--by', '-b', required=True, help='Who established the fact')
    
    # Query command
    query_parser = subparsers.add_parser('query', help='Query context')
    query_parser.add_argument('query', help='What to search for')
    query_parser.add_argument('--types', '-t', nargs='+', help='Filter by item types')
    query_parser.add_argument('--top', '-n', type=int, default=10, help='Max results')
    
    # Summary command
    summary_parser = subparsers.add_parser('summary', help='Generate context summary')
    
    # Diff command
    diff_parser = subparsers.add_parser('diff', help='Get context changes')
    diff_parser.add_argument('--since', '-s', help='Since summary ID')
    
    # Agent context command
    agent_parser = subparsers.add_parser('agent', help='Get agent-specific context')
    agent_parser.add_argument('name', help='Agent name')
    
    # Important items command
    important_parser = subparsers.add_parser('important', help='Get important items')
    important_parser.add_argument('--top', '-n', type=int, default=20, help='Number of items')
    important_parser.add_argument('--types', '-t', nargs='+', help='Filter by types')
    
    # Contradictions command
    contradictions_parser = subparsers.add_parser('contradictions', help='Get contradictions')
    contradictions_parser.add_argument('--all', '-a', action='store_true', help='Include resolved')
    
    # Facts command
    facts_parser = subparsers.add_parser('facts', help='List verified facts')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Get context status')
    
    # Export command
    export_parser = subparsers.add_parser('export', help='Export context')
    export_parser.add_argument('--output', '-o', help='Output path')
    export_parser.add_argument('--format', '-f', choices=['json', 'markdown'], 
                               default='json', help='Export format')
    
    parser.add_argument('--version', action='version', version='%(prog)s 1.0')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 0
    
    # Initialize
    cp = ContextPreserver()
    
    # Execute command
    if args.command == 'start':
        session_id = cp.start_session(args.session)
        print(f"[OK] Session started: {session_id}")
    
    elif args.command == 'add':
        result = cp.process_message(args.message, args.sender)
        print(f"[OK] Added {result['items_extracted']} item(s)")
        if result.get('contradictions'):
            print(f"[!] Contradictions detected: {len(result['contradictions'])}")
    
    elif args.command == 'fact':
        result = cp.add_fact(args.statement, args.by)
        print(f"[OK] Fact added: {result['fact']['id']}")
    
    elif args.command == 'query':
        result = cp.query_context(args.query, args.types, args.top)
        print(f"Query: {result['query']}")
        print(f"Results: {len(result['results'])} of {result['total_items']} items")
        for r in result['results']:
            print(f"  [{r['score']:.2f}] {r['item']['content'][:80]}...")
    
    elif args.command == 'summary':
        summary = cp.generate_summary()
        print(f"Context Summary ({summary.timestamp})")
        print(f"  Messages: {summary.message_count}")
        print(f"  Participants: {', '.join(summary.active_participants)}")
        print(f"  Decisions: {len(summary.key_decisions)}")
        print(f"  Actions: {len(summary.action_items)}")
        print(f"  Votes: {len(summary.recent_votes)}")
    
    elif args.command == 'diff':
        diff = cp.get_context_diff(args.since)
        if 'error' in diff:
            print(f"[X] {diff['error']}")
        else:
            print(f"Context Diff ({diff['since']} -> {diff['until']})")
            print(f"  New messages: {diff['new_messages']}")
            print(f"  New decisions: {len(diff['new_decisions'])}")
            print(f"  New actions: {len(diff['new_actions'])}")
            print(f"  Context changed: {diff['context_changed']}")
    
    elif args.command == 'agent':
        context = cp.get_agent_context(args.name)
        print(f"Context for {context['agent']}")
        print(f"  Messages from: {context['message_count']}")
        print(f"  Times mentioned: {context['mention_count']}")
    
    elif args.command == 'important':
        items = cp.get_important_items(args.top, args.types)
        print(f"Top {len(items)} Important Items:")
        for item in items:
            score = item['importance_score']
            content = item['item']['content'][:60]
            itype = item['item']['item_type']
            print(f"  [{score:.2f}] ({itype}) {content}...")
    
    elif args.command == 'contradictions':
        contradictions = cp.get_contradictions(not args.all)
        print(f"Contradictions ({len(contradictions)}):")
        for c in contradictions:
            status = "[RESOLVED]" if c['resolved'] else f"[{c['severity'].upper()}]"
            print(f"  {status} {c['claimed_by']}: {c['claim'][:50]}...")
    
    elif args.command == 'facts':
        facts = cp.get_facts()
        print(f"Verified Facts ({len(facts)}):")
        for f in facts:
            print(f"  - {f['statement'][:80]}")
            print(f"    (by {f['established_by']} at {f['established_at'][:10]})")
    
    elif args.command == 'status':
        status = cp.get_status()
        print("Context Status:")
        print(f"  Session: {status['session_id']}")
        print(f"  Messages: {status['message_count']}")
        print(f"  Items: {status['total_items']}")
        print(f"  Summaries: {status['total_summaries']}")
        print(f"  Facts: {status['total_facts']}")
        print(f"  Contradictions: {status['unresolved_contradictions']}")
        print(f"  Items by type:")
        for itype, count in status['items_by_type'].items():
            print(f"    - {itype}: {count}")
    
    elif args.command == 'export':
        output_path = Path(args.output) if args.output else None
        path = cp.export_context(output_path, args.format)
        print(f"[OK] Exported to: {path}")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
