from abc import ABC, abstractmethod

class Printable(ABC):
    @abstractmethod
    def get_info(self) -> str: ...

class InterestBearing(ABC):
    """Интерфейс: умеет начислять проценты."""
    @abstractmethod
    def apply_interest(self) -> None: ...
