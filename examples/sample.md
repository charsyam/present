---
title: 표준 발표 문서 형식
subtitle: present-marp Markdown 작성 예제
author: charsyam
date: 2026-05-05
footer: present-marp
---

<!-- kind: title -->
# 표준 발표 문서 형식
## Markdown은 의미만 쓰고, 레이아웃은 빌더가 고정한다

charsyam · 2026-05-05

---

<!-- kind: section -->
# 1. 기본 구조

---

<!-- kind: content -->
## 문서는 슬라이드 단위로 나눈다

- 전체 문서의 메타데이터는 맨 위 front matter에 작성한다.
- 각 슬라이드는 `---`로 구분한다.
- 각 슬라이드 첫 줄에 `<!-- kind: ... -->`를 넣어 역할을 지정한다.
- `kind`를 생략하면 빌더가 `title`, `section`, `content` 중 하나로 추론한다.

---

<!-- kind: content -->
## 지원하는 슬라이드 종류

| kind | 용도 |
| :--- | :--- |
| `title` | 발표 첫 장 |
| `section` | 장 구분 |
| `content` | 일반 본문 1단 |
| `two-column` | 좌우 2단 본문 |
| `three-column` | 3단 비교 본문 |
| `image` | 이미지 중심 슬라이드 |
| `quote` | 인용문 |
| `closing` | 마무리 |

---

<!-- kind: content -->
<!-- table: middle -->
## 표 정렬

표는 기본적으로 슬라이드 폭의 75%를 사용한다. 표 위치는 `<!-- table: left -->`, `<!-- table: middle -->`, `<!-- table: right -->` 중 하나로 지정한다.

| 항목 | 상태 | 비율 |
| :--- | :---: | ---: |
| 타이틀 | 완료 | 100% |
| 본문 | 진행 | 75% |
| 이미지 | 예정 | 25% |

<p class="note">컬럼 내부 정렬은 Markdown 표 구분선의 `:---`, `:---:`, `---:`로 지정한다.</p>

---

<!-- kind: section -->
# 2. 문서형 슬라이드

---

<!-- kind: content -->
## 1단 본문

1단 본문은 가장 기본적인 문서형 슬라이드다. 제목은 보통 `##`를 사용하고, 본문에는 문단, 목록, 표, 코드블록을 넣을 수 있다.

- 한 슬라이드에는 하나의 메시지를 담는다.
- 목록은 3개에서 5개 정도가 읽기 쉽다.
- 강조가 필요한 단어는 **굵게** 표시한다.

---

<!-- kind: content -->
## 코드 하이라이팅

코드블록은 fence 뒤에 언어 이름을 붙인다. Marp가 언어를 인식하면 테마의 하이라이트 색상을 적용한다.

```python
from pathlib import Path

from present_marp.deck import normalize_deck

markdown = Path("examples/sample.md").read_text(encoding="utf-8")
normalized = normalize_deck(markdown)
```

<p class="note">긴 코드는 별도 문서나 저장소 링크로 분리하는 편이 좋다.</p>

---

<!-- kind: content -->
## 다른 언어 예시

```sql
SELECT kind, COUNT(*) AS slide_count
FROM slides
WHERE deck_id = 'sample'
GROUP BY kind
ORDER BY slide_count DESC;
```

언어 이름을 생략하면 일반 코드블록으로 렌더링된다.

---

<!-- kind: two-column -->
## 2단 본문

<div class="columns">
<div>

### 입력 규칙

- 슬라이드는 `---`로 구분한다.
- 슬라이드 역할은 `kind`로 지정한다.
- 제목 계층은 `#`, `##`, `###`를 사용한다.

</div>
<div>

### 출력 규칙

- Marp front matter는 빌더가 고정한다.
- `kind`는 `_class`로 변환된다.
- 실제 시각 스타일은 CSS 테마에서 관리한다.

</div>
</div>

---

<!-- kind: section -->
# 3. 이미지

---

<!-- kind: image -->
<!-- image: middle -->
## 이미지 중심 슬라이드

![아키텍처 다이어그램](./images/architecture.svg)

<p class="caption">이미지가 주인공인 슬라이드는 제목, 이미지, 짧은 캡션으로 구성한다.</p>

---

<!-- kind: image -->
<!-- image: right -->
## 오른쪽 이미지 배치

![빌드 흐름](./images/build-flow.svg)

<p class="caption">`image` 주석으로 left, middle, right, full 배치를 지정할 수 있다.</p>

---

<!-- kind: two-column -->
## 이미지와 설명을 함께 쓰는 2단

<div class="columns">
<div>

![빌드 흐름](./images/build-flow.svg)

<p class="caption">Markdown에서 PDF까지의 변환 흐름</p>

</div>
<div>

### 처리 단계

1. Markdown 파일을 읽는다.
2. 슬라이드 단위로 분리한다.
3. `kind`를 기준으로 `_class`를 붙인다.
4. Marp CLI로 PDF를 생성한다.

</div>
</div>

---

<!-- kind: two-column -->
## 양쪽 모두 이미지인 2단

<div class="columns">
<div>

![아키텍처 다이어그램](./images/architecture.svg)

<p class="caption">정규화 전후 구조를 한눈에 본다.</p>

</div>
<div>

![빌드 흐름](./images/build-flow.svg)

<p class="caption">빌드 단계와 산출물을 함께 비교한다.</p>

</div>
</div>

---

<!-- kind: three-column -->
## 3단 비교 레이아웃

<div class="columns">
<div>

![아키텍처 다이어그램](./images/architecture.svg)

### 입력

Markdown 원본은 의미와 순서만 가진다.

</div>
<div>

![빌드 흐름](./images/build-flow.svg)

### 처리

정규화 단계에서 슬라이드 역할을 고정한다.

</div>
<div>

![아키텍처 다이어그램](./images/architecture.svg)

### 출력

테마 CSS가 적용된 PDF나 HTML을 만든다.

</div>
</div>

---

<!-- kind: section -->
# 4. 특수 슬라이드

---

<!-- kind: quote -->
> 형식은 작성자가 매번 고민하지 않고, 내용만 채우도록 만든다.

<p class="caption">present-marp 작성 원칙</p>

---

<!-- kind: content -->
## 핵심 지표 강조

<p class="kpi">8</p>

공식 슬라이드 종류는 8개로 제한한다. 종류가 늘어날수록 작성 규칙과 CSS 유지보수 비용도 함께 증가한다.

---

<!-- kind: content -->
<!-- shape: rect x=840 y=180 w=150 h=84 color=#159a88 radius=8 opacity=0.9 -->
<!-- shape: rect x=1010 y=180 w=150 h=84 color=#f06a00 radius=8 opacity=0.9 -->
<!-- shape: circle x=925 y=310 w=72 h=72 color=var(--gold) opacity=0.8 -->
## 도형 배치 예시

`shape` 주석은 슬라이드 좌표를 기준으로 단순 도형을 배치한다.

- `rect`: 사각형
- `circle`: 원
- `x`, `y`, `w`, `h`, `color`, `opacity`, `z` 속성 지원

---

<!-- kind: closing -->
<!-- shape: rect x=0 y=0 w=1280 h=68 color=#e8ecef -->
<!-- shape: rect x=116 y=166 w=54 h=6 color=#159a88 -->
<!-- shape: rect x=170 y=166 w=52 h=6 color=#f06a00 -->
# 감사합니다
## Q&A
