# AI 泡沫监测（第三方周更）

来源：https://crystal-xiaoxiao.github.io/ai-bubble-monitor/  
数据：`data/latest.json`（Issue 周更，对方称周一更新；时区未知）

## 例行时机
全球周一结束后再拉：America/Los_Angeles **周二 05:03**（约等于 UTC-12 周一结束），避免对方尚未发布。

## 我方处理
1. 拉 latest → 存 `market/ai_bubble/source_latest.json`
2. 交叉验证红/黄灯 vs 我方 HY OAS、私募信贷、情绪、FOMC/宏观、组合相关标的
3. 写 `market/ai_bubble_status.json` 供看板（今日总结下方；私募信贷首页条已于 2026-12-07 取消）
4. 有实质新信号才提醒；无变化 quiet

## 纪律
- 对方数字标注来源，不冒充我方实测
- 历史相似度是框架类比，不是预测
