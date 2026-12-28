# 生成配方（先新建 A，再注入 B）

每次**新建**工程。平台未确认不准落地，见 [platforms.md](platforms.md)：小米走 [xiaomi.md](xiaomi.md)，vivo 走 [vivo.md](vivo.md)。生名未确认不准落地，见 [naming.md](naming.md)。名称点头后 A 面按**该平台**+品类台手写完，再注入 YJVehicle 的 B 和法律壳，见 [b-side.md](b-side.md) · [legal-mine.md](legal-mine.md)。  
禁止把 YJVehicle 整仓当新工程。不要把七包 dinosaur/pottery 源码改名交差。

## 0. 工程落地（新建，不是复制）

- 目录：`$HOME/Downloads/<确认的前名>/`（或用户点名的 PROJECT_ROOT），空目录新建。已有目录且用户说改它 → 不要新建、不要碰兄弟文件夹。路径规则见 [portable.md](portable.md)。`--app-name` = 前名，不要用后缀。
- **先检测本机，再脚手架**（用户没指定 SDK/NDK 就用这台电脑 Android Studio 正在用的，不要另下最新包）：

```
python3 $SKILL_ROOT/scripts/detect_android_env.py --project <PROJECT_ROOT>
python3 $SKILL_ROOT/scripts/scaffold_a_project.py \
  --project <PROJECT_ROOT> \
  --a-namespace <A包名> \
  --app-name <桌面中文名>
# 只有用户点名才加： --compile-sdk N --ndk 27.x.x --sdk-dir ...
```

写出 `DELIVER/ENV.json`。缺 Studio/SDK/完整 NDK 就停，把缺项告诉用户。
- `applicationId` 必须用 `scripts/make_app_id.py` 生成：`com.{大小写字母随机段}.{you|he|she}keyboard`（例 `com.DfjaksdkFjwidaDwl.youkeyboard`）。中间段每次新的；`keyboard` 不变；`you`/`he`/`she` 三选一。不要问用户填包名。
- A namespace 另随机小写（非 com.ironpulse）；**versionCode=1**（大版本 1），**versionName=1.0.x**（x 随机 1–9）
- 用户开工项：[user-intake.md](user-intake.md)。缺 icon/URL/签名也先写完 A+B；对照表未齐不要 seal、不要 keytool、不要 release
- 协议邮箱电话：`python3 scripts/make_contact.py --json`
- 写齐 A 面：`HubActivity`（必须叫这个名）+ 台 + 画布 + 三工具 + **该平台周围页** + 我的产品区。数量和版式按该平台「规模/版式」（[xiaomi.md](xiaomi.md) / [vivo.md](vivo.md)）：工作面 ≥10、主台面 ≥6 控件、首页 ≥4 区。**小米**：按 [xiaomi.md](xiaomi.md) 骨架卡发明周围动手页，不要 14 题。**vivo**：第二台面/对照/记下，栏名客户能懂，不要练习 14 题。禁止复印观星页树。
- **不允许薄壳**（[quality-gate.md](quality-gate.md)）：密度非常高，像认真做的独立工具。壳的形状跟**平台 + 台**走：小米用 [xiaomi.md](xiaomi.md) 骨架卡 / [page-tree.md](page-tree.md) D；vivo 用 [vivo.md](vivo.md)；造景用造景 page-tree。禁止把另一平台页树套过来。
- **页树按平台**。小米按骨架卡写动手页，不要配方墙/练习题。vivo 不加资讯/知识查询/科普阅读，原槽换成厚动手页，见 [category-bank.md](category-bank.md)。两套：**列表只能当辅，首页必须是台面**；店详**只写能动手完成的事**。
- **多品类思维**：每套按本品类重想主界面。只换色换名、或认错台做成另一套壳 = 没做完。
- **提示窗**：手写本品类 Dialog（纸卡/底栏/浮层 + 主色钮），覆盖确认、输入、列表、短提示。禁止 `AlertDialog.Builder` 和系统 Toast 当产品提示。
- **闭环（功能密度）**：按 [closed-loops.md](closed-loops.md) 把每个入口走完。消息是页；我的数字是门；改备注有按钮；空态有 CTA；答错能套回台面；杀掉进程参数还在。写了方法却没入口 = 没做完。
- **经验复用**：把做过的每一套当经验。用户挑过的断环变成地板，下一套不许再犯。当追求完美的开发者，单调页继续打磨，不要等用户再说一点做一点。
- **然后**注入：

