# 换商店身份（只改点名的那一目录）

**默认路径**：第一包已完成并同步 → 先问要不要提其他平台 → 用户说要 → 按 [store-clone.md](store-clone.md) 复制成 `xxxx2`，再对本页改 **2** 的身份。不要在第一包目录里改。

只有用户**点名已有目录**（例如已经复制好的 `xxxx2`）时，才按下面在原地换皮。这是同一套 A 面换身份，不是新工程。

## 只改这些（用户会发）

| 项 | 做什么 |
|----|--------|
| 应用名称 | `strings.xml` 的 `app_name`、`Flavor.FAMILY`、协议标题里的应用名、Consent/首页标题、`store-listing.txt` |
| 公司 / 公司名称 | 协议运营主体、隐私页公司名、签名 `O=`。两个词都当**公司名称** |
| 公司地址 | 若这次给了就换协议地址和签名 `L=`；没给则**沿用当前工程里的地址** |
| kGateUrl / kEntryUrl | 只密封**本工程** `native-lib.cpp`（`seal_entry_url.py`） |
| icon / launch | `place_brand.py`：icon 同时当 `icon_logo`；launch 各密度 |
| 签名 | 用户给了现成 `.keystore` 或说「签名已经有了」→ 拷进 `app/`、写 `keystore.properties`，**禁止再 keytool**。没给文件才按**签名名称**重新 keytool 一份（不要复用 vivo 那个文件）。`app/<签名名称>.keystore`，别名=密码=名称；`CN=阿伟`，`O/L`=这次的公司名/地址，`C=CN`。**vivo 旧 keystore 留着别删** |

用户缺哪项就对照表标缺，齐了再改。

## 禁止动

- 不要新建工程、不要重写 A 面、不要改底栏/工具/画布
- 不要改 `applicationId`、A namespace、versionCode（除非用户明文给了新包名；不给则沿用第一包）
- 不要换协议里的随机邮箱/电话
- 不要动 B 面业务逻辑

## 连带必须跟上（否则商店主体对不上）

改公司名/应用名后：

1. `patch_legal_assets.py` 打 `assets/index.html` 和 `terms.txt`
2. 按 [privacy-pages.md](privacy-pages.md) 再发一版 GitHub Pages。应用名变了或该拼音页已被**另一包**占用 → 新文件名（rch2）。同一工程自己的页才覆盖
3. 更新 `DELIVER/store-listing.txt` 里的名称和公司
4. listing 改名称和公司。**同一套应用做过图就不要再做五图**（沿用第一包 `feature-01`…`05`）。换包名也不另拍。只有新做的 A 面才按 [store-shots.md](store-shots.md) 出图

## 打包

执行方永远不 assemble。身份改完、隐私页发完：`applicationId` 不给新的就保持第一包并写入 INTAKE 冻结值。先过 [reviewer.md](reviewer.md)（换店可只复测 Consent/我的/名称是否对上）。`REVIEW.md` 通过后 **等用户验收**。A 面没改 → 五图沿用第一包，验收后告诉用户商店包自己打。禁止为换店重拍。资质图按 [psd-docs.md](psd-docs.md) 用本包平台模板重出，再问验收完毕。

## 台账

换店完毕必须 **改 GongZuoTai 同一条**（按 category / applicationId 找），更新桌面名、隐私 URL、`note`（vivo 名 / 小米名 / 两份签名 / 经验）。然后 **push 到 main**。禁止再 append 一条相同品类。

## 工程锁：只改用户点名的那一个目录。不要把「彩虹配比台」和「彩虹配比台2」当成同一个工程。

## 看见这句话就开干

触发：用户点名 **已有的** `xxxx2`（或「我要做小米」且目录已经是 2）。用户接着会给上面那几项（含签名名称）。收到就按本页改完，改完给对照表，不要问要不要重做功能。第一包还没复制成 2 → 先走 [store-clone.md](store-clone.md)。
