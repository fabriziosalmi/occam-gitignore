# SPDX-License-Identifier: MIT
from __future__ import annotations

import pytest

from occam_gitignore_core import DefaultFingerprinter, Feature


def test_python_is_detected() -> None:
    fp = DefaultFingerprinter().fingerprint(("pyproject.toml", "src/main.py"))
    assert Feature("python") in fp.features


def test_unknown_tree_yields_empty_features() -> None:
    fp = DefaultFingerprinter().fingerprint(("README.md", "LICENSE"))
    assert fp.features == ()


def test_features_are_sorted() -> None:
    fp = DefaultFingerprinter().fingerprint(
        ("Dockerfile", "main.go", "pyproject.toml", "Cargo.toml"),
    )
    assert list(fp.features) == sorted(fp.features)


def test_evidence_matches_features() -> None:
    fp = DefaultFingerprinter().fingerprint(("pyproject.toml", "Dockerfile"))
    feature_names = {f.name for f in fp.features}
    evidence_names = {name for name, _ in fp.evidence}
    assert feature_names == evidence_names


def test_invalid_feature_name_rejected() -> None:
    with pytest.raises(ValueError, match="invalid feature name"):
        Feature("bad name!")


def test_uppercase_feature_name_rejected() -> None:
    with pytest.raises(ValueError, match="lowercase"):
        Feature("Python")


@pytest.mark.parametrize(
    ("tree", "expected"),
    [
        (("pom.xml", "src/main/java/A.java"), "java"),
        (("build.gradle.kts",), "java"),
        (("Gemfile", "app/x.rb"), "ruby"),
        (("App.csproj", "Program.cs"), "csharp"),
        (("Package.swift", "Sources/main.swift"), "swift"),
        (("model.onnx",), "ml"),
        (("checkpoints/model.pt",), "ml"),
        (("weights.safetensors",), "ml"),
        (("llama.gguf",), "ml"),
    ],
)
def test_new_detectors(tree: tuple[str, ...], expected: str) -> None:
    fp = DefaultFingerprinter().fingerprint(tree)
    assert Feature(expected) in fp.features


def test_ml_detection_is_conservative() -> None:
    """A plain Python repo (no model weights) must NOT be flagged as ml."""
    fp = DefaultFingerprinter().fingerprint(("pyproject.toml", "src/main.py"))
    assert Feature("ml") not in fp.features


@pytest.mark.parametrize(
    "tree",
    [
        ("docs/.vitepress/config.ts", "assets/app.js"),  # a docs site is not a Node project
        ("Formula/tool.rb",),  # a Homebrew tap is not a Ruby project
        ("vendor/github.com/example/lib/Rakefile",),  # nor is a vendored Rakefile
    ],
)
def test_node_and_ruby_need_a_manifest(tree: tuple[str, ...]) -> None:
    names = {f.name for f in DefaultFingerprinter().fingerprint(tree).features}
    assert not names & {"node", "ruby"}


@pytest.mark.parametrize(
    ("tree", "expected"),
    [
        (("web/package.json",), "node"),
        (("pnpm-lock.yaml",), "node"),
        (("bun.lock",), "node"),
        (("Gemfile.lock",), "ruby"),
        (("tool.gemspec",), "ruby"),
    ],
)
def test_manifests_and_lockfiles_detect(tree: tuple[str, ...], expected: str) -> None:
    assert Feature(expected) in DefaultFingerprinter().fingerprint(tree).features


@pytest.mark.parametrize(
    "path",
    ["compose.yaml", "compose.yml", "deploy/compose.yaml", "deploy/compose.yml"],
)
def test_compose_file_is_docker(path: str) -> None:
    fp = DefaultFingerprinter().fingerprint((path,))
    assert Feature("docker") in fp.features


@pytest.mark.parametrize("path", ["my-compose.yaml", "deploy/my-compose.yml"])
def test_name_ending_in_compose_is_not_docker(path: str) -> None:
    fp = DefaultFingerprinter().fingerprint((path,))
    assert Feature("docker") not in fp.features


@pytest.mark.parametrize("path", ["App.slnx", "src/App.slnx"])
def test_slnx_solution_is_csharp(path: str) -> None:
    fp = DefaultFingerprinter().fingerprint((path,))
    assert Feature("csharp") in fp.features
