import csv
import gzip
import json
import sys
from pathlib import Path


def read_varint(buf, pos):
    result = 0
    shift = 0
    while True:
        byte = buf[pos]
        pos += 1
        result |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return result, pos
        shift += 7


def parse(buf):
    fields = {}
    pos = 0
    while pos < len(buf):
        key, pos = read_varint(buf, pos)
        number, wire = key >> 3, key & 7
        if wire == 0:
            value, pos = read_varint(buf, pos)
        elif wire == 2:
            length, pos = read_varint(buf, pos)
            value = buf[pos:pos + length]
            pos += length
        elif wire == 1:
            value = buf[pos:pos + 8]
            pos += 8
        elif wire == 5:
            value = buf[pos:pos + 4]
            pos += 4
        else:
            raise ValueError(f"unsupported wire type {wire} at {pos}")
        fields.setdefault(number, []).append(value)
    return fields


def text(fields, number, default=""):
    values = fields.get(number)
    return values[0].decode("utf-8") if values else default


def number_field(fields, number, default=0):
    values = fields.get(number)
    return values[0] if values else default


WARNINGS = {0: "UNSPECIFIED", 1: "SAFE", 2: "MIXED", 3: "NSFW"}


def main(src, out_dir):
    raw = Path(src).read_bytes()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    store = parse(raw)
    contact = parse(store[4][0]) if 4 in store else {}
    meta = {
        "name": text(store, 1),
        "badgeLabel": text(store, 2),
        "signingKey": text(store, 3),
        "website": text(contact, 1),
        "discord": text(contact, 2),
        "iconUrl": text(store, 5),
        "extensionListUrl": text(store, 102),
    }
    extensions = []
    if 101 in store:
        ext_list = parse(store[101][0])
        for ext_raw in ext_list.get(1, []):
            ext = parse(ext_raw)
            res = parse(ext[3][0]) if 3 in ext else {}
            sources = []
            for src_raw in ext.get(8, []):
                source = parse(src_raw)
                sources.append({
                    "id": number_field(source, 1),
                    "name": text(source, 2),
                    "lang": text(source, 3),
                    "homeUrl": text(source, 4),
                    "mirrorUrls": [m.decode("utf-8") for m in source.get(5, [])],
                })
            extensions.append({
                "name": text(ext, 1),
                "package": text(ext, 2),
                "apkUrl": text(res, 1),
                "iconUrl": text(res, 2),
                "lib": text(ext, 4),
                "versionCode": number_field(ext, 5),
                "version": text(ext, 6),
                "contentWarning": WARNINGS.get(number_field(ext, 7), "?"),
                "sources": sources,
            })
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.json").write_text(
        json.dumps({"meta": meta, "extensions": extensions}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    rows = []
    for ext in extensions:
        for source in ext["sources"]:
            rows.append([source["lang"], source["name"], source["homeUrl"],
                         " ".join(source["mirrorUrls"]), ext["contentWarning"],
                         ext["name"], ext["package"]])
    rows.sort(key=lambda r: (r[0], r[1].lower()))
    with open(out / "sources.csv", "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.writer(fh)
        writer.writerow(["lang", "source", "homeUrl", "mirrors", "contentWarning", "extension", "package"])
        writer.writerows(rows)
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    print(f"extensions={len(extensions)} sources={len(rows)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
