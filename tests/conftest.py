import json
from pathlib import Path

import pytest


@pytest.fixture
def raw():
    return json.loads(Path("examples/weekend.json").read_text(encoding="utf-8"))


@pytest.fixture
def trip(raw):
    from park_optimizer.models import parse

    return parse(json.dumps(raw))


@pytest.fixture
def case():
    from park_optimizer.models import Activity, Day, Request

    def build(durations, budgets, *, required=(), priorities=None) -> Request:
        return Request(
            version="0.1",
            location_ids=["base"],
            travel_min=[[0]],
            days=[
                Day(id=str(i), earliest_min=0, latest_min=b, start="base", end="base")
                for i, b in enumerate(budgets)
            ],
            activities=[
                Activity(
                    id=str(i), entry="base", exit="base", duration_min=duration,
                    required=i in required,
                    priority="medium" if priorities is None else priorities[i],
                )
                for i, duration in enumerate(durations)
            ],
        )

    return build
