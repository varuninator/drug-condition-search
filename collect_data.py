"""Collect a small, reproducible DailyMed indication-text corpus (Python 3.10+)."""

import argparse
import csv
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://dailymed.nlm.nih.gov/dailymed/services/v2"
NS = {"h": "urn:hl7-org:v3"}
DEFAULT_DRUGS = ["lisinopril", "amlodipine", "metformin", "atorvastatin",
                 "omeprazole", "sumatriptan", "topiramate", "fluoxetine",
                 "sertraline", "montelukast"]
FIELDS = ["drug_id", "drug_name", "indications", "source_url"]


def download(url):
    """Use timeouts and bounded retries; space requests to avoid hammering the API."""
    for attempt in range(3):
        time.sleep(0.3)
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "CS410-DrugSearch/1.0"})
            with urllib.request.urlopen(request, timeout=30) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise
        time.sleep(2 ** attempt)


def extract_indications(xml):
    """Extract only coded indication sections, including nested subsections."""
    root = ET.fromstring(xml)
    code = root.find("h:code", NS)
    if code is None or code.get("code") != "34391-3":
        return ""  # Human prescription labels only.
    parts = []

    def visit(element, inside=False):
        if element.tag == "{urn:hl7-org:v3}section":
            section_code = element.find("h:code", NS)
            inside = inside or (section_code is not None and section_code.get("code") == "34067-9")
        if inside and element.tag == "{urn:hl7-org:v3}text":
            value = re.sub(r"\s+", " ", " ".join(element.itertext())).strip()
            if value and value not in parts:
                parts.append(value)
            return
        for child in element:
            visit(child, inside)

    visit(root)
    return "\n\n".join(parts)


def collect(drug, raw_dir, max_candidates):
    params = urllib.parse.urlencode({"drug_name": drug, "name_type": "generic",
                                    "doctype": "34391-3", "pagesize": max_candidates})
    search_url = f"{BASE}/spls.json?{params}"
    search = download(search_url)
    slug = re.sub(r"[^a-z0-9]+", "_", drug.lower()).strip("_") or "query"
    (raw_dir / f"search_{slug}.json").write_bytes(search)
    candidates = json.loads(search).get("data", [])
    # Prefer a title beginning with the requested name; retain actual label titles.
    candidates.sort(key=lambda item: not item.get("title", "").lower().startswith(drug.lower()))
    for candidate in candidates:
        setid = str(uuid.UUID(candidate["setid"]))
        xml_url = f"{BASE}/spls/{setid}.xml"
        try:
            xml = download(xml_url)
            root = ET.fromstring(xml)
            ingredients = set()
            for ingredient in root.findall(".//h:ingredient", NS):
                if ingredient.get("classCode", "").startswith("ACTI"):
                    name = ingredient.find("h:ingredientSubstance/h:name", NS)
                    if name is not None and name.text:
                        ingredients.add(name.text.strip().lower())
            if len(ingredients) != 1:
                continue  # Keep this starter corpus to single-ingredient products.
            text = extract_indications(xml)
        except (urllib.error.URLError, TimeoutError, ET.ParseError) as error:
            print(f"  Skipping {setid}: {error}", flush=True)
            continue
        if not text:
            continue
        (raw_dir / f"{setid}.xml").write_bytes(xml)
        row = dict(zip(FIELDS, [setid, candidate["title"], text,
                              f"https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid={setid}"]))
        provenance = {"query": drug, **candidate, "xml_url": xml_url,
                      "downloaded_at": datetime.now(timezone.utc).isoformat()}
        return row, provenance
    raise ValueError(f"No usable indication section in the first {max_candidates} matches")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drugs", nargs="+", default=DEFAULT_DRUGS, help="Generic names; quote multiword names")
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent / "data" / "pilot_10")
    parser.add_argument("--max-candidates", type=int, default=10)
    parser.add_argument("--overwrite", action="store_true", help="Replace an existing populated CSV")
    args = parser.parse_args()
    if not 1 <= args.max_candidates <= 100:
        parser.error("--max-candidates must be between 1 and 100")
    output = args.output_dir.resolve()
    csv_path = output / "drugs.csv"
    if csv_path.exists() and not args.overwrite:
        with csv_path.open(encoding="utf-8-sig", newline="") as handle:
            if next(csv.DictReader(handle), None) is not None:
                parser.error(f"{csv_path} already contains records; use --overwrite to replace it")
    raw_dir = output / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    rows, provenance, failures, seen = [], [], [], set()
    for drug in dict.fromkeys(name.strip().lower() for name in args.drugs if name.strip()):
        print(f"Collecting {drug}...", flush=True)
        try:
            row, source = collect(drug, raw_dir, args.max_candidates)
            if row["drug_id"] in seen:
                raise ValueError("Selected label duplicates an earlier query")
            seen.add(row["drug_id"])
            rows.append(row)
            provenance.append(source)
            print(f"  Saved {len(row['indications'])} characters", flush=True)
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as error:
            failures.append({"query": drug, "error": str(error)})
            print(f"  FAILED: {error}", flush=True)
    (output / "collection_manifest.json").write_text(json.dumps(
        {"records": provenance, "failures": failures}, indent=2), encoding="utf-8")
    if not rows:
        print("No records collected. Existing CSV left unchanged; see collection_manifest.json.")
        return 1
    temporary = csv_path.with_suffix(".csv.tmp")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(csv_path)
    print(f"Saved {len(rows)} records to {csv_path}; {len(failures)} failed queries.")
    print("Review label titles/formulations and indication passages before using this pilot corpus.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
