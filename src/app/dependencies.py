import logging
from typing import Annotated, AsyncGenerator
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.settings import get_settings, Settings
from src.app.resources.findall_resource import FindAllResource
from src.app.utils.db import get_session

def get_logger(name: str = "app") -> logging.Logger:
    return logging.getLogger(name)

async def get_findall_resource(
    settings: Annotated[Settings, Depends(get_settings)],
    logger: Annotated[logging.Logger, Depends(lambda: get_logger("findall_resource"))],
) -> FindAllResource:
    return FindAllResource(settings=settings, logger=logger)
