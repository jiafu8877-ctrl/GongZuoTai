# 可移植冷启动（任何电脑 · 任何 AI · 同一套结果）

这套工作流的效果必须来自**仓库里的文件**，不能来自某台电脑上的聊天记忆、agent transcript、或「上次那位助手记得」。

换机器、换 AI、新开对话，只要 clone 了 GongZuoTai 并读本目录，就必须跑出同一套闸、同一套顺序、同一套禁止项。

## 开工咒语（用户可贴给任何 AI）

本对话从第一句起就同时有起名、开发者、审核员。**审核员从写第一页就跟着**，真机跑完还要精益求精：UI/按钮/功能/密度还能优化就继续改。交到用户手里必须没 bug、密度极强、使用感很强。**先认平台**：小米 [xiaomi.md](xiaomi.md)，vivo [vivo.md](vivo.md) + [craft.md](craft.md) 真物件。生名先起名，点头了才写。按 [thicken.md](thicken.md) 自己发明本品类加厚。写完自动真机测：**手指滑走马灯一下停一页**；栏名客户能懂；现实体验逼真、主画布够大；交互调参按实际情况加可全屏模拟，入口用横幅，完事记下当场配置和结果；首页第一次进去要有小半透明上下滑手势教程。每次真机逐屏检查文字整齐度。破相、空卡不准用「通过（附建议）」放过。不要让用户另开窗口。工作流用到用户不用操心。

```
按 GongZuoTai 仓库 skills/hobby-workbench-pipeline 跑。
先读 SKILL.md、portable.md、platforms.md。
先问做小米还是 vivo，再走对应工作流。
开工先把要准备的事说清楚（公司、图、URL、签名、GitHub 台账和隐私页账号）。
文件优先于任何聊天记忆。
只改我点名的工程目录。
```

审核员细则：[reviewer.md](reviewer.md)。`REVIEW.md` 未通过不准交给客户。通过之后 **等用户验收** 才出商店五图。五图之后按 [psd-docs.md](psd-docs.md) 出资质图，图交给用户看过才问验收完毕。禁止请用户去开审核窗口。

## 文件优先（硬）

| 算数 | 不算数 |
|------|--------|
| 本目录全部 md + scripts | 上一轮聊天、压缩摘要、本机「印象」 |
| `ledger/apps.json`（先 pull） | 「我记得彩虹已经做过」却不打开台账 |
| 用户**本句**点名的绝对路径 / 文件夹名 | 名字像的兄弟目录 |
| 工程内 `DELIVER/INTAKE.md`、`DELIVER/REVIEW.md` | 执行方口头对照、开发者自批通过 |

禁止凭记忆改工程。第一件事永远是：读 `SKILL.md` → 读本页。用户给的是生名 → 读 [naming.md](naming.md)，名称点头之后才 `sync_ledger.py pull`。已经写死应用名称+品类才直接 pull。

## 权威副本

```
jiafu8877-ctrl/GongZuoTai
  skills/hobby-workbench-pipeline/     ← 权威，必须 git push
  ledger/apps.json
  AGENTS.md
```

改工作流 = 改仓库这一份并 **push main**。  
用户 Agent Store 若有同名 skill，从仓库拉齐；禁止只改本机 Store 不 push（那样换电脑就丢）。

## 路径（禁止写死 /Users/mac/...）

用发现，不用某台机器的家目录。

| 变量 | 怎么找 |
|------|--------|
| `FACTORY_ROOT` | ① 环境变量 `FACTORY_ROOT` ② 当前目录或父目录里有 `ledger/apps.json` ③ `$HOME/canvas-factory` 且含台账。找不到就 clone `git@github.com:jiafu8877-ctrl/GongZuoTai.git`，不要猜别人的路径 |
| `SKILL_ROOT` | `$FACTORY_ROOT/skills/hobby-workbench-pipeline`；没有则用户 Agent Store 里同名目录 |
| `PROJECT_ROOT` | 用户给的绝对路径优先；否则 `$HOME/Downloads/<应用名称或品类>` |
| B 面材料 | 默认 `$SKILL_ROOT/donor`（仓库已带）。只有要用另一份才设 `YJVEHICLE_ROOT`。禁止把观星应用整仓复制成新产品 |

脚本一律 `--project <PROJECT_ROOT>`，禁止在命令里写死用户名。

## 工程锁（硬）

用户点了哪个目录，就只写哪个目录。

