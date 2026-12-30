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
  Use for 品类, 生名, 起名, 指定台, 批量生成, 工作流, 活画布工厂, 纳总下最新的工作流, 换商店, 做小米, 做vivo.
disable-model-invocation: true
---

# 活画布工厂（同机器 · 不同品类 · 可批量）

**权威副本**：`jiafu8877-ctrl/GongZuoTai` → `skills/hobby-workbench-pipeline/`。换电脑、换 AI、新开对话，都从这份文件跑，禁止靠聊天记忆。冷启动、路径发现、工程锁见 [portable.md](portable.md)。

**开工第一句**：先把 [user-intake.md](user-intake.md)「开工先说准备」整份清单贴给用户（平台、名称、公司、图、两个 URL、签名、GitHub 台账、GitHub 隐私页账号）。**GitHub 账号和协作者/PAT 必须提前说**，不准写完代码、推页失败才补。然后再认平台。用户说做**小米**还是 **vivo** → 读 [platforms.md](platforms.md) 再进对应文件（[xiaomi.md](xiaomi.md) / [vivo.md](vivo.md)）。没说就先问一句，不准建工程、不准写 A。两套各自独立，不准混闸。  
然后你同时是起名、开发者、审核员，不要让用户另开窗口。**审核员从写第一页就跟着**，真机跑完还要精益求精：UI / 按钮 / 功能 / 密度还能优化就切回开发者继续改。交到用户手里必须没 bug、密度极强、使用感很强。**画布按平台**：vivo 必须像真物件（[craft.md](craft.md)）；小米按 [xiaomi.md](xiaomi.md) 专属台面能拖、有肉眼结果，不要用 vivo 真物件/立体闸把虹条判假。用户给生名（乐鱼体育）先按 [naming.md](naming.md) 取前名+后缀+品类方案，**点头之前不准建工程、不准写 A**。名称定了再按 [developer-stance.md](developer-stance.md) 和 [thicken.md](thicken.md) 写：本品类能想到的加厚**自己发明**，不要等用户开口。破相/薄密度不准用「附建议」放过。工作流用到用户不用操心。

七包（NMCA / ETBAG / DMS / BkMS / YJDorgp / ECSS / BeikeCloud）已经把**机器**反出来了。  
以后用这套工厂：**台跟着品类走**；用户开工项见 [user-intake.md](user-intake.md)。生名先 [naming.md](naming.md)，点头才写代码。名称定了之后缺公司/图/URL 先写再对照表，齐了才密封 URL / 拷图 / 签名 / 发隐私页；打包永远由用户手动做。  
**对照表有缺 = 每轮必须提醒。** 把整张表贴出来，写清还要用户补什么。不准只放进 `DELIVER/INTAKE.md` 却不在对话里说。见 [user-intake.md](user-intake.md)「缺了必须提醒」。  
只有用户同时指定「品类 + 台」才用指定的台。  
细则：[from-category.md](from-category.md) · [stations.md](stations.md) · [developer-stance.md](developer-stance.md)

**换商店**：第一包完成并同步后**必须问**要不要提其他平台。用户说要 → 按 [store-clone.md](store-clone.md) 把 `xxxx` 整份复制成 `xxxx2`，只在 2 里删第一包签名，A 面不改。用户点名已有的 `xxxx2` 才按 [store-port.md](store-port.md) 在那一目录换身份。包名不给就沿用第一包；隐私第一包 `xxxx.html` → 第二包 `xxxx2.html`。禁止重做 A。

