from typing import Annotated, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

Identifier = Annotated[str, Field(pattern=r"\S")]
Minute = Annotated[int, Field(ge=0, le=1440)]


class StrictModel(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


class Activity(StrictModel):
    id: Identifier
    entry: Identifier
    exit: Identifier
    duration_min: Minute
    required: bool = False
    priority: Literal["high", "medium", "low"] = "medium"


class Day(StrictModel):
    id: Identifier
    earliest_min: Minute
    latest_min: Minute
    start: Identifier
    end: Identifier

    @model_validator(mode="after")
    def check_window(self):
        if self.earliest_min >= self.latest_min:
            raise ValueError("earliest_min must precede latest_min")
        return self


class Request(StrictModel):
    version: Literal["0.1"]
    location_ids: list[Identifier] = Field(min_length=1)
    travel_min: list[list[Minute]]
    days: list[Day] = Field(min_length=1)
    activities: list[Activity]

    @model_validator(mode="after")
    def check_references(self):
        locations = set(self.location_ids)
        size = len(locations)
        if size != len(self.location_ids):
            raise ValueError("duplicate location ID")
        if len({day.id for day in self.days}) != len(self.days):
            raise ValueError("duplicate day ID")
        if len({a.id for a in self.activities}) != len(self.activities):
            raise ValueError("duplicate activity ID")

        if len(self.travel_min) != size or any(len(row) != size for row in self.travel_min):
            raise ValueError("travel_min must have one row and column per location")
        if any(row[i] for i, row in enumerate(self.travel_min)):
            raise ValueError("travel_min diagonal must be zero")
        for day in self.days:
            if day.start not in locations or day.end not in locations:
                raise ValueError(f"unknown location for day {day.id}")
        for activity in self.activities:
            if activity.entry not in locations or activity.exit not in locations:
                raise ValueError(f"unknown location for activity {activity.id}")
        return self


def parse(raw: str) -> Request:
    return Request.model_validate_json(raw)


class Visit(StrictModel):
    id: Identifier
    start_min: Minute
    end_min: Minute


class DaySchedule(StrictModel):
    id: Identifier
    departure_min: Minute
    finish_min: Minute
    visits: list[Visit]
    legs_min: list[Minute]


class Schedule(StrictModel):
    points: int
    travel_min: int
    omitted: list[Identifier]
    days: list[DaySchedule]


class Result(StrictModel):
    version: Literal["0.1"]
    status: Literal["optimal", "feasible", "infeasible", "unknown", "invalid_input", "error"]
    points_proven: bool
    travel_proven: bool
    elapsed_s: float
    issues: list[str]
    schedule: Optional[Schedule]
