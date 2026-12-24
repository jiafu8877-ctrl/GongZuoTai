# 可移植冷启动（任何电脑 · 任何 AI · 同一套结果）

这套工作流的效果必须来自**仓库里的文件**，不能来自某台电脑上的聊天记忆、agent transcript、或「上次那位助手记得」。

换机器、换 AI、新开对话，只要 clone 了 GongZuoTai 并读本目录，就必须跑出同一套闸、同一套顺序、同一套禁止项。

## 两个窗口（不要一个人既写又过）

| 窗口 | 咒语 |
|------|------|
| 开发者 | 按 `SKILL.md` 跑。写应用。`REVIEW.md` 未通过不准出五图交给客户。 |
| 审核员 | 按 [reviewer.md](reviewer.md) 跑。真机测、写返工单。不改产品代码。 |

开发者咒语：

```
按 GongZuoTai 仓库 skills/hobby-workbench-pipeline 跑。
先读 SKILL.md 和 portable.md。文件优先于任何聊天记忆。
你是开发者，不是审核员。只改我点名的工程目录。
写完后等审核窗口 DELIVER/REVIEW.md 写「通过」再出五图交给我。
```

审核员咒语（另开窗口）：

```
按 GongZuoTai 仓库 skills/hobby-workbench-pipeline/reviewer.md 跑。
你是审核员，不是开发者。不要改产品功能代码。
只测我点名的工程。真机点完写入 DELIVER/REVIEW.md。
有问题打回开发者返工。只有「通过」才能交给客户。
```

## 文件优先（硬）

| 算数 | 不算数 |
|------|--------|
| 本目录全部 md + scripts | 上一轮聊天、压缩摘要、本机「印象」 |
| `ledger/apps.json`（先 pull） | 「我记得彩虹已经做过」却不打开台账 |
| 用户**本句**点名的绝对路径 / 文件夹名 | 名字像的兄弟目录 |
| 工程内 `DELIVER/INTAKE.md`、`DELIVER/REVIEW.md` | 执行方口头对照、开发者自批通过 |

禁止凭记忆改工程。第一件事永远是：读 `SKILL.md` → 读本页 → `sync_ledger.py pull`。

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

## 三种开工，不要混

| 用户怎么说 | 做什么 | 台账 |
|------------|--------|------|
| 新品类 / 新做一套 | `$HOME/Downloads/<名>` **新建**（不要复制 YJVehicle 当本体） | **append** 新品类 |
| 「我要做小米」（或换店） | **当前已点名工程**只改名称/公司/URL/icon/launch/签名。禁止重做 A | **改同一条**，禁止再插相同品类 |
| 「用新工作流改 X」且 X 目录已在 | 只打开 X，按市场闸加厚 A；不新建、不改兄弟目录 | 品类已占 → **不 append**，只更新 `note` |

## 已有产物不覆盖（硬）

- **keystore 已在工程里**，或用户给了 `.keystore` 路径 / 说「签名已经有了」→ 禁止 `keytool -genkey`。拷进 `app/`（若还在外面），写 `keystore.properties`。别名和密码默认 = 文件名去掉 `.keystore`，用户另说则用用户的。
- **永远禁止** `./gradlew assemble*` / `bundle*`。对照表齐、隐私已发：冻结 `applicationId`，立刻按 [store-shots.md](store-shots.md) 截图。真机没装本包 → 请用户 Android Studio Run，**不要**等 `assembleOtherRelease`。五图跑完后再告诉用户商店包自己打。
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

## 新机器清单（缺了就停，写给用户，不要假装齐）

- git，能 SSH 或 gh 登录 `jiafu8877-ctrl`（台账）和 Pages 仓 Write
- JDK 或 Android Studio JBR（密封回退、Gradle 给用户自己打）
- clone 下来的 `skills/hobby-workbench-pipeline/donor` + `legal/`（B 面和协议模板已在仓里）
- Android SDK（用户自己打包时用；执行方被禁止打包时可以没有）

## 自检（换 AI 也要过）

- [ ] 本轮只改了 `PROJECT_ROOT`
- [ ] 台账已 pull；新品类才 append，否则改同一条并 push
- [ ] 没靠聊天记忆填公司名 / URL / 包名
- [ ] 现成签名没被重新 keytool
- [ ] 没有跑 assemble / bundle
- [ ] 对照表齐后已送审核窗口；REVIEW.md 通过后才出五图
- [ ] 开发者没有自批 REVIEW 通过
- [ ] listing 包名 = 冻结 applicationId
- [ ] 五图跑完后才告知用户自行 assembleOtherRelease
- [ ] 隐私 slug 冲突走了 2/3，没覆盖旧页
- [ ] 进度只写在 `DELIVER/INTAKE.md` 一张表
