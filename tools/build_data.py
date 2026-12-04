"""ZZZ 세팅 시트(xlsx) → data/settings.json + images/ 변환기.

사용법:  python3 build_data.py <시트.xlsx> <저장소 폴더>
시트 구조(캐릭터 1명 = 4줄): 데이터 줄 → (빈 줄) → 진영 줄 → 이름 줄
"""
import collections, datetime, hashlib, io, json, re, sys
from pathlib import Path

import openpyxl
from PIL import Image

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])

# 시트별 열 → JSON 키. 라벨은 시트 머리글에서 그대로 가져온다.
SHEETS = [
    {"name": "세팅", "id": "graduate", "short": "졸업셋팅", "title_cell": "B1", "notes_cell": "B3",
     "header_row": 4,
     "columns": {"C": "role", "D": "skillLevels", "E": "position", "F": "engines",
                 "G": "set4", "H": "set2", "I": "main4", "J": "main5", "K": "main6",
                 "L": "subStats", "M": "keyMindscape", "N": "statTarget", "O": "crit", "P": "note"},
     "faction_row_columns": {"E": "altPosition"}},
    {"name": "응애", "id": "newbie", "short": "유치원생", "title_cell": "B1", "notes_cell": "B3",
     "header_row": 4,
     "columns": {"C": "role", "D": "skillLevels", "E": "engines", "F": "set4", "G": "set2",
                 "H": "main4", "I": "main5", "J": "main6", "K": "subStats",
                 "L": "statTarget", "M": "anomalyMastery", "N": "crit", "O": "note"},
     "faction_row_columns": {}},
    {"name": "악귀", "id": "whale", "short": "악귀", "title_cell": "A1", "notes_cell": "A4",
     "header_row": 5,
     "columns": {"B": "set4", "C": "set2", "D": "statTarget", "E": "crit", "F": "note"},
     "faction_row_columns": {}},
]
# 화면에 보일 표현 바꾸기 (원본 시트 표현 → 앱 표현)
TEXT_REPLACE = [("이잘키 세팅", "졸업셋팅"), ("이잘키", "졸업")]
MAIN_LABELS = {"main4": "4번", "main5": "5번", "main6": "6번"}
ELEMENT_WORDS = ["물리", "불", "얼음", "전기", "에테르", "바람"]


def text(v):
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    s = str(v).replace("\r", "")
    s = "\n".join(line.strip() for line in s.split("\n"))
    for old, new in TEXT_REPLACE:
        s = s.replace(old, new)
    return s.strip()


def rgb(cell):
    if cell.fill is None or cell.fill.fill_type != "solid":
        return None
    c = cell.fill.fgColor.rgb
    return "#" + c[-6:] if isinstance(c, str) and len(c) >= 6 else None


def style(cell):
    st = {}
    if cell.font is not None and cell.font.b:
        st["bold"] = True
    col = cell.font.color.rgb if cell.font is not None and cell.font.color is not None else None
    if isinstance(col, str) and col[-6:] not in ("000000",):
        st["color"] = "#" + col[-6:]
    return st


def save_image(raw, folder, size):
    img = Image.open(io.BytesIO(raw))
    img = img.convert("RGBA")
    img.thumbnail((size, size), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "WEBP", quality=82, method=6)
    data = buf.getvalue()
    name = hashlib.sha1(data).hexdigest()[:12] + ".webp"
    path = OUT / "images" / folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return f"images/{folder}/{name}"


