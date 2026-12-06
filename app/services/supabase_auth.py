from supabase import Client, create_client

from config import settings


def get_supabase_client() -> Client:
    if not settings.supabase_url or not settings.supabase_key:
        raise RuntimeError("SUPABASE_URL and SUPABASE_KEY are required")

    return create_client(
        settings.supabase_url,
        settings.supabase_key,
    )