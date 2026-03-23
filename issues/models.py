from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any


class BaseEntity(ABC):
    @abstractmethod
    def validate(self) -> None:
        pass

    def to_dict(self) -> dict[str, Any]:
        return {key: value for key, value in self.__dict__.items()}


class Reporter(BaseEntity):
    def __init__(self, id: int, name: str, email: str, team: str) -> None:
        self.id: int = id
        self.name: str = name
        self.email: str = email
        self.team: str = team

    def validate(self) -> None:
        if not isinstance(self.id, int):
            raise ValueError("Reporter ID must be an integer")
        if not self.name:
            raise ValueError("Name cannot be empty")
        if "@" not in self.email:
            raise ValueError("Invalid email")
        if not self.team:
            raise ValueError("Team cannot be empty")


class Issue(BaseEntity):
    ALLOWED_STATUSES: set[str] = {"open", "in_progress", "resolved", "closed"}
    ALLOWED_PRIORITIES: set[str] = {"low", "medium", "high", "critical"}

    def __init__(
        self,
        id: int,
        title: str,
        description: str,
        status: str,
        priority: str,
        reporter_id: int,
        created_at: str | None = None,
    ) -> None:
        self.id: int = id
        self.title: str = title
        self.description: str = description
        self.status: str = status
        self.priority: str = priority
        self.reporter_id: int = reporter_id
        self.created_at: str = created_at or str(datetime.now())

    def validate(self) -> None:
        if not isinstance(self.id, int):
            raise ValueError("Issue ID must be an integer")
        if not isinstance(self.reporter_id, int):
            raise ValueError("Reporter ID must be an integer")
        if not self.title:
            raise ValueError("Title cannot be empty")
        if self.status not in self.ALLOWED_STATUSES:
            raise ValueError("Invalid status")
        if self.priority not in self.ALLOWED_PRIORITIES:
            raise ValueError("Invalid priority")

    def describe(self) -> str:
        return f"{self.title} [{self.priority}]"


class CriticalIssue(Issue):
    def describe(self) -> str:
        return f"[URGENT] {self.title} - needs immediate attention"


class LowPriorityIssue(Issue):
    def describe(self) -> str:
        return f"{self.title} - low priority, handle when free"
