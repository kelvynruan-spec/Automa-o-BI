"""Grava valores em células de um .xlsx mexendo só no XML dessas células.
Preserva estilos, formatação condicional, validações, fórmulas e tudo o mais.

Uso:
  python3 xlsx_write.py entrada.xlsx saida.xlsx valores.json
valores.json = {"Nome da aba": {"Q5": 123.45, "B2": "texto", "R5": null}}
  número -> valor numérico | texto -> inlineStr | null -> limpa o valor (mantém estilo)
Não toca em células com fórmula (recusa e avisa).
"""
import json, re, sys, zipfile
from xml.sax.saxutils import escape


def col_idx(ref):
    letters = re.match(r"[A-Z]+", ref).group(0)
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n


def sheet_paths(z):
    wb = z.read("xl/workbook.xml").decode("utf8")
    rels = z.read("xl/_rels/workbook.xml.rels").decode("utf8")
    rid_target = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="([^"]+)"', rels))
    rid_target.update({a: b for b, a in re.findall(r'Target="([^"]+)"[^>]*Id="(rId\d+)"', rels)})
    out = {}
    for name, rid in re.findall(r'<sheet name="([^"]+)" sheetId="\d+" r:id="(rId\d+)"', wb):
        name = name.replace("&amp;", "&")
        out[name] = "xl/" + rid_target[rid].lstrip("/").replace("xl/", "")
    return out


def build_cell(ref, style, value):
    s = f' s="{style}"' if style else ""
    if value is None:
        return f'<c r="{ref}"{s}/>'
    if isinstance(value, (int, float)):
        return f'<c r="{ref}"{s}><v>{repr(float(value)) if isinstance(value, float) else value}</v></c>'
    return f'<c r="{ref}"{s} t="inlineStr"><is><t>{escape(str(value))}</t></is></c>'


def set_cell(xml, ref, value):
    row = int(re.search(r"\d+", ref).group(0))
    cell_re = re.compile(r'<c r="%s"(?P<attrs>[^>]*?)(?:/>|>(?P<body>.*?)</c>)' % ref, re.S)
    m = cell_re.search(xml)
    if m:
        if m.group("body") and "<f" in m.group("body"):
            raise ValueError(f"{ref} tem fórmula — não sobrescrevo")
        sm = re.search(r's="(\d+)"', m.group("attrs"))
        new = build_cell(ref, sm.group(1) if sm else None, value)
        return xml[: m.start()] + new + xml[m.end():]
    # célula não existe: inserir na linha, na posição certa
    row_re = re.compile(r'<row r="%d"(?P<attrs>[^>]*?)(?:/>|>(?P<body>.*?)</row>)' % row, re.S)
    rm = row_re.search(xml)
    new = build_cell(ref, None, value)
    if not rm:
        raise ValueError(f"linha {row} não existe na aba — não crio linhas novas")
    body = rm.group("body") or ""
    cells = list(re.finditer(r'<c r="([A-Z]+)\d+"', body))
    pos = len(body)
    for c in cells:
        if col_idx(c.group(1)) > col_idx(ref):
            pos = c.start()
            break
    body = body[:pos] + new + body[pos:]
    full = f'<row r="{row}"{rm.group("attrs")}>{body}</row>'
    return xml[: rm.start()] + full + xml[rm.end():]


def main(src, dst, values):
    with zipfile.ZipFile(src) as z:
        paths = sheet_paths(z)
        files = {i.filename: (i, z.read(i.filename)) for i in z.infolist()}
    for sheet, cells in values.items():
        p = paths[sheet]
        xml = files[p][1].decode("utf8")
        for ref, v in cells.items():
            xml = set_cell(xml, ref, v)
        files[p] = (files[p][0], xml.encode("utf8"))
    # força recálculo ao abrir e remove cache de cálculo
    wb_info, wb = files["xl/workbook.xml"]
    wbs = wb.decode("utf8")
    if "fullCalcOnLoad" not in wbs:
        wbs = wbs.replace("<calcPr ", '<calcPr fullCalcOnLoad="1" ', 1)
    files["xl/workbook.xml"] = (wb_info, wbs.encode("utf8"))
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as out:
        for name, (info, data) in files.items():
            out.writestr(info, data)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])))
