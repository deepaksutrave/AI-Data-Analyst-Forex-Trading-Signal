from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
POWERBI_ROOT = PROJECT_ROOT / "powerbi"
PBIP_NAME = "ForexGPT"


def read_csv_metadata(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        return list(reader.fieldnames or []), rows


def power_query_type(header: str, rows: list[dict[str, str]]) -> str:
    if header.lower() == "datetime" or header.lower().endswith("datetime"):
        return "type datetime"
    values = [row.get(header, "") for row in rows if row.get(header, "") not in (None, "")]
    if values and all(value.lower() in {"true", "false"} for value in values):
        return "type logical"
    if values:
        try:
            if all(float(value).is_integer() for value in values):
                return "Int64.Type"
            float(values[0])
            return "type number"
        except ValueError:
            pass
    return "type text"


def model_data_type(header: str, rows: list[dict[str, str]]) -> str:
    pq_type = power_query_type(header, rows)
    if pq_type == "type datetime":
        return "dateTime"
    if pq_type == "Int64.Type":
        return "int64"
    if pq_type == "type number":
        return "double"
    if pq_type == "type logical":
        return "boolean"
    return "string"


def typed_headers(headers: list[str], rows: list[dict[str, str]]) -> list[str]:
    pairs = [f'{{"{header.replace(chr(34), chr(34) * 2)}", {power_query_type(header, rows)}}}' for header in headers]
    return [
        "Typed = Table.TransformColumnTypes(Promoted, {",
        "    " + ",\n    ".join(pairs),
        "}),",
    ]


def csv_query(relative_path: str, headers: list[str], rows: list[dict[str, str]], aliases: list[str] | None = None) -> list[str]:
    aliases = aliases or []
    path_literal = relative_path.replace('"', '""')
    lines = [
        "let",
        f'    ProjectRoot = "{PROJECT_ROOT.as_posix()}",',
        f'    Source = Csv.Document(File.Contents(ProjectRoot & "\\{path_literal}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        "    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
    ]
    lines.extend([f"    {line}" if index == 0 else f"    {line}" for index, line in enumerate(typed_headers(headers, rows))])
    lines[-1] = lines[-1].rstrip(",") + ","
    current = "Typed"
    if "DateTime" in headers:
        lines.append(f'    AddDateKey = Table.AddColumn({current}, "DateKey", each DateTime.From(Date.From([DateTime])), type datetime),')
        lines.append('    AddTimeKey = Table.AddColumn(AddDateKey, "TimeKey", each Time.Hour(Time.From([DateTime])) * 100 + Time.Minute(Time.From([DateTime])), Int64.Type),')
        lines.append('    AddDateTimeKey = Table.AddColumn(AddTimeKey, "DateTimeKey", each [DateTime], type datetime),')
        current = "AddDateTimeKey"
    if "Return_1" in headers:
        lines.append(f'    AddReturn1 = Table.AddColumn({current}, "Return1", each [Return_1], type number),')
        current = "AddReturn1"
    if "DateTime" in headers and "FutureReturn" in aliases:
        lines.append(f'    AddFutureReturn = Table.AddColumn({current}, "FutureReturn", each null, type number),')
        current = "AddFutureReturn"
    if "PairName" in headers and "PairID" not in headers and "PairID" in aliases:
        lines.append(
            f'    AddPairID = Table.AddColumn({current}, "PairID", each if [PairName] = "EUR/USD" then 1 else if [PairName] = "AUD/USD" then 2 else if [PairName] = "GBP/USD" then 3 else if [PairName] = "USD/INR" then 4 else if [PairName] = "USD/JPY" then 5 else null, Int64.Type),'
        )
        current = "AddPairID"
    lines[-1] = lines[-1].rstrip(",")
    lines.append(f"in\n    {current}")
    return lines


def literal_query(columns: list[str], rows: list[list[Any]]) -> list[str]:
    if not rows:
        return [
            "let",
            '    Data = #table({' + ", ".join('"' + value.replace('"', '""') + '"' for value in columns) + "}, {}),",
            "    Typed = Table.TransformColumnTypes(Data, {})",
            "in",
            "    Typed",
        ]
    encoded_rows = []
    for row in rows:
        values = []
        for column_name, value in zip(columns, row):
            if value is None:
                values.append("null")
            elif isinstance(value, bool):
                values.append("true" if value else "false")
            elif isinstance(value, (int, float)):
                values.append(str(value))
            elif column_name == "Date" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(value)):
                year, month, day = (int(part) for part in str(value).split("-"))
                values.append(f"#datetime({year}, {month}, {day}, 0, 0, 0)")
            else:
                values.append('"' + str(value).replace('"', '""') + '"')
        encoded_rows.append("{" + ", ".join(values) + "}")
    return [
        "let",
        '    Data = #table({' + ", ".join('"' + value.replace('"', '""') + '"' for value in columns) + "}, {",
        "        " + ",\n        ".join(encoded_rows),
        "    }),",
        "    Typed = Table.TransformColumnTypes(Data, {})",
        "in",
        "    Typed",
    ]


