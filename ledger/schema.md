# 台账格式

`ledger/apps.json` 是唯一真相。工作台从 GitHub **main** 拉这份文件。  
每套完毕必须 **push 回 main**：新包 append；换店或同品类工作流加厚 **改同一条**。未 push = 没交付完。用来防重复品类，也给下一套当经验。禁止靠聊天记忆判断品类是否占用。

## App 记录

| 字段 | 说明 |
|------|------|
| id | 稳定 id，`{batch_id}-{slot}` 或 applicationId |
| batch_id | 批次 |
| slot | A/B/C… |
| desktop_name | 桌面名（中文品类） |
| home_title | 首页标题，必须能对上 desktop_name |
| category | 品类，全局唯一（禁区也占坑） |
| geometry_class | 几何课，同批不得重复；原机七课永久占用 |
| ia | workbench / studio / path / snap / beat / register / blend |
| tools | 三个 Chip 名 |
| status | original_machine / generated / shipping |
| generated_at | ISO 日期 |
| submit_week | 提交周，用来错开 |
| application_id | 包名，可空 |
| note | 经验：台形态、vivo/小米店名、隐私 URL、踩坑。换店改同一条，不新增品类 |

## 闸（脚本会挡）

- category 已存在 → 拒绝
- geometry_class 属于原机七课 → 拒绝（新包）
- 同一 batch 内 geometry_class 重复 → 拒绝
- 同一 batch 内 workbench_5 > 2 → 拒绝
- N≥3 的 batch 没有 studio_5 → 拒绝