```
python3 $SKILL_ROOT/scripts/inject_yjvehicle_b.py \
  --project <PROJECT_ROOT> \
  --a-namespace <A包名> \
  --app-name <桌面中文名> \
  --application-id <applicationId>
```

- 「我的」接 `MineLegal.attach`
- Consent 正文 + `assets/index.html` / `terms.txt` 用 `legal/` 模板 + `patch_legal_assets.py --from-template` 填本品类（禁止 split_rail，禁止观星原文）
- 注入接上即可，**不要**跑 gradle。对照表齐后本对话自动审核（[reviewer.md](reviewer.md)）；`REVIEW.md` 通过后 **等用户验收**，验收通过才拍五图。不要请用户另开窗口。商店包用户自己打
- 用户补齐后：`place_brand.py`（icon 同时当 icon_logo）→ `seal_entry_url.py --gate-url … --entry-url …` → 已有 keystore 只写 `keystore.properties`，没有才 `make_keystore.py`（签名在 `app/`，CN=阿伟，C=CN）
- 商店包由用户手动 `assembleOtherRelease` + R8，**截图跑完后再告知**，不挡五图。对照表未齐不要拍商店图。顺序只跟 [SKILL.md](SKILL.md) 0–9。

## 1. 只复用的壳（可以相同思路，必须换皮）

这些是机器，不是产品：

- 启动：`GuiSplashActivity` 思路（短闪 → Main）
- 工作台容器：Chip × 3、画布卡、四格、滑条组、对比/保存/复制/重置
- 对比页：左右 `Illustration` + 结果对照 + 参数对照 + 换参照
- 案例库 / 配方：小米新品类不要做。vivo 不要做成样张图册
- 周围页：跟平台+品类走。小米按骨架卡发明动手页。vivo 走第二台面/对照/记下，栏名客户能懂。必须厚、必须能回灌主控件
- 记录：Realm（或等价本地库）一条 = toolId + values[] + note + time
- 我的：分组卡片。头像区用应用 icon + 昵称 + 收藏/记录/练习计数；**消息常驻**（未读红点数字，仿真机 `#FF3B30`）；YJVehicle 四项；本机（清缓存不清消息、版本）。禁止设置行堆叠
- 首页标题左边放应用图标（`getApplicationInfo().icon`，即用户给的 icon）

换皮最低限度：主色、Chip 形状、底栏图标、卡片圆角、字体、Consent/Mine 变体。同批不得共用同一套。

## 2. 每套必须手写（这才是不同品类）

在 A 面建 `Flavor.kt`（名字随 namespace）：

```kotlin
data class Control(val label: String, val min: Int, val max: Int, val unit: String,
                   val format: ((Int) -> String)? = null)
data class Scene(val title: String, val summary: String, val detail: String, val values: IntArray)
data class Tool(
    val id: String,
    val familyTitle: String,
    val tagline: String,
    val accent: Int,
    val chip: String,
    val collection: String,
    val controls: List<Control>,
    val scenes: List<Scene>,           // ≥4
    val result: (IntArray) -> List<Pair<String, String>>,  // 四格
    val advice: (IntArray) -> String,
    val draw: (Canvas, IntArray) -> Unit
)
```

三把 Tool 的 `familyTitle` 相同，等于首页大标题，等于桌面名。

`draw` 规则：

- 逻辑画布建议 340×200（可改，三工具一致）
- 参数必须画在图上（尺寸线、水位、力箭头），不能只改四格
- 禁止贴bitmap当主内容；禁止从七包反编译抄 Path
- **vivo** 主画布必须像真物件（[craft.md](craft.md)）：球场有草纹禁区球门，不要九宫格硬线盖住标线。**小米**专属台面能拖、参数在图上即可，不要用本条判虹条失败
- 三工具几何明显不同：审核员切 Chip 必须看出换了图
- **本品类对象变体自己发明**：按 [thicken.md](thicken.md)，不要等用户开口，也不要把某一套的「四种球场」抄到下一套。审核员写第一页就要看见能切换、切完图画变

## 3. 练习题怎么从场景长出来（只原机工作台）

