"""drawio 의 모든 탭을 세로로 이어 붙인 한 페이지짜리 drawio 를 만든다 (한 장 PNG/SVG 내보내기용).
사용: python3 -I combine_pages.py <입력.drawio> <출력.drawio>"""
import sys
import xml.etree.ElementTree as ET

src, dst = sys.argv[1], sys.argv[2]
root = ET.parse(src).getroot()
GAP = 120
cells_out, y_off, width = [], 0, 0
for pi, d in enumerate(root.findall("diagram")):
    model = d.find("mxGraphModel")
    pw, ph = int(float(model.get("pageWidth", 1600))), int(float(model.get("pageHeight", 1000)))
    width = max(width, pw)
    # 탭 제목 띠
    cells_out.append(ET.Element("mxCell", {
        "id": f"p{pi}_title", "value": f"{pi + 1}. {d.get('name')}", "vertex": "1", "parent": "1",
        "style": "text;html=1;fontSize=34;fontStyle=1;align=left;verticalAlign=middle;fillColor=#333333;fontColor=#ffffff;spacingLeft=20;"}))
    g = ET.SubElement(cells_out[-1], "mxGeometry", {"x": "0", "y": str(y_off), "width": str(pw), "height": "70", "as": "geometry"})
    y_off += 90
    for c in model.find("root").findall("mxCell"):
        cid = c.get("id")
        if cid in ("0", "1"):
            continue
        n = ET.fromstring(ET.tostring(c))
        n.set("id", f"p{pi}_{cid}")
        par = n.get("parent")
        n.set("parent", "1" if par in (None, "0", "1") else f"p{pi}_{par}")
        for k in ("source", "target"):
            if n.get(k):
                n.set(k, f"p{pi}_{n.get(k)}")
        geo = n.find("mxGeometry")
        if geo is not None and par in (None, "0", "1"):
            if n.get("edge") == "1":
                for pt in geo.iter("mxPoint"):
                    if pt.get("as") != "offset" and pt.get("y") is not None:
                        pt.set("y", str(float(pt.get("y")) + y_off))
            else:
                geo.set("y", str(float(geo.get("y", 0)) + y_off))
        cells_out.append(n)
    y_off += ph + GAP
mx = ET.Element("mxfile", {"host": "app.diagrams.net", "agent": "claude-code"})
dg = ET.SubElement(mx, "diagram", {"id": "all", "name": "전체 (탭 3개 합침)"})
gm = ET.SubElement(dg, "mxGraphModel", {"grid": "0", "page": "1", "pageWidth": str(width), "pageHeight": str(y_off)})
rt = ET.SubElement(gm, "root")
ET.SubElement(rt, "mxCell", {"id": "0"})
ET.SubElement(rt, "mxCell", {"id": "1", "parent": "0"})
for c in cells_out:
    rt.append(c)
ET.ElementTree(mx).write(dst, encoding="utf-8", xml_declaration=False)
print("combined", len(cells_out), "cells, size", width, y_off)
