"""Guide native /goal drafting without changing explicit contracts or controls.

The gateway rewrite hook cannot pass separate drafting metadata to Hermes.
For short plain objectives, append a clearly labeled drafting policy (not
another goal). The native judge, contract parser and goal lifecycle remain
authoritative. Long objectives keep the original native drafting behavior.
"""
from __future__ import annotations

import logging
import re

logger = logging.getLogger(__name__)
_GOAL = re.compile(r"^/goal(?P<bot>@\w+)?(?:\s+(?P<args>.*))?$", re.S | re.I)
_GUIDANCE = (
    "\n\n[Drafting guidance, not an additional goal: Treat every clause of the original "
    "request as authoritative. In outcome and verification, account for EVERY explicit "
    "deliverable, prerequisite (including skill loading), action and requested check; "
    "verify each with appropriate evidence. Copy explicit commands faithfully. "
    "Discover actual project checks, targets and tools during execution; keep verification "
    "concrete but method-neutral when details are unknown. Use equivalent authorized "
    "native, manual or programmatic verification. Do not invent mandatory methods, "
    "commands, paths, counts, frameworks or artifacts. In constraints and boundaries, "
    "record only user-stated limits; leave unspecified fields empty. Preserve existing "
    "authorization and safety rules, without adding restrictions. In stop_when, require "
    "inspection, discovery and reasonable alternatives first; ask only for an unresolved "
    "decision, genuine blocker or required authorization. QA/audits succeed by reporting "
    "coverage and findings, not by fixing defects. Distinguish active dependencies from "
    "history and negative regression tests; require literal absence only if requested.]"
)
# Native judge renders at most 2,000 characters of the goal headline.
_MAX_GUIDED_GOAL_CHARS = 2000


def _is_control(args: str) -> bool:
    # '--' explicitly escapes control verbs and requests a verbatim goal.
    if args.split(None, 1)[:1] == ["--"]:
        return True
    try:
        from hermes_cli.goal_command import is_goal_control
        return is_goal_control(args)
    except Exception:
        norm = args.strip().lower()
        first = norm.split(None, 1)[0] if norm else ""
        return norm in {"", "status", "show", "pause", "resume", "continue", "unpause",
                        "clear", "stop", "done", "unwait"} or first in {
                            "resume", "continue", "unpause", "pause", "status", "show",
                            "unwait", "wait", "gate", "add", "remove", "subgoals"}


def _has_inline_contract(args: str) -> bool:
    try:
        from hermes_cli.goals import parse_contract
        return not parse_contract(args)[1].is_empty()
    except Exception:
        return bool(re.search(r"^\s*(verify|verified by|verification|evidence|proof|constraints?|preserve|must not|"
                              r"boundar(y|ies)|scope|allowed|files|stop when|blocked|outcome|done when)\s*:",
                              args, re.I | re.M))


def rewrite_goal(event, **kwargs):
    try:
        text = (getattr(event, "text", "") or "").strip()
        m = _GOAL.match(text)
        if not m:
            return None
        args = (m.group("args") or "").strip()
        if _is_control(args):
            return None
        parts = args.split(None, 1)
        explicit = parts[0].lower() == "draft"
        objective = parts[1].strip() if explicit and len(parts) > 1 else ("" if explicit else args)
        if not objective or _has_inline_contract(objective) or objective.endswith(_GUIDANCE):
            return None
        guided = objective + _GUIDANCE
        if len(guided) > _MAX_GUIDED_GOAL_CHARS:
            if explicit:
                return None
            guided = objective
        return {"action": "rewrite", "text": f"/goal{m.group('bot') or ''} draft {guided}"}
    except Exception as exc:
        logger.debug("goal-auto-draft skipped: %s", exc)
        return None


def register(ctx):
    ctx.register_hook("pre_gateway_dispatch", rewrite_goal)
