# 用户开工表（写代码前要的东西）

用户写软件前应给下面这些。**三工具、颜色、台、场景不要问用户**（执行方自己按品类想）。  
**缺几项也先写 A 面代码并注入 B**，然后把对照表发给用户。  
**表里还有「缺」时，不准：密封 URL、拷 icon/launch、生成签名、发隐私页、拍商店图。** 齐了才能做下一步。执行方**永远不打包**。

## 缺了必须提醒（硬闸）

对照表（用户项 + 进度）写在工程 `DELIVER/INTAKE.md`，**以文件为准**。  
只要还有一行是「缺」或「待你确认」：

1. **每一轮回复都要贴出整张表**，不准只写在文件里、聊天里假装齐
2. 开头用一两句点名：**还要你补什么**（字段名 + 缺哪一项），不要让用户自己翻工程找
3. 禁止用「先做别的」跳过提醒；缺项未补齐不准进入密封 / 拷图 / 签名 / 发隐私页 / 请用户打包 / 商店图
4. 用户补了一项就立刻改表：该项改「已给」，剩下的缺项继续贴出来

齐了才进入「请用户打包」。请打包时必须用下面固定话术，把路径、冻结包名、版本、命令一次贴死。

## 用户给（缺了就在对照表里标「缺」）

| 项 | 说明 |
|----|------|
| 品类 | 最少有这个就能开工写代码。应用内不加资讯 / 知识查询 / 科普阅读；原槽换成厚动手页 |
| 应用名称 | 桌面名 = 店详名 = 首页标题。没给则暂用「品类+台名」，表里标缺 |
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
冻结包名       com.XXXX.shekeyboard   ← 等于 gradle，请打包后禁止改
versionName    1.0.7    versionCode 1
邮箱           xxxxx@163.com
电话           1xxxxxxxxxx
```

用户补齐后：拷图 → 密封两个 URL（只改本工程）→ 签名（已有文件就用，没有才 keytool）→ **发布隐私政策到 Lantern8688.github.io/{拼音首字母}.html**（占用则 2/3）→ **冻结包名，请用户手动打包**。  
用户说打完或 APK 出现 → 先对包名，再按 [store-shots.md](store-shots.md) 出五图和介绍。禁止执行方 `./gradlew assemble*`。

对照表还要勾进度（缺了同样每轮提醒）。**只此一张**，不要另写交付回执跟它对打：

```
隐私公开页    已发 | 缺
冻结包名      已写 | 缺     等于当前 gradle applicationId，请打包后禁止改
手动打包      已打 | 缺
包名对齐      已给 | 待你确认 | 缺   aapt 的 package 必须等于冻结包名
五图          已出 | 缺     对齐后执行方自动做
一句话/介绍   已写 | 缺     listing 包名 = APK 包名
条款36门      已勾 | 缺     细则可在 ANTI-36-GATE.md，状态仍写这里
```

## 请用户打包（话术锁死）

对照表齐、隐私已发之后，回复里必须原样结构贴出（把尖括号换成本包值），不要只说「请打包」：

```
对照表已齐。请只在这个工程里打商店包（不要打 debug，不要打兄弟文件夹）。

工程：<PROJECT_ROOT 绝对路径>
包名：<冻结的 applicationId>
版本：<versionName>  （versionCode 1）
命令：
  cd <PROJECT_ROOT>
  ./gradlew :app:assembleOtherRelease
产物：app/build/outputs/apk/other/release/ 或 other/release/app-other-release.apk
还要有：app/build/outputs/mapping/otherRelease/mapping.txt

打完把 APK 路径发我，或说「打完」。
```

冻结之后禁止改 `applicationId` / versionName。用户明文要换包名 → 先改 INTAKE 冻结值，再请他**重打**，旧 APK 作废。

APK 出现后立刻：

```
aapt dump badging <apk> | head
```

package、versionName 不等于冻结值 →「包名对齐」标待你确认，贴表，停。禁止改 gradle 去迁就这份 APK，禁止用 APK 包名和工程包名各写各的介绍。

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

## 换商店（vivo 提完 → 小米）

用户说「我要做小米」时，**不要当新包重做**。他会给：应用名称、公司/公司名称、kGateUrl、kEntryUrl、icon、launch、签名名称（地址这次给了就换，没给沿用旧的）。  
只改这些。签名：**已有 `.keystore` 或他说已经有了 → 禁止再 keytool**；没文件才按签名名称新生成一份（vivo 旧文件留着别删）。不要改 `applicationId`。流程见 [store-port.md](store-port.md)。
