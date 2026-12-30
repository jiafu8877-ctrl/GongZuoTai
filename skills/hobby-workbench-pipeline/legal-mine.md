# 隐私弹窗 +「我的」四项（从 YJVehicle 接入，类型锁死）

这四块**不跟品类台走**，也不跟七包 `aent.html` 走。照 YJVehicle 的类型接进每套生成包。

构图每套可换皮（颜色跟本品类），**行为、文案键、去向**与 YJVehicle 一致。

## 1. 隐私政策弹窗 · ConsentActivity

- 布局：`court_sheet`（`activity_consent.xml`）
  - 顶：应用名 + 一句本品类简述
  - 中：白卡片正文（`consent_message`）
  - 下：主按钮「同意」在上，次按钮「不同意」TextButton
- **永久禁止 `split_rail`**
- 正文里可点《隐私政策》《用户协议》→ `LegalDocumentActivity`
- 同意 → `SkyPrefs.setAccepted(true)` → 进本品类 Hub/台
- 不同意 → `finishAffinity()` 退出
- 已同意再进 Consent → 直接进台
- `ConsentActivity.startFresh`：撤销后清栈回到弹窗

正文按**本品类真实功能**写（无定位就不要写定位；无注册就不要写注册；**绝不写广告展示/广告配置等未接入能力**）。不要用观星「观测手记」原文交差。  
**小米包推荐正文结构**：在 `consent_message` 白卡片中清晰分条呈现 4 条透明承诺（**本地优先**：数据默认保存在本机，无需注册即可使用全部功能；**最小必要**：仅处理提供本机功能所需信息；**网络克制**：本地创作与配置数据不上传云端；**权限透明**：所有敏感权限均在使用前说明用途，可随时在系统设置撤回），底部仍保留《用户协议》《隐私政策》可点链与「同意 / 不同意」双按钮。

协议正文用仓库里的固定模板 [`legal/index.html`](legal/index.html) / [`legal/terms.txt`](legal/terms.txt)（JieCiXi 结构：引言、功能对照、收集清单表、不收集清单、使用、存储、共享、自启动、权限表、权利、未成年人、联系）。  
`scripts/patch_legal_assets.py --from-template` 填占位符。**没有的功能不要写进 FEATURES**（登录、支付、通讯录、位置、相机、相册、通知）。**实际会做的要明示**（本机记录、昵称、随机 UUID、启动联网、反馈是否上传）。  
需要向系统申请运行时权限或打开相册/文件选择器时：**先应用内纸卡说明用途，用户点同意后才申请/打开；点不同意则不申请。** 用 `PermissionAsk`，禁止直接 `requestPermissions`。安装时权限（如 INTERNET）在表里写清「安装时授予，使用中不再弹窗」。

id 保持：`consent_root` / `consent_message` / `btn_agree` / `btn_disagree`

## 2. 协议正文 · LegalDocumentActivity + LegalDocs

| 入口文案（不可改名） | type | 资产 |
|----------------------|------|------|
| 隐私政策 | `TYPE_PRIVACY` | `assets/index.html` |
| 用户协议 | `TYPE_USER` | `assets/terms.txt` |

阅读页：顶栏返回 + 标题，**不要**写「来自本地 assets / 仅本机展示」。  
打包前把同一份隐私政策发到 `https://Lantern8688.github.io/{拼音首字母}.html`（见 [privacy-pages.md](privacy-pages.md)）。应用内仍读本地 assets。  
用 `scripts/patch_legal_assets.py --from-template` 从 `legal/` 写入桌面中文名、公司、地址、邮箱、电话和本品类功能句。  
联系邮箱和手机号用 `scripts/make_contact.py` **随机生成**，写进协议「运营主体与联系方式」和用户协议「联系我们」。每套新的。禁止抄 JieCiXi 的 `fotuyj250@163.com` / `15601993579`，也禁止复用上一包。公司名和地址用用户给的；用户还没给就先空着，对照表标缺，不要编一家假公司。

## 3. 「我的」固定四项（顺序与 YJVehicle 相同）

接在本品类「我的」里，文案不可改：

1. **隐私政策** → `LegalDocumentActivity.open(..., TYPE_PRIVACY)`
2. **用户协议** → `LegalDocumentActivity.open(..., TYPE_USER)`
3. **撤销已同意的协议** → 确认框「撤销后将回到隐私同意页。」／取消／确认撤销 → `setAccepted(false)` → `ConsentActivity.startFresh`
4. **意见反馈** → 新 Activity，不要对话框

意见反馈（YJVehicle `FeedbackActivity` 行为）：

- 独立页，多行输入
- 空提交 Toast「请先写一点内容」
- 有内容 Toast「感谢反馈，我们已收到」并 finish
- 假提交，界面上不要写「只在本机 / 不会上传」

「我的」其它产品入口（收藏数、记录、**消息常驻**、设置昵称/清缓存/版本）跟台走；上面四项每套必有。

## 3b. 消息（每套必有，不许拿掉）

- 「我的」里永远有「消息」入口，空也要在，禁止按条数隐藏
- **首次进入预置一条未读**：标题「欢迎使用本应用」，正文「这里是信息提示框」。只写一次，清缓存也不删、不重复插入
- 记下 / 收藏 / 答对 / 反馈 各留一条，点开能跳回；已读也不删
- 清缓存不清消息
- **未读红点（仿真机）**：未读数 > 0 时，底栏「我的」图标右上角红底白字数字（1…99+），消息行右侧同样一颗。颜色用系统通知红 `#FF3B30`，不要用品牌色冒充
- 点进某一条才把该条标已读；打开消息列表不要整页已读
- 消息页必须有：**全部已读**、**查看未读**（过滤）、**管理/长按选中后删除**、**全部删除**（确认纸卡）。不许只做列表不能操作
- 「我的」页做成分组卡片（头像区 + 计数 + 消息 + 协议 + 本机），禁止一排排单独圆角设置行堆出来

## 3c. 首页标题旁 icon

首页应用名**左边**放应用图标（`getApplicationInfo().icon`，圆角裁切）。每套都要，不许只写字。

## 4. Manifest

由 `inject_yjvehicle_b.py` 写入（包名随 A namespace），不要整仓复制 YJVehicle：

- `ConsentActivity` exported=false
- `LegalDocumentActivity` exported=false
- `FeedbackActivity` exported=false，`adjustResize`
- 台宿主（原 `HubActivity`）exported=false

R8 keep：Consent / Hub / Legal / Feedback 全名（`GameScreen` 字符串反射）。

## 5. 冷启动路径（已在 YJVehicle 点通）

```
MainActivity（B）
  └─ GameScreen
       ├─ 未同意 → ConsentActivity
       │            同意 → Hub（本品类台）
       │            不同意 → 退出
       └─ 已同意 → Hub
我的.撤销 → ConsentActivity.startFresh
```
