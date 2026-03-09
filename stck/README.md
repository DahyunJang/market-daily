# stck briefing

Yahoo Finance 주요 뉴스를 가져와서 아침 브리핑 Markdown을 생성하는 작은 CLI 프로젝트입니다.

구현 범위:

- 주요 시장 지수 브리핑
- 원화 채권 ETF 프록시 가격 브리핑
- 환율, 금, 비트코인 브리핑
- Yahoo Finance RSS 주요 뉴스 수집
- 전쟁, 관세, 일본 금리/BOJ 관련 키워드 기반 이벤트 감지
- 이벤트별 영향이 큰 업종 설명
- 미리 정의한 과거 유사 사례에 대해 티커별 당시 종가와 1주일 뒤 종가 계산
- 결과를 `output/daily_briefing_YYYYMMDD.md`로 저장
- 선택적으로 Notion 페이지 생성

## Install

```bash
python3 -m pip install -e .
```

## Usage

```bash
stck-briefing --print
```

또는:

```bash
python3 -m stck_briefing.cli --print
```

LLM 에이전트 버전:

```bash
export OPENAI_API_KEY=sk-...
stck-briefing-llm --print
```

Notion까지 함께:

```bash
export OPENAI_API_KEY=sk-...
export NOTION_API_KEY=ntn_xxx
export NOTION_PARENT_PAGE_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
stck-briefing-llm --print --notion
```

Notion 전송까지 하려면:

```bash
export NOTION_API_KEY=secret_xxx
export NOTION_PARENT_PAGE_ID=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
stck-briefing --print --notion
```

## Notes

- 현재 이벤트 판별은 키워드 규칙 기반입니다.
- "유사 과거 사례"는 코드 내 설정값을 사용합니다. 필요하면 케이스와 티커를 추가해서 정밀도를 높일 수 있습니다.
- 가격 데이터는 `yfinance`를 통해 받아오므로 네트워크 연결이 필요합니다.
- 원화 채권은 Yahoo Finance에서 조회 가능한 한국 국채 ETF를 프록시로 사용합니다.
- `stck-briefing-llm`은 OpenAI 모델을 사용해 선물/지수/환율/원자재 움직임을 바탕으로 쇼크 여부와 원인을 해석합니다.