**市场闸按平台，不准混。写 A、审核、细则都先看 INTAKE 平台，禁止把另一套套过来：**  
- **vivo** → [vivo.md](vivo.md) + [category-bank.md](category-bank.md)：不要资讯/知识查询/科普阅读；原槽换成第二台面/对照这类动手页，**栏名客户能懂，禁止每套都叫「两条」**。偷换三处（使用说明/知识角；Chip+列表+长文；简介了解知识）vivo 硬拦。主画布真物件、够大；配比类立体可转。现实体验要逼真；交互调参按实际情况加可全屏的模拟。  
- **小米** → [xiaomi.md](xiaomi.md) + [xiaomi-spec-bank.md](xiaomi-spec-bank.md)：**高密度离线实用工具流（零广告版）**。开工未给完整任务书时，先查台账出 **3 份对标标杆密度的小米 App Spec** 让用户点选，点头后再写骨架卡 + 3 件不同实用事；标配 `scaffold_a_project.py --platform xiaomi`（`BootGuard` + `SettingsStore` + `DataHub` + `DesignTokens`）、无权限本地实时预览、深浅双视觉体系错开、单文件 ≤400 行、零广告代码与零 `com.template.*` 固定包名、Bento 5 屏科技海报。不要套 vivo 页树，不要做配方墙/练习题。店详只写能动手完成的事，不要写成百科。

**批量复用的是机器，不是品类。** 禁止再做恐龙 / 陶艺 / 露营 / 光学 / 咖啡 / 轨道 / 水族，禁止再做「换个兴趣、同一套五栏滑条墙」。  
**生成的应用不允许是薄壳。** 色块画布、emoji 底栏、无缩略图案例库、练习三行按钮、我的纯 TextView 堆叠、首页联动做成设置行（三行字+›）= 没做完，不许交差。首页联动必须带本品类缩略图、差多少、进度点。

**强制的是高密度，不是同一套壳。** 对不同品类以及台要有自己的见解、创新或升级；**不是**偷工减料以次充好。  
原机造景台地板就和工作台不一样（灵感大图 / 拖缸 / 用料清单），那是对的。新台也必须做出**自己的高密度形态**，不许把工作台滑条墙套过去，也不许做成薄列表。  
你是多品类软件开发者：不同情况做出不同的高密度软件。薄壳、换皮、一屏空 = 以次充好，整套作废。

