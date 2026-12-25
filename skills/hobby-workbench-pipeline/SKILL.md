---
name: hobby-workbench-pipeline
description: >-
  Batch-generate live-canvas Android tools from the NMCA-class factory.
  Portable: files in GongZuoTai beat chat memory; same gates on any machine
  or AI. User may give a raw name (乐鱼体育) or 品类 + 应用名称, plus 公司, 地址, icon,
  launch, kGateUrl, kEntryUrl, and signing name. Raw names go through naming.md
  first; code starts only after the user confirms the front name. Missing intake
  items get a gap table after code is written.
  Same run includes namer + developer + auto reviewer in one chat.
  Do not ask the user to open a second window.
  Station follows the category unless named. New Android project each run;
  write A-side first, then inject YJVehicle B-side + court_sheet consent
  + Mine legal four. Never clone YJVehicle as the app. Not thin shells.
  Use for 品类, 生名, 起名, 指定台, 批量生成, 工作流, 活画布工厂, 纳总下最新的工作流, 换商店.
disable-model-invocation: true
---

# 活画布工厂（同机器 · 不同品类 · 可批量）

**权威副本**：`jiafu8877-ctrl/GongZuoTai` → `skills/hobby-workbench-pipeline/`。换电脑、换 AI、新开对话，都从这份文件跑，禁止靠聊天记忆。冷启动、路径发现、工程锁见 [portable.md](portable.md)。

**开工第一句**：你同时是起名、开发者、审核员，不要让用户另开窗口。**审核员从写第一页就跟着**，真机跑完还要按 [craft.md](craft.md) 精益求精：UI / 按钮 / 功能 / 密度还能优化就切回开发者继续改。交到用户手里必须没 bug、密度极强、使用感很强。主画布必须像真物件，禁止示意图/玩具棋盘交差。用户给生名（乐鱼体育）先按 [naming.md](naming.md) 取前名+后缀+品类方案，**点头之前不准建工程、不准写 A**。名称定了再按 [developer-stance.md](developer-stance.md) 和 [thicken.md](thicken.md) 写：本品类能想到的加厚**自己发明**，不要等用户开口。破相/薄密度/画布假不准用「附建议」放过。工作流用到用户不用操心。

七包（NMCA / ETBAG / DMS / BkMS / YJDorgp / ECSS / BeikeCloud）已经把**机器**反出来了。  
以后用这套工厂：**台跟着品类走**；用户开工项见 [user-intake.md](user-intake.md)。生名先 [naming.md](naming.md)，点头才写代码。名称定了之后缺公司/图/URL 先写再对照表，齐了才密封 URL / 拷图 / 签名 / 发隐私页；打包永远由用户手动做。  
**对照表有缺 = 每轮必须提醒。** 把整张表贴出来，写清还要用户补什么。不准只放进 `DELIVER/INTAKE.md` 却不在对话里说。见 [user-intake.md](user-intake.md)「缺了必须提醒」。  
只有用户同时指定「品类 + 台」才用指定的台。  
细则：[from-category.md](from-category.md) · [stations.md](stations.md) · [developer-stance.md](developer-stance.md)

**换商店**：第一包完成并同步后**必须问**要不要提其他平台。用户说要 → 按 [store-clone.md](store-clone.md) 把 `xxxx` 整份复制成 `xxxx2`，只在 2 里删第一包签名，A 面不改。用户点名已有的 `xxxx2` 才按 [store-port.md](store-port.md) 在那一目录换身份。包名不给就沿用第一包；隐私第一包 `xxxx.html` → 第二包 `xxxx2.html`。禁止重做 A。

**市场闸（硬）**：商店暂不收录单一资讯、知识查询、科普阅读，所以应用里**不要加这三种元素**。原先它们占的槽**必须替换成同等密度的动手模块**，禁止删空、禁止少一个 Tab、禁止三行字凑数。见 [category-bank.md](category-bank.md) 替换表。  
**翻卡片看 = 仍算这三种。** 样张图册、配方库、百科卡、套用墙、对照样张给用户「看完再点套上」——即使没有长文、即使能拖一下——整体仍偏向资讯/查询/科普，商店会拦。每一栏都必须是**能改参数、出结果、回灌台面**的工具面（叠两条、拿数字当尺、锁一段、记下再追），不能把密度做成「好看的目录」。用户打开后 30 秒主要在操作，不是在浏览。

