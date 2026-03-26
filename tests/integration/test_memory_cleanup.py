from bot.handlers.memory_commands import handle_delete_command
from bot.membership_sync import sync_membership
from memory.memory_repository import MemoryRepository


def test_memory_cleanup_on_delete_and_membership_change():
    repository = MemoryRepository()
    repository.save("u1", "remember me")
    handle_delete_command("u1", repository)
    assert repository.get("u1") is None
    repository.save("u1", "remember me again")
    sync_membership("u1", 1, "left", repository)
    assert repository.get("u1") is None

