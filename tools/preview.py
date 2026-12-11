"""공개 전 확인용: site/index.html에 dash.json · geo.json · 공통 파일(npf.css · npf.js · npf-app.js)을 넣은
한 파일짜리 미리보기를 만든다(외부 글꼴 · 라이브러리 주소는 그대로 둠).
사용: python3 tools/preview.py <출력 경로>
"""
import json, re, sys

SITE = "site/"
h = open(SITE + "index.html", encoding="utf-8").read()
d = json.load(open(SITE + "data/dash.json", encoding="utf-8"))
cov = d["permits"].get("coverage", {})
done, tot = sum(v[0] for v in cov.values()), sum(v[1] for v in cov.values()) or 1
note = ("건축 인허가는 전국 수집을 마쳤고 매일 바뀐 대장만 다시 받습니다." if d["permits"].get("complete") else
        f"건축 인허가는 전국 동·리 단위를 매일 나눠 도는 첫 바퀴 중({done / tot * 100:.0f}%, {done:,}/{tot:,} 단위)이라 아직 돌지 않은 지역은 빠져 있습니다.")
draft = (f'<div class="draft" role="note"><b>공개 전 시안</b><span>모든 칸이 원출처에서 자동으로 받은 실제 값입니다. {note} '
         f'제도·일정과 용량(MW)은 공개 보도·보고서를 매일 다시 검색해 갱신합니다.</span></div>')


def local(path):
    text = open(SITE + path.lstrip("/").split("?")[0], encoding="utf-8").read()
    return text.replace("</", "<\\/") if path.split("?")[0].endswith(".js") else text


# 사이트 안 파일(/npf.css 등)은 미리보기 한 파일 안으로. 아이콘 · 주소 표시용 링크는 미리보기에 필요 없어 뺀다.
h = re.sub(r'<link rel="stylesheet" href="(/[^"]+)">', lambda m: "<style>\n" + local(m.group(1)) + "\n</style>", h)
h = re.sub(r'<link rel="(?:icon|apple-touch-icon|canonical|manifest)"[^>]*>\n?', "", h)
deferred = []
h = re.sub(r'<script src="(/[^"]+)" defer></script>\n?', lambda m: deferred.append(local(m.group(1))) or "", h)

data = ("<script>window.DASH=" + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        + ";\nwindow.GEO_DATA=" + open(SITE + "data/geo.json", encoding="utf-8").read().strip().replace("</", "<\\/") + ";</script>\n")
for need in ("<!--DRAFT-->", "<script>\nconst $=", "</body>"):
    if need not in h:
        raise SystemExit(f"preview: index.html 에서 '{need.strip()}' 자리를 못 찾음")
h = h.replace("<!--DRAFT-->", draft, 1)
h = h.replace("<script>\nconst $=", data + "<script>\nconst $=", 1)
# defer 로 읽던 공통 스크립트는 본문이 다 그려진 뒤(본문 끝)에 둔다
h = h.replace("</body>", "".join(f"<script>\n{s}\n</script>\n" for s in deferred) + "</body>", 1)
out = sys.argv[1] if len(sys.argv) > 1 else "preview.html"
open(out, "w", encoding="utf-8").write(h)
print("preview", out, len(h))
