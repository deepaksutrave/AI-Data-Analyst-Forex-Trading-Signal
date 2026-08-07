from __future__ import annotations

import hashlib
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_DEFINITION = PROJECT_ROOT / "powerbi" / "ForexGPT.Report" / "definition"
PAGES_ROOT = REPORT_DEFINITION / "pages"
VISUAL_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json"


def visual_name(page: str, index: int) -> str:
    return hashlib.sha1(f"{page}:{index}".encode("utf-8")).hexdigest()[:20]


def source_ref(entity: str) -> dict[str, str]:
    return {"Entity": entity}


def measure_field(entity: str, measure: str) -> dict:
    return {
        "Measure": {
            "Expression": {"SourceRef": source_ref(entity)},
            "Property": measure,
        }
    }


def column_field(entity: str, column: str) -> dict:
    return {
        "Column": {
            "Expression": {"SourceRef": source_ref(entity)},
            "Property": column,
        }
    }


def aggregation_field(entity: str, column: str, function: int = 0) -> dict:
    return {
        "Aggregation": {
            "Expression": column_field(entity, column),
            "Function": function,
        }
    }


def projection(field: dict, query_ref: str, native_ref: str) -> dict:
    return {"field": field, "queryRef": query_ref, "nativeQueryRef": native_ref}


def card(measures: list[str], x: int, y: int, width: int, height: int, page: str, index: int) -> dict:
    return {
        "$schema": VISUAL_SCHEMA,
        "name": visual_name(page, index),
        "position": {"x": x, "y": y, "z": 1000 + index, "height": height, "width": width, "tabOrder": index},
        "visual": {
            "visualType": "cardVisual",
            "query": {
                "queryState": {
                    "Data": {
                        "projections": [
                            projection(measure_field("FactSignals", measure), f"FactSignals.{measure}", measure)
                            for measure in measures
                        ]
                    }
                }
            },
        },
    }


def line_chart(
    entity: str,
    category: str,
    value_field: dict,
    value_ref: str,
    value_native_ref: str,
    x: int,
    y: int,
    width: int,
    height: int,
    page: str,
    index: int,
) -> dict:
    return {
        "$schema": VISUAL_SCHEMA,
        "name": visual_name(page, index),
        "position": {"x": x, "y": y, "z": 1000 + index, "height": height, "width": width, "tabOrder": index},
        "visual": {
            "visualType": "lineChart",
            "query": {
                "queryState": {
                    "Category": {"projections": [projection(column_field(entity, category), f"{entity}.{category}", category)]},
                    "Y": {"projections": [projection(value_field, value_ref, value_native_ref)]},
                }
            },
        },
    }


def table(entity: str, fields: list[tuple[str, dict]], x: int, y: int, width: int, height: int, page: str, index: int) -> dict:
    return {
        "$schema": VISUAL_SCHEMA,
        "name": visual_name(page, index),
        "position": {"x": x, "y": y, "z": 1000 + index, "height": height, "width": width, "tabOrder": index},
        "visual": {
            "visualType": "tableEx",
            "query": {
                "queryState": {
                    "Values": {
                        "projections": [projection(field, f"{entity}.{name}", name) for name, field in fields]
                    }
                }
            },
        },
    }


def write_visuals(page_name: str, visuals: list[dict]) -> None:
    page_dir = PAGES_ROOT / page_name / "visuals"
    page_dir.mkdir(parents=True, exist_ok=True)
    for child in page_dir.iterdir():
        if child.is_dir():
            for file in child.glob("*.json"):
                file.unlink()
            child.rmdir()
    for item in visuals:
        visual_dir = page_dir / item["name"]
        visual_dir.mkdir()
        (visual_dir / "visual.json").write_text(json.dumps(item, indent=2), encoding="utf-8")