**模型最容易偷换的三处（硬拦，写进产物前先过）：**
- 用「使用说明 / 知识角 / 每日贴士」加厚：看起来功能变多，审核仍像科普阅读。**加厚只能加操作，不能加阅读。**
- 把高密度做成 Chip + 列表 + 详情长文：那是目录壳。**列表只能当辅，首页必须是台面。**
- 简介写成「帮助你了解××知识」：应用内再像工具，店详也会被归到查询/科普。**介绍只写能动手完成的事。**

**批量复用的是机器，不是品类。** 禁止再做恐龙 / 陶艺 / 露营 / 光学 / 咖啡 / 轨道 / 水族，禁止再做「换个兴趣、同一套五栏滑条墙」。  
**生成的应用不允许是薄壳。** 色块画布、emoji 底栏、无缩略图案例库、练习三行按钮、我的纯 TextView 堆叠、首页联动做成设置行（三行字+›）= 没做完，不许交差。首页联动必须带本品类缩略图、差多少、进度点。

**强制的是高密度，不是同一套壳。** 对不同品类以及台要有自己的见解、创新或升级；**不是**偷工减料以次充好。  
原机造景台地板就和工作台不一样（灵感大图 / 拖缸 / 用料清单），那是对的。新台也必须做出**自己的高密度形态**，不许把工作台滑条墙套过去，也不许做成薄列表。  
你是多品类软件开发者：不同情况做出不同的高密度软件。薄壳、换皮、一屏空 = 以次充好，整套作废。

对照原机：[flavor-matrix.md](flavor-matrix.md) · [page-tree.md](page-tree.md)  
**禁止薄壳**：[quality-gate.md](quality-gate.md)（密度要厚、看起来认真做；风格跟品类走，禁止套七包深色实验台）  
台切换：[stations.md](stations.md)（工作台/造景台锁死，另 5 个新台可切）  
B 面 + 法律壳：[b-side.md](b-side.md) · [legal-mine.md](legal-mine.md)（从 YJVehicle 接入）  
开工表：[user-intake.md](user-intake.md) · [naming.md](naming.md) · [batch-spec.yaml](batch-spec.yaml) · [input-template.md](input-template.md) · [category-bank.md](category-bank.md)  
提其他平台：[store-clone.md](store-clone.md) · [store-port.md](store-port.md)  
可移植冷启动：[portable.md](portable.md)  
编码：[generate-recipe.md](generate-recipe.md) · [improve-backlog.md](improve-backlog.md)  
闭环 / 功能密度 / 开发者自测：[closed-loops.md](closed-loops.md)（**不等用户挑**；上一套的断环是下一套地板）  
**扩散加厚（每套自己发明）**：[thicken.md](thicken.md)。用户不是产品经理。会换几种对象、用三天会缺什么、卡片截给审核员看不破相——写 A 前写进 stance。禁止只给点名的那一套打补丁。  
**精益求精**：[craft.md](craft.md)。主画布像真物件；审核员觉得 UI/按钮/功能/密度还能优化就必须返工。交到用户手里：没 bug、密度极强、使用感很强。  
**审核员（同一趟自动跑）**：[reviewer.md](reviewer.md)。开工就带着这个角色，写每一页时就在场，跑完还要做精益求精闸。开发者写完立刻切审核员真机测，不通过就同一对话返工再测。**禁止请用户另开窗口。** `DELIVER/REVIEW.md` 结论「通过」之后，**等用户明文验收通过**再出商店五图。用户没点头不准拍。

**GitHub 工作台（固定仓库）**：<https://github.com/jiafu8877-ctrl/GongZuoTai>  
本地根目录 = [portable.md](portable.md) 的 `FACTORY_ROOT`（有 `ledger/apps.json` 的 clone，禁止写死某台机器的 `/Users/某用户/...`）。  
生成前 `python3 $FACTORY_ROOT/scripts/sync_ledger.py pull`。  
**每套完毕（含换店、工作流加厚）必须立刻把台账写回 GitHub 并 push。** 新包 `append`；换店或同品类加厚 **改同一条**（品类已占坑，禁止再插一条彩虹）。`note` 写清：台形态、商店身份、隐私 URL、踩过的坑。未 push 到 `jiafu8877-ctrl/GongZuoTai` = 没交付完。台账既是防重复闸，也是下一套的经验。

