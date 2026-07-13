from dataclasses import dataclass

@dataclass(frozen=True)
class Browser:
    name: str
    path: str
    details: str