def build() -> None:
    write_visuals(
        "ReportSectionExecutiveSummary",
        [
            card(["Total PnL", "Sharpe Ratio", "Maximum Drawdown", "MC VaR 95"], 24, 24, 1232, 120, "exec", 0),
            line_chart(
                "FactBacktest", "DateTime", aggregation_field("FactBacktest", "Equity", 4),
                "Max(FactBacktest.Equity)", "Equity", 24, 168, 1232, 260, "exec", 1,
            ),
            table(
                "DimStrategy",
                [
                    ("StrategyName", column_field("DimStrategy", "StrategyName")),
                    ("Strategy PnL", measure_field("FactSignals", "Strategy PnL")),
                    ("Strategy Win Rate", measure_field("FactSignals", "Strategy Win Rate")),
                ],
                24, 448, 600, 240, "exec", 2,
            ),
            table(
                "DimCurrencyPair",
                [
                    ("PairName", column_field("DimCurrencyPair", "PairName")),
                    ("PnL by Pair", measure_field("FactSignals", "PnL by Pair")),
                    ("Win Rate by Pair", measure_field("FactSignals", "Win Rate by Pair")),
                ],
                656, 448, 600, 240, "exec", 3,
            ),
        ],
    )
    write_visuals(
        "ReportSectionSignals",
        [
            card(["Total Signals", "Average Confidence", "Buy Signals", "Sell Signals"], 24, 24, 1232, 120, "signals", 0),
            line_chart(
                "FactSignals", "DateTime", measure_field("FactSignals", "Average Confidence"),
                "FactSignals.Average Confidence", "Average Confidence", 24, 168, 760, 260, "signals", 1,
            ),
            table(
                "FactSignals",
                [
                    ("PairName", column_field("FactSignals", "PairName")),
                    ("SignalType", column_field("FactSignals", "SignalType")),
                    ("Confidence", column_field("FactSignals", "Confidence")),
                    ("EnsembleScore", column_field("FactSignals", "EnsembleScore")),
                ],
                808, 168, 448, 260, "signals", 2,
            ),
            table(
                "DimCurrencyPair",
                [
                    ("PairName", column_field("DimCurrencyPair", "PairName")),
                    ("Signals by Pair", measure_field("FactSignals", "Signals by Pair")),
                    ("Average Confidence by Pair", measure_field("FactSignals", "Average Confidence by Pair")),
                ],
                24, 448, 1232, 240, "signals", 3,
            ),
        ],
    )
    write_visuals(
        "ReportSectionRisk",
        [
            card(["MC VaR 95", "MC CVaR 95", "Maximum Drawdown", "Kelly Criterion"], 24, 24, 1232, 120, "risk", 0),
            line_chart(
                "FactBacktest", "DateTime", aggregation_field("FactBacktest", "DrawdownPct", 4),
                "Max(FactBacktest.DrawdownPct)", "DrawdownPct", 24, 168, 760, 260, "risk", 1,
            ),
            table(
                "FactMCScenarios",
                [
                    ("ScenarioID", column_field("FactMCScenarios", "ScenarioID")),
                    ("PortfolioPnL", column_field("FactMCScenarios", "PortfolioPnL")),
                    ("VolShock", column_field("FactMCScenarios", "VolShock")),
                ],
                808, 168, 448, 260, "risk", 2,
            ),
            table(
                "DimTime",
                [
                    ("Session", column_field("DimTime", "Session")),
                    ("Session PnL", measure_field("FactSignals", "Session PnL")),
                    ("Session Win Rate", measure_field("FactSignals", "Session Win Rate")),
                ],
                24, 448, 1232, 240, "risk", 3,
            ),
        ],
    )
    write_visuals(
        "ReportSectionPerformance",
        [
            card(["Total Trades", "Win Rate", "Profit Factor", "Net PnL"], 24, 24, 1232, 120, "performance", 0),
            table(
                "DimStrategy",
                [
                    ("StrategyName", column_field("DimStrategy", "StrategyName")),
                    ("Strategy PnL", measure_field("FactSignals", "Strategy PnL")),
                    ("Strategy Win Rate", measure_field("FactSignals", "Strategy Win Rate")),
                    ("Strategy Profit Factor", measure_field("FactSignals", "Strategy Profit Factor")),
                ],
                24, 168, 760, 260, "performance", 1,
            ),
            table(
                "DimCurrencyPair",
                [
                    ("PairName", column_field("DimCurrencyPair", "PairName")),
                    ("PnL by Pair", measure_field("FactSignals", "PnL by Pair")),
                    ("Win Rate by Pair", measure_field("FactSignals", "Win Rate by Pair")),
                ],
                808, 168, 448, 260, "performance", 2,
            ),
            line_chart(
                "FactTrades", "ExitDateTime", aggregation_field("FactTrades", "PnL", 0),
                "Sum(FactTrades.PnL)", "PnL", 24, 448, 1232, 240, "performance", 3,
            ),
        ],
    )
    write_visuals(
        "ReportSectionExplainability",
        [
            card(["ML Accuracy", "ML Precision", "ML F1 Score", "ML ROC AUC"], 24, 24, 1232, 120, "explainability", 0),
            table(
                "FactModelResults",
                [
                    ("ModelName", column_field("FactModelResults", "ModelName")),
                    ("Accuracy", column_field("FactModelResults", "Accuracy")),
                    ("Precision", column_field("FactModelResults", "Precision")),
                    ("Recall", column_field("FactModelResults", "Recall")),
                    ("F1", column_field("FactModelResults", "F1")),
                    ("RocAuc", column_field("FactModelResults", "RocAuc")),
                ],
                24, 168, 1232, 260, "explainability", 1,
            ),
            line_chart(
                "FactSignals", "DateTime", measure_field("FactSignals", "Average ML Probability"),
                "FactSignals.Average ML Probability", "Average ML Probability", 24, 448, 1232, 240, "explainability", 2,
            ),
        ],
    )
    write_visuals(
        "ReportSectionRL",
        [
            card(["RL Episodes", "RL Average Reward", "RL Win Rate", "RL Average Drawdown"], 24, 24, 1232, 120, "rl", 0),
            table(
                "FactRLEpisodes",
                [
                    ("EpisodeID", column_field("FactRLEpisodes", "EpisodeID")),
                    ("EpisodeReward", column_field("FactRLEpisodes", "EpisodeReward")),
                    ("EpisodePnL", column_field("FactRLEpisodes", "EpisodePnL")),
                    ("MaxDrawdown", column_field("FactRLEpisodes", "MaxDrawdown")),
                ],
                24, 168, 760, 260, "rl", 1,
            ),
            line_chart(
                "FactRLEpisodes", "EpisodeID", aggregation_field("FactRLEpisodes", "EpisodeReward", 0),
                "Sum(FactRLEpisodes.EpisodeReward)", "EpisodeReward", 808, 168, 448, 260, "rl", 2,
            ),
            line_chart(
                "FactRLEpisodes", "EpisodeID", aggregation_field("FactRLEpisodes", "EpisodePnL", 0),
                "Sum(FactRLEpisodes.EpisodePnL)", "EpisodePnL", 24, 448, 1232, 240, "rl", 3,
            ),
        ],
    )
    print("Wrote PBIR visuals for six report pages")


if __name__ == "__main__":
    build()
