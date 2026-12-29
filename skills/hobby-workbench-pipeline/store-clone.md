# 提其他平台（完成包 → xxxx2）

第一包 **审核通过、五图出完、台账已 push** 之后，执行方必须问一句：

> 这套已经完成并同步了。要提其他平台吗？

不要等用户自己想起来。不要问完就当交付结束——用户说「要」才开干，说「不要」才收工。

## 用户说要

已完成工程叫 `xxxx`（例：`游九宫`）→ 复制成旁边的 `xxxx2`（例：`/…/Downloads/游九宫2`）。

```
python3 $SKILL_ROOT/scripts/clone_for_other_store.py --src <第一包 PROJECT_ROOT>
```

脚本会：整份复制（不含 build / .gradle）、**只在 2 里删签名**、写出 2 的 `DELIVER/INTAKE.md`。  
**第一包目录一行都不许改。** 2 里 A 面、底栏、画布、B 业务、邮箱电话、versionCode **先原样留着**。

已有 `xxxx2` 则 `xxxx3`。禁止覆盖已有目录。

## 2 里只删签名

从 **xxxx2** 删掉第一包带来的：

- `app/*.keystore`、`*.jks`
- 工程根和 `app/` 下的 `keystore.properties`

第一包的签名文件留在第一包，禁止删源。

## 只要用户补这些（其它不要问）

| 项 | 规则 |
|----|------|
| 包名 | 用户给了就写进 2 的 `applicationId`。**不给 = 沿用第一包包名** |
| 公司名称 | 协议主体、签名 `O=` |
| 公司地址 | 协议地址、签名 `L=` |
| 应用名称 | 桌面名 = 店详 = 首页标题 |
| kGateUrl | 只密封 **xxxx2** 的 `native-lib.cpp` |
| kEntryUrl | 同上 |
| 签名文件名称 | 2 里按名称新 keytool（或用户给现成文件则只拷进 2、禁止再 gen）。别名=密码=名称 |
| icon | `place_brand.py`；**icon_logo 必须和 icon 同一张** |
| launch | 各密度 `launch.png` |

三工具、颜色、台、场景、要不要重做功能：**不要问、不要改。**

对照表写在 **xxxx2** 的 `DELIVER/INTAKE.md`，有缺每轮贴整表。齐了才：拷图 → 密封 URL → 签名 → 发隐私页 → 装 2 审核 → 等验收。商店包用户自己打 2 的 `assembleOtherRelease`。

**同一套应用做过图就不要再做。** xxxx2 是复制出来的、A 面没改 → **禁止**再跑 `compose_store_shots.py`、禁止重截、禁止重合成。换包名、换应用名、换 icon、换公司都不另拍。INTAKE「五图」写成「沿用第一包」。listing 只改公司/应用名/隐私 URL。只有新品类、新写的 A 面才按 [store-shots.md](store-shots.md) 出五图。

## 隐私页

第一包是 `xxxx.html` → 第二包必须是 `xxxx2.html`，禁止覆盖第一包页。

例：`yjg.html` → `yjg2.html`；`rch.html` → `rch2.html`。第一包已经是 `rch2.html` 则下一家 `rch3.html`。

```
python3 $SKILL_ROOT/scripts/publish_privacy.py \
  --project <xxxx2> --app-name <这次应用名称> --slug <xxxx2> --push
```

`--slug` 用脚本打印的计划文件名（不含 `.html`）。

## 齐了之后只改 2 的身份

按 [store-port.md](store-port.md) 那几项脚本跑，**路径全部指向 xxxx2**：

1. 应用名 / 公司 / 地址 → `patch_legal_assets.py` + strings / Flavor
2. 用户给了新包名才改 gradle `applicationId`；没给则冻结第一包那个
3. `place_brand.py`（icon=icon_logo）
4. `seal_entry_url.py` 只密封 2
5. 2 里新签名（已有文件优先，没有才 keytool；CN=阿伟）
6. 发 `xxxx2.html`
7. `install_for_qa.py --project xxxx2`；换店复测 Consent / 我的 / 名称 / 包名。A 面功能不重做
8. `REVIEW.md` 通过 → **等用户验收**。xxxx2 是同一套应用 → **不要再出五图**。验收后告诉用户商店包自己打。五图沿用之后，仍按 [psd-docs.md](psd-docs.md) 用 **2 的平台** 重出资质图，再问验收完毕
9. 台账 **改同一条**（禁止再 append 同品类）：`note` 写清第一包路径、2 路径、两份签名、两个隐私 URL、五图是否沿用。push main

## 禁止

- 改第一包任何文件
- 把 2 当新品类重写 A / 重起名 / 重走 00–1c
- 把第一包 keystore 留在 2 里交差
- 覆盖第一包隐私 html
- 同一套应用（只换身份）还重做商店五图；2 未验收就交差；执行方打商店包

## 看见这句话就开干

触发：同步后用户答「要」/「提其他平台」/「做小米」且第一包已完成。  
立刻复制成 xxxx2、删 2 的签名、贴对照表，不要先问要不要重做功能。