对照原机：[flavor-matrix.md](flavor-matrix.md) · [page-tree.md](page-tree.md)（A 树是原机工作台；小米新品类走 [xiaomi.md](xiaomi.md) 骨架卡，不要勾 A 的配方/练习；vivo 走 [vivo.md](vivo.md) 页树，不要勾 A 的配方/练习当失败）  
**禁止薄壳**：[quality-gate.md](quality-gate.md)（密度要厚、看起来认真做；风格跟品类走，禁止套七包深色实验台）。市场闸和真物件闸按平台，见本页上文。  
台切换：[stations.md](stations.md)（工作台/造景台锁死，另 5 个新台可切）  
B 面 + 法律壳：[b-side.md](b-side.md) · [legal-mine.md](legal-mine.md)（从 YJVehicle 接入）  
**功能数 / 版式 / 密度**：写在 [xiaomi.md](xiaomi.md) / [vivo.md](vivo.md) 的「规模」「版式」里，跟页树一起做。计量底稿 [yjvehicle-essence.md](yjvehicle-essence.md)，禁止复印观星页树和夜空皮。  
开工表：[user-intake.md](user-intake.md) · [naming.md](naming.md) · [batch-spec.yaml](batch-spec.yaml) · [input-template.md](input-template.md) · [category-bank.md](category-bank.md)  
提其他平台：[store-clone.md](store-clone.md) · [store-port.md](store-port.md)  
可移植冷启动：[portable.md](portable.md)  
编码：[generate-recipe.md](generate-recipe.md) · [improve-backlog.md](improve-backlog.md)  
闭环 / 功能密度 / 开发者自测：[closed-loops.md](closed-loops.md)（**不等用户挑**；上一套的断环是下一套地板）  
**扩散加厚（每套自己发明）**：[thicken.md](thicken.md)。用户不是产品经理。会换几种对象、用三天会缺什么、卡片截给审核员看不破相、本品类要哪几种排版手势（正反一直滑 + 按品类发明用得上的，配比才转环，走位不要转圈）、现实体验要不要逼真活物、调参后要不要加模拟、首页要不要上下滑手势教程、模拟入口要不要横幅、模拟完事要不要记下当场配置和结果——写 A 前写进 stance。禁止只给点名的那一套打补丁。用户点过的注意项见 thicken.md 末节，下一套当地板。  
**精益求精**：审核员觉得 UI/按钮/功能/密度还能优化就必须返工。**布局要对齐好看**：字切边、叠在图上、一行不齐、露出半截字 = 返工。每次真机逐屏检查文字整齐度：同一列表后加行跟上面齐，换行不甩标点，底栏不裁字。vivo 另按 [craft.md](craft.md) 主画布像真物件。交到用户手里：没 bug、密度极强、使用感很强。  
**审核员（同一趟自动跑）**：[reviewer.md](reviewer.md)。开工就带着这个角色，写每一页时就在场，跑完还要做精益求精闸。开发者写完立刻切审核员真机测，不通过就同一对话返工再测。**禁止请用户另开窗口。** `DELIVER/REVIEW.md` 结论「通过」之后，**等用户明文验收通过**再出商店五图。用户没点头不准拍。五图之后按 [psd-docs.md](psd-docs.md) 出资质图，看过图才问验收完毕。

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
| 品类 | 七个都是「兴趣参数台」 | 本批每套品类互斥；且不在 [category-bank.md](category-bank.md) 禁区。**vivo** 不加资讯/查询/科普；**小米**按骨架卡发明动手页，不要做成新闻流，也不要再做配方墙/练习题 |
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
用户开工项见 [user-intake.md](user-intake.md)：**平台（小米|vivo）**、品类、应用名称、公司名称、公司地址、icon、launch、kGateUrl、kEntryUrl、签名文件名称。平台没给 → 先问，见 [platforms.md](platforms.md)。
给的是生名而不是已定「应用名称+品类」→ 先 00 起名。三工具/颜色/台不要问。名称确认后缺公司/图/URL 才先写代码再对照表；表未齐不准密封 URL、拷图、签名。**商店包永远由用户打。** 审核/截图由执行方 `install_for_qa.py` 自己装（有真机装真机，没有用模拟器）。
开工先读 [portable.md](portable.md)：文件优先于聊天记忆；只改用户点名的 PROJECT_ROOT；兄弟目录禁止碰。
00. **起名闸（硬）**。生名按 [naming.md](naming.md) 出主推+备选（前名含前半每个字、可换序、不直白不牵强；后缀=后半+应用提示；附品类/台/30秒/主控件）。**vivo**：把名称写给用户之前，先在 <https://h5.appstore.vivo.com.cn/> 搜这个前名，同样几个字换前后顺序也要搜；页上已有同名或只是换序的，不准给用户选。用户没点「用哪条」：禁止新建、禁止脚手架、禁止写 A。不满意按他这句再取。已同时写死应用名称和品类 → 跳过 00。换店/改已有目录不走 00。
0. pull GongZuoTai 台账。新品类才在 $HOME/Downloads/<确认的前名>/ **新建**工程（不要复制 YJVehicle）。先跑 `detect_android_env.py`：Studio 用这台电脑已装的最新一份；SDK/NDK/compileSdk 用这台 Studio **现成**的（最高已装完整包），用户没点名不要改、不要另下。再 `scaffold_a_project.py` 落 Hub 空壳（**小米**必加 `--platform xiaomi` 同步生成 `BootGuard`/`SettingsStore`/`DataHub`/`DesignTokens` 零广告底座）。用户说改已有目录 X → 只打开 X，不新建、不改兄弟工程。**A 面按平台**：小米走 [xiaomi.md](xiaomi.md) 高密度离线实用工具流；vivo 资讯/查询/科普不要做，原槽换成厚动手页（[vivo.md](vivo.md)）。不许留空，也不许把另一套页树套过来
0b. 当顶级开发者先想（写入 DELIVER/stance.txt）：这品类人 30 秒干什么；这一套为什么不是上一套。**按该平台「规模」表**写清工作面 ≥10、主操作区 ≥6 控件、首页 ≥4 区分别落在哪。**小米**先写 `DELIVER/skeleton.txt` 六项、三件不同实用事与无权限本地预览策略（不强绑走马灯/活物/上下滑教程/模拟横幅）；**vivo**写清资讯/查询/科普的原槽换成了哪几个厚动手页，栏名客户能懂，并按 [thicken.md](thicken.md) 写齐九句。审核员这一步已经在场，空卡/薄壳就要拦
1. 按 **该平台**工作流与规模/版式写齐 A 面。小米：按 [xiaomi.md](xiaomi.md) 骨架卡写真实离线实用工具（零广告、无权限预览、浅色三主题或暗黑专业皮、单文件 ≤400 行、深度二级页与本地持久化），禁止配方墙和看图课。vivo：按 from-category.md + [vivo.md](vivo.md)（配比/第二台面/对照/记下），栏名客户能懂，禁止配方图册和看图课。造景用造景密法。禁止薄壳。禁止把另一平台的底栏抄过来。
1b. 对照 quality-gate.md：薄壳、空页、或「换了台还是上一套壳」就重做，不许注入 B 蒙混
1c. 对照 closed-loops.md 当经验丰富、追求完美的开发者自测：每个可点入口有下一站，动作能在别的页看见。消息/计数/改备注/空态/会话续上 缺一条 = 没做完。禁止等用户说一点补一点
2. inject_yjvehicle_b.py 注入 B + Consent + 我的四项，接上能编过；**不要**跑 `./gradlew`
2b. 协议邮箱和手机号用 make_contact.py 随机生成（禁止抄上一包）
2c. versionCode=1，versionName=1.0.x（x 随机 1–9）
3. 跑闸：品类/几何未占用、非原机近义、同一台代号≤2、三处中文名对齐；B 业务未改。**另按平台文件的规模表**：小米核对骨架卡已落、三件动手事彼此不同、周围页都是动手、没有案例墙/练习题、ANTI-36 能勾、工作面/控件/首页区达标；vivo 核对无资讯/查询/科普、原槽已换成厚动手页、规模表达标。拿错平台的闸 = 没跑完
4. 把 user-intake 对照表写入 `DELIVER/INTAKE.md` **并贴进回复**。表里还有「缺」：每一轮都重贴整表，点名还要用户补哪几项；禁止只写文件不提醒、禁止假装齐。缺的等补齐
5. 公司/图/签名齐了之后：place_brand.py 拷 icon（同时当 icon_logo）和 launch；keystore 用户已给或工程里已有 → 只写 keystore.properties，禁止再 keytool；没有才 make_keystore.py（CN=阿伟，O/L=用户公司名和地址，C=CN，别名和密码=签名名称）。`kGateUrl` / `kEntryUrl` 延后到第 7 步出完商店五图之后再让用户填入并 `seal_entry_url.py`（不挡审核与五图）
5b. 审核之前把隐私政策发到 GitHub Pages：[privacy-pages.md](privacy-pages.md)。`publish_privacy.py --push` → `https://Lantern8688.github.io/{拼音首字母}.html`。slug 已占用则 rch2/rch3，禁止覆盖。没写权限就停，等用户把 `jiafu8877-ctrl` 加成 Lantern8688.github.io 的 Write
5c. **审核闸（硬）**：对照表齐后**本对话立刻**按 [reviewer.md](reviewer.md) 切成审核员测（尺子跟平台：小米 [xiaomi.md](xiaomi.md) + ANTI-36；vivo [vivo.md](vivo.md) + P0-7）。先 `python3 $SKILL_ROOT/scripts/install_for_qa.py --project PROJECT_ROOT`：adb 已连真机就装真机；没有真机就启动本机已有 AVD。禁止请用户 Studio Run、禁止另开窗口。写入 `DELIVER/REVIEW.md`。**走马灯必须手指滑，一下停一整页**；只点 ‹ › 不算测过。P0/P1、使用感弱、以及审核员觉得 UI/按钮/功能/密度还能优化 → 结论「返工」，同一趟切回开发者改产物，标「待复测」再测。不准「能用就过」。vivo 另加：画布假、立体不能转或不跟配比走、栏名叫「两条」、主画布太小、现实体验不逼真、该有的模拟不能全屏或全屏里切不了条件 = 返工。小米不要用真物件闸把能拖的虹条判假。直到审核员愿意自己留在手机上。没有写完实测证据不准标通过。INTAKE「审核」不是通过 → **不准出商店图、不准向客户说做完**
6. 审核结论「通过」之后：**冻结** gradle `applicationId` 写入 INTAKE。INTAKE「五图」写成 **等用户验收**。回复里写清：本对话审核过了，请你验收；**验收通过再出商店图**。这一步禁止拍五图、禁止写 listing 交差。
7. **用户明文验收通过**（「验收通过」「可以出商店图」「过了」）之后：按 [store-shots.md](store-shots.md) 出五张 1080×1920 + `store-listing.txt`。执行方禁止 `assembleOtherRelease` / `assembleGoogleRelease` / `bundle*`。五图出完后：① 若 `kGateUrl` / `kEntryUrl` 尚未密封，请用户提供并立即 `seal_entry_url.py` 密封进本工程 `native-lib.cpp`；② 密封完成后告诉用户商店包请他自己打 `assembleOtherRelease`（R8）。**不等他打完。** 用户没验收就出五图 = 工作流失败
7b. **五图之后、验收完毕之前（硬闸）**：按 [psd-docs.md](psd-docs.md) 用 `doc_psd_replacer` 的「我的PSD模版」出资质图。先看 INTAKE 平台，只跑这一边的 `fill_store_psd.py --platform <vivo|xiaomi> --form`，只把这一边每个 PSD 的填写表贴给用户：每一项前面写清这一格填什么，格式跟工具一样 `xx，xx，xx`。vivo 不问小米模板，小米不问 vivo 模板。软著的软件名称、简称、著作权人、登记号只填内容，标签和中间空格按模板原样保留。用户给齐三行后再替换，用工具同一套「存当前图」存到下载。vivo：`软著vivo` / `vivo授权书` / `承诺函vivo`。小米：`软著小米` / `小米授权书` / `承诺函小米`。图交给用户看过之后，才问验收完毕。用户没填表、图没出，不准问验收完毕，不准进台账收工
8. **台账同步（硬闸）**：资质图已出、用户看过之后：`sync_ledger.py pull` → 新包 append / 换店或同品类加厚改同一条（品类、applicationId）→ `git push` 到 GongZuoTai **main**。`note` 写经验。没 push = 没完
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

