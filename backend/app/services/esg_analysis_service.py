from pathlib import Path

import pandas as pd
from pypdf import PdfReader
from docx import Document


def extract_document_content(file_path: str):

    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".csv":
        df = pd.read_csv(path)

        return {
            "file_type": "CSV",
            "content": df.to_dict(orient="records")
        }

    elif extension in [".xlsx", ".xls"]:
        df = pd.read_excel(path)

        return {
            "file_type": "Excel",
            "content": df.to_dict(orient="records")
        }

    elif extension == ".pdf":
        reader = PdfReader(path)

        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

        return {
            "file_type": "PDF",
            "content": text
        }

    elif extension == ".docx":
        document = Document(path)

        text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

        return {
            "file_type": "Word",
            "content": text
        }

    else:
        raise ValueError("Unsupported document format")

ESG_KEYWORDS = {
    "Environmental": [
        "carbon",
        "emission",
        "electricity",
        "energy",
        "water",
        "waste",
        "renewable",
        "pollution",
        "fuel"
    ],

    "Social": [
        "employee",
        "training",
        "safety",
        "diversity",
        "gender",
        "health",
        "community",
        "human rights"
    ],

    "Governance": [
        "board",
        "ethics",
        "compliance",
        "corruption",
        "audit",
        "transparency",
        "policy",
        "governance"
    ]
}


def classify_esg_metric(metric_name: str):

    metric = metric_name.lower()

    # Governance indicators get priority
    for keyword in ESG_KEYWORDS["Governance"]:
        if keyword in metric:
            return "Governance"

    for keyword in ESG_KEYWORDS["Environmental"]:
        if keyword in metric:
            return "Environmental"

    for keyword in ESG_KEYWORDS["Social"]:
        if keyword in metric:
            return "Social"

    return "Unclassified"


def analyze_esg_data(extracted_data):

    content = extracted_data["content"]

    results = {
        "Environmental": [],
        "Social": [],
        "Governance": [],
        "Unclassified": []
    }

    if isinstance(content, list):

        for row in content:

            metric_name = str(
                row.get("Metric", row.get("metric", ""))
            )

            category = classify_esg_metric(metric_name)

            results[category].append({
                "metric": metric_name,
                "value": row.get("Value", row.get("value")),
                "unit": row.get("Unit", row.get("unit"))
            })

    elif isinstance(content, str):

        for line in content.splitlines():

            category = classify_esg_metric(line)

            if category != "Unclassified":
                results[category].append({
                    "metric": line.strip(),
                    "value": None,
                    "unit": None
                })

    summary = {
        category: len(metrics)
        for category, metrics in results.items()
    }

    return {
        "file_type": extracted_data["file_type"],
        "total_metrics": sum(summary.values()),
        "category_summary": summary,
        "metrics": results
    }