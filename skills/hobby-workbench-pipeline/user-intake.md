# 用户开工表（写代码前要的东西）

用户写软件前应给下面这些。**三工具、颜色、台、场景不要问用户**（执行方自己按品类想）。  

## 开工先说准备（硬闸）

**每一套开工的第一轮回复，必须先把用户要准备的事说清楚。** 不准写完代码、推隐私页失败了才补一句。平台还没问也要先贴这份清单，再问小米还是 vivo。

用户侧要准备：

1. **平台**：小米或 vivo。
2. **名称**：生名，或已经定好的应用名称 + 品类。
3. **公司名称、公司地址**：写进协议和签名。
4. **icon、launch**：各一张图。icon 同时当 `icon_logo`。
5. **kGateUrl、kEntryUrl**：两个 B 面地址（**可等应用审核、验收并出完商店五图之后再提供**，不挡真机审核与五图；出完五图后、用户自打商店包前再补齐密封）。
6. **签名文件名称**：或现成 `.keystore`。
7. **GitHub 台账**：本机能推 `jiafu8877-ctrl/GongZuoTai` 的 `main`（SSH 或已配好的 token）。生成前要 pull，每套完毕要 push。
8. **GitHub 隐私页**：隐私政策发到 `https://Lantern8688.github.io/{拼音首字母}.html`，仓库是 `Lantern8688/Lantern8688.github.io`。用户要提前做好下面任一件，并在开工时说用哪个账号：
   - 用 **Lantern8688** 本号登录，本机能 `git push` 这个仓；或
   - 把实际推送用的账号（常见是 `jiafu8877-ctrl`）加成该仓 **Write** 协作者，被邀请的号要点 Accept；或
   - 给一个只开这个仓、Contents = Read and write 的 PAT。
   HTTPS 要用户名失败时改 SSH：`git@github.com:Lantern8688/Lantern8688.github.io.git`。没权限就停，把这三件事再贴给用户，不要换别的站点。

公司、图、签名可以等名称定了再补；**kGateUrl / kEntryUrl 延后到出完商店五图之后再让用户填入并密封**（不挡真机审核与五图，出完五图后立刻提醒补齐，密封后再让用户自打正式商店包）；**GitHub 两项必须在开工时就告诉用户**，不要等发隐私页才说。用户以前给过账号或 token，本套仍要说清「隐私页用哪个仓、哪个号推」，不要默默换号。

**生名先起名。** 用户给「乐鱼体育」这种而不是已定的应用名称+品类 → 按 [naming.md](naming.md) 出主推+备选，**点头之前不准写 A、不准注入、不准建工程**。vivo 出名前先在 https://h5.appstore.vivo.com.cn/ 搜前名和换序，同名或只是换序的不准给选。不满意按他这句再取。点头后：应用名称=前名，品类=方案品类。

点头之后，公司/图/签名缺几项才先写 A 并注入 B，然后把对照表发给用户。  
**公司/图/签名还有「缺」时，不准：拷 icon/launch、生成签名、发隐私页、拍商店图。** `kGateUrl` / `kEntryUrl` 在出完五图之前标「待出五图后补」，不挡真机审核与五图；五图出完后再请用户提供并执行 `seal_entry_url.py`，密封完成后再让用户自行打商店包。执行方**永远不打包**。

## 缺了必须提醒（硬闸）

对照表（用户项 + 进度）写在工程 `DELIVER/INTAKE.md`，**以文件为准**。  
只要还有一行是「缺」或「待你确认」：

1. **每一轮回复都要贴出整张表**，不准只写在文件里、聊天里假装齐
2. 开头用一两句点名：**还要你补什么**（字段名 + 缺哪一项），不要让用户自己翻工程找
3. 禁止用「先做别的」跳过提醒；缺项未补齐不准进入密封 / 拷图 / 签名 / 发隐私页 / 商店图
4. 用户补了一项就立刻改表：该项改「已给」，剩下的缺项继续贴出来

齐了本对话立刻自动审核，**不要立刻截图、不要请用户另开窗口**。`DELIVER/REVIEW.md` 结论「通过」后等用户验收，验收通过才出五图。商店包等五图跑完再让用户自己打。

## 用户给（缺了就在对照表里标「缺」）