def main():
    wb = openpyxl.load_workbook(SRC)
    sheets_out = []
    color_element_votes = collections.defaultdict(collections.Counter)
    name_element = {}

    for cfg in SHEETS:
        ws = wb[cfg["name"]]
        images = {(im.anchor._from.row + 1, im.anchor._from.col): im for im in ws._images}
        hr = cfg["header_row"]
        fields = []
        for col, key in cfg["columns"].items():
            label = text(ws[f"{col}{hr}"].value) or MAIN_LABELS.get(key, key)
            if key in MAIN_LABELS:
                label = MAIN_LABELS[key]
            fields.append({"key": key, "label": label.replace("\n", " ")})

        chars = []
        for r in range(hr + 1, ws.max_row + 1):
            name = text(ws.cell(r, 1).value)
            if not name or any(ws.cell(r, c).value for c in range(2, ws.max_column + 1)):
                continue
            data_row = r - 3
            values, styles = {}, {}
            for col, key in cfg["columns"].items():
                cell = ws[f"{col}{data_row}"]
                t = text(cell.value)
                if t:
                    values[key] = t
                    st = style(cell)
                    if st:
                        styles[key] = st
            extra = {}
            for col, key in cfg["faction_row_columns"].items():
                t = text(ws[f"{col}{r - 1}"].value)
                if t:
                    extra[key] = t
            first_col = list(cfg["columns"])[0]
            color = rgb(ws[f"{first_col}{data_row}"]) or rgb(ws.cell(r, 1))
            ch = {"name": name, "color": color}
            faction = text(ws.cell(r - 1, 2).value)
            if faction:
                ch["faction"] = faction.replace("\n", " ")
            portrait = images.get((data_row, 0))
            if portrait:
                ch["image"] = save_image(portrait._data(), "portraits", 320)
            emblem = images.get((data_row, 1))
            if emblem:
                ch["factionImage"] = save_image(emblem._data(), "factions", 128)
            ch["values"] = values
            if styles:
                ch["styles"] = styles
            if extra:
                ch["extra"] = extra
            chars.append(ch)

            m = re.search(r"(" + "|".join(ELEMENT_WORDS) + r") 피해", values.get("main5", ""))
            if m and cfg["id"] != "newbie":
                color_element_votes[color][m.group(1)] += 1

        sheets_out.append({
            "id": cfg["id"], "short": cfg["short"],
            "title": text(ws[cfg["title_cell"]].value),
            "notes": [n for n in text(ws[cfg["notes_cell"]].value).split("\n") if n],
            "fields": fields, "characters": chars,
        })

    # 색 → 속성: 같은 색 캐릭터들의 5번 디스크 'OO 피해'로 추정
    color_element = {c: v.most_common(1)[0][0] for c, v in color_element_votes.items()}
    for s in sheets_out:
        if s["id"] == "newbie":
            continue
        for ch in s["characters"]:
            el = color_element.get(ch["color"])
            if el:
                ch["element"] = el
                name_element.setdefault(ch["name"], el)
    for s in sheets_out:
        for ch in s["characters"]:
            if "element" not in ch and ch["name"] in name_element:
                ch["element"] = name_element[ch["name"]]

    # 시트에 없는 특성·진영은 다른 시트의 같은 캐릭터에서 채운다 (악귀 시트용)
    ref = {}
    for s in sheets_out:
        for ch in s["characters"]:
            r = ref.setdefault(ch["name"], {})
            if ch["values"].get("role"):
                r.setdefault("role", ch["values"]["role"])
            for k in ("faction", "factionImage"):
                if ch.get(k):
                    r.setdefault(k, ch[k])
    for s in sheets_out:
        for ch in s["characters"]:
            r = ref.get(ch["name"], {})
            ch["role"] = ch["values"].get("role") or r.get("role", "")
            for k in ("faction", "factionImage"):
                if not ch.get(k) and r.get(k):
                    ch[k] = r[k]

    elements = []
    for el in ELEMENT_WORDS:
        colors = [c for c, e in color_element.items() if e == el]
        if colors:
            elements.append({"name": el, "color": colors[0]})
    roles = []
    for s in sheets_out:
        for ch in s["characters"]:
            r = ch["values"].get("role")
            if r and r not in roles:
                roles.append(r)

    out = {
        "updated": datetime.date.today().isoformat(),
        "elements": elements,
        "roles": roles,
        "sheets": sheets_out,
    }
    (OUT / "data").mkdir(parents=True, exist_ok=True)
    (OUT / "data" / "settings.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for s in sheets_out:
        print(s["id"], len(s["characters"]), "명", sum(1 for c in s["characters"] if "image" in c), "이미지")
    print("elements", elements)
    print("roles", roles)
    unknown = [c for c in color_element_votes if c not in color_element]
    print("color→element", color_element, "unmapped", unknown)


if __name__ == "__main__":
    main()
