"""Apply model-compatible types to existing literal PBIP partitions."""

from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "powerbi" / "ForexGPT.SemanticModel" / "definition" / "tables"
TYPE_MAP = {
    "int64": "Int64.Type",
    "double": "type number",
    "dateTime": "type datetime",
    "boolean": "type logical",
    "string": "type text",
}


def main() -> None:
    for path in sorted(TABLES.glob("*.tmdl")):
        text = path.read_text(encoding="utf-8")
        if "#table(" not in text or "Table.TransformColumnTypes(Data, {})" not in text:
            continue
        columns = []
        for match in re.finditer(r"^\tcolumn ([^\r\n]+)\r?$", text, re.MULTILINE):
            tail_end = text.find("\n\tcolumn ", match.end())
            tail = text[match.end() : tail_end if tail_end >= 0 else len(text)]
            type_match = re.search(r"^\t\tdataType: ([^\r\n]+)", tail, re.MULTILINE)
            if type_match:
                columns.append((match.group(1).strip(), type_match.group(1).strip()))
        typed = ", ".join(f'{{"{name}", {TYPE_MAP[data_type]}}}' for name, data_type in columns)
        updated = text.replace("Table.TransformColumnTypes(Data, {})", f"Table.TransformColumnTypes(Data, {{{typed}}})")
        path.write_text(updated, encoding="utf-8")
        print(f"typed {path.name}: {len(columns)} columns")


if __name__ == "__main__":
    main()
