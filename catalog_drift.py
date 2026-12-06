from kfp import dsl


@dsl.component(base_image="python:3.11-slim", install_kfp_package=False)
def compare_saved_catalogs(before: dict, after: dict) -> dict:
    """Compare exact rate variants in two saved USD media catalogs."""
    import json
    from decimal import Decimal, InvalidOperation

    def to_decimal(amount):
        if not isinstance(amount, str):
            raise ValueError("Catalog rates require decimal strings")
        try:
            value = Decimal(amount)
        except InvalidOperation as exc:
            raise ValueError("Invalid catalog rate") from exc
        if not value.is_finite() or value < 0:
            raise ValueError("Non-finite or negative catalog rate")
        return value

    def normalized(snapshot):
        if snapshot.get("currency") != "USD" or not isinstance(snapshot.get("models"), list):
            raise ValueError("Expected saved USD catalog snapshots")
        result = {}
        for model in snapshot["models"]:
            for rate in model["prices"]:
                conditions = rate.get("when", {})
                key = (
                    model["slug"], rate["operation"], rate["resolution"], rate["duration"], rate["unit"],
                    json.dumps(conditions, separators=(",", ":"), sort_keys=True),
                )
                if key in result:
                    raise ValueError("Duplicate exact rate variant")
                fee = rate.get("inputImageFee")
                result[key] = (
                    to_decimal(rate["amount"]),
                    None if fee is None else (to_decimal(fee["amount"]), fee["free"]),
                )
        return result

    old, current = normalized(before), normalized(after)
    added = current.keys() - old.keys()
    removed = old.keys() - current.keys()
    common = old.keys() & current.keys()
    base_changes = sorted(key for key in common if old[key][0] != current[key][0])
    fee_changes = sorted(key for key in common if old[key][1] != current[key][1])
    return {
        "added": [list(key) for key in sorted(added)],
        "removed": [list(key) for key in sorted(removed)],
        "base_changes": [{
            "variant": list(key),
            "before_usd": str(old[key][0]),
            "after_usd": str(current[key][0]),
        } for key in base_changes],
        "fee_changes": [list(key) for key in fee_changes],
    }