## 机器是什么（可复用的是「高密度活画布」，不是同一套页）

不是 CRUD 列表壳。每套必须是看得见、立刻能动手的本品类工具。  
工作台那六套的页（Chip / 四格 / 14 题 / 记录）是**工作台的密法**；造景台是另一套密法（灵感 / 拖缸 / 图鉴 / 养护）。新台再自拟。复用的是「一屏很满、手势跟品类」，不是复印其中一种 IA。

工作台形态（A 树）**只适用于工作台**：Chip / 四格 / 14 题 / 记录。造景用造景那套。其它台**不要默认抄 14 题**。强制的是：首页本品类主控件、打开就能动手、周围页跟品类一样厚、功能全闭环。页叫什么、练什么，开发者按品类自己定。

造景形态（B 树）见 [page-tree.md](page-tree.md) B：轮播、四入口、拖放、用料清单、图鉴、养护。不要把工作台 1–6 套到造景或新台上。

原机数据核（jadx `cn.spdme.vapp.content.c`）：

```
Tool {
  id, title, tagline, accentArgb, toolChip, collectionName,
  controls[] { label, min, max, unit, format? },
  scenes[]  { title, summary, detail, values[] },
  result(values) -> 四格 metrics,
  advice(values) -> 一句说明,
  draw(canvas, values)          // 每套手写，禁止复用上一套路径
}
```

画布控件：`Illustration` 把画布缩到 340×200 逻辑坐标，再调 `draw`。新包可改逻辑尺寸，但必须是 **Canvas 重绘**，禁止 ImageView 死图 + 只改数字。

## 批量时什么必须换（不能复用）

| 维 | 原七包踩的坑 | 新一批硬闸 |
|----|--------------|------------|
| 品类 | 七个都是「兴趣参数台」 | 本批每套品类互斥；且不在 [category-bank.md](category-bank.md) 禁区；应用内**不加**资讯 / 知识查询 / 科普阅读元素 |
| 画布几何 | 六套都是滑条墙 + 示意图 | 每套选不同 **geometry class**，同批不得重复 |
| 底栏 IA | 六套同一五栏 | 同批同一台代号 ≤2；N≥3 必须 ≥2 种台 |
| 桌面名 | NMCA ≠ 恐龙世界 | 桌面名 = 店详名 = 首页大标题（中文品类，禁止无意义缩写） |
| 主色/图标 | 六套深墨绿 + 圆角方抽象标 | 同批主色、图标几何、Consent/Mine 变体全部错开 |
| 法律/邮箱 | 七包同一 `aent.html` + 同一邮箱 | 每套按真实功能重写；联系邮箱不同 |
| 提交 | 同账号连交 | **不得同周批量交同构壳**；排期写进 batch-spec |

## 台（首页主控件 · 从原机两种衍生）

**台跟着品类走。** 只给品类 → 按手势选台；品类和台都指定了才用指定的。  
工作台、造景台原机布局锁死。目录见 [stations.md](stations.md)。

| 代号 | 台 | 首页主角 |
|------|----|----------|
| `workbench` | 工作台 | 滑条 + 画布 + 四格 |
| `studio` | 造景台 | 拖素材 + 用料清单 |
| `path` | 走线台 | 拉线 / 拖节点 |
| `snap` | 拼装台 | 零件吸附，接缝出间隙 |
| `beat` | 节拍台 | 时间轴 scrub，画布跟帧 |
| `register` | 对位台 | 两层叠合，拨偏移 |
| `blend` | 配比台 | 可拖宽的条带，总和 100% |

同批同一代号 ≤2；N≥3 必须 ≥2 种台。  
禁止用少两个 Tab 冒充新台。禁止只换底栏名、手还在滑同一排条。

## 几何课（每套只选一类，同批不重复）

原机七课已经占用，新包禁止再占：

