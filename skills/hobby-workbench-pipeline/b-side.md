# B 面注入（每次新建 A 工程之后）

**禁止**把 YJVehicle 整仓复制当新工程。  
正确顺序：

```
1. 每次新建空工程目录 $HOME/Downloads/<桌面名>/（或用户点名的 PROJECT_ROOT）
1b. `detect_android_env.py` + `scaffold_a_project.py`（本机 Studio 现用 SDK/NDK；用户没点名不要改）
2. 生成全部 A 面代码（HubActivity + 台 + 画布 + 三工具 + 周围厚页 + 我的产品区）
3. 再注入 YJVehicle 的 B 面 + 隐私弹窗 + 我的四项（gradle 的 compileSdk/ndk 用 ENV.json）
4. 适配到能编译、能装、能进台
```

Donor（只当材料库，不当工程本体）：默认 `$SKILL_ROOT/donor`（已随 GongZuoTai 上传）。只有要用另一份时才设 `YJVEHICLE_ROOT` 或 `--donor`。禁止把观星 Hub 当新品类本体。

## 注入命令

A 宿主类名必须是 `HubActivity`。

```
python3 <skill>/scripts/inject_yjvehicle_b.py \
  --project <PROJECT_ROOT> \
  --a-namespace com.<随机>.<随机> \
  --app-name <桌面中文名> \
  --application-id com.<随机大小写字母>.<you|he|she>keyboard
# donor 默认 skill/donor，不必再带 --donor
```

脚本会：

- 把 B 包 `com.example.baseadsproject`、runtime、cpp、keepRules、buildSrc 叠进新工程
- 把 Consent / Legal / Feedback / SkyPrefs 改包名写进 A namespace
- 改 `GameScreen` 两处全名：未同意 → `ConsentActivity`，已同意 → `HubActivity`
- Manifest：启动还是 B 的 `MainActivity`；法律页和 Hub 是 A
- Gradle `namespace` 锁死 `com.example.baseadsproject`（JNI / R），**不要**改成 A 包名
- 写入 `MineLegal.java`；「我的」必须 `MineLegal.attach(this, menu)`
- **不**拷观星 Hub / 星图 / 手记

然后：代码接上即可，**不要**跑 `./gradlew`。编不过的适配（R import、缺 layout、我的四项没接）改到用户手动打包能过。商店包永远用户自己打。

## B 业务禁止改

路由 / WebView / 加密 / 归因 / 启动分流。只允许改 `GameScreen` 里 A 的类名字符串。  
用户给了 `kGateUrl` / `kEntryUrl` 之后，只对本工程 `native-lib.cpp` 密封这两个数组，禁止改其它工程。未给齐就先留注入时的占位密文，对照表标缺。

## 法律壳

见 [legal-mine.md](legal-mine.md)。注入后 Consent 正文、协议 assets 按本品类重写（`patch_legal_assets.py`），不要留观星文案。
