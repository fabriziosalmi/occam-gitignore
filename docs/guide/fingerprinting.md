# Fingerprinting

The fingerprinter answers a single question: **which features does this tree
contain?** Features are the keys that drive both template selection and
rules-table lookup.

## Default detectors

The default `Fingerprinter` ships with **12 detectors**:

| Feature | Triggers on |
|---------|-------------|
| `python` | `pyproject.toml`, `requirements.txt`, `setup.py`, `setup.cfg`, `*.py` |
| `node` | `package.json`, `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`, `bun.lock`, `bun.lockb` |
| `go` | `go.mod`, `*.go` |
| `rust` | `Cargo.toml`, `*.rs` |
| `docker` | `Dockerfile`, `docker-compose.{yml,yaml}`, `compose.{yml,yaml}` |
| `terraform` | `*.tf`, `*.tfvars` |
| `jupyter` | `*.ipynb` |
| `java` | `pom.xml`, `build.gradle{,.kts}`, `settings.gradle{,.kts}`, `*.java`, `*.kt`, `*.kts`, `*.gradle` |
| `ruby` | `Gemfile`, `Gemfile.lock`, `*.gemspec` |
| `csharp` | `*.{csproj,sln,slnx,cs,fsproj,vbproj}` |
| `swift` | `Package.swift`, `*.swift` |
| `ml` | `*.pt`, `*.onnx`, `*.gguf`, `*.safetensors` |

Manifest and lock-file names match at any directory depth. Node and Ruby
require a manifest or lock file (or a gemspec for Ruby); stray JavaScript,
TypeScript or Ruby source files alone do not trigger their detectors.

The 13th feature, **`common`**, is not a detector. The fingerprinter adds it
implicitly whenever at least one detector matches, with the evidence path
`(implicit)`. An empty fingerprint has no features, including `common`.
This lets the generator select common OS/IDE ignore patterns from the
fingerprint's features without a separate detection rule.

## Result shape

```python
@dataclass(frozen=True, slots=True)
class FingerprintResult:
    features: tuple[Feature, ...]      # sorted, deduplicated
    evidence: tuple[tuple[str, str], ...]  # sorted (feature_name, witness_path)
```

`evidence` carries one witness path per detected feature, useful for
debugging and explainable output.

## Extending detectors

Add a `Detector` and pass a custom tuple to `DefaultFingerprinter(...)`:

```python
from occam_gitignore_core import DefaultFingerprinter, Detector, Feature

custom = (
    *DefaultFingerprinter._DETECTORS,  # type: ignore[attr-defined]
    Detector(Feature("haskell"), lambda p: p.endswith((".hs", ".cabal"))),
)
fp = DefaultFingerprinter(detectors=custom)
```

In practice, prefer adding the detector to `fingerprint.py` and submitting a
PR: that way it benefits everyone, the rules-table miner sees the new
feature, and the bench corpus can cover it.
