"""Initial transactional tables placeholder migration."""

revision = "001_initial_app_tables"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> list[str]:
    """Return the SQL operations expected for the initial migration."""

    return [
        "create table user_accounts (...)",
        "create table group_memberships (...)",
        "create table conversation_memory (...)",
        "create table review_tasks (...)",
        "create table evaluation_cases (...)",
    ]


def downgrade() -> list[str]:
    """Return reverse operations for the initial migration."""

    return [
        "drop table evaluation_cases",
        "drop table review_tasks",
        "drop table conversation_memory",
        "drop table group_memberships",
        "drop table user_accounts",
    ]

