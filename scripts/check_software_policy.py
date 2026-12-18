#!/usr/bin/env python3
"""Check the free/OSS/free-to-use software inventory and agent ledger."""

from __future__ import annotations

import argparse
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

import yaml

LICENSES = {"oss", "free-to-use", "proprietary", "unknown"}
COSTS = {"free", "paid", "unknown"}
STATUSES = {"approved", "approved-exception", "blocked"}
FREE_LICENSES = {"oss", "free-to-use"}
PAID_STATUS = "approved-exception"


def _date(value: Any, field: str) -> date | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValueError(f"{field} must be ISO date YYYY-MM-DD") from exc
    raise ValueError(f"{field} must be an ISO date")


def _load(path: Path) -> dict[str, Any]:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"missing file: {path}") from exc
    except yaml.YAMLError as exc:
        raise ValueError(f"invalid YAML in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a mapping")
    return data


def _require(condition: bool, message: str, failures: list[str]) -> None:
    if not condition:
        failures.append(message)


def check_inventory(path: Path, today: date, failures: list[str]) -> dict[str, dict[str, Any]]:
    data = _load(path)
    items = data.get("items")
    _require(isinstance(items, list), f"{path}: 'items' must be a list", failures)
    if not isinstance(items, list):
        return {}

    by_id: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(items):
        label = f"{path}: items[{index}]"
        if not isinstance(raw, dict):
            failures.append(f"{label} must be a mapping")
            continue
        item_id = raw.get("id")
        _require(isinstance(item_id, str) and item_id.strip(), f"{label}: id is required", failures)
        if not isinstance(item_id, str) or not item_id.strip():
            continue
        if item_id in by_id:
            failures.append(f"{label}: duplicate id {item_id!r}")
            continue

        license = str(raw.get("license", "")).lower()
        cost = str(raw.get("cost", "")).lower()
        status = str(raw.get("status", "")).lower()
        scope = str(raw.get("scope", "")).lower()
        _require(license in LICENSES, f"{label}: invalid license {license!r}", failures)
        _require(cost in COSTS, f"{label}: invalid cost {cost!r}", failures)
        _require(status in STATUSES, f"{label}: invalid status {status!r}", failures)
        if license not in LICENSES or cost not in COSTS or status not in STATUSES:
            continue

        approved_by = raw.get("approved_by")
        approved_on = _date(raw.get("approved_on"), f"{label}: approved_on")
        review_by = _date(raw.get("review_by"), f"{label}: review_by")

        if status == "blocked":
            failures.append(f"{label}: blocked item {item_id!r} must be removed or approved")
        if cost == "unknown" or license == "unknown":
            failures.append(f"{label}: unknown cost/license for {item_id!r}")

        if cost == "paid":
            if status != PAID_STATUS:
                failures.append(f"{label}: paid item {item_id!r} needs status {PAID_STATUS!r}")
            if scope not in {"per-agent", "agent"}:
                failures.append(f"{label}: paid item {item_id!r} must be per-agent")
            if not isinstance(approved_by, str) or not approved_by.strip():
                failures.append(f"{label}: paid item {item_id!r} needs approved_by")
            if approved_on is None or approved_on > today:
                failures.append(f"{label}: paid item {item_id!r} needs approved_on on/before {today.isoformat()}")
            if review_by is None or review_by < today:
                failures.append(f"{label}: paid item {item_id!r} needs a future review_by")
        elif cost == "free":
            if status != "approved":
                failures.append(f"{label}: free item {item_id!r} needs status 'approved'")
            if license not in FREE_LICENSES:
                failures.append(f"{label}: free item {item_id!r} must be oss or free-to-use")
        elif status == PAID_STATUS:
            failures.append(f"{label}: paid-exception status requires cost 'paid'")

        by_id[item_id] = raw

    return by_id


def check_ledger(
    path: Path,
    items: dict[str, dict[str, Any]],
    today: date,
    failures: list[str],
) -> int:
    data = _load(path)
    agents = data.get("agents")
    _require(isinstance(agents, list), f"{path}: 'agents' must be a list", failures)
    if not isinstance(agents, list):
        return 0

    seen: set[str] = set()
    referenced: set[str] = set()
    for index, raw in enumerate(agents):
        label = f"{path}: agents[{index}]"
        if not isinstance(raw, dict):
            failures.append(f"{label} must be a mapping")
            continue
        agent = raw.get("agent")
        _require(isinstance(agent, str) and agent.strip(), f"{label}: agent is required", failures)
        if not isinstance(agent, str) or not agent.strip():
            continue
        if agent.lower() in {"default", "global", "*"}:
            failures.append(f"{label}: paid provider agent {agent!r} must be a named agent")
        if agent in seen:
            failures.append(f"{label}: duplicate agent {agent!r}")
        seen.add(agent)

        provider = str(raw.get("provider", "")).lower()
        inventory_ref = raw.get("inventory_ref")
        _require(bool(provider), f"{label}: provider is required", failures)
        _require(isinstance(inventory_ref, str) and inventory_ref in items, f"{label}: unknown inventory_ref {inventory_ref!r}", failures)
        if inventory_ref not in items:
            continue

        item = items[inventory_ref]
        referenced.add(inventory_ref)
        item_cost = str(item.get("cost", "")).lower()
        item_status = str(item.get("status", "")).lower()
        if item_cost != "paid" or item_status != PAID_STATUS:
            failures.append(f"{label}: {inventory_ref!r} must be a paid approved-exception item")

        approved_by = raw.get("approved_by")
        approved_on = _date(raw.get("approved_on"), f"{label}: approved_on")
        review_by = _date(raw.get("review_by"), f"{label}: review_by")
        cost_cap = raw.get("cost_cap")
        _require(isinstance(approved_by, str) and approved_by.strip(), f"{label}: needs approved_by", failures)
        _require(approved_on is not None and approved_on <= today, f"{label}: needs approved_on on/before {today.isoformat()}", failures)
        _require(review_by is not None and review_by >= today, f"{label}: needs a future review_by", failures)
        _require(cost_cap is not None and bool(str(cost_cap).strip()), f"{label}: needs cost_cap", failures)

    paid_ids = {
        item_id
        for item_id, raw in items.items()
        if str(raw.get("cost", "")).lower() == "paid"
        and str(raw.get("status", "")).lower() == PAID_STATUS
    }
    for item_id in sorted(paid_ids - referenced):
        failures.append(f"{path}: paid exception {item_id!r} has no named-agent ledger entry")

    return len(agents)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check software licensing/cost policy")
    parser.add_argument("--repo", default=".", help="repository root (default: .)")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    inventory_path = repo / "docs/factory/software-inventory.yaml"
    ledger_path = repo / "docs/factory/agent-provider-exceptions.yaml"
    failures: list[str] = []

    try:
        today = date.today()
        items = check_inventory(inventory_path, today, failures)
        check_ledger(ledger_path, items, today, failures)
    except ValueError as exc:
        failures.append(str(exc))

    if failures:
        print("software-policy: FAILED", file=sys.stderr)
        for failure in failures:
            print(f"- {failure}", file=sys.stderr)
        return 1

    print(f"software-policy: OK ({len(items)} inventory items)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())