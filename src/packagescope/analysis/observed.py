"""Observed actions: events deduplicated per phase by signature (DETECTION-RULES section 7)."""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from packagescope.analysis.policy import Policy
from packagescope.models import Event, ObservedAction

PHASE_ORDER = {"install": 0, "use": 1, "unknown": 2}


def is_observed(event: Event, policy: Policy) -> bool:
    if event.category == "process":
        return event.success
    if event.category == "network":
        return True
    if event.category == "file":
        return policy.is_sensitive(event.target) or not policy.is_noise(event.target)
    return False


def observed_actions(
    events: Iterable[Event],
    policy: Policy,
    rule_ids_by_event: Mapping[str, Iterable[str]] | None = None,
) -> list[ObservedAction]:
    """Sorted by (phase order, signature) so repeated runs produce identical lists."""
    rule_ids_by_event = rule_ids_by_event or {}
    grouped: dict[tuple[str, str], list[Event]] = {}
    for event in events:
        if is_observed(event, policy):
            grouped.setdefault((event.phase, event.signature), []).append(event)
    actions: list[ObservedAction] = []
    for (phase, sig), members in grouped.items():
        first = min(members, key=lambda e: (e.t_rel_s, e.id))
        rule_ids = sorted({rid for e in members for rid in rule_ids_by_event.get(e.id, ())})
        actions.append(
            ObservedAction(
                signature=sig,
                category=first.category,
                action=first.action,
                target=first.target,
                phase=phase,
                count=len(members),
                first_t_rel_s=first.t_rel_s,
                success_count=sum(1 for e in members if e.success),
                processes=sorted({e.process.display() for e in members}),
                rule_ids=rule_ids,
                event_ids=[e.id for e in members],
            )
        )
    actions.sort(key=lambda a: (PHASE_ORDER.get(a.phase, 9), a.signature))
    return actions
