from pathlib import Path
from fastapi.openapi.utils import get_openapi
from app.main import app

# Generate OpenAPI JSON and a minimal Markdown summary
root = Path(__file__).resolve().parents[1]
docs_dir = root / 'docs'
docs_dir.mkdir(parents=True, exist_ok=True)

version = getattr(app, 'version', '0.1.0')
openapi = get_openapi(
    title=app.title,
    version=version,
    routes=app.routes,
)

json_path = docs_dir / 'openapi.json'
json_path.write_text(__import__('json').dumps(openapi, indent=2))

# Versioned copy: docs/openapi/v{version}.json
ver_dir = docs_dir / 'openapi'
ver_dir.mkdir(parents=True, exist_ok=True)
ver_json = ver_dir / f"v{version}.json"
ver_json.write_text(__import__('json').dumps(openapi, indent=2))

# Simple Markdown index
md = [
    f"# {app.title} – OpenAPI",
    "",
    "This OpenAPI document was generated from the running FastAPI app.",
    "",
    "## How to regenerate",
    "",
    "```powershell",
    ". .\\.venv\\Scripts\\Activate.ps1",
    "python scripts\\export_openapi.py",
    "```",
    "",
    "## Notes",
    "- See docs/openapi.json for full schema.",
]
(docs_dir / 'API.md').write_text("\n".join(md))

print(f"Wrote {json_path}, {ver_json} and {docs_dir / 'API.md'}")
