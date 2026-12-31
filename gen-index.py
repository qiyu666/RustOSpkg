#!/usr/bin/env python3
"""RustOSpkg 索引生成器:
  1) 扫描根目录 *.rub, 生成机器索引 index.json (rub update 用)
  2) 遍历整棵目录树, 给每个目录生成 http.server 风格的目录列表页 index.html
     (效果等同 python3 -m http.server 的 autoindex: "Index of /..." 三列表格)

不写死任何目录/包名: 每次运行都重新扫描.
布局: 包按首字母分类, 36 个夹 a-z + 0-9:
  <首字母>/<包名>.rub   清单
  <首字母>/<包名>/...   载荷 (与清单 files[].src 一致)
生成器保证 36 个首字母夹都存在 (空夹放 .gitkeep), 新包按 name[0] 归位.
用法:
  python3 gen-index.py            # 在脚本所在目录
  RUBPKG_REPO=/path/to/repo python3 /anywhere/gen-index.py
添加/修改 .rub 与 pkgs/ 后, 重跑本脚本再提交推送即可.
"""
import datetime
import glob
import json
import os
import time


FIRST_CHARS = [chr(c) for c in range(ord("a"), ord("z") + 1)] + [str(d) for d in range(10)]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    repo = os.environ.get("RUBPKG_REPO", here)
    repo = os.path.abspath(repo)

    # 保证 36 个首字母夹存在 (a-z + 0-9), 空夹放 .gitkeep
    for fc in FIRST_CHARS:
        d = os.path.join(repo, fc)
        os.makedirs(d, exist_ok=True)
        if not os.listdir(d):
            with open(os.path.join(d, ".gitkeep"), "w") as fh:
                fh.write("")

    # ---------- 1) index.json (machine index, 扫 <首字母>/*.rub, 不写死包名) ----------
    entries = []
    for f in sorted(glob.glob(os.path.join(repo, "[a-z0-9]", "*.rub"))):
        with open(f, "r", encoding="utf-8") as fh:
            d = json.load(fh)
        entries.append(
            {
                "name": d["name"],
                "version": d.get("version", "0.0.0"),
                "description": d.get("description", ""),
                "depends": d.get("depends", []),
                "manifest": os.path.relpath(f, repo),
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

    # ---------- 2) 每个目录的 autoindex 页 ----------
    def fmt_ts(path):
        return time.strftime("%d-%b-%Y %H:%M", time.localtime(os.path.getmtime(path)))

    STYLE = (
        "body{font-family:ui-monospace,Menlo,Consolas,monospace;background:#fff;color:#000;margin:10px;font-size:15px}"
        "a{color:#0000ee;text-decoration:underline}"
        "h1{font-size:1.05em;margin:.4em 0}"
        "table{border-collapse:collapse;max-width:100%}"
        "td{padding:4px 16px 4px 0;white-space:nowrap}"
        "td.d{text-align:right}"
        "@media(max-width:600px){"
        "body{font-size:14px;margin:6px}"
        "h1{font-size:1em}"
        "td{padding:6px 8px 6px 0}"
        "td.d{display:none}"
        "}"
    )

    def page(rel, rows_html, title_disp):
        return (
            "<!DOCTYPE html>\n<html>\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            "<title>Index of " + title_disp + "</title>\n"
            "<style>" + STYLE + "</style>\n</head>\n<body>\n"
            "<h1>Index of " + title_disp + "</h1>\n"
            "<table>\n" + rows_html + "\n</table>\n</body>\n</html>\n"
        )

    n_html = 0
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = sorted(d for d in dirnames if d != ".git")
        rel = os.path.relpath(dirpath, repo)
        if rel == ".":
            rel = ""
        disp = "/" + (rel + "/" if rel else "")
        rows = []
        if rel:
            rows.append("<tr><td><a href=\"../\">..</a></td><td class=\"d\"></td><td></td></tr>")
        for d in dirnames:
            p = os.path.join(dirpath, d)
            rows.append(
                "<tr><td><a href=\"%s/\">%s/</a></td><td class=\"d\">%s</td><td>-</td></tr>"
                % (d, d, fmt_ts(p))
            )
        for f in sorted(filenames):
            p = os.path.join(dirpath, f)
            rows.append(
                "<tr><td><a href=\"%s\">%s</a></td><td class=\"d\">%s</td><td>%d</td></tr>"
                % (f, f, fmt_ts(p), os.path.getsize(p))
            )
        with open(os.path.join(dirpath, "index.html"), "w", encoding="utf-8") as fh:
            fh.write(page(rel, "\n".join(rows), disp))
        n_html += 1

    print(
        "generated index.json (%d packages) + %d directory pages"
        % (len(entries), n_html)
    )


if __name__ == "__main__":
    main()
