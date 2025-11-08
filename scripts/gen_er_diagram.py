from pathlib import Path

# Generate a simple PlantUML ER diagram (schema.puml) from SQLAlchemy models

def main():
    # Import models to register metadata
    from app.core.database import Base
    import importlib
    importlib.import_module("app.models.user")
    importlib.import_module("app.models.project")
    importlib.import_module("app.models.task")
    importlib.import_module("app.models.automation")

    meta = Base.metadata
    out = Path(__file__).resolve().parents[1] / "docs" / "schema.puml"
    out.parent.mkdir(parents=True, exist_ok=True)

    lines = []
    lines.append("@startuml")
    # Entities
    for table in meta.sorted_tables:
        lines.append(f"entity {table.name} {{")
        for col in table.columns:
            pk = " (PK)" if col.primary_key else ""
            lines.append(f"  {col.name}:{col.type}{pk}")
        lines.append("}")

    # Relationships
    for table in meta.sorted_tables:
        for fk in table.foreign_keys:
            src = table.name
            tgt = fk.column.table.name
            lines.append(f"{tgt} ||--o{src} : FK")

    lines.append("@enduml")
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