def column(name: str, data_type: str, source_column: str | None = None) -> dict[str, Any]:
    result: dict[str, Any] = {"name": name, "dataType": data_type}
    if source_column:
        result["sourceColumn"] = source_column
    return result


def csv_table(
    name: str,
    relative_path: str,
    aliases: list[str] | None = None,
    measure_definitions: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    path = PROJECT_ROOT / relative_path
    headers, rows = read_csv_metadata(path)
    aliases = aliases or []
    columns = [column(header, model_data_type(header, rows), header) for header in headers]
    for alias in aliases:
        if alias not in headers:
            alias_source = {"Return1": "Return_1"}.get(alias, alias)
            alias_type = {
                "DateKey": "dateTime",
                "DateTimeKey": "dateTime",
                "Return1": "double",
                "FutureReturn": "double",
            }.get(alias, "int64")
            columns.append(column(alias, alias_type, alias_source))
    expression = csv_query(relative_path, headers, rows, aliases)
    table: dict[str, Any] = {
        "name": name,
        "columns": columns,
        "partitions": [
            {
                "name": f"{name}_Partition",
                "mode": "import",
                "dataView": "full",
                "source": {"type": "m", "expression": expression},
            }
        ],
    }
    if measure_definitions:
        table["measures"] = measure_definitions
    return table


def literal_table(name: str, columns: list[tuple[str, str]], rows: list[list[Any]]) -> dict[str, Any]:
    return {
        "name": name,
        "columns": [column(column_name, data_type, column_name) for column_name, data_type in columns],
        "partitions": [
            {
                "name": f"{name}_Partition",
                "mode": "import",
                "dataView": "full",
                "source": {"type": "m", "expression": literal_query([name for name, _ in columns], rows)},
            }
        ],
    }


def parse_measures(path: Path) -> list[dict[str, Any]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    measures: list[dict[str, Any]] = []
    index = 0
    while index < len(lines):
        match = re.match(r"^(.+?)\s+=\s*$", lines[index])
        if not match or lines[index].lstrip().startswith("--"):
            index += 1
            continue
        name = match.group(1).strip()
        index += 1
        formula: list[str] = []
        while index < len(lines) and lines[index].strip() and not re.match(r"^(.+?)\s+=\s*$", lines[index]):
            formula.append(lines[index])
            index += 1
        measures.append({"name": name, "expression": "\n".join(formula), "formatString": "#,##0.00"})
    return measures


def relationship(name: str, from_table: str, from_column: str, to_table: str, to_column: str) -> dict[str, Any]:
    return {
        "name": name,
        "fromTable": from_table,
        "fromColumn": from_column,
        "toTable": to_table,
        "toColumn": to_column,
        "crossFilteringBehavior": "oneDirection",
    }


def build() -> None:
    processed = PROJECT_ROOT / "data" / "processed"
    raw = PROJECT_ROOT / "data" / "raw"
    measures = parse_measures(POWERBI_ROOT / "forexgpt_measures.dax")
    POWERBI_ROOT.mkdir(parents=True, exist_ok=True)
    report_dir = POWERBI_ROOT / f"{PBIP_NAME}.Report"
    semantic_dir = POWERBI_ROOT / f"{PBIP_NAME}.SemanticModel"
    report_dir.mkdir(parents=True, exist_ok=True)
    semantic_dir.mkdir(parents=True, exist_ok=True)
    (semantic_dir / "DAXQueries").mkdir(exist_ok=True)

    tables = [
        csv_table("FactMarketData", "data/processed/engineered_features.csv", ["DateKey", "TimeKey", "DateTimeKey", "Return1"]),
        csv_table("FactSignals", "data/processed/signals.csv", ["DateKey", "TimeKey", "DateTimeKey", "FutureReturn"], measures),
        csv_table("FactBacktest", "data/processed/backtest_equity_curve.csv", ["DateKey", "TimeKey", "DateTimeKey"]),
        csv_table("FactTrades", "data/raw/trade_log.csv", ["PairID"]),
        csv_table("FactMCScenarios", "data/raw/mc_scenarios.csv"),
    ]

    pair_rows = [
        [1, "EUR/USD", "EUR", "USD", 0.0001],
        [2, "AUD/USD", "AUD", "USD", 0.0001],
        [3, "GBP/USD", "GBP", "USD", 0.0001],
        [4, "USD/INR", "USD", "INR", 0.01],
        [5, "USD/JPY", "USD", "JPY", 0.01],
    ]
    strategy_rows = [[index, name, "Rule/ML", "Medium"] for index, name in enumerate(
        ["MA_Cross", "MACD_Trend", "RSI_Reversion", "Bollinger_Band", "Breakout", "Ensemble", "RL_Agent"], 1
    )]
    time_rows = [[hour * 100, hour, 0, "Tokyo" if hour < 8 else "London" if hour < 13 else "New York" if hour < 21 else "Tokyo", 8 <= hour < 17] for hour in range(24)]
    date_rows = [["2023-01-01", 20230101, 2023, 1, 1, 7, 1]]
    parameter_rows = [[100000.0, 0.01, 60.0, 2.0]]
    model_rows = [[0.5267857143, 0.5140186916, 0.9821428571, 0.6748466258, None, "numpy_logistic_baseline"]]
    _, rl_metadata = read_csv_metadata(processed / "rl_episodes.csv")
    rl_rows = [
        [int(row["EpisodeID"]), float(row["EpisodeReward"]), float(row["EpisodePnL"]), float(row["MaxDrawdown"])]
        for row in rl_metadata
    ]

    tables.extend([
        literal_table("DimCurrencyPair", [("PairID", "int64"), ("PairName", "string"), ("BaseCurrency", "string"), ("QuoteCurrency", "string"), ("PipSize", "double")], pair_rows),
        literal_table("DimStrategy", [("StrategyID", "int64"), ("StrategyName", "string"), ("ModelType", "string"), ("RiskLevel", "string")], strategy_rows),
        literal_table("DimTime", [("TimeKey", "int64"), ("Hour", "int64"), ("Minute", "int64"), ("Session", "string"), ("IsOverlap", "boolean")], time_rows),
        literal_table("DimDate", [("Date", "dateTime"), ("DateKey", "dateTime"), ("Year", "int64"), ("Quarter", "int64"), ("Month", "int64"), ("Day", "int64"), ("DayOfWeek", "int64")], date_rows),
        literal_table("DimParameter", [("StartingCapital", "double"), ("RiskPerTradePct", "double"), ("ConfidenceThreshold", "double"), ("RiskRewardTarget", "double")], parameter_rows),
        literal_table("FactModelResults", [("Accuracy", "double"), ("Precision", "double"), ("Recall", "double"), ("F1", "double"), ("RocAuc", "double"), ("ModelName", "string")], model_rows),
        literal_table("FactRLEpisodes", [("EpisodeID", "int64"), ("EpisodeReward", "double"), ("EpisodePnL", "double"), ("MaxDrawdown", "double")], rl_rows),
    ])

    relationships = [
        relationship("DimCurrencyPair_to_FactMarketData", "DimCurrencyPair", "PairID", "FactMarketData", "PairID"),
        relationship("DimCurrencyPair_to_FactSignals", "DimCurrencyPair", "PairID", "FactSignals", "PairID"),
        relationship("DimCurrencyPair_to_FactTrades", "DimCurrencyPair", "PairID", "FactTrades", "PairID"),
        relationship("DimDate_to_FactMarketData", "DimDate", "DateKey", "FactMarketData", "DateKey"),
        relationship("DimDate_to_FactSignals", "DimDate", "DateKey", "FactSignals", "DateKey"),
        relationship("DimDate_to_FactBacktest", "DimDate", "DateKey", "FactBacktest", "DateKey"),
        relationship("DimTime_to_FactMarketData", "DimTime", "TimeKey", "FactMarketData", "TimeKey"),
        relationship("DimTime_to_FactSignals", "DimTime", "TimeKey", "FactSignals", "TimeKey"),
        relationship("DimTime_to_FactBacktest", "DimTime", "TimeKey", "FactBacktest", "TimeKey"),
        relationship("DimStrategy_to_FactTrades", "DimStrategy", "StrategyName", "FactTrades", "StrategyName"),
    ]

    model = {
        "name": PBIP_NAME,
        "compatibilityLevel": 1567,
        "model": {
            "culture": "en-US",
            "dataAccessOptions": {"legacyRedirects": True, "returnErrorValuesAsNull": True},
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "sourceQueryCulture": "en-US",
            "discourageImplicitMeasures": True,
            "tables": tables,
            "relationships": relationships,
        },
    }
    (semantic_dir / "model.bim").write_text(json.dumps(model, indent=2), encoding="utf-8")
    (semantic_dir / "definition.pbism").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "1.0",
    }, indent=2), encoding="utf-8")
    (semantic_dir / "DAXQueries" / "ForexGPT_Measures.dax").write_text((POWERBI_ROOT / "forexgpt_measures.dax").read_text(encoding="utf-8"), encoding="utf-8")

    report_config = {
        "version": "5.59",
        "themeCollection": {"baseTheme": {"name": "CY24SU10", "version": "5.61", "type": 2}},
        "activeSectionIndex": 0,
        "defaultDrillFilterOtherVisuals": True,
        "settings": {"useNewFilterPaneExperience": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True},
    }
    page_names = ["Executive Summary", "Signals", "Risk", "Performance", "Explainability", "RL"]
    sections = []
    for page_name in page_names:
        sections.append({
            "config": "{}",
            "displayName": page_name,
            "displayOption": 1,
            "filters": "[]",
            "height": 720.0,
            "name": "ReportSection" + re.sub(r"[^A-Za-z0-9]", "", page_name),
            "visualContainers": [],
            "width": 1280.0,
        })
    report = {"config": json.dumps(report_config, separators=(",", ":")), "layoutOptimization": 0, "resourcePackages": [], "sections": sections}
    (report_dir / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (report_dir / "definition.pbir").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{PBIP_NAME}.SemanticModel"}},
    }, indent=2), encoding="utf-8")
    (POWERBI_ROOT / f"{PBIP_NAME}.pbip").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": f"{PBIP_NAME}.Report"}}],
    }, indent=2), encoding="utf-8")
    (POWERBI_ROOT / ".gitignore").write_text("**/.pbi/localSettings.json\n**/.pbi/cache.abf\n", encoding="utf-8")
    (POWERBI_ROOT / "PBIP_README.md").write_text(
        "# ForexGPT Power BI Project\n\n"
        "Open `ForexGPT.pbip` with Power BI Desktop. Power BI Projects must be enabled under File > Options > Preview features.\n\n"
        "The semantic model uses the CSV outputs in the sibling `data` folder. If this project is moved, update the `ProjectRoot` value in `ForexGPT.SemanticModel/model.bim`.\n\n"
        "The project contains the 160 generated measures, six starter report pages, and the semantic model tables. The report pages are intentionally empty so visuals can be designed or refreshed in Power BI Desktop.\n",
        encoding="utf-8",
    )
    print(f"Wrote {POWERBI_ROOT / (PBIP_NAME + '.pbip')}")
    print(f"Wrote {len(measures)} measures into {semantic_dir / 'model.bim'}")


if __name__ == "__main__":
    build()
