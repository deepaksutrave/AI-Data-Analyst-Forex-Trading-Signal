"""Replace CSV-backed PBIP partitions with deterministic literal M tables."""

from __future__ import annotations

import csv
import re
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODEL_TABLES = ROOT / "powerbi" / "ForexGPT.SemanticModel" / "definition" / "tables"

TABLES = {
    "FactSignals": (ROOT / "data" / "processed" / "signals.csv", {}),
    "FactMarketData": (ROOT / "data" / "processed" / "engineered_features.csv", {}),
    "FactBacktest": (ROOT / "data" / "processed" / "backtest_equity_curve.csv", {}),
    "FactMCScenarios": (ROOT / "data" / "raw" / "mc_scenarios.csv", {}),
    "FactTrades": (ROOT / "data" / "raw" / "trade_log.csv", {}),
}


def columns_from_tmdl(path: Path) -> list[tuple[str, str]]:
    text = path.read_text(encoding="utf-8")
    matches = list(re.finditer(r"^\tcolumn ([^\r\n]+)\r?$", text, re.MULTILINE))
    columns: list[tuple[str, str]] = []
    for match in matches:
        name = match.group(1).strip()
        tail = text[match.end() : text.find("\n\tcolumn ", match.end()) if text.find("\n\tcolumn ", match.end()) >= 0 else len(text)]
        data_type = re.search(r"^\t\tdataType: ([^\r\n]+)", tail, re.MULTILINE)
        if data_type:
            columns.append((name, data_type.group(1).strip()))
    return columns


def parse_datetime(value: str) -> str:
    value = value.strip()
    if len(value) == 10:
        dt = datetime.strptime(value, "%Y-%m-%d")
    else:
        # Python accepts at most microseconds while the source contains nanoseconds.
        value = re.sub(r"(\.\d{6})\d+", r"\1", value)
        dt = datetime.fromisoformat(value)
    # The source contains nanosecond text; the model only needs whole seconds.
    return f"#datetime({dt.year}, {dt.month}, {dt.day}, {dt.hour}, {dt.minute}, {dt.second})"


def m_value(value: str | None, data_type: str) -> str:
    if value is None or value == "":
        return "null"
    if data_type == "dateTime":
        return parse_datetime(value)
    if data_type == "int64":
        return str(int(float(value)))
    if data_type == "double":
        number = float(value)
        return "null" if number != number else repr(number)
    if data_type == "boolean":
        return "true" if value.strip().lower() in {"true", "1"} else "false"
    return '"' + value.replace('"', '""') + '"'


def derived_value(table: str, column: str, row: dict[str, str]) -> str | None:
    dt_text = row.get("DateTime")
    if table in {"FactSignals", "FactMarketData", "FactBacktest"} and dt_text:
        dt = datetime.strptime(dt_text[:19], "%Y-%m-%d %H:%M:%S")
        if column == "DateKey":
            return f"#datetime({dt.year}, {dt.month}, {dt.day}, 0, 0, 0)"
        if column == "TimeKey":
            return str(dt.hour * 100 + dt.minute)
        if column == "DateTimeKey":
            return f"#datetime({dt.year}, {dt.month}, {dt.day}, {dt.hour}, {dt.minute}, {dt.second})"
    if table == "FactSignals" and column == "FutureReturn":
        return "null"
    if table == "FactMarketData" and column == "Return1":
        return row.get("Return_1") or "null"
    if table == "FactTrades" and column == "PairID":
        return {"EUR/USD": "1", "AUD/USD": "2", "GBP/USD": "3", "USD/INR": "4", "USD/JPY": "5"}.get(row.get("PairName", ""), "null")
    return None


def build_partition(table: str, csv_path: Path, columns: list[tuple[str, str]]) -> str:
    with csv_path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    header = ", ".join('"' + name.replace('"', '""') + '"' for name, _ in columns)
    rendered_rows = []
    for row in rows:
        values = []
        for name, data_type in columns:
            derived = derived_value(table, name, row)
            values.append(derived if derived is not None else m_value(row.get(name), data_type))
        rendered_rows.append("{" + ", ".join(values) + "}")
    data = ",\n".join("\t\t\t\t        " + row for row in rendered_rows)
    type_map = {
        "int64": "Int64.Type",
        "double": "type number",
        "dateTime": "type datetime",
        "boolean": "type logical",
        "string": "type text",
    }
    typed = ", ".join(f'{{"{name}", {type_map[data_type]}}}' for name, data_type in columns)
    return (
        f"\n\tpartition {table}_Partition = m\n"
        "\t\tmode: import\n"
        "\t\tdataView: full\n"
        "\t\tsource =\n"
        "\t\t\t\tlet\n"
        f"\t\t\t\t    Data = #table({{{header}}}, {{\n{data}\n\t\t\t\t    }}),\n"
        f"\t\t\t\t    Typed = Table.TransformColumnTypes(Data, {{{typed}}})\n"
        "\t\t\t\tin\n"
        "\t\t\t\t    Typed\n"
    )


def main() -> None:
    for table, (csv_path, _) in TABLES.items():
        tmdl_path = MODEL_TABLES / f"{table}.tmdl"
        text = tmdl_path.read_text(encoding="utf-8")
        columns = columns_from_tmdl(tmdl_path)
        if not columns:
            raise RuntimeError(f"No columns found in {tmdl_path}")
        partition = build_partition(table, csv_path, columns)
        text = re.sub(r"\n\tpartition " + re.escape(table) + r"_Partition = m[\s\S]*\Z", partition, text)
        tmdl_path.write_text(text.rstrip() + "\n", encoding="utf-8")
        print(f"{table}: {len(columns)} columns, {sum(1 for _ in csv.DictReader(csv_path.open(encoding='utf-8-sig', newline='')))} rows")


if __name__ == "__main__":
    main()
