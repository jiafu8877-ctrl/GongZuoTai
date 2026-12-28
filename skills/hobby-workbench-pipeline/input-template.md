# 单包内部草稿（执行方自己填；用户项见 user-intake.md）

用户给的：平台（小米|vivo）、生名 或 已定品类+应用名称、公司名称、公司地址、icon、launch、kGateUrl、kEntryUrl、签名文件名称。  
生名先 [naming.md](naming.md)，点头前不写代码。不要问三工具、颜色、IA。名称定了之后缺公司/图/URL 先写代码，对照表标缺。  
不要填恐龙/陶艺/露营/光学/咖啡/轨道/水族。  
**小米**：先写骨架卡，底栏和周围页按卡发明。**vivo**：不要资讯/知识查询/科普阅读，原槽换成第二台面/对照/记下，栏名客户能懂。

```
批次 / slot：
桌面名 / 店详名 / 首页大标题：（必须能对上；优先用用户给的应用名称）
公司 / 地址：（用户给；缺则空着）
联系邮箱 / 电话：（make_contact.py 随机，不问用户）
kGateUrl / kEntryUrl / 签名名称 / icon / launch：（用户给；缺则对照表）
applicationId：com.{随机大小写字母}.{you|he|she}keyboard（执行方 make_app_id.py，不问用户）
A namespace：随机，非 com.ironpulse
台：workbench / studio / path / snap / beat / register / blend
geometry class：（不占原机七课，同批不重复）
主色：
默认主题：浅 | 纸 | 深色块 | 其他（不要再默认全家深墨绿）
图标几何：（一句话）
品类一句话：
画布隐喻：（打开 3 秒能看懂在画什么）

工具 A：
  Chip名 / 案例库小标题：
  控件：
  四格结果：
  场景 ≥4：

工具 B：
  Chip名 / 案例库小标题：
  控件：
  四格结果：
  场景 ≥4：

工具 C：
  Chip名 / 案例库小标题：
  控件：
  四格结果：
  场景 ≥4：
  （必须换几何，禁止 A 的换皮）

小米骨架卡六项：（导航形 / 首页骨架 / 周围页角色 / 主手势族 / 回看形 / 皮）
练习：小米新品类不做 14 题。
Consent：YJVehicle court_sheet（禁止 split_rail）；正文按本品类
我的四项：隐私政策 / 用户协议 / 撤销已同意的协议 / 意见反馈（YJVehicle 行为）
法律页：patch_legal_assets.py + 按真实功能重写

近史错开：
  品类：
  画布几何：
  底栏 IA：
  主色/图标：

mi.com ≥3：
眼前一亮 ≥3：
submit_week：
```
