#!/usr/bin/env python3
"""RustOSpkg 索引生成器:
  1) 扫描根目录 *.rub, 生成机器索引 index.json (rub update 用)
  2) 遍历整棵目录树, 给每个目录生成 http.server 风格的目录列表页 index.html
     (效果等同 python3 -m http.server 的 autoindex: "Index of /..." 三列表格)

不写死任何目录/包名: 每次运行都重新扫描.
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


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    repo = os.environ.get("RUBPKG_REPO", here)
    repo = os.path.abspath(repo)

    # ---------- 1) index.json (machine index, 只扫根目录 *.rub) ----------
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

    # ---------- 2) 每个目录的 autoindex 页 ----------
    def fmt_ts(path):
        return time.strftime("%d-%b-%Y %H:%M", time.localtime(os.path.getmtime(path)))

    STYLE = (
        "body{font-family:monospace,monospace;background:#fff;color:#000;margin:10px}"
        "a{color:#0000ee;text-decoration:underline}"
        "h1{font-size:1.1em;margin:0.4em 0}"
        "table{border-collapse:collapse}"
        "td{padding:0 18px 0 0;white-space:nowrap}"
    )

    def page(rel, rows_html, title_disp):
        return (
            "<!DOCTYPE html>\n<html>\n<head>\n<meta charset=\"utf-8\">\n"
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
            rows.append("<tr><td><a href=\"../\">..</a></td><td></td><td></td></tr>")
        for d in dirnames:
            p = os.path.join(dirpath, d)
            rows.append(
                "<tr><td><a href=\"%s/\">%s/</a></td><td>%s</td><td>-</td></tr>"
                % (d, d, fmt_ts(p))
            )
        for f in sorted(filenames):
            p = os.path.join(dirpath, f)
            rows.append(
                "<tr><td><a href=\"%s\">%s</a></td><td>%s</td><td>%d</td></tr>"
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
