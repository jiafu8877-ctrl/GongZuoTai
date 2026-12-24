# 活画布工厂 · 给任何 AI 的第一页

你正在 `jiafu8877-ctrl/GongZuoTai`。这不是普通 Android 仓库。

1. **立刻读** [`skills/hobby-workbench-pipeline/SKILL.md`](skills/hobby-workbench-pipeline/SKILL.md) 和 [`skills/hobby-workbench-pipeline/portable.md`](skills/hobby-workbench-pipeline/portable.md)。
2. **文件优先于聊天记忆。** 上一轮对话、本机印象、agent transcript 不算工作流。
3. 只改用户点名的工程目录。名字像的兄弟文件夹禁止碰。
4. 生成前 `python3 scripts/sync_ledger.py pull`。每套完毕必须把 `ledger/apps.json` push 回 **main**。
5. B 面和协议模板在 `skills/hobby-workbench-pipeline/donor/` 与 `legal/`，不要再去某台电脑的 Downloads 里找 YJVehicle。
6. **不要打包。** 对照表齐了：冻结 applicationId，用固定话术请用户手动 assembleOtherRelease（路径+包名+版本+命令）。APK 出现后先 aapt 对包名，对齐再截图、出五张 1080×1920 商店图、写一句话（≤15 字）和详情介绍。
7. **对照表有缺必须提醒。** 只认 `DELIVER/INTAKE.md` 一张。每轮把还标「缺」的项贴出来。不准只写文件不说话。
8. **主顺序只在** `skills/hobby-workbench-pipeline/SKILL.md` 的 0–9。其它 md 是细则，不要另写一套步骤。

开工咒语（用户可贴）：

```
按 GongZuoTai 仓库 skills/hobby-workbench-pipeline 跑。
先读 SKILL.md 和 portable.md。文件优先于任何聊天记忆。
只改我点名的工程目录。
```
