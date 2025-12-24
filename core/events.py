from typing import Callable, Dict, List
import logging

logger = logging.getLogger(__name__)

_EVENT_REGISTRY: Dict[str, List[Callable]] = {}

def register(event: str, handler: Callable):
    _EVENT_REGISTRY.setdefault(event, []).append(handler)

def dispatch(event: str, payload: dict):
    logger.info(f"Dispatching event: {event} with payload: {payload}")
    for handler in _EVENT_REGISTRY.get(event, []):
        try:
            handler(payload)
        except Exception:
            logger.exception(f"Event handler failed: {event}")
