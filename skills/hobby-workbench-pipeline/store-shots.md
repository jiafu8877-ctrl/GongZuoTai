# 商店五图 + 介绍（用户打完包之后，执行方自动做）

**执行方禁止打包。** 不要跑 `./gradlew assemble*` / `bundle*`。  
对照表齐、隐私页已发、包名已冻结 → 请用户手动 `assembleOtherRelease`（R8），话术见 [user-intake.md](user-intake.md)。  
用户说打完，或工程里出现 `**/app-other-release.apk` → 先对包名，对齐后再截图、合成五张、写介绍。不要再问「要不要拍」。

顺序只跟 [SKILL.md](SKILL.md) 第 6–7 步，本页是细则。

## 先对包名（硬）

```
aapt dump badging <apk>
```

| 必须相等 | 来源 |
|----------|------|
| package | INTAKE 冻结的 applicationId = 当前 gradle `defaultConfig.applicationId` |
| versionName | INTAKE / gradle `versionName` |

对不上：INTAKE「包名对齐」→ 待你确认，整表贴给用户，**停**。禁止改 gradle 迁就 APK，禁止 listing 写一套、工程另一套。  
对齐后 listing 的包名 = **这份 APK 的 package**。

## 装包（硬）

1. `adb shell pm path <冻结包名>`：真机已有同包名 → **先告诉用户**「要卸的就是这个包：…」，再 `adb uninstall <这个包名>`。禁止静默乱卸、禁止卸兄弟应用。
2. 签名冲突（`INSTALL_FAILED_UPDATE_INCOMPATIBLE`）同样：说明是同包名旧签名，问过或已声明后只卸这一包再装。
3. `adb install` 刚对过包名的那份 APK。

## 点五页（硬）

用 `uiautomator dump` 的 **clickable bounds 中心**点底栏和按钮。禁止猜 Y（例如写死 1548）。点完立刻 screencap 核对：五张必须是五个不同 IA 页，点到协议/桌面就停下来重 dump，不准五张同一页交差。

## 规格（锁死）

- 五张 **1080×1920** PNG
- **本包真机**画面，禁止旧工程/错品类图
- 构图：本品类场景底 + 上方功能介绍 + 中间真机框（对标商店营销图）。认彩虹 = 青空虹带远山；深色应用 = 本品类暗底涟漪。禁止空底/套错品类的深蓝
- **禁止应用名称**出现在图上标题、副文、角标（不要写认彩虹 / CAST）
- **禁止系统栏**：裁掉时间、电量、信号、底部横条；首页再裁掉带应用名的顶栏；我的页资料卡若写着应用名，裁掉称呼行或换没有应用名的页
- **上方**：这一页在干什么。大标题 + 一行副文，浮在场景底上；可用轻阴影，禁止白边描字、禁止再扣一张白卡片挡背景
- **中间**：窄长圆角真机框，框里铺满裁过系统栏的实机界面，底栏要完整
- 文件：`DELIVER/feature-01.png` … `feature-05.png`
- 另写 `DELIVER/store-listing.txt`：
  - **一句话介绍**：短且精炼，不超过 **15 个字**。只说清**这是什么东西**（品类 + 工具形态），例如「彩虹条带配比工具」。禁止口号、卖点句。
  - **详细介绍**：商店正常篇幅即可（大约三四段，把主功能和各页点到）。不要三五行空话，也不要写成操作说明书。只写点得出来的；须过广告法用词闸，见下。
  - 包名、版本、公司以 **APK + 已对齐的 INTAKE** 为准

## 广告法用词（详细介绍强制避开）

商店详情是广告。禁止绝对化、夸大、无法验证的用语，包括但不限于：

最、第一、唯一、顶级、极致、绝对、国家级、世界级、首选、领先、填补空白、永久、万能、保证、100%、全网、全国、首家、最佳、完美、专家、权威、王牌、驰名、特效、高效、立即、马上、瞬间、史上、独家、顶尖、终极、必备、超级、极速、精准、无与伦比、专业级、智能（当卖点吹）

也不要用「一键」当卖点（改成「全部已读」这类实操说法）。  
功能事实可以写（三种工具、保存在本机），不要写效果承诺（马上变、立刻看见、最接近）。  
条带合计用「各段加起来为整条」，不要写 100%。（应用内配比数字可以是各段合计为整条；**介绍里**禁止写 100%。）

## 五张各拍哪

跟本包 IA 走，不要五张同一页。默认：

1. 首页主控件正在干活（拖/点之后肉眼有结果）
2. 第二主功能页
3. 第三主功能页
4. 可回看/记录/对照
5. 我的或记录（消息/协议；界面里若顶上写着应用名，换一张没有应用名的页）

每张标题必须对得上图里的界面。禁止空喊「专业」「智能」。禁止把应用名称写进标题。

## 自动怎么做

1. 找到用户打的 `app-other-release.apk`（`other/release/` 或 `app/build/outputs/apk/other/release/`）
2. `aapt dump badging` 对冻结包名；不过就停
3. 声明包名后按需卸载再 `adb install`
4. 同意 → uiautomator 点通五页 → `adb exec-out screencap -p` 落到 `DELIVER/store-screenshots/`
5. `python3 $SKILL_ROOT/scripts/compose_store_shots.py --out DELIVER --motif <本品类>`（认彩虹用 `rainbow`）。禁止默认深蓝
6. 写 `DELIVER/store-listing.txt`：一句话 ≤15 字 + 详细介绍，包名抄 APK，把两段原文给用户贴商店

脚本在 [scripts/compose_store_shots.py](scripts/compose_store_shots.py)。