**小米新品类不要做这一节。vivo 也不要做。** 看图选参数课会撞条款 36。

原机：14 题，按三工具切分（常见 5/5/4 或 4/5/5）。

对每个 scene：

1. 用 `result(scene.values)` 算出正确四格
2. 题面 = 画布（按 scene.values 绘制）+「下列哪组参数会得到这个结果」
3. 正确项 = scene.values
4. 干扰项 = 把 1～2 个控件 ±10%～30%，使四格肉眼不同
5. 提示文案 = `advice(values)` 里的关键数字，必须和工作台算出来的一致

禁止手写与场景无关的题。

## 4. 按台裁页面（关联不断）

台的代号见 [stations.md](stations.md)。页面树：

| 台 | 小米走哪棵 | vivo 走哪棵 | 记录放哪 |
|----|-------------|--------------|----------|
| workbench / blend 等 | [xiaomi.md](xiaomi.md) 骨架卡 + page-tree D | [vivo.md](vivo.md) 五栏 | 小米按骨架卡回看 / vivo「记下」 |
| studio | page-tree B | page-tree B，周围页仍不要资讯流 | 「我的方案」 |

保存能回看、主控件能被周围页套上，每种台都要有。**小米**不要做配方/练习。**vivo 不要**做 14 题练习。密度不许低于工作台。

首页联动必须是**看得见的本品类画面**（缩略图、差多少、进度），不是设置行（三行字 + ›）。联动的对象跟你发明的周围页走，不强制「练习 14 点」。

## 4b. 对照表（写完代码必须发，缺了每轮都要提醒）

按 [user-intake.md](user-intake.md) 把用户项勾成「已给 / 缺」，**只写入** `DELIVER/INTAKE.md`（不要第二张进度表）。  
写完代码的那一轮，以及之后**每一轮只要还有缺**：必须把整张表贴给用户，并列出还要补的字段。禁止只改文件不提醒。  
缺任何一项：到此停下等用户补，不要 seal、不要 keytool、不要拍商店图。

## 5. 法律页

每套生成两份正文，写入 assets，**按该包真实功能**，结构对照 JieCiXi：

- 单机参数工具、数据仅本机、无账号、无身份证、无会员
- 应用名用桌面中文名，不用缩写
- 禁止复制七包 `aent.html`（里面还在写注册）
- 收集清单 / 权限表只写本包实际会做的；没有的权限和功能不要写
- 需要运行时权限或打开相册/文件选择器：先 `PermissionAsk` 纸卡，同意才申请；不同意则不申请

## 6. 真机勾选

- workbench / 默认：`page-tree.md` A 树
- studio_5：B 树
- 4/3 栏：A 树里没有的 Tab 划掉，但「关联饱和」五条必须点过

滑条拨一下画布必须变。不变 = 未完成，不要用 Toast 代替。

## 7. GitHub 台账（固定仓库）

远程：<https://github.com/jiafu8877-ctrl/GongZuoTai>  
未 pull 不准立项；未 **push 到 GongZuoTai main** 不准说交付完。push 完必须问要不要提其他平台；要则复制 `xxxx2`（[store-clone.md](store-clone.md)）。换店改同一条，禁止重复品类。`note` 写经验。

```
python3 $FACTORY_ROOT/scripts/sync_ledger.py pull
# …编码、对照表齐后自动审核、用户验收通过后五图、商店包用户自打…
python3 $FACTORY_ROOT/scripts/sync_ledger.py append --json '{
  "batch_id": "...", "slot": "A",
  "desktop_name": "...", "home_title": "...",
  "category": "...", "geometry_class": "...",
  "ia": "snap",
  "tools": ["...", "...", "..."],
  "submit_week": "2026-W01",
  "application_id": "..."
}'
```

脚本会挡：品类已占用、原机七课几何、一批 `workbench_5`>2。挡住就改 spec。

## 8. 一批并行时的隔离

- 每个 slot 独立工程目录，禁止在同一 module 里靠 flavor 再产 7 个同壳（原机就是这样被看成一家人）
- 图标、五图、mapping 分目录。用户验收通过后按 store-shots.md 出 1080×1920 商店图；一句话须说明这是什么工具（≤15 字）；详细介绍避开广告法违规词
- `batch-spec.yaml` 的 `submit_week` 提醒用户错开提交，执行方不得自行同周交齐
