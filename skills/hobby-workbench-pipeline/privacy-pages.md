# 隐私政策 GitHub Pages（打包前必做）

对照页：https://Lantern8688.github.io/wuai2.html  
固定站点：https://Lantern8688.github.io/  
仓库：`Lantern8688/Lantern8688.github.io`

## 规则

应用中文名 → **拼音首字母** `.html`，放在站点根下：

| 应用名 | 文件 | 可查看地址 |
|--------|------|------------|
| 认彩虹 | `rch.html` | https://Lantern8688.github.io/rch.html |
| 星空记 | （例）wuai2.html | 已有页保持不动 |

- 内容 = 本包 `app/src/main/assets/index.html` 的正文，套 wuai2 那套 CSS（可读、手机能看）
- 文件名冲突（这个缩写已有页）：`rch2.html`、`rch3.html`，和 `wuai2` 同规则。**禁止覆盖**已占用的 `rch.html`（即使应用名同为认彩虹、两包主体相同）
- **提其他平台**：第一包隐私是 `xxxx.html` → 第二包必须发 `xxxx2.html`（`publish_privacy.py --slug xxxx2`）。例：`yjg.html` → `yjg2.html`。禁止覆盖第一包页
- 应用内协议仍读本地 assets，这条链接给商店/随时外开
- **截图之前**必须已经 push 成功，回执里写上公开 URL。执行方不打包，但仍要先 push 隐私页
- HTTPS clone/push 要用户名失败 → 改 SSH：`git@github.com:Lantern8688/Lantern8688.github.io.git`

```
python3 <skill>/scripts/publish_privacy.py \
  --project <工程> \
  --app-name 认彩虹 \
  --push
```

## 开工就要说（不要等到推页失败）

发隐私页之前，第一轮回复就要告诉用户：页会发到 `https://Lantern8688.github.io/`，仓是 `Lantern8688/Lantern8688.github.io`，需要哪个 GitHub 账号能写这个仓。用户说「用我之前给的那个账号」就用那个号，不要改成别的号。细则也写在 [user-intake.md](user-intake.md)「开工先说准备」。

## 用户需要配合（只这一件）

本机 git 用户是 `jiafu8877-ctrl`，Pages 仓在 **Lantern8688** 名下，没有写权限就 push 不上去。

请任选一个：

1. 打开 https://github.com/Lantern8688/Lantern8688.github.io/settings/access  
   把 **`jiafu8877-ctrl`** 加成 **Write** 协作者，对方邮箱点 Accept
2. 或者发一个 **Fine-grained PAT**：只勾这个仓库，Permissions → Contents = Read and write

GitHub Pages 已经在用，不用再开。不用自己起拼音。
