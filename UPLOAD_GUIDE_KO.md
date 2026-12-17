# GitHub 업로드 안내 (맥북 / 초보자용)

1. 이 폴더를 VS Code로 연다. 기존에 작업한 회사 데이터가 든 V4.5 폴더와 **절대 섞지 않는다**.
2. `data/demo_factories.csv`에는 완전 가상 예시 4곳만 들어 있는지 확인한다. `data/factories.csv`(기업 제공 원본)과 `.xlsx`는 업로드하지 않는다.
3. 터미널에서 `python -m unittest discover -s tests -v` 명령을 실행하고 모두 통과하는지 확인한다.
4. GitHub 웹사이트에서 `+` → `New repository` → 이름 `factory-match-v1` → `Public` 또는 `Private`를 선택한다. 먼저 `Private`로 생성한 후 자료 확인 시 공개 전환하는 방법을 권한다. README 자동 생성은 체크하지 않는다.
5. 아래 명령에서 `<내-계정>` 부분만 실제 GitHub 사용자명으로 바꾼 뒤 순서대로 실행한다.

```bash
git init
git branch -M main
git add .
git status
git commit -m "Initial Factory Match demo prototype"
git remote add origin https://github.com/<내-계정>/factory-match-v1.git
git push -u origin main
```

6. **중요**: `git status`에서 원본 회사 데이터 또는 개인 문서가 포함돼 보이면 **커밋하지 말고 중지**한다.
7. 업로드 후 GitHub에서 `README.md`, `app.py`, `matcher.py`, `data/demo_factories.csv`, `docs/DECISIONS.md`가 보이는지 확인한다.

**제출 시 주의**: 공개용 GitHub 데모에는 가상 데이터만 포함된다. 기업 제공 원본 16개 데이터는 로컬 V4.5에만 보관한다. 시연 영상은 로컬 V4.5로 촬영할 수 있지만, GitHub 데모와 데이터·사례가 다른 이유를 README에 명확히 기재한다.
