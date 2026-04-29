import hashlib
import json
import os

CACHE_FILE = "data/cache.json"


def load_cache():
    if not os.path.exists(CACHE_FILE):
        return {}
    try:
        with open(CACHE_FILE, "r") as f:
            return json.load(f)
    except:
        return {}


def save_cache(cache):
    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f, indent=2)


def get_hash(text):
    return hashlib.md5(text.encode()).hexdigest()


def get_cached(text):
    cache = load_cache()
    key = get_hash(text)
    return cache.get(key)


def set_cache(text, data):
    if not isinstance(data, dict):
        return