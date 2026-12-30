# 活画布工厂 · 给任何 AI 的第一页

你正在 `jiafu8877-ctrl/GongZuoTai`。这不是普通 Android 仓库。

1. **立刻读** [`skills/hobby-workbench-pipeline/SKILL.md`](skills/hobby-workbench-pipeline/SKILL.md) 和 [`skills/hobby-workbench-pipeline/portable.md`](skills/hobby-workbench-pipeline/portable.md)。
2. **文件优先于聊天记忆。** 上一轮对话、本机印象、agent transcript 不算工作流。
3. 只改用户点名的工程目录。名字像的兄弟文件夹禁止碰。
4. 生成前 `python3 scripts/sync_ledger.py pull`。每套完毕必须把 `ledger/apps.json` push 回 **main**。
5. B 面和协议模板在 `skills/hobby-workbench-pipeline/donor/` 与 `legal/`，不要再去某台电脑的 Downloads 里找 YJVehicle。
6. **商店包不要打。** 审核用 `install_for_qa.py`：有 adb 真机就自己装；没有就开已有模拟器再装。禁止等用户 Studio Run。禁止 `assembleOtherRelease` / `bundle*`。本对话审核通过后**等用户验收**。用户明文验收通过才出五张 1080×1920 商店图、写一句话（≤15 字）和详情介绍：**小米**默认走 `--style bento`（5 屏暗色微光 Bento 科技海报，自动裁状态栏、无应用名、过广告法违禁词闸）；**vivo**沿用铁道模型排版壳（顶 Chip + 大标题/副文 + 中间真机框，背景切合本包品类内容，禁止套上一套的天、禁止非彩虹包用七色虹条）。**`kGateUrl` 和 `kEntryUrl` 等应用出完商店五图之后再让用户填入并密封**（不挡审核与五图，密封完再告诉用户自己 `assembleOtherRelease`）。用户没验收不准拍商店图。**五图之后、问验收完毕之前**，按 [`psd-docs.md`](skills/hobby-workbench-pipeline/psd-docs.md) 用 `doc_psd_replacer` 出软著 / 授权书 / 承诺函：先按 INTAKE 平台只贴这一边 PSD 的填写表（每项前面写清填什么，格式 `xx，xx，xx`；软著的软件名称、简称、著作权人、登记号只填内容，标签和空格按模板保留）。vivo 只填 vivo 的，小米只填小米的。用户给齐后再替换，用工具「存当前图」存到下载。vivo 存 `软著vivo` / `vivo授权书` / `承诺函vivo`；小米存 `软著小米` / `小米授权书` / `承诺函小米`。
7. **对照表有缺必须提醒。** 只认 `DELIVER/INTAKE.md` 一张。每轮把还标「缺」的项贴出来。不准只写文件不说话。
8. **开工先说准备，再认平台跑 00–10。** 第一轮就要告诉用户：平台、名称、公司、图、两个 URL、签名，以及 GitHub 台账和隐私页要用哪个账号、要不要加协作者或 PAT。细则见 [`user-intake.md`](skills/hobby-workbench-pipeline/user-intake.md)。用户说做小米还是 vivo；没说先问。小米走 [`xiaomi.md`](skills/hobby-workbench-pipeline/xiaomi.md) + [`xiaomi-spec-bank.md`](skills/hobby-workbench-pipeline/xiaomi-spec-bank.md)（开工先查台账出 3 份标杆级离线实用工具 Spec 供用户点选 · 零广告 + 骨架卡 + 无权限本地预览 + `BootGuard`/`DataHub`/`SettingsStore`/`DesignTokens` + Bento 五图）。vivo 走 [`vivo.md`](skills/hobby-workbench-pipeline/vivo.md)（页树 + 市场闸 + 规模/版式）。分流见 [`platforms.md`](skills/hobby-workbench-pipeline/platforms.md)。功能数已经写在对应工作流里，不要另跑一套。禁止复印观星内容。主顺序只在 [`SKILL.md`](skills/hobby-workbench-pipeline/SKILL.md) 的 00–10。生名先按 [`naming.md`](skills/hobby-workbench-pipeline/naming.md) 定名前名，用户点头才建工程。vivo 把名称给用户之前，先在 https://h5.appstore.vivo.com.cn/ 搜这个前名；同样几个字换前后顺序也算已有名称，这种不准给用户选。其它 md 是细则，不要另写一套步骤。不准把 vivo 闸套到小米包上，也不准把小米页树套到 vivo 包上。
9. **开发者 + 审核员同一趟。** 审核员从写第一页就跟着，真机跑完还要精益求精：UI/按钮/功能/密度还能优化就继续改。交到用户手里必须没 bug、密度极强、使用感很强。**审核尺子跟平台**：小米条款 36 + 骨架卡 + 三件不同实用事 + 零广告代码 + 无权限可交互预览；vivo 资讯闸 + 真物件 + 活物画布/走马灯/上下滑教程/模拟横幅。写完立刻按 [`reviewer.md`](skills/hobby-workbench-pipeline/reviewer.md) 真机测。**每次真机逐屏检查文字整齐度**：同一列表后加行跟上面齐，换行不甩标点，底栏不裁字。破相、空卡、薄壳交差不准用「通过（附建议）」放过。禁止请用户另开窗口。未通过不准交给客户。
10. **同步后必问提其他平台。** 第一包完成并 push 后问用户要不要提。要 → 按 [`store-clone.md`](skills/hobby-workbench-pipeline/store-clone.md) 复制成 `xxxx2`，只删 2 里签名；只要包名（不给=第一包）、公司、地址、应用名、两个 URL、签名名、icon、launch。隐私 `xxxx.html` → `xxxx2.html`。不要动第一包，不要重做 A。**同一套应用做过图就不要再做五图**（复制的 xxxx2、只换身份也不拍；换包名同样不拍）。

开工咒语（用户可贴）：

```
按 GongZuoTai 仓库 skills/hobby-workbench-pipeline 跑。
先读 SKILL.md、portable.md、platforms.md。
先问做小米还是 vivo，再走对应工作流。
开工先把要准备的事说清楚（公司、图、URL、签名、GitHub 台账和隐私页账号）。
文件优先于任何聊天记忆。
只改我点名的工程目录。
```
