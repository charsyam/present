# present-marp

Markdown 발표 원고를 고정된 Marp 형식으로 정규화하고 PDF로 빌드하는 Python CLI입니다.

## 특징

- 슬라이드 역할을 `kind` 주석으로 고정합니다.
- 제목, 본문, 2단, 3단, 이미지, 인용, 마무리 레이아웃을 일관되게 렌더링합니다.
- 표와 이미지의 좌우 배치를 주석으로 제어합니다.
- 단순 도형을 `shape` 주석으로 배치할 수 있습니다.
- 모든 시각 스타일은 [themes/present-standard.css](./themes/present-standard.css) 한 곳에서 관리합니다.
- 입력 Markdown이 조금 달라도 빌드 결과가 같은 규칙을 따르도록 정규화합니다.

## 미리보기

샘플 PDF에서 추출한 렌더링 결과입니다.

![이미지 중심 슬라이드](./docs/images/sample-image-slide.png)

![3단 비교 레이아웃](./docs/images/sample-three-column.png)

## 빠른 시작

샘플 PDF 빌드:

```bash
python3 -m present_marp build examples/sample.md -o dist/sample.pdf
```

정규화 결과만 확인:

```bash
python3 -m present_marp build examples/sample.md --dry-run
```

검증:

```bash
python3 -m unittest discover -s tests
```

## 포함된 발표 자료

- [examples/sample.md](./examples/sample.md): 지원 레이아웃과 문법 예제
- [ai.md](./ai.md): `a.pdf`를 현재 문법으로 재구성한 예제 발표 자료
- [cmd.md](./cmd.md): Git Bash 기본 명령어 교안
- [vim.md](./vim.md): vi 기본 사용법 교안
- [git.md](./git.md): Git/GitHub 입문 교안

---

## 목표

- 제목, 섹션, 본문, 2단, 인용, 마무리 슬라이드의 형태를 고정합니다.
- 시각 표현은 `themes/present-standard.css` 한 곳에서 관리합니다.
- 입력 Markdown이 조금 달라도 빌드 결과는 같은 규칙을 따르도록 정규화합니다.

## 준비

PDF 변환은 Marp CLI와 브라우저가 필요합니다.

```bash
npm install -g @marp-team/marp-cli
```

## 사용

```bash
python3 -m present_marp build examples/sample.md -o dist/sample.pdf
```

Marp 실행 없이 정규화된 Markdown만 확인하려면:

```bash
python3 -m present_marp build examples/sample.md --dry-run
```

전역 `marp` 명령을 설치하지 않았다면 `npx`를 지정할 수 있습니다.

```bash
python3 -m present_marp build examples/sample.md -o dist/sample.pdf --marp-bin "npx --yes @marp-team/marp-cli@latest"
```

브라우저 실행이 느리거나 기본 브라우저 감지가 실패하면 다음처럼 지정합니다.

```bash
python3 -m present_marp build examples/sample.md -o dist/sample.pdf --browser chrome --browser-timeout 120
```

정규화 결과는 기본적으로 `.present-build/<파일명>.marp.md`에 저장됩니다.

## Markdown 규칙

각 슬라이드는 `---`로 나눕니다. 슬라이드 첫 부분에 `kind` 주석을 넣으면 해당 레이아웃으로 고정됩니다.

```markdown
<!-- kind: section -->
# 1. 배경
```

지원하는 `kind` 값:

- `title`
- `section`
- `content`
- `two-column`
- `three-column`
- `image`
- `quote`
- `closing`

`kind`를 생략하면 첫 슬라이드는 `title`, 짧은 `#` 제목 슬라이드는 `section`, 나머지는 `content`로 처리합니다.

코드 하이라이팅은 fenced code block 뒤에 언어 이름을 붙여 사용합니다.

````markdown
```python
from present_marp.deck import normalize_deck

normalized = normalize_deck(markdown)
```
````

표는 기본적으로 슬라이드 폭의 75%를 사용합니다. 표 위치는 슬라이드 첫 부분에 `table` 주석으로 지정합니다.

```markdown
<!-- kind: content -->
<!-- table: right -->
## 표 예시

| 항목 | 상태 | 비율 |
| :--- | :---: | ---: |
| 타이틀 | 완료 | 100% |
| 본문 | 진행 | 75% |
```

컬럼 내부 정렬은 Markdown 표 구분선으로 지정합니다.

- `:---`: 왼쪽 정렬
- `:---:`: 가운데 정렬
- `---:`: 오른쪽 정렬

이미지 위치는 슬라이드 첫 부분에 `image` 주석으로 지정합니다.

```markdown
<!-- kind: image -->
<!-- image: right -->
## 이미지 예시

![다이어그램](./images/diagram.png)
```

지원하는 `image` 값:

- `left`
- `middle`
- `center`: `middle`과 같음
- `right`
- `full`: 슬라이드 폭에 맞춤

단순 도형은 `shape` 주석으로 배치합니다. 좌표는 16:9 슬라이드 기준 픽셀 좌표처럼 사용합니다.

```markdown
<!-- kind: closing -->
<!-- shape: rect x=0 y=0 w=1280 h=68 color=#e8ecef -->
<!-- shape: rect x=116 y=166 w=54 h=6 color=#159a88 -->
<!-- shape: rect x=170 y=166 w=52 h=6 color=#f06a00 -->
# 감사합니다.
```

지원하는 도형:

- `rect`
- `circle`

지원하는 속성:

- `x`, `y`: 왼쪽 위 위치
- `w`, `h`: 너비와 높이
- `color` 또는 `fill`: 배경색
- `radius`: `rect`의 둥근 모서리
- `opacity`: 투명도
- `z`: 쌓임 순서
