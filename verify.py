from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from kfp import compiler, dsl, local

from catalog_drift import compare_saved_catalogs


@dsl.pipeline(name="giky-saved-catalog-drift")
def catalog_drift_pipeline(before: dict, after: dict) -> dict:
    return compare_saved_catalogs(before=before, after=after).output


def build():
    compiler.Compiler().compile(catalog_drift_pipeline, package_path="catalog-drift.yaml")
    return Path("catalog-drift.yaml")


def verify():
    fixture = json.loads(Path("fixture.json").read_text())
    with TemporaryDirectory() as output:
        local.init(runner=local.SubprocessRunner(use_venv=False), pipeline_root=output)
        result = catalog_drift_pipeline(before=fixture["before"], after=fixture["after"]).output
    assert result["base_changes"] == [{
        "variant": ["fixture-motion", "image-to-video", "720p", 5, "second", '{"generate_audio":false}'],
        "before_usd": "0.010000",
        "after_usd": "0.012000",
    }], result
    assert len(result["added"]) == 1 and "1080p" in result["added"][0]
    assert len(result["removed"]) == 1 and "480p" in result["removed"][0]
    assert result["fee_changes"] == [
        ["fixture-still", "image-to-image", "1K", 0, "image", '{"quality":"draft"}']
    ]
    assert "generate_audio" in build().read_text() or "compare-saved-catalogs" in Path("catalog-drift.yaml").read_text()
    bad = deepcopy(fixture["before"])
    bad["models"][0]["prices"].append(deepcopy(bad["models"][0]["prices"][0]))
    try:
        compare_saved_catalogs.python_func(bad, fixture["after"])
    except ValueError as error:
        assert str(error) == "Duplicate exact rate variant"
    else:
        raise AssertionError("Duplicate variant was not rejected")
    print("KFP 2.18.3 compiled the pipeline and ran the native subprocess with saved catalog drift fixtures.")


if __name__ == "__main__":
    verify()
