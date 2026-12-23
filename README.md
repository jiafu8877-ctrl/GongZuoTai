# 活画布工厂工作台

仓库：<https://github.com/jiafu8877-ctrl/GongZuoTai>

流水线每生成一套应用，就把**品类 / 几何课 / 底栏 IA** 写进 `ledger/apps.json`。工作台连上这份台账，用来看已经做过什么，下一套不再做成同类型。

## 打开工作台

```bash
cd /Users/mac/canvas-factory
python3 -m http.server 8765
```

浏览器打开 <http://127.0.0.1:8765/workbench/>  
页面会默认拉取本仓库的 `ledger/apps.json`。

也可在 GitHub 打开：<https://github.com/jiafu8877-ctrl/GongZuoTai/blob/main/workbench/index.html>

## 流水线生成后必须同步

```bash
python3 scripts/sync_ledger.py connect --owner jiafu8877-ctrl --repo GongZuoTai --token ghp_xxx
python3 scripts/sync_ledger.py pull

python3 scripts/sync_ledger.py append --json '{
  "batch_id": "2026-w52-canvas",
  "slot": "A",
  "desktop_name": "榫卯尺寸台",
  "home_title": "榫卯尺寸台",
  "category": "木工榫卯",
  "geometry_class": "joinery_fit",
  "ia": "workbench_5",
  "tools": ["榫头尺寸", "过盈配合", "楔角"],
  "submit_week": "2026-W01"
}'
```

或一整批：`python3 scripts/sync_ledger.py append --from-batch /path/to/batch-spec.yaml`

闸：品类已占用、几何课是原机七课、一批里 `workbench_5` 超过 2，脚本会失败，不会写进 GitHub。

Token 放 `.github-remote.json`（已 gitignore），不要提交。

## 文件

| 路径 | 作用 |
|------|------|
| `ledger/apps.json` | 台账（唯一真相） |
| `workbench/index.html` | 工作台 |
| `scripts/sync_ledger.py` | pull / push / append |
