# 과제번호가 같으면 사업 성과로 셀 수 있을까?

나노·소재기술개발과 관련된 국무회의 안건, 예산표, 논문 두 편의 연구비 표기를 대조했다. **두 논문에 같은 지원 번호가 적혀 있다. 2018년 세부사업에 귀속할 논문 수는 미확정이다.**

| 대조한 기록 | 확인한 내용 | 판단 |
|---|---|---|
| [2025년 제32회 국무회의](https://korea-cabinet-stp.parkjui92.workers.dev/#meeting=2025-032) · [정부 기록](https://www.korea.kr/briefing/stateCouncilView.do?newsId=148952431) | 7월 22일 과기정통부 제출 1009호 나노기술개발촉진법시행령 전부개정령안. 아카이브의 국무회의 결과란은 공란 | 예산보다 7년 뒤에 상정됐다. 이 예산의 근거로 연결하지 않는다 |
| [2018년 예산 자료 두 건](https://github.com/parkjui92/kr-sti-data/blob/main/docs/budget-record.md) | 과기정통부 일반회계 1139-401. 두 표의 단위 표시가 달라 환산액은 보류 | 사업별 예산을 개별 과제 지원액으로 간주하지 않는다 |
| [2019년 논문](https://link.springer.com/article/10.1186/s40580-019-0206-1)과 [2020년 논문](https://link.springer.com/article/10.1186/s40580-020-00229-4) Funding | 두 편 모두 NRF-2015M3A7B6027970 명시. 다른 지원 과제도 함께 기재 | 해당 번호의 사사 2건을 확인했다. 전체 논문 수나 단독 기여도는 알 수 없다 |

논문에 적힌 영문 사업명은 연결을 검토할 단서다. NRF 번호 속 2015는 예산연도를 증명하지 않는다. 부처·회계·연도·세부사업코드와 과제번호가 함께 실린 공식 배정표가 없어 사업과 과제의 관계는 **후보**로 둔다. NTIS 성과 전수 조회는 수행하지 않았다.

## 재현

저장소 하나만 있어도 [예산 기록](../examples/budget.json)과 [사사·안건 전사본](../examples/nano.json)으로 실행할 수 있다. 네트워크를 사용하지 않는다.

```bash
python3 connect_case.py examples/budget.json examples/nano.json
```

세 저장소를 같은 폴더에 둔 경우 예산표에서 다시 시작하고 아카이브의 회차·안건번호·제목·일자·제출자·결과란을 대조한다.

```bash
python3 ../kr-sti-data/budget_record.py ../kr-sti-data/examples/nano-2018.csv > budget-check.json
python3 connect_case.py budget-check.json examples/nano.json --archive ../korea-cabinet-stp/data/export/agenda_items.jsonl
```

기대값은 agenda_budget=later_record, budget_grant=candidate, acknowledged=2다. attributed_papers와 attributed_amount는 미확인으로 남는다. 논문 전문은 담지 않았다. 자동 검사는 전사한 과제번호와 DOI를 대조하며, 출판사 본문 확인은 조사자가 한다.

향후 배정표를 확보하면 bridge에 agency, year, program_code, account, grant, url, locator를 기록한다. 키가 모두 맞아도 원문을 검토할 후보로만 표시한다. 서로 다른 사업에서 같은 규칙을 검증한 뒤 일반화한다.

## 두 번째 과제번호와 NTIS 내려받기 파일

[2024년 논문의 연구비 정보](https://pubmed.ncbi.nlm.nih.gov/38580640/)에서 확인한 NRF-2017M3A7B8065394를 별도로 대조했다. [출판 논문](https://doi.org/10.1038/s41467-024-47415-0)의 사사에는 다른 지원도 함께 기재돼 있다.

```bash
python3 ../kr-sti-data/sti.py ntis match projects.csv --year 2018 --grant NRF-2017M3A7B8065394 > local-match.json
python3 connect_case.py examples/budget.json examples/nano-second.json --ntis local-match.json
```

이 시험에 사용한 부분 내보내기 파일에서는 연도·부처·사업명·번호가 일치한 후보가 한 건이었다. 결과는 metadata_match_only다. 회계와 세부사업코드가 없어 사업비와 성과의 귀속은 여전히 보류한다. 다른 표본에서는 같은 번호가 없었다. 사용자가 가지고 있는 내려받기 파일의 범위에 따라 결과가 달라진다. 과제 파일은 공개하지 않는다.
