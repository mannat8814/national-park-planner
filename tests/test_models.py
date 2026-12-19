import json

import pytest
from pydantic import ValidationError


def test_weekend(trip):
    assert trip.activities[2].priority == "medium"
    assert trip.activities[0].required is True
    assert trip.activities[1].required is False


@pytest.mark.parametrize("path,value", [
    (("travel_min", 0, 1), True),
    (("travel_min", 0, 1), 1441),
    (("activities", 0, "duration_min"), -1),
    (("activities", 1, "id"), "hike"),
    (("days", 1, "id"), "fri"),
    (("days", 0, "latest_min"), 480),
    (("activities", 0, "id"), "  "),
    (("days", 0, "end"), None),
    (("activities", 0, "exit"), "unknown"),
    (("travel_min", 1), [0]),
    (("travel_min", 1, 1), 1),
    (("version",), "0.2"),
    (("activities", 0, "day"), "sat"),
])
def test_invalid(raw, path, value):
    from park_optimizer.models import parse

    target = raw
    for key in path[:-1]:
        target = target[key]
    if value is None:
        del target[path[-1]]
    else:
        target[path[-1]] = value
    with pytest.raises(ValidationError):
        parse(json.dumps(raw))
