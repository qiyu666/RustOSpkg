# RustOSpkg

<https://pkg.aiit.us.ci>

RustOS 软件包仓库 — 供终端里 `rub update` / `rub upgrade` 在线刷新与升级。

## 结构

- `*.rub`       包清单 (JSON: name/version/description/depends/files)
- `pkgs/`       包载荷 (二进制与脚本, 与清单里 files[].src 对应)
- `index.json`  机器索引 (rub update 读取)
- `index.html`  目录页 (浏览器看)
- `gen-index.py` 索引生成器 (扫描 *.rub, 动态生成上面两个, 不写死包名)

## 添加 / 更新一个包

1. 放入 `xxx.rub` 清单与 `pkgs/xxx/...` 载荷
2. `python3 gen-index.py`   # 重新生成 index.json + index.html
3. `git add -A && git commit -m "xxx" && git push`

## 终端里使用 (RustOS)

```
rub update     # 从本仓库刷新本地 RUB_REPO (拉新包/新版本的 .rub 与载荷)
rub upgrade    # 刷新后, 升级已安装且本地有新版本的包
```

默认在线地址: `https://raw.githubusercontent.com/qiyu666/RustOSpkg/main/index.json`
(可用环境变量 `RUB_UPDATE_URL` 覆盖, 指向任意 index.json)