| 项 | 说明 |
|----|------|
| 平台 | **小米** 或 **vivo**。没给先问，见 [platforms.md](platforms.md)。小米走 [xiaomi.md](xiaomi.md)，vivo 走 [vivo.md](vivo.md) |
| 品类 | 起名确认后的品类，或用户直接写死的品类。没确认生名 = 还不能开工。vivo：应用内不加资讯 / 知识查询 / 科普阅读，原槽换成厚动手页。小米：先写骨架卡再按卡发明动手页，不要再做配方墙/练习题 |
| 应用名称 | 桌面名 = 店详名 = 首页标题 = 起名确认的前名（≤4 字）。用户已写死则用用户的 |
| 公司名称 | 写进协议运营主体、签名 O |
| 公司地址 | 写进协议注册/办公地址、签名 L |
| icon | 一张图；同时用作 `icon` 和 `icon_logo`（两份一样） |
| launch | 启动图，放到各密度 `mipmap-*/launch.png` |
| kGateUrl | B 面加解密启动闸 URL，密封进 `native-lib.cpp` 的 `kGateUrl` |
| kEntryUrl | B 面加解密入口 URL，密封进 `kEntryUrl` |
| 签名文件名称 | 不含路径。别名、密码都等于这个名称。用户给了现成 `.keystore` 或说「签名已经有了」则不要再生成，见下方 |

## 执行方自己生成（不要问用户）

| 项 | 规则 |
|----|------|
| applicationId | `scripts/make_app_id.py` → `com.{大小写字母}.{you\|he\|she}keyboard` |
| A namespace | 随机小写 |
| versionCode | **1**（大版本号 1） |
| versionName | **1.0.x**，x 随机 1–9 |
| 联系邮箱 | `scripts/make_contact.py`，每套新的，禁止抄上一包 |
| 联系电话 | 同上，大陆 11 位手机号形态，禁止抄 `15601993579` |
| 台 / 几何 / 主色 | 跟品类走 |

## 对照表（代码写完立刻发给用户）

把用户给的项逐行勾。例：

```
项            状态   备注
平台          已给   小米 | vivo
品类          已给   彩虹
应用名称      已给   彩虹配比台
公司名称      缺     协议运营主体还空着
公司地址      缺
icon          缺     icon 与 icon_logo 同一张
launch        缺
kGateUrl      缺     不密封、不改其它工程
kEntryUrl     缺
签名文件名称  缺     齐了才 keytool，文件放 app/

已生成（无需你补）
冻结包名       com.XXXX.shekeyboard   ← 等于 gradle applicationId
versionName    1.0.7    versionCode 1
邮箱           xxxxx@163.com
电话           1xxxxxxxxxx
```

用户补齐后：拷图 → 密封两个 URL（只改本工程）→ 签名（已有文件就用，没有才 keytool）→ **发布隐私政策** → `install_for_qa.py` 自己装（有真机装真机，没有用模拟器）→ **本对话自动审核**（[reviewer.md](reviewer.md)）。禁止 `assembleOtherRelease` / `bundle*`。禁止请用户 Studio Run 或另开审核窗口。  
本对话审核通过后 **等用户验收**。用户明文验收通过才按 [store-shots.md](store-shots.md) 出五图。五图出完后告诉用户商店包请他自己打，**不等打包、不把打包当闸**。用户没验收不准拍商店图。  
五图之后、问验收完毕之前，按 [psd-docs.md](psd-docs.md) 只贴当前平台的 PSD 填写表。vivo 只填 vivo 三张，小米只填小米三张。用户按 `xx，xx，xx` 给齐这一边的三行后，出资质图存到下载，再问验收完毕。

对照表还要勾进度（缺了同样每轮提醒）。**只此一张**，不要另写交付回执跟它对打：

```
隐私公开页    已发 | 缺
冻结包名      已写 | 缺     等于当前 gradle applicationId；listing 抄这个
审核          通过 | 返工 | 待复测 | 缺   以 DELIVER/REVIEW.md 为准；尺子跟平台，开发者不准自批通过
五图          已出 | 等用户验收 | 缺     用户验收通过后才拍；本对话审核过了也不准先拍
一句话/介绍   已写 | 缺
资质图        已出 | 等用户填 PSD | 缺     五图之后才问；下载里三张图齐了才算已出
条款36门      已勾 | 缺 | —   只小米勾 ANTI-36-GATE.md；vivo 写「—」
市场闸        已过 | 缺 | —   只 vivo 勾（无资讯/查询/科普、原槽已换）；小米写「—」
商店包        用户自打      截图跑完后告知即可，不挡流程
```

