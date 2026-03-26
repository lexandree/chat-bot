from memory.memory_repository import MemoryRepository
from memory.memory_policy import can_use_memory
from memory.isolation_guard import ensure_user_isolation


def test_scoped_followup_memory_behavior():
    repository = MemoryRepository()
    entry = repository.save("u1", "previous answer context")
    assert can_use_memory(entry)
    assert ensure_user_isolation("u1", entry)

