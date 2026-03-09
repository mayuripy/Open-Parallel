import logging
from src.app.settings import Settings

class BaseResource:
    """Base class for all resources, providing common access to shared services."""
    
    def __init__(self, settings: Settings, logger: logging.Logger):
        self.settings = settings
        self.logger = logger
