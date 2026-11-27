"""Duplica uma aba de um .xlsx de forma idêntica (estilos, formatação condicional, validações,
comentários, larguras), logo depois da original, com novo nome. Opcionalmente limpa valores
digitados (não fórmulas) em uma lista de intervalos e grava textos novos (título/nota).

Uso: python3 xlsx_dup_sheet.py entrada.xlsx saida.xlsx "Performance Nov26" "Performance Dez26" config.json
config.json = {"limpar": ["H5:AD18", "AB3:AC3"], "valores": {"B1": "Performance ... Dez/26 ..."}}
"""
import json, re, sys, zipfile
sys.path.insert(0, __import__("os").path.dirname(__file__))
from xlsx_write import set_cell, sheet_paths, col_idx


def col_letter(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def expand(rng):
    a, b = rng.split(":")
    c1, r1 = re.match(r"([A-Z]+)(\d+)", a).groups()
    c2, r2 = re.match(r"([A-Z]+)(\d+)", b).groups()
    for r in range(int(r1), int(r2) + 1):
        for c in range(col_idx(c1), col_idx(c2) + 1):
            yield f"{col_letter(c)}{r}"


def main(src, dst, old, new, cfg):
    z = zipfile.ZipFile(src)
    files = {i.filename: [i, z.read(i.filename)] for i in z.infolist()}
    names = list(files)
    paths = sheet_paths(z)
    old_path = paths[old]                      # xl/worksheets/sheet5.xml
    n_sheets = len([p for p in names if re.match(r"xl/worksheets/sheet\d+\.xml$", p)])
    new_num = max(int(re.search(r"sheet(\d+)", p).group(1)) for p in names if re.match(r"xl/worksheets/sheet\d+\.xml$", p)) + 1
    new_path = f"xl/worksheets/sheet{new_num}.xml"

    sheet_xml = files[old_path][1].decode("utf8")
    sheet_xml = sheet_xml.replace(' tabSelected="1"', "")
    # comentários / vml
    old_rels_path = old_path.replace("worksheets/", "worksheets/_rels/") + ".rels"
    ct = files["[Content_Types].xml"][1].decode("utf8")
    if old_rels_path in files:
        rels = files[old_rels_path][1].decode("utf8")
        for target in re.findall(r'Target="([^"]+)"', rels):
            full = "xl/" + target.replace("../", "")
            base, ext = re.match(r"(.*?)(\d*)(\.\w+)$", full).group(1), re.match(r".*(\.\w+)$", full).group(1)
            k = 1
            while f"{base}{k}{ext}" in files:
                k += 1
            new_full = f"{base}{k}{ext}"
            files[new_full] = [zipfile.ZipInfo(new_full), files[full][1]]
            files[new_full][0].compress_type = zipfile.ZIP_DEFLATED
            rels = rels.replace(target, "../" + new_full.replace("xl/", ""))
            if ext == ".xml":
                ctype = re.search(r'<Override PartName="/%s" ContentType="([^"]+)"' % re.escape(full), ct).group(1)
                ct = ct.replace("</Types>", f'<Override PartName="/{new_full}" ContentType="{ctype}"/></Types>')
        nr = new_path.replace("worksheets/", "worksheets/_rels/") + ".rels"
        files[nr] = [zipfile.ZipInfo(nr), rels.encode("utf8")]
        files[nr][0].compress_type = zipfile.ZIP_DEFLATED
    ct = ct.replace("</Types>", f'<Override PartName="/{new_path}" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
    # remove calcChain (Excel recria)
    ct = re.sub(r'<Override PartName="/xl/calcChain.xml"[^>]*/>', "", ct)
    files.pop("xl/calcChain.xml", None)
    files["[Content_Types].xml"][1] = ct.encode("utf8")

    # limpar valores digitados e gravar textos
    for rng in cfg.get("limpar", []):
        for ref in expand(rng):
            m = re.search(r'<c r="%s"[^>]*?(?:/>|>(.*?)</c>)' % ref, sheet_xml, re.S)
            if m and m.group(1) and "<f" not in m.group(1):
                sheet_xml = set_cell(sheet_xml, ref, None)
    for ref, v in cfg.get("valores", {}).items():
        sheet_xml = set_cell(sheet_xml, ref, v)
    files[new_path] = [zipfile.ZipInfo(new_path), sheet_xml.encode("utf8")]
    files[new_path][0].compress_type = zipfile.ZIP_DEFLATED

    # workbook rels
    wrels = files["xl/_rels/workbook.xml.rels"][1].decode("utf8")
    wrels = re.sub(r'<Relationship Id="rId\d+" Type="[^"]*calcChain"[^>]*/>', "", wrels)
    rid = "rId" + str(max(int(x) for x in re.findall(r'Id="rId(\d+)"', wrels)) + 1)
    wrels = wrels.replace("</Relationships>", f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{new_num}.xml"/></Relationships>')
    files["xl/_rels/workbook.xml.rels"][1] = wrels.encode("utf8")

    # workbook: inserir aba após a original e ajustar localSheetId
    wb = files["xl/workbook.xml"][1].decode("utf8")
    sheets = re.findall(r'<sheet name="[^"]+" sheetId="\d+" r:id="rId\d+"/>', wb)
    pos = [i for i, s in enumerate(sheets) if f'name="{old}"' in s][0]
    new_id = max(int(x) for x in re.findall(r'sheetId="(\d+)"', wb)) + 1
    tag = f'<sheet name="{new}" sheetId="{new_id}" r:id="{rid}"/>'
    wb = wb.replace(sheets[pos], sheets[pos] + tag, 1)

    def shift(m):
        i = int(m.group(1))
        return f'localSheetId="{i + 1 if i > pos else i}"'
    wb = re.sub(r'localSheetId="(\d+)"', shift, wb)
    # filtro da aba nova
    fm = re.search(r"<definedName name=\"_xlnm._FilterDatabase\" localSheetId=\"%d\" hidden=\"1\">'%s'!([^<]+)</definedName>" % (pos, re.escape(old)), wb)
    if fm:
        wb = wb.replace("</definedNames>", f"<definedName name=\"_xlnm._FilterDatabase\" localSheetId=\"{pos + 1}\" hidden=\"1\">'{new}'!{fm.group(1)}</definedName></definedNames>")
    if "fullCalcOnLoad" not in wb:
        wb = wb.replace("<calcPr ", '<calcPr fullCalcOnLoad="1" ', 1)
    files["xl/workbook.xml"][1] = wb.encode("utf8")

    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as out:
        for name, (info, data) in files.items():
            out.writestr(info, data)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {})
