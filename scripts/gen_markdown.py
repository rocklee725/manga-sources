import csv
import sys
from collections import defaultdict


def main(csv_path, out_path):
    rows = []
    with open(csv_path, encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            rows.append(row)

    by_lang = defaultdict(list)
    for row in rows:
        by_lang[row["lang"]].append(row)

    lines = [
        "# 漫画源地址列表",
        "",
        "> 数据来源：[Keiyoushi](https://keiyoushi.github.io) 扩展仓库索引 `index.pb`（Mihon / Tachiyomi 生态）。",
        f"> 共 {len(set(r['extension'] for r in rows))} 个扩展、{len(rows)} 个源地址。",
        "",
        "---",
        "",
    ]

    for lang in sorted(by_lang):
        group = sorted(by_lang[lang], key=lambda r: r["source"].lower())
        lines.append(f"## {lang}")
        lines.append("")
        lines.append("| 源名称 | 地址 | 扩展 | 分级 |")
        lines.append("| --- | --- | --- | --- |")
        for row in group:
            name = row["source"].replace("|", "\\|")
            url = row["homeUrl"].replace("|", "\\|")
            ext = row["extension"].replace("|", "\\|")
            warning = row["contentWarning"]
            lines.append(f"| {name} | {url} | {ext} | {warning} |")
        lines.append("")

    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print(f"wrote {out_path} with {len(rows)} sources across {len(by_lang)} langs")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
