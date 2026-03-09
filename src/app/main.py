import logging
import logfire
from fastapi import FastAPI
from src.app.settings import get_settings
from src.app.api.routers.findall import create_findall_router
from src.app.utils.db import validate_database_startup

# Configure logfire
settings = get_settings()
logfire.configure(pydantic_plugin=logfire.PydanticPlugin(record="all"))

app = FastAPI(
    title="Parallel Clone API",
    description="Refactored FindAll pipeline with Pydantic AI and FastAPI",
    version="0.1.0"
)

# Instrument FastAPI with logfire
logfire.instrument_fastapi(app)

# Include Routers
app.include_router(create_findall_router())

@app.on_event("startup")
async def startup_checks():
    await validate_database_startup()

@app.get("/health")
async def health_check():
    return {"status": "ok"}

async def run():
    """CLI testing function (maintained for backwards compatibility)"""
    from src.app.utils.db import get_session
    from src.app.agents.findall.ingest import ingest_agent
    from src.app.types.agents.findall.types import AgentFindAllDeps
    from pydantic_ai.usage import RunUsage, UsageLimits
    from src.app.resources.findall_resource import FindAllResource
    
    async for session in get_session():
        logger = logging.getLogger("cli_run")
        resource = FindAllResource(settings=get_settings(), logger=logger)
        
        query = "Find 2 companies that are based out of India or USA and are working on autonomous drones."
        request_obj = await resource.ingest(query, session)
        await resource.initialize_candidate_generation(request_obj.id, session)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
