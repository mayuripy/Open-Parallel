from pydantic_ai_todo import TodoStorage, create_todo_toolset


todo_storage = TodoStorage()
todo_toolset = create_todo_toolset(storage=todo_storage)