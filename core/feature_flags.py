# Central feature flags registry

FEATURES = {
    "quotes": True,
    "catalog": True,
    "orders": True,
    "payments": True,
    "blog": False,
    "reviews": True,
    "content": True,
    "notifications": True,
    "cart": True,
}

def is_feature_enabled(feature_name: str) -> bool:
    return FEATURES.get(feature_name, False)