**小米**（按骨架卡，不要配方墙、不要看图课）：

```
台面.记下 ──► 回看页（载回/改备注/删除）
周围动手页.改参数或对照 ──► 首页台面跟着变
回看.载回 ──► 主控件恢复
我的.记录数 = 回看条数
```

**vivo**（不要配方图册、不要看图课）：

```
台面.记下 ──► 记下页（载回/钉住/删除）
第二台面.拷/取中间/用其中一套 ──► 首页台面
对照.差多少 ──► 能用这条载回
记下.载回 ──► Chip+主控件恢复
我的.记录数 = 记下 Tab 条数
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
- 商店五图 = **本包真机** 1080×1920：**小米**默认 `--style bento`（5 屏暗色微光 Bento 科技海报，自动裁状态栏、无应用名、过广告法违禁词闸）；**vivo**沿用铁道模型排版壳（顶 Chip + 大标题/副文 + 中间真机框，背景跟应用内容主题走，禁止套上一套的天与非彩虹包七色虹条）。见 [store-shots.md](store-shots.md)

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
隐私公开页 / 冻结包名 / 审核（REVIEW.md 通过） / 五图（等用户验收 | 已出） / 一句话 / 介绍 / 资质图（等用户填 PSD | 已出）（商店包用户自打，不挡流程）
条款36门（小米）：已勾 | 缺     市场闸（vivo）：已过 | 缺
submit_week
```

未过闸不准说「可提审」。不承诺商店一定过，只承诺按这套机器和错开规则做到位。