- ~~`scale_compare`~~ 恐龙 vs 小人
- ~~`cross_section`~~ 器形剖面
- ~~`plan_view`~~ 营地平面
- ~~`ray_trace`~~ 光路
- ~~`fill_level`~~ 手冲水位
- ~~`time_orbit`~~ 行星轨迹
- ~~`drag_compose`~~ 缸体拖素材

新课从 [category-bank.md](category-bank.md) 的 **geometry 池** 抽，或自拟但必须 3 秒能看懂在画什么。

## 一批怎么跑（唯一主顺序）

**主轴只在下面 00–10。** 其它 md 是细则，禁止另写一套步骤跟这里打架。对照表只承认工程里的 `DELIVER/INTAKE.md` 一张。

```
用户开工项见 [user-intake.md](user-intake.md)：品类、应用名称、公司名称、公司地址、icon、launch、kGateUrl、kEntryUrl、签名文件名称。
给的是生名而不是已定「应用名称+品类」→ 先 00 起名。三工具/颜色/台不要问。名称确认后缺公司/图/URL 才先写代码再对照表；表未齐不准密封 URL、拷图、签名。**商店包永远由用户打。** 审核/截图由执行方 `install_for_qa.py` 自己装（有真机装真机，没有用模拟器）。
开工先读 [portable.md](portable.md)：文件优先于聊天记忆；只改用户点名的 PROJECT_ROOT；兄弟目录禁止碰。
00. **起名闸（硬）**。生名按 [naming.md](naming.md) 出主推+备选（前名含前半每个字、可换序、不直白不牵强；后缀=后半+应用提示；附品类/台/30秒/主控件）。用户没点「用哪条」：禁止新建、禁止脚手架、禁止写 A。不满意按他这句再取。已同时写死应用名称和品类 → 跳过 00。换店/改已有目录不走 00。
0. pull GongZuoTai 台账。新品类才在 $HOME/Downloads/<确认的前名>/ **新建**工程（不要复制 YJVehicle）。先跑 `detect_android_env.py`：Studio 用这台电脑已装的最新一份；SDK/NDK/compileSdk 用这台 Studio **现成**的（最高已装完整包），用户没点名不要改、不要另下。再 `scaffold_a_project.py` 落 Hub 空壳。用户说改已有目录 X → 只打开 X，不新建、不改兄弟工程。资讯/查询/科普阅读不要做；**原槽换成厚动手页**，不许留空
0b. 当顶级开发者先想（写入 DELIVER/stance.txt）：这品类人 30 秒干什么；这一台主控件为什么不是上一套；周围页为什么是这几个而不是默认练习题；资讯/查询/科普阅读的原槽换成了哪几个厚动手页；再按 [thicken.md](thicken.md) 写五句——会换几种对象、用三天会缺什么、卡片给审核员看、Chip 会不会滚走、上一套破相当地板。答案必须是本品类的，禁止抄「四种球场」当宇宙模板。形状跟台走，密度不许薄。审核员这一步已经在场，空卡/一种台面就要拦
1. 按 from-category.md + 该台需要的页写齐 A 面。工作台才用工作台密法；造景用造景密法；新台自拟同等密度。禁止把工作台「14 题练习」当宇宙模板。禁止薄壳。
1b. 对照 quality-gate.md：薄壳、空页、或「换了台还是上一套壳」就重做，不许注入 B 蒙混
1c. 对照 closed-loops.md 当经验丰富、追求完美的开发者自测：每个可点入口有下一站，动作能在别的页看见。消息/计数/改备注/空态/会话续上 缺一条 = 没做完。禁止等用户说一点补一点
2. inject_yjvehicle_b.py 注入 B + Consent + 我的四项，接上能编过；**不要**跑 `./gradlew`
2b. 协议邮箱和手机号用 make_contact.py 随机生成（禁止抄上一包）
2c. versionCode=1，versionName=1.0.x（x 随机 1–9）
3. 跑闸：品类/几何未占用、非原机近义、**无资讯/查询/科普阅读且原槽已换成厚动手页**、同一台代号≤2、三处中文名对齐；B 业务未改
4. 把 user-intake 对照表写入 `DELIVER/INTAKE.md` **并贴进回复**。表里还有「缺」：每一轮都重贴整表，点名还要用户补哪几项；禁止只写文件不提醒、禁止假装齐。缺的等补齐
5. 齐了之后：place_brand.py 拷 icon（同时当 icon_logo）和 launch；seal_entry_url.py 只密封 **PROJECT_ROOT** 的 kGateUrl 与 kEntryUrl（无 pycryptodome 走脚本内 Java 回退，禁止 pip 死等）。keystore 用户已给或工程里已有 → 只写 keystore.properties，禁止再 keytool；没有才 make_keystore.py（CN=阿伟，O/L=用户公司名和地址，C=CN，别名和密码=签名名称）
5b. 审核之前把隐私政策发到 GitHub Pages：[privacy-pages.md](privacy-pages.md)。`publish_privacy.py --push` → `https://Lantern8688.github.io/{拼音首字母}.html`。slug 已占用则 rch2/rch3，禁止覆盖。没写权限就停，等用户把 `jiafu8877-ctrl` 加成 Lantern8688.github.io 的 Write
5c. **审核闸（硬）**：对照表齐后**本对话立刻**按 [reviewer.md](reviewer.md) 切成审核员测。先 `python3 $SKILL_ROOT/scripts/install_for_qa.py --project PROJECT_ROOT`：adb 已连真机就装真机；没有真机就启动本机已有 AVD。禁止请用户 Studio Run、禁止另开窗口。写入 `DELIVER/REVIEW.md`。P0/P1、画布不像真物件、使用感弱、以及审核员觉得 UI/按钮/功能/密度还能优化 → 结论「返工」，同一趟切回开发者改产物，标「待复测」再测。不准「能用就过」。直到审核员愿意自己留在手机上。没有写完实测证据不准标通过。INTAKE「审核」不是通过 → **不准出商店图、不准向客户说做完**
6. 审核结论「通过」之后：**冻结** gradle `applicationId` 写入 INTAKE。INTAKE「五图」写成 **等用户验收**。回复里写清：本对话审核过了，请你验收；**验收通过再出商店图**。这一步禁止拍五图、禁止写 listing 交差。
7. **用户明文验收通过**（「验收通过」「可以出商店图」「过了」）之后：按 [store-shots.md](store-shots.md) 出五张 1080×1920 + `store-listing.txt`。执行方禁止 `assembleOtherRelease` / `assembleGoogleRelease` / `bundle*`。五图出完后告诉用户商店包请他自己打 `assembleOtherRelease`（R8）。**不等他打完。** 用户没验收就出五图 = 工作流失败
8. **台账同步（硬闸）**：`sync_ledger.py pull` → 新包 append / 换店或同品类加厚改同一条（品类、applicationId）→ `git push` 到 GongZuoTai **main**。`note` 写经验。没 push = 没完
9. 工作台能看到新品类；submit_week 错开
10. **提其他平台（硬闸）**：第 8 步 push 完，同一条回复必须问：要不要提其他平台？用户说不要才收工。用户说要 → 按 [store-clone.md](store-clone.md) 复制 `xxxx` → `xxxx2`，只删 2 里的签名，第一包禁止动。立刻贴 2 的对照表，只要：包名（不给=第一包）、公司名称、公司地址、应用名称、kGateUrl、kEntryUrl、签名文件名称、icon、launch（icon_logo=icon）。隐私 `xxxx.html` → `xxxx2.html`。齐了只改 2 的身份，走 5–8（审核、等验收、台账改同一条）。**同一套应用（A 面没改）→ 禁止再拍五图。** 换包名也不拍。禁止重做 A、禁止用第一包 keystore 交差