## 截图跑完后（备忘，不挡流程）

五图和介绍已经交给用户之后，再附一句商店包他自己打。不要停下来等「打完」，不要在截图前贴这段。  
同一轮还要按 [psd-docs.md](psd-docs.md) 贴资质图表单，等用户填完出图。资质图没出，不准问验收完毕。

```
商店包请你自己打（我这边不打）：
  cd <PROJECT_ROOT>
  ./gradlew :app:assembleOtherRelease
包名：<冻结的 applicationId>
要有 mapping.txt。不要打 debug。
```

## icon / launch

用户给的 icon 复制到：

```
app/src/main/res/mipmap-{mdpi,hdpi,xhdpi,xxhdpi,xxxhdpi}/icon.png
app/src/main/res/mipmap-{mdpi,hdpi,xhdpi,xxhdpi,xxxhdpi}/icon_logo.png
```

`icon_logo` **必须和 icon 是同一张图**。  
launch 复制到各密度 `launch.png`。删掉 `mipmap-anydpi-v26` 自适应图标，避免 AAPT 缺资源。

## 两个 URL

只改 **PROJECT_ROOT**（用户点名的那一个目录）`app/src/main/cpp/native-lib.cpp`：

```
python3 <skill>/scripts/seal_entry_url.py --project <工程> --gate-url '<kGateUrl>' --entry-url '<kEntryUrl>'
```

无 pycryptodome 时脚本会走 Java 回退，禁止为此 pip 死等。禁止改兄弟工程的数组。明文不要写进商店介绍。

## 签名（全部补齐后才做）

**已有文件优先。** 用户给了 `.keystore` 路径，或工程 `app/` 下已经有同名文件，或他说「签名已经有了」：

1. 禁止 `keytool -genkey` / `make_keystore.py`
2. 把文件放到本工程 `app/`（若还在工程外）
3. 写 `keystore.properties`；别名和两个密码默认 = 文件名去掉 `.keystore`，用户另说则用用户的

没有现成文件才生成。文件放在**对应工程的 `app/` 下面**。名称、别名、store 密码、key 密码相同。

```
name=<签名文件名称>          # 若带 .keystore 则去掉后缀
cd <工程>
keytool -genkey -v \
  -keystore app/${name}.keystore \
  -alias ${name} \
  -keyalg RSA -keysize 2048 -validity 10000 \
  -storepass ${name} -keypass ${name} \
  -dname "CN=阿伟, O=<公司名称>, L=<公司地址去逗号>, C=CN"
```

也可用 `scripts/make_keystore.py`。再写工程根目录 `keystore.properties`：

```
storeFile=app/<name>.keystore
storePassword=<name>
keyAlias=<name>
keyPassword=<name>
```

`dname`：姓名固定 **阿伟**；公司名称和地址用用户给的；国家 **CN**。

## 提其他平台（第一包完成并同步之后）

台账 push 完必须问用户要不要提其他平台。说要 → 按 [store-clone.md](store-clone.md) 复制成 `xxxx2`，**只删 2 里的签名**，A 面不改，第一包不动。

2 的对照表只要这些（缺了每轮贴）：

```
项            状态   备注
包名          缺     不提供则沿用第一包 applicationId
公司名称      缺
公司地址      缺
应用名称      缺
kGateUrl      缺
kEntryUrl     缺
签名文件名称  缺     不要用第一包那份 keystore
icon          缺     icon_logo 同一张
launch        缺
隐私公开页    将发   第一包 xxxx.html → 本包 xxxx2.html
```

齐了只改 **xxxx2** 身份。签名：用户给了现成文件或说已经有了 → 禁止再 keytool；没有才按名称在 2 里新生成。包名他不给就冻结第一包那个。**同一套应用、A 面没改 → 2 不再拍商店图**（换包名也不拍），INTAKE 写「沿用第一包」。

用户点名已有的 `xxxx2` 才按 [store-port.md](store-port.md) 原地换。