- `彩虹配比台` 和 `彩虹配比台2` 是两个工程。点名「只改 2」就禁止碰不带 2 的那份。
- 「就是之前的工程」= **本句点名的文件夹**，不是同品类的原包，也不是台账里最早那条。
- 密封 URL / 拷 icon / keytool / 改 strings / 注入 B：路径必须落在 `PROJECT_ROOT` 内。写到兄弟目录 = 事故。
- 改完用 `grep` 确认未点名的工程 `native-lib.cpp` / `strings.xml` / `app_name` 没有被这轮改到。

## 怎么开工，不要混

| 用户怎么说 | 做什么 | 台账 |
|------------|--------|------|
| 没说小米还是 vivo | 先问，读 [platforms.md](platforms.md)。没答不准写 A | — |
| 做小米 | [xiaomi.md](xiaomi.md) + SKILL 00–10。A 面先写骨架卡再按卡发明 | 按 00–10 |
| 做 vivo | [vivo.md](vivo.md) + SKILL 00–10。A 面按现在市场闸 | 按 00–10 |
| 生名（乐鱼体育） | 先 [naming.md](naming.md)，点头后才 `$HOME/Downloads/<前名>/` **新建** | 点头后 **append** 确认品类 |
| 已定应用名称+品类 / 新做一套 | `$HOME/Downloads/<名>` **新建**（不要复制 YJVehicle 当本体） | **append** 新品类 |
| 「我要做小米」（或换店）且点名已有目录 | **只改点名的那一目录**的名称/公司/URL/icon/launch/签名。禁止重做 A，禁止按另一平台改页树 | **改同一条**，禁止再插相同品类 |
| 第一包已同步，用户说「要提其他平台」 | 按 [store-clone.md](store-clone.md) 复制 `xxxx` → `xxxx2`，只删 2 的签名；第一包禁止动。A 面不改（第一包小米则 2 仍是小米页树） | **改同一条**，note 写 2 路径和 `xxxx2.html` |
| 「用新工作流改 X」且 X 目录已在 | 先认平台。只打开 X，按 **该平台** 加厚 A（小米按骨架卡改动手页，不要加回配方/练习；vivo 不要加回配方图册）；不新建、不改兄弟目录。已经提审过的包，用户没点名不要动 | 品类已占 → **不 append**，只更新 `note` |

## 已有产物不覆盖（硬）

- **keystore 已在工程里**，或用户给了 `.keystore` 路径 / 说「签名已经有了」→ 禁止 `keytool -genkey`。拷进 `app/`（若还在外面），写 `keystore.properties`。别名和密码默认 = 文件名去掉 `.keystore`，用户另说则用用户的。
- **商店包禁止** `assembleOtherRelease` / `assembleGoogleRelease` / `bundle*`。审核由执行方自己装 debug：`python3 $SKILL_ROOT/scripts/install_for_qa.py --project PROJECT_ROOT`。adb 已连真机 → 装真机；没有真机 → 启动本机已有 AVD。禁止请用户 Android Studio Run。商店五图等用户验收通过再拍；拍完再告诉用户商店包自己打。五图之后按 [psd-docs.md](psd-docs.md) 出资质图，存到下载。
- **对照表只有一张。** 只认 `DELIVER/INTAKE.md`。有缺必须每轮贴整表。`ANTI-36-GATE.md` / 交付回执不是第二套进度。
- **装包只动声明过的包名。** 真机已有同包或签名冲突：先写出要 `uninstall` 的 package，再卸再装。点页用 uiautomator bounds，禁止猜 Y。
- 隐私页拼音已占用（HTTP 非 404）→ `rch2.html` / `rch3.html`。禁止覆盖别人的 `rch.html`。
- 品类在台账已有 → 禁止 append 第二条彩虹。

## 脚本在新机器上怎么跑

不要为跑脚本挂代理 `pip install` 死等。

| 脚本 | 缺依赖时 |
|------|----------|
| `seal_entry_url.py` | 无 pycryptodome 则用本机 `JAVA_HOME` / Android Studio JBR / `java_home` 做 AES-128-GCM。都没有则报错停，不要循环 pip |
| `publish_privacy.py --push` | HTTPS 要用户名则改 `git@github.com:Lantern8688/Lantern8688.github.io.git`。没 Write 权限就停，把协作说明给用户 |
| `place_brand.py` | 只写入 `--project` 的 mipmap。拷失败不要改 gradle 去指另一台机器的绝对路径 |
| `detect_android_env.py` / `scaffold_a_project.py` | 读这台电脑已装 Studio/SDK/NDK。用户没指定就不要改版本、不要下载 |
| `compose_store_shots.py` | 用本机中文字体（小米默认 `--style bento --bento-spec`，vivo 沿用 `--style classic`）。没有中文字体就停，不要写死 `/System/Library/Fonts/PingFang.ttc` |
| `fill_store_psd.py` | 找 `$HOME/Downloads/doc_psd_replacer` 或 `DOC_PSD_REPLACER`。工具不在就停，不要另找软件 |
| `clone_for_other_store.py` | 第一包完成后复制成 xxxx2 并删 2 的签名。禁止改第一包 |

