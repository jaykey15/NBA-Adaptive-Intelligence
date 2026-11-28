# Evidence-driven execution｜30场前瞻运行验收
目的：落实现有研究要求，不新增预测模块。形式校验与语义审查分开，实际冻结/结果/复盘账本仍是准入和评分唯一权威。本协议不是新的准入门禁或独立模型试验。自北京时间2026-11-29 00:00（2026-11-28T16:00Z）起，按所有已公开的赛程槽位及开球顺序前30场（包括漏冻结；未核实开球、缺日期赛程单列），不是先挑30场成功预测。真实确认、结果及复盘成熟后再判定试验；若赛程有修订或缺日期，报告为暂定。原累计30/100/300/1000与独立量化试验不改。

## 原有执行过程中的质量回执
按单场实际阶段读既有规范；完成真实研究、反证与交付前自审。无需重复写长报告，回执只作定位与缺口记录。每个新正式预测版本（包括有实质更新的临场版）为 pregame，已有无实质改变临场 outcome 回执保持；每次实际赛中AI研究为 live（无新增触发，纯程序采集不算），每个正式复盘版本为 postgame。取证与分析应发生在真实相应时点；严禁虚构查询、证据、时间、队伍、冻结或用赛后资料证明赛前研究。完成/部分/证据不足/未执行区别如下：
- completed：实际研究和结论，有当前同场的具体数据/来源定位，不能只写标题；关键回合须有真实事件编号，每队尽可能至少2个有意义的成功/失败或反制回合；教练/阵容/角色须有实证而非比分代理，媒体须按原四渠道研究。
- evidence_insufficient：已执行、确有获取限制，保存真实检索对象、UTC、结果和具体不足；未知不冒充结论。
- partial：实际研究但仍有可做缺项，指出下一步；当次交付前先补做，若时间不足如实记录，不延误合格正式冻结。
- not_executed：未开展，不可假装证据不足。

追加 JSON 至 reports/automation/execution/<game_id>/<phase>/<record_id>/<实际唯一UTC名>.json；record_id 是已使用的 prediction_id（pregame/postgame）或 observation_id（live）。两队按主客排列。可与原 inbox 请求同批提交，入库后解析验证；也可在该场合格记录保存后立即追加（赛前实际取证不晚于冻结，赛中不晚于终场）。不得为了回执拖延冻结，不得事后补造。旧文件不可覆盖，补充报告保留时间与原始文件。入库及回执分别远端读回。下面是仅格式示例，不能当实测数据：

```json
{"version":"1.0","phase":"pregame","game_id":"<实际ID>","record_id":"<实际prediction_id>","teams":["<主队>","<客队>"],"checked_at_utc":"<实际UTC>","stages":{"01_data_audit":{"status":"completed","finding":"<真实发现及反证/限制>","evidence":[{"artifact":"prediction","pointer":"/data_utilization/modules/0/module","source_ids":["PACKET"]}],"attempts":[]},"06_media_intelligence":{"status":"evidence_insufficient","finding":"<真实检索缺口>","evidence":[],"attempts":[{"team":"<实际队码>","query_or_page":"<真实查询或原始页面>","checked_at_utc":"<实际UTC>","outcome":"searched_no_relevant","detail":"<具体限制>"}]}}}
```

所有阶段逐项提交；未列出的阶段会自动记为未执行。阶段名为 scripts/execution_quality.py STAGES：pregame 十阶段+既有知识回读；live 当前比分钟、已结束节次、假说/反证、剩余路径；postgame 数值、球员/分节、双方战术教练阵容、双方真实回合、双方角色和备用手段、双方媒体、压力证据、错误及知识。现有 schema 数据中的 JSON pointer 必须指向已存在的具体标量，不是空对象、整份报告或未知字段；source_ids 使用实际该记录来源。artifact prediction/review/result/observation 对应当场已归档数据；event 可引用实际 live/events/*.jsonl，提供 path、event_id、revision、pointer（/action/description 或其他明确字段），不可用对手事件替代本队回合。外部检索如实填 attempts（team、query_or_page、checked_at_utc、outcome、detail），outcome 为 found / searched_no_relevant / unavailable / not_yet_released / conflict。有原始材料再写来源映射，不把尝试当作证据；完成状态需要实际定位且语义自查。赛前阶段须与本阶段字段匹配；赛后关键回合须可定位两个不同事件，采访完成须原 review 双方各4渠道完整检索。机器不能独立验证网页真的被阅读或战术结论真实，仍必须认真研究、主动反证；证据不足保留未知。没有正式预测的描述性研究仍保留在原 research-observations 路径，不能成为正式回执或成绩。

## 自动发现、纠正与验收
已有 court_report/ingest reindex 的 handoff.execution_quality 输出连续30场的预测覆盖、已核实开球、结果、逐版本回执、阶段状态、未支持的完成声明、待修项、复盘准入覆盖。仅报告，不改变评分或预测资格；报告异常显式 audit_error 不阻断研究。需要纠正的当次研究在现有执行内补做；已冻结阶段禁止补造，在后续原有研究中只做明确标记的补充研究；已完成正式复盘不重复派发，若需要补充保留原 review，追加实际新证据与新回执。对待正式复盘沿用既有两小时媒体窗口和有限补派。日常在已有回执验收、赛前/赛后任务或用户查询中读取 handoff.execution_quality.repair_queue 并报告缺口，优先恢复实际预测及完成当场；不新建定时AI调用、自动重复无限重试或强制等待无关材料。不因缺回执阻断正式记录，不把格式通过宣称研究质量充分。
30场后检查实际预测覆盖≥95%、必要环节实际完成或确有检索缺口覆盖100%、无未支持完成声明、已到复盘窗口的合格场次正式复盘≥95%。同时报告 completed 与 evidence_insufficient、partial、not_executed 分布；两类充分程度不能混为一谈。缺赛程、未确认开球、赛果未验证、复盘尚未到期或审计错误均披露，不自动判定通过；独立抽查实际取证及语义后才能给最终结论。目标是实际可追溯执行，不是伪造状态达标或证明预测能力提升。未完成的真实比赛计入缺口，不能删除。无新增调度/模型/付费 API。

### 回执语义边界
赛前 checked_at_utc 是实际完成当次自审的时点，必须不晚于正式冻结；可以稍后提交该已实际产生的回执，不得虚构时点。媒体研究优先复用原正式记录中各队四个 phase_checks：全部检索确有记录但教练/球员原文不全，标 evidence_insufficient；不能凭单队一次搜索通过双队媒体验收。知识回读的证据不足须有双队分别检索。赛中当前比分至少绑定双方比分及比赛钟，分节比较绑定实际使用的冻结预测和已结束节次观测，不能以未结束节次替代。机器仅检验定位，不证明回合语义或访谈真实性。
