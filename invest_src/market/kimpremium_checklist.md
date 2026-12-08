# 韩股散户杠杆监控（第三方日更）

来源：https://kimpremium.com/  
API：`GET https://kimpremium.com/api/v1/summary`（另有 `/meta` `/thermo` `/series`；说明 `/api/agent.md`）

## 对方更新时区
- **北京时间 UTC+8**，约 **09:40 / 14:16 / 21:30** 三次
- **14:16** 最全（含当日最新 T+2 信用余额）
- 对方建议：每天在 **北京 14:20 之后** 拉一次（= 06:20 UTC）
- `generated` 字段为北京时间；`asof` 为数据日（信用常滞后 1–2 日，`freshness.stale_days`）

## 我方例行
America/Los_Angeles **工作日 08:03**（此时北京已过当日 21:30，三更齐；白天可读）。

## 处理步骤
1. `curl` summary → 存 `market/kimpremium/summary.json`（可附 meta）
2. 交叉验证：KOSPI/海力士等 vs 我方亚盘；温度计与强平分位是否同向恶化；不冒充我方实测
3. 写 `market/kimpremium_status.json`（看板在 AI 泡沫条下方；标题链到 kimpremium.com）
4. 阈值沿用对方：**温度计 >40 warn、>45 critical**；有等级跳升、强平分位急升或与韩股高 beta 组合相关时才提醒；否则 quiet log + 刷时间戳
5. 发布看板：`bash /workspace/invest/publish_pages.sh`（不再同步 Mac）

## 纪律
- 第三方可视化，非投资建议
- 高杠杆 ≠ 已踩踏：看强平分位与回撤是否同步
