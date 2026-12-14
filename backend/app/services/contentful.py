from app.cache.content import get_content as get_cached_content
from app.integrations.contentful import get_all_content


def get_content() -> dict:
    return get_cached_content(fetch_func=get_all_content)