换店：同步后问了说「要」/「做小米」→ **先复制成 xxxx2**，不要在第一包目录里改。用户点名已有的 `xxxx2` 才按 [store-port.md](store-port.md) 原地换身份。包名不给就沿用。**换完同样同步台账**（改同一条，不要新增品类）。
```

## GitHub 工作台

固定远程：`jiafu8877-ctrl/GongZuoTai`（不要换仓）。

```
cd $FACTORY_ROOT    # 含 ledger/apps.json 的 clone
python3 -m http.server 8765
# http://127.0.0.1:8765/workbench/
python3 scripts/sync_ledger.py connect --owner jiafu8877-ctrl --repo GongZuoTai --token ghp_xxx
python3 scripts/sync_ledger.py pull
```

N 的建议：一次 **3～4 套**。不要一次 7 套同构五栏——那就是原机被拒的姿势。

## 点选即所见 / 关联（批量也不能丢）

```
工作台.保存 ──► 记录（可载入、改备注、删除）
工作台.对比 ──► 双画布；换参照 ──► 案例场景
案例库.套用 ──► 工作台参数+画布
案例库.收藏 ──► 我的.收藏数
练习题.values 来自案例场景
记录.载入 ──► Chip+滑条+画布恢复
我的.记录数 = 记录 Tab 条数
```

`bench_4` / `field_3` 没有独立「记录」Tab 时：载入/删除必须出现在台面或档案里，禁止把关联做丢。

## B 面 / 法律 / 上架

- **A 面** = 每次新建工程后生成
- **B 面 + 法律壳** = A 写完再注入；材料在 skill 的 `donor/` 与 `legal/`，不必再找本机 YJVehicle（[b-side.md](b-side.md)）
- **隐私弹窗 + 我的四项** = YJVehicle 类型（[legal-mine.md](legal-mine.md)）：court_sheet；用户协议、隐私政策、撤销已同意的协议、意见反馈
- **消息常驻「我的」**：不清缓存、不隐藏；首次一条未读欢迎「欢迎使用本应用 / 这里是信息提示框」；未读红点；页内全部已读 / 只看未读 / 选中删除 / 全部删除
- **首页标题左边**放应用 `icon`
- 协议按 JieCiXi 结构写**真实单机功能**；没有的不要写，该明示的写进清单/权限表；运行时权限必须先纸卡说明再申请（[legal-mine.md](legal-mine.md)）
- 协议里的**邮箱和手机号随机生成**（`scripts/make_contact.py`），每套不同，禁止抄 JieCiXi / 上一包
- **versionCode=1**，**versionName=1.0.x**（x 随机 1–9）
- 用户补齐 icon/launch/两个 URL/签名名之前，只写代码；齐了再密封、拷图、keytool、发隐私页、截图。商店包用户自己打，执行方不等打包
- **applicationId 每套随机，格式锁死**：`com.{大小写字母随机段}.{you|he|she}keyboard`  
  例：`com.DfjaksdkFjwidaDwl.youkeyboard`  
  中间段每次新生成（约 17 位纯字母、大小写混）；末段 `keyboard` 不变，前缀只在 `you` / `he` / `she` 里抽一个。  
  用 `scripts/make_app_id.py` 生成，回执里写给用户看。禁止再用 `.app` 结尾。  
- A namespace 仍是小写随机 Java 包（给 Hub/Consent 用），**不是**商店包名。上架包由**用户手动** `assembleOtherRelease` + R8 + `mapping.txt`；执行方不打
- 商店五图 = **本包真机** 1080×1920；图上禁止应用名称、禁止状态栏电量/信号。**每一张背景按当前这包内容风格**（走位用球场/草/线/门，不要虹、不要上一套的天）。五张换光，物件仍是本品。禁止纯色底加几个字。见 [store-shots.md](store-shots.md)

## 交付回执（从 INTAKE 抄，不另建勾选）

进度只认 `DELIVER/INTAKE.md`。下面这些写进同一张表的「已生成 / 进度」区，禁止再开第二份对照表跟它打架（`ANTI-36-GATE.md`、`review-path.txt` 是细则附件，状态仍要回到 INTAKE 一行）。

```
批次 / slot / 工程路径
桌面名 = 首页标题 = 店详名
冻结 applicationId / A namespace / versionName / versionCode
IA / geometry / 三工具 / 画布隐喻
密度对照 / 本品类见解 / 本台形态
邮箱 / 电话
kGateUrl / kEntryUrl：已密封 | 缺
签名：app/<name>.keystore | 缺
隐私公开页 / 冻结包名 / 审核（REVIEW.md 通过） / 五图（等用户验收 | 已出） / 一句话 / 介绍（商店包用户自打，不挡流程）
条款36门：已勾 | 缺
submit_week
```

未过闸不准说「可提审」。不承诺商店一定过，只承诺按这套机器和错开规则做到位。
