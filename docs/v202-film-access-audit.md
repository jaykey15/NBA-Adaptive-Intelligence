# V2.0.2 — 官方回合录像可达性审计
2026-11-26；仅元数据/页面检索。独立查看三个官方事件页面：
- https://www.nba.com/stats/events?CFID=&CFPARAMS=&GameEventID=514&GameID=0022600273&Season=2026-27&flag=1
- https://www.nba.com/stats/events?CFID=&CFPARAMS=&GameEventID=608&GameID=0022500100&Season=2025-26&flag=1&sct=plot
- https://www.nba.com/stats/events?CFID=&CFPARAMS=&GameEventID=431&GameID=0022600016&Season=2026-27&flag=1
检索发现3个事件入口；前两个正文打开仅返回页面框架，第三个只有搜索索引。未观察画面、未核验PBP事件匹配、未核验播放与访问地域、未评估覆盖率。不能据此认定视频可使用。NBA.com/termsofuse（https://www.nba.com/termsofuse）限制统计使用及综合持续数据库等用途；视频权利须独立确认。禁止绕过访问限制、批量采集、存储视频/帧、训练或博彩关联。只在适用范围确认后开展人工、有限、独立研究。
## 预先固定的可行性试验
分层选12个已核实比赛、每场5个事先列出的官方PBP事件（投篮/失误/篮板/犯规/其他，无法找到对应事件如实记缺失）。只使用已获准资料。独立核对game_id、event_id、节次、时钟、球队、动作及可见上下文。记录页面可达、播放可达、事件匹配、可观察战术、缺失原因、访问实际UTC、来源链接、观察者和权利依据，分别报告60事件分母及比例。未获权限则停在入口审计，不执行。不得将页面链接等同录像观察或将未见动作补全。视频能力用真实可见材料和独立人工编码核验，不用PBP文本冒充视频理解。候选研究成功不等于预测增益；通过后进入同场、同截止信息消融，不改正式规则。
