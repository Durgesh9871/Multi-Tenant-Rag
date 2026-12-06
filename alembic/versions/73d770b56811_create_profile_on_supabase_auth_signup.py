"""create profile on supabase auth signup

Revision ID: 73d770b56811
Revises: 76cfcf01edfd
Create Date: 2026-12-06 18:30:46.128408

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '73d770b56811'
down_revision: Union[str, Sequence[str], None] = '76cfcf01edfd'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        create or replace function public.handle_new_user()
        returns trigger
        language plpgsql
        security definer set search_path = ''
        as $$
        begin
            insert into public.profiles (user_id, display_name)
            values (
                new.id,
                coalesce(
                    new.raw_user_meta_data ->> 'display_name',
                    split_part(new.email, '@', 1)
                )
            );

            return new;
        end;
        $$;
    """)

    op.execute("""
        create trigger on_auth_user_created
        after insert on auth.users
        for each row execute function public.handle_new_user();
    """)

    # Adds a profile for any Auth user created before this trigger.
    op.execute("""
        insert into public.profiles (user_id, display_name)
        select
            id,
            coalesce(
                raw_user_meta_data ->> 'display_name',
                split_part(email, '@', 1)
            )
        from auth.users
        on conflict (user_id) do nothing;
    """)


def downgrade() -> None:
    op.execute("drop trigger if exists on_auth_user_created on auth.users;")
    op.execute("drop function if exists public.handle_new_user();")