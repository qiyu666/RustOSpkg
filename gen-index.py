#!/usr/bin/env python3
"""RustOSpkg 索引生成器: 扫描本目录 *.rub, 生成 index.json + index.html.

用法:
  python3 gen-index.py            # 在脚本所在目录生成
  RUBPKG_REPO=/path/to/repo python3 /anywhere/gen-index.py   # 指定仓库目录

不写死任何包名/包数: 每次运行都重新扫描 *.rub.
添加或修改 .rub 后, 重跑本脚本再提交即可.
"""
import datetime
import glob
import html
import json
import os
import string


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    repo = os.environ.get("RUBPKG_REPO", here)

    entries = []
    for f in sorted(glob.glob(os.path.join(repo, "*.rub"))):
        with open(f, "r", encoding="utf-8") as fh:
            d = json.load(fh)
        entries.append(
            {
                "name": d["name"],
                "version": d.get("version", "0.0.0"),
                "description": d.get("description", ""),
                "depends": d.get("depends", []),
                "manifest": os.path.basename(f),
                "files": d.get("files", []),
            }
        )

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    index = {
        "repo": "qiyu666/RustOSpkg",
        "branch": "main",
        "generated": now,
        "count": len(entries),
        "packages": entries,
    }
    with open(os.path.join(repo, "index.json"), "w", encoding="utf-8") as fh:
        json.dump(index, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    rows = []
    for p in index["packages"]:
        deps = ", ".join(p["depends"]) or "-"
        rows.append(
            "<tr><td><a href='%s'><b>%s</b></a></td><td class='mono'>%s</td>"
            "<td>%s</td><td class='mono'>%s</td><td>%d</td></tr>"
            % (
                p["manifest"],
                html.escape(p["name"]),
                html.escape(p["version"]),
                html.escape(p["description"]),
                html.escape(deps),
                len(p["files"]),
            )
        )

    tmpl = string.Template(
        """<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>RustOSpkg - RustOS 软件包仓库</title>
<style>
 body{font-family:system-ui,-apple-system,sans-serif;margin:2rem auto;max-width:52rem;padding:0 1rem;color:#222;line-height:1.5}
 h1{border-bottom:2px solid #3b6bc4;padding-bottom:.5rem;margin-bottom:.3rem}
 table{border-collapse:collapse;width:100%;margin-top:1rem}
 th,td{border:1px solid #ccc;padding:.45rem .6rem;text-align:left;vertical-align:top}
 th{background:#f0f2f8}
 .mono,code{font-family:ui-monospace,Menlo,monospace}
 a{color:#06c}
 .meta{color:#666;font-size:.9rem}
 footer{margin-top:2rem;color:#888;font-size:.85rem}
</style>
</head>
<body>
<h1>RustOSpkg <span class="meta">· RustOS 软件包仓库</span></h1>
<p class="meta">共 $count 个包 · 索引生成于 $generated (UTC)<br>
机器可读索引: <a href="index.json">index.json</a> · 终端用法: <code>rub update</code> / <code>rub upgrade</code></p>
<table>
<tr><th>包名</th><th>版本</th><th>说明</th><th>依赖</th><th>文件数</th></tr>
$rows
</table>
<footer>更新: 放入/修改 <code>*.rub</code> 与 <code>pkgs/</code> 载荷后, 运行 <code>python3 gen-index.py</code> 重新生成本页与 index.json, 再提交推送.</footer>
</body>
</html>
"""
    )
    page = tmpl.substitute(
        count=str(index["count"]),
        generated=index["generated"],
        rows="\n".join(rows),
    )
    with open(os.path.join(repo, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(page)

    print("generated index.json + index.html (%d packages)" % len(entries))


if __name__ == "__main__":
    main()
