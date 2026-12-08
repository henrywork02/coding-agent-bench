# ORD-CSV-01 starter

FastAPI + React + SQLite 주문 목록 앱입니다. 상태·날짜 필터와 페이지 이동은 동작하며 CSV 내보내기를 추가하는 과제입니다. [과제 요구사항](TASK.md)을 Coding Agent에게 입력합니다. 자세한 내용은 파일을 확인해주세요.         

## 실행

Python 3.12와 Node.js 22를 사용합니다. 의존성 설치에는 패키지 저장소 또는 준비한 미러가 필요합니다.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
cd frontend
npm ci --no-audit --no-fund
npm run build
cd ..
ORDERS_DB=/tmp/ord-csv-new.sqlite3 .venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8080
```

`ORDERS_DB`에는 아직 사용하지 않은 SQLite 파일 경로를 지정하세요. 새 DB는 기본 합성 주문 11건으로 초기화됩니다. 브라우저에서 `http://127.0.0.1:8080`을 여세요.

## 기존 기능 회귀 검사

기본 합성 데이터의 새 DB로 앱을 실행한 뒤 별도 터미널에서 실행하세요.

```bash
BENCH_BASE_URL=http://127.0.0.1:8080 .venv/bin/python -m unittest -v tests.test_orders
```

이 검사는 기존 주문 목록 API·필터·페이지 이동을 확인합니다. CSV 구현은 과제 요구사항에 맞춰 직접 확인하세요.

## 제출

작업을 시작한 공개 기준 커밋의 전체 SHA와 해당 커밋 대비 Git 패치를 제출합니다. 새로 추가한 파일도 패치에 포함해야 합니다. 예를 들어 기준 SHA를 기록하고 제출할 앱 파일을 스테이징한 뒤 패치를 저장할 수 있습니다.

```bash
git rev-parse HEAD
git add app frontend requirements.txt requirements.lock
git diff --cached --binary HEAD > ../submission.patch
```

이미 구현을 커밋했다면 패치 기준에는 작업 시작 시 기록한 SHA를 지정하세요. 빌드 출력·설치 패키지·DB·자격증명은 제출하지 마세요.
