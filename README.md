# manga-sources

漫画源地址列表，从 Mihon / Tachiyomi 生态的扩展仓库索引中提取整理。

## 扩展仓库（安装到 Mihon / Tachiyomi）

| 名称 | 类型 | 地址 |
| --- | --- | --- |
| Keiyoushi | tachiyomi | `https://github.com/keiyoushi/extensions/raw/repo/index.pb` |

> 在 Mihon 中：设置 → 浏览 → 扩展仓库，添加上面的地址。

## 源地址列表

- `sources.md`：从 Keiyoushi `index.pb` 解码出的全部漫画源，按语言分组（源名称 / 地址 / 扩展 / 分级）。
- `sources.csv`：同样的数据，CSV 格式，含镜像地址列。

## 数据说明

- 数据来源：[keiyoushi/extensions](https://github.com/keiyoushi/extensions) 的 `index.pb`。
- 解码依据：[mihonapp/mihon](https://github.com/mihonapp/mihon) 的 `NetworkExtensionStore` protobuf 定义。
- `index.pb` 是 gzip 压缩的 protobuf，解码脚本见 `scripts/decode_index.py`。

## 目录结构

```
.
├── README.md                 # 本说明
├── sources.md                # 全部源地址（按语言分组）
├── sources.csv               # 全部源地址（CSV，含镜像）
└── scripts/
    ├── decode_index.py       # index.pb → JSON/CSV 解码器
    └── gen_markdown.py       # CSV → sources.md 生成器
```
