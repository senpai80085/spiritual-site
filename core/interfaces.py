from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Dict, Any

class PaymentProviderInterface(ABC):
    @abstractmethod
    def charge(self, amount: Decimal, metadata: Dict[str, Any]) -> bool:
        """
        Charge the amount. Metadata usually contains 'order_id'.
        Returns True if successful, False otherwise.
        """
        pass

class ReadOnlyProviderInterface(ABC):
    @abstractmethod
    def get(self, **filters):
        pass