## 新机器清单（缺了就停，写给用户，不要假装齐）

- git，能 SSH 或 gh 登录 `jiafu8877-ctrl`（台账）和 Pages 仓 Write
- JDK 或 Android Studio JBR（密封回退、Gradle 给用户自己打）
- clone 下来的 `skills/hobby-workbench-pipeline/donor` + `legal/`（B 面和协议模板已在仓里）。donor 缺了必须停，禁止去猜 `Downloads/YJVehicle`
- 本机 Android Studio（用已装最新一份）+ 它正在用的 SDK/NDK。开工先跑 `scripts/detect_android_env.py`
- Pillow（`python3 -c "from PIL import Image"`）和任意中文字体（Noto / 雅黑 / PingFang）。五图脚本自适配本机字体，禁止写死 PingFang 路径

## 自检（换 AI 也要过）

- [ ] 本轮只改了 `PROJECT_ROOT`
- [ ] 台账已 pull；新品类才 append，否则改同一条并 push
- [ ] 没靠聊天记忆填公司名 / URL / 包名
- [ ] 现成签名没被重新 keytool
- [ ] 没有跑 assembleOtherRelease / bundle*；审核截图用 install_for_qa.py 自装
- [ ] 对照表齐后已自动审核（没让用户另开窗口）；REVIEW.md 通过后等用户验收，验收通过才出五图
- [ ] 五图之后只贴了当前平台的 PSD 填写表；用户给齐这一边三行后资质图已存到下载；看过图才问验收完毕
- [ ] 没有实测证据就标 REVIEW 通过
- [ ] listing 包名 = 冻结 applicationId
- [ ] 五图和资质图都跑完、台账 push 后问了要不要提其他平台；说要才复制 xxxx2 并删 2 的签名
- [ ] 五图跑完后才告知用户自行 assembleOtherRelease
- [ ] 隐私 slug 冲突走了 2/3，没覆盖旧页
- [ ] 进度只写在 `DELIVER/INTAKE.md` 一张表
- [ ] 开工先 `detect_android_env.py`；SDK/NDK 用本机 Studio 现成的，用户没点名不要改、不要另下
- [ ] 五图字体是本机自检出来的，没有写死 PingFang 路径
- [ ] 生名先按 naming.md 取名并等用户点头，没点头没建工程
- [ ] vivo 出名前已在 h5.appstore.vivo.com.cn 搜过前名和换序；同名或只是换序的没有交给用户选
- [ ] 开工已认平台；小米走 xiaomi.md（高密度离线实用工具流 · 零广告 + `scaffold_a_project.py --platform xiaomi` + `--style bento` 五图），vivo 走 vivo.md；没混闸
- [ ] A 面按该平台 xiaomi.md / vivo.md 的规模表勾完（工作面≥10、主操作区≥6 控件、首页≥4 区）；没有复印观星页树/夜空皮；小米零广告代码、零 `com.template.*`、无权限可预览
- [ ] 前名含生名前半每个字；后缀有后半+应用提示。vivo 不是资讯/百科；小米已写骨架卡，周围页是实用动手页，且至少三件彼此不同的实用功能
- [ ] 没有使用说明/知识角/每日贴士凑密度。小米没有案例墙、练习题、看图课
- [ ] 首页是主操作台面不是 Chip+列表+详情长文
- [ ] 店详只写能动手完成的事，没有「帮助你了解××知识」
- [ ] （vivo 必过；小米含走马灯/模拟品类才适用）走马灯真机手指滑过一下停一整页；首页主画布够大且现实体验逼真；交互调参按实际情况加可全屏模拟（单独横幅入口、完事记下配置和结果）；首页有上下滑换层时带半透明手势教程
- [ ] vivo 第二栏名客户能懂，没有照抄「两条」
- [ ] 真机逐屏检查过文字整齐度：同一列表左缘/行高/字号齐，换行不甩标点，底栏不裁字
