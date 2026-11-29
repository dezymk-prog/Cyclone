from dataclasses import dataclass


@dataclass(frozen=True)
class MenuAction:
    up: bool = False
    down: bool = False
    left: bool = False
    right: bool = False
    select: bool = False
    back: bool = False
