# 젠존제 셋팅 참고

젠존제 셋팅 참고하라구~.
주소: https://fmspalfm-boop.github.io/zzz-setting/

젠레스 존 제로 캐릭터별 W-엔진·디스크·목표 스탯을 휴대폰에서 바로 찾아보는 개인용 페이지.
내용은 세팅 시트(졸업셋팅 / 유치원생 / 악귀 세팅)를 변환한 것이다.

## 구조

```
index.html              화면과 기능 (HTML·CSS·JS 한 파일)
data/settings.json      내용 전체 (시트에서 자동 변환)
images/portraits/       캐릭터 이미지 (시트에 들어 있던 그림)
images/factions/        진영 엠블럼
fonts/pretendard-sub.woff2
icons/                  홈 화면 아이콘, 링크 미리보기 이미지
manifest.webmanifest, sw.js   홈 화면 추가·오프라인용
brand/zzz-mark.png     상단 마크
tools/build_data.py     시트(xlsx) → JSON·이미지 변환기 (원본 "이잘키" 표현은 "졸업"으로 바꿔 넣음)
tools/make_icons.py     마크·키아트로 아이콘과 링크 미리보기 이미지 생성
```

## 시트가 바뀌었을 때 갱신하는 법

1. 최신 세팅 시트(xlsx)를 받는다.
2. `python3 tools/build_data.py "ZZZ 세팅 시트.xlsx" .` 실행
3. 바뀐 `data/`, `images/`를 커밋·push → 1~2분 뒤 반영

시트 구조 전제: 캐릭터 1명 = 4줄 (데이터 줄 → 빈 줄 → 진영 줄 → 이름 줄).
캐릭터 그림은 데이터 줄 A열, 진영 엠블럼은 B열에 붙어 있어야 한다.
열 배치가 바뀌면 `tools/build_data.py` 맨 위 `SHEETS`의 열 매핑만 고치면 된다.

## settings.json 키

| 키 | 뜻 |
|---|---|
| `updated` | 변환한 날짜 |
| `elements` | 속성 목록과 시트 색 (`name`, `color`) — 같은 색 캐릭터들의 5번 디스크 "OO 피해"로 자동 추정 |
| `roles` | 특성 목록 (강공·이상·격파 등) |
| `sheets[]` | 시트별 데이터 |
| `sheets[].id` / `short` / `title` | 시트 구분값 / 탭 이름 / 시트 제목 |
| `sheets[].notes` | 시트 상단 세팅 기준 문장 |
| `sheets[].fields` | 열 키와 시트 머리글 이름 |
| `characters[].name` | 캐릭터 이름 |
| `characters[].color` | 시트의 행 배경색 (화면 강조색으로 그대로 사용) |
| `characters[].element` / `role` | 속성 / 특성 |
| `characters[].faction` / `factionImage` | 진영 이름 / 엠블럼 |
| `characters[].image` | 캐릭터 그림 |
| `characters[].values` | 시트 칸 내용 (키는 아래) |
| `characters[].styles` | 시트에서 굵게·색 글씨였던 칸 |
| `characters[].extra.altPosition` | 진영 줄 옆에 적힌 다른 용도 |

`values` 키: `role` 특성, `skillLevels` 스킬 레벨(평,회,지,특,궁), `position` 포지션, `engines` W-엔진,
`set4` 4세트, `set2` 2세트, `main4`·`main5`·`main6` 디스크 주옵, `subStats` 유효 부옵션,
`keyMindscape` 핵심 돌파, `statTarget` 목표 스탯, `anomalyMastery` 이상 마스터리, `crit` 치명타(치확/치피), `note` 기타.

W-엔진 줄의 `[전엔]`, `[시드]` 같은 꼬리표는 화면에서 태그로 표시된다.

## 주의

- 세팅 내용은 원본 시트 작성자의 자료다. 공개 저장소에 올리면 누구나 볼 수 있다.
- 캐릭터·진영 그림의 권리는 원저작자(게임사, 팬아트 작가)에게 있다.
