
from pathlib import Path
from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parents[1]


def test_required_dependencies_are_present():
    requirements = ROOT / "requirements.txt"

    dependencies = {
        Requirement(line).name.lower()
        for line in requirements.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    }

    expected = {
        "streamlit",
        "google-genai",
        "sentence-transformers",
        "scikit-learn",
        "numpy",
        "pandas",
        "pypdf",
        "faiss-cpu",
        "rank-bm25",
    }

    assert expected.issubset(dependencies)


def test_dependencies_have_minimum_versions():
    requirements = ROOT / "requirements.txt"

    for line in requirements.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue

        requirement = Requirement(line)

        assert requirement.specifier
        assert any(
            spec.operator == ">="
            for spec in requirement.specifier
        ), f"{requirement.name} has no minimum version"


def test_environment_template_has_safe_api_key_placeholder():
    env_file = ROOT / ".env.example"
    content = env_file.read_text(encoding="utf-8")

    assert "GEMINI_API_KEY=" in content
    assert "your_gemini_api_key_here" in content
    assert ".streamlit/secrets.toml" in content

