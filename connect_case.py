"""Trace evidence links for one public case. No API requests or inferred attribution."""
import argparse
from datetime import date
import json
from pathlib import Path
import re
from grant_trace import normalize


def identifier(raw):
    result = normalize(raw)
    if not result.canonical or result.scheme != "NRF":
        raise ValueError("식별 가능한 NRF 번호 필요")
    return result.canonical


def check_agenda(agenda, archive):
    keys = ("meeting_key","bill_no")
    with archive.open(encoding="utf-8") as f:
        matches = [row for row in map(json.loads,f) if all(agenda[k]==row[k] for k in keys)]
    if len(matches)!=1 or any(matches[0][k]!=agenda[k] for k in
                              ("held_on","title","submitter","cabinet_result")):
        raise ValueError("국무회의 안건 불일치 또는 중복")


def local_match(budget, case, record):
    if record.get("schema") != "kr-sti/ntis-local@1":
        raise ValueError("NTIS 내보내기 형식 오류")
    if record["year"] != budget["year"] or identifier(record["grant"]) != identifier(case["grant"]):
        raise ValueError("NTIS 연도·과제번호 불일치")
    if record["status"] in ("not_in_export","ambiguous"):
        return record["status"]
    if record["status"] != "unique" or record["matches"] != 1:
        raise ValueError("NTIS 후보 상태 확인 필요")
    program = re.sub(r"\s*\(R&D\)$","",record["program"].strip())
    if record["agency"] != budget["agency"] or program != budget["program"]:
        return "metadata_differs"
    return "metadata_match_only"


def connect(budget, case):
    if (budget["schema"] != "kr-sti/budget@1" or not budget["sources"]
            or budget["status"] not in ("consistent","conflict","single_source")
            or (budget["status"] != "consistent" and budget["amount_krw"] is not None)):
        raise ValueError("예산 출처·상태 확인 필요")
    agenda = case["agenda"]
    later = date.fromisoformat(agenda["held_on"]).year > budget["year"]
    grant = identifier(case["grant"])
    bridge = case.get("bridge")
    match = "candidate"
    if bridge is not None:
        if not bridge["url"].startswith("https://") or not bridge["locator"].strip():
            raise ValueError("과제 배정표 원문과 위치 필요")
        same = (all(bridge[k] == budget[k] for k in ("agency","year","program_code","account"))
                and identifier(bridge["grant"]) == grant)
        match = "keys_match_review_source" if same else "mismatch"
    papers = []
    seen = set()
    for row in case["papers"]:
        doi = re.sub(r"^https?://doi\.org/","",row["doi"].strip().lower())
        if doi in seen or not re.fullmatch(r"10\.\d{4,9}/[-._;()/:a-z0-9]+",doi):
            raise ValueError("중복 또는 잘못된 DOI")
        seen.add(doi)
        if (not row["locator"].strip() or not row["url"].startswith("https://")
                or not row["url"].lower().endswith("/"+doi)):
            raise ValueError("DOI별 출판사 원문과 위치 필요")
        same = identifier(row["grant"]) == grant
        papers.append(dict(row,doi=doi,grant_link="acknowledged" if same else "mismatch",
                           before_budget=row["year"] < budget["year"]))
    return dict(agenda=agenda,agenda_budget="later_record" if later else "topic_only",
                budget={k:budget[k] for k in ("year","agency","program_code","account","program","status")},
                budget_grant=match,grant=grant,papers=papers,
                acknowledged=sum(p["grant_link"]=="acknowledged" for p in papers),
                attributed_papers=None,attributed_amount=None)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("budget",type=Path)
    p.add_argument("case",type=Path)
    p.add_argument("--archive",type=Path,help="korea-cabinet-stp/data/export/agenda_items.jsonl")
    p.add_argument("--ntis",type=Path,help="kr-sti-data ntis match 출력 JSON")
    args = p.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8"))
        if args.archive:
            check_agenda(case["agenda"],args.archive)
        budget = json.loads(args.budget.read_text(encoding="utf-8"))
        result = connect(budget,case)
        if args.ntis:
            result["ntis"] = local_match(budget,case,json.loads(args.ntis.read_text(encoding="utf-8")))
        result["archive_checked"] = bool(args.archive)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (KeyError,TypeError,AttributeError,ValueError,OSError) as e:
        p.error(str(e))
