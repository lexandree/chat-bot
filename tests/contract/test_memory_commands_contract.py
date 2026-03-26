from bot.handlers.memory_commands import handle_compress_command, handle_delete_command
from memory.memory_repository import MemoryRepository


def test_memory_command_responses_are_user_facing():
    repository = MemoryRepository()
    repository.save("u1", "long memory text for compression")
    assert "condensed" in handle_compress_command("u1", repository)["answer"].lower()
    assert "deleted" in handle_delete_command("u1", repository)["answer"].lower()

