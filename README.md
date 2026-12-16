# NBA Adaptive Intelligence · V2.0.2

运行检查见 [赛前数据恢复和同场对照](docs/forecast-recovery.md)。正式版本以 SYSTEM_STATE.json 为准。

联网 AI 负责当场研究，Git 私有仓库保存有版本的研究记录，Python 校验时间和证据、生成报告并统计误差。第一阶段的交付目标是一场比赛从赛前冻结到赛后复盘，再到下一场能读回经验。最新正式记录数见 SYSTEM_STATE.json。

## 日常使用（无需在自己的电脑上运行 Python）

| 场景 | 可直接发给有仓库权限的联网 AI |
|---|---|
| 赛前 | 读取本仓库状态、当前规则、两队历史和最近表现。按 prompts/pregame.md 分析北京时间〔日期〕的〔客队〕对〔主队〕，核实实际开球时间，提交预测并给我冻结回执。 |
| 临场 | 同一 game_id 获取最新伤病，用新 prediction_id 冻结更新，说明与上一版的差异。 |
| 赛后 | 按 prompts/postgame.md 获取官方最终数据，逐项核对冻结预测，记录有证据的失误，更新球队知识和系统表现。 |
| 阶段审查 | 按 prompts/evolution.md 汇总重复错误和反例，登记具备验证条件的候选规则。 |

新对话从 SYSTEM_STATE.json、当前规则、reports/context_index.json 的两队键、reports/latest.md、calibration/latest.json 开始。索引给出球队/球员条目位置和近期预测、复盘入口。按需取该场 data.json、report.md 和 receipt.json。球员可按 subject_id 或球队定位；对跨队战术可检索 knowledge/tactics。再次核对当日事实。若仅有读取权限，联网 AI 可交付完整输入 JSON 给有写权限的执行者。

## 首次部署至私有 GitHub

目标仓库名 NBA-Adaptive-Intelligence，默认分支 main。此包包含 .github/workflows，请保留隐藏文件。已配置 GitHub CLI 与 Git 身份的环境可在解压后的项目目录执行以下命令（新仓库）。若已存在受版本管理的工作树，从对应步骤继续。

```sh
git init -b main
git add .
git commit -m "Initialize NBA research ledger v1.0.0"
gh repo create NBA-Adaptive-Intelligence --private --source=. --remote=origin --push
```

若已建空仓库，用 GitHub 提供的 clone URL 执行 git remote add origin 和 git push -u origin main。开通 Actions；File import 需要 contents:write，Validate research archive 仅读取。仓库组织策略或分支保护若拒绝自动推送，可在有权限的工作分支运行 CLI、验证后合并。使用可信写入账户、保留工作流日志，按需要将 Validate 设为必需检查并保护默认分支和工作流。初次部署先检查 Actions 页面上的实际运行结果。日常无需常驻服务器或模型密钥。

## 通过 GitHub 提交文件

1. 按 schemas/ 或 tests/fixtures/ 的字段格式生成一份真实记录。fixtures 仅作形状参考。使用官方固定 game_id，需新版本时给新的 prediction_id，如 NBA-0022600001-v02。
2. 在默认分支添加 inbox/<唯一名称>.json，外层仅有 kind 与 data 两键。kind 为 prediction、result、review、knowledge、candidate、audit、quote、study 或 decision；data 值是符合相应 schema 的完整对象。JSON 标准不允许注释。预测的完整 Markdown 放入 analysis_markdown，冻结时自动生成可阅读的 .md 文件。
3. 推送请求触发 **File import**；也可从 Actions 手动选择同一工作流，输入已存在的 inbox 文件名。对有依赖的记录按预测→结果→复盘→知识/候选顺序提交，等前一条入账，再提交下一条。批次内先按记录依赖、再按文件名排序，可以用 01、02 等前缀表达依赖。推送请求和真正冻结是两个时点；为排队和校验留出时间。
4. 检查默认分支的记录包及回执。相同内容重试幂等；同 ID 不同内容会被拒绝。修改 inbox 草稿不能更改冻结记录。Actions 排队、权限或并发推送冲突时先核对是否已有回执；缺失且仍在赛前则在默认分支最新提交上手动调度原文件。过时预测不可补记。严禁强推解决冲突。

## 本地或云端命令行

Python 3.10+（已测试 3.12），Git，直接 Python 依赖 jsonschema。首次安装依赖需要软件包来源；安装后研究数据导入、统计、上下文和演示均可断网运行。正式规则决策导入另需联网核验所有者审批。命令从项目根目录执行。

```sh
python -m pip install -r requirements.txt
python scripts/nba.py check
python -m unittest discover -s tests -v
python scripts/demo.py
python scripts/nba.py context BOS WAS --topics E04 rebounding
```

以下 file.json 是由联网 AI 整理的**裸数据对象**；CLI 不使用 inbox 外层。示例 ID 请换成自己的。

```sh
python scripts/nba.py import prediction prediction.json
python scripts/nba.py show prediction NBA-0022600001-v01
python scripts/nba.py import result result.json
python scripts/nba.py score NBA-0022600001-v01
python scripts/nba.py import review review.json
python scripts/nba.py import knowledge knowledge.json
python scripts/nba.py import candidate candidate.json
python scripts/nba.py context BOS WAS --players player-id --topics E04
python scripts/nba.py refresh
python scripts/nba.py check
```

普通导入会自动重建状态与报告。context 可传 --as-of UTC 和 --limit N，按可用时间筛选结果、复盘、经验和指标。语境中的 rules 为当前发行版；严格历史回放须检出当时版本的代码、规则和球队资料再执行。context 的相似案例按共同球队、错误标签和时间排序；不会将全库塞入上下文。

## 保存结构与数据约定

| 位置 | 读写约定 |
|---|---|
| config、schemas、prompts、AGENTS.md | 版本、全套分类、版本化研究及审计 schema、三份工作提示词与操作规范 |
| predictions/<prediction_id>/ | 冻结 JSON、Markdown 和 SHA-256 回执，按版本追加 |
| results/<game_id>/、reviews/<prediction_id>/ | 最终赛果、每个版本的独立审计 |
| knowledge/{teams,players,tactics}/<subject>/<entry_id>/ | 有来源、有效期和类型的观察或假设；teams 下另有30个球队入口 |
| knowledge/rules/、evolution/{candidates,validated,rejected}/ | 当前正式规则、候选及未来受审升级记录 |
| SYSTEM_STATE.json、reports/、calibration/ | 由原始记录重建；各指标单独记录有效分母 |
| market/ | 历史盘口、可成交深度与纸面模拟输入 |
| scripts/、tests/、.github/workflows/、inbox/ | CLI、离线验收、云端自动校验和文件入口 |

所有时间使用带 Z 的 UTC ISO 8601。证据依次记录 source_id、URL、标题、发布时间、取证时间、适用场次或窗口、grade 和 covers（字段名数组）。没有公布精确发布时间时，published_at_utc 填 null 并注明原因，以实际检索时间作为最早可证实的已知时点。完整分析中再用 source_id 对应具体数字与判断。查不到数据以 null 和 missing_data 中的 JSON 路径说明，示例为 `"/team_form/home/last10": "官方接口不可用，备用来源只有赛季汇总"`。空数组表示有依据的空集合。未知首发不能用空列表伪装完整阵容。示例中的 example.invalid 与所有球队统计都属于合成数据。

得分、球员数据均含加时，分差为主减客，四节走势只对应常规时间。概率、命中率和篮板率用 0–1，小数形式；交流时可转为百分数。效率单位为每100回合得失分；节奏为每48分钟回合数，罚球率采用 FTA/FGA，球队总篮板率为本队总篮板除以双方合计。来源定义不一致应注明并留空不可比值。

## 冻结、计分与经验复用

- 只有 evidence published ≤ retrieved ≤ cutoff ≤ created ≤ recorded < scheduled tipoff 的赛前记录可进入账本。冻结时间由执行程序生成，CLI 无回填时钟选项。实际提前开球时按 actual_tipoff 再剔除迟到版本。每场只选剩余合格版本中最后冻结的一份，无合格版本的比赛不进入成绩。
- 预测结果中包含 accuracy、二元 Brier（主队胜为1）、主客队得分 MAE、分差及总分 MAE。Brier 为 (p−y)² 的均值。每个预测区间单独检查命中，逐场保留球员区间中点误差。0.5 胜率保留 Brier、胜负弃判；缺失字段只影响相应指标分母。分箱为未经拟合的描述统计。
- 分析人员逐一撰写复盘九项判断、每个假设及六种压力测试。score 命令提供可复现数值，定性归因需证据支持。程序检查项目完整、来源关联和数据一致性，人工负责核验网页真伪、自然语言结论及比分以外的战术判断。
- 经验更新按同一 subject_type、subject、topic 追加新 entry_id，新记录可用 retired 显式废止旧判断。球队交易或教练变更时应标记相关条目；context 只选到查询时间为止最新且未过期的有效条目。历史案例仍可回看。候选仅存 Proposed，单独存放；验证与审阅流程见下文。
- 记录完整性采用目录原子发布、写锁、规范化 JSON、回执及 Git 历史差异检查。CI 检查新预测到达工作流的可信时间，已归档文件的修改和删除会报错。托管导入以 GitHub runner 时钟冻结，写入工作流自行运行整套校验。单机文件和自报来源时间本身不能独立证明预测早于比赛，保留远端提交与工作流运行作为外部记录。

## 排错与恢复

| 表现 | 处理 |
|---|---|
| schema / Missing reasons / source mapping | 校验错误列出字段或原因。补齐来源和空值说明后，用同一请求重试。 |
| after tipoff / Future quote / Evidence outside time window | 核对时区和原始发布日期。若已开球，放弃本场赛前入账；单列赛中或回顾研究。 |
| Frozen ID conflict | 比较已冻结文件。临场更新另建预测 ID。已发布赛果的官方更正需保留旧记录并做受审版本迁移。 |
| Concurrent writer | 等待正在写入的任务结束。只有在确认无写者、保存现场后才清理遗留的空 .nba-write.lock，再运行 check。 |
| 统计残缺或导入后中断 | 先核对记录包。refresh 根据已提交包重建所有派生文件，然后 check；原请求可以重放。 |
| GitHub 流程排队、权限拒绝或推送被拒 | 查看该运行和默认分支回执。可在最新分支手动调度指定请求；有冲突时重新读取最新记录，不覆盖。 |
| NBA 数据服务故障 | 联网 AI 使用可核实的替代来源；无法核验的值留空。已取得来源的记录可离线导入。 |

## 1.1 研究、统计及复盘

- 新预测使用 schemas/prediction-1.1.schema.json，标记 schema_version=1.1、system_version=1.1.0。支持原无版本字段的1.0.0记录；按原渲染规则原样校验历史回执。正式研究规则仍为1.0.0。新版十部分、原始A–F与原有六类风险都在 prompts/pregame.md。
- research.windows 的 ORB%、DRB%、eFG%、TS%、三分/篮下出手与终结等按小数记录；篮下要声明区域定义、二次进攻得分要声明每场或每百回合；对手强度需同时给出定义。每个窗口记录真实样本量。unknown 字段有逐项原因。
- 写完十节后运行 `python scripts/nba.py render draft.json`，把输出存为 analysis_markdown。程序将主队胜率/比分和十节正文与结构化输入比对。其他自由文本的统计口径、因果解释和来源真实性仍由审阅者复查。
- `python scripts/nba.py audit PREDICTION_ID` 显示来源与完整性。另以 audit 请求提交从第二份来源取得的观测值、URL、定位及取证时间；程序与冻结 JSON 路径逐字段比较，结果见 reports/independent-checks.json。区分不同来源、不同审阅人、同人复读；同一新闻转载和共同数据供应商并非独立证据。
- `python scripts/nba.py status REQUEST_STEM` 或 reports/imports/ 可查成功/失败及原因。合并积压请求；重复成功请求幂等。文件或校验失败单独记录，其他合格记录继续。每次写冲突从最新远端状态重新验证，最多3次。单个失败重试可按文件名手动调度。受保护分支若拒绝写入，Actions 日志为准。
- `python scripts/nba.py evaluate` 或 reports/evaluation.json 提供首版、开赛前60分钟时的最后一版、最终版、仅有更新的比赛四组成绩。每场每组最多一份，过实际开球和候选影子版本从正式成绩剔除。Brier、自然对数 Log Loss（概率边界裁剪至1e−15）、十等宽箱ECE、MAE/RMSE、得分与球员区间覆盖率均附分母。分层包括胜率、热门方、球队、版本、体能、伤停及节奏；未知单列。球员覆盖率按有匹配的球员×指标计。
- 基准只使用截止时已入账的历史赛果或同份冻结资料。主场经验率、Elo（初始1500、主场60、K=20；双方必须有历史）、效率模型（双方攻防效率均值×平均pace，用13分标准差映射概率）、两侧十进制赔率比例去水。仅在各基准与AI均可用的同场次作配对；列出比赛ID、双方Brier与按UTC比赛日聚类重抽样的95%区间。稀疏账本上的主胜率和Elo反映本仓库覆盖的比赛；不是全联盟基准历史。空样本不产生排名。
- 温度校准按开球日顺序60%/20%/20%切分，清除下一期最早预测截止时尚未入账的赛果；训练选择温度，验证和测试分别对比原始概率。各期至少60/20/20个有效案例且有两类结果，验证改善及测试区间改善才列 eligible_for_review。滚动报表仅用于研究，未自动启用任何校准器。正式版本声明需锁定未使用过的前瞻测试期。
- 球队、球员与战术知识按观察增量写入，支持 applicability、observed_metrics、invalidation_triggers。交易、教练或角色变化后以新增 retired 条目使旧知识失效。context 读取有效记录及相关可追溯来源复核。

## 受控规则研究

candidate 提出问题，study 在测试期开球前登记开发样本、规则ID、旧/新模型标签、主要指标、容许副作用及最小配对数（真实研究至少30场）。challenger 预测使用 research.variant=challenger 和 candidate_rule_id；正式版使用 production。两份预测用同一证据截止时点，在开球前分别冻结。执行 `python scripts/nba.py trial STUDY_ID`。保留精确配对、未配对、独立期、按比赛日聚类的不确定区间及误差方向；未记录的比赛不会构成分母。分层错误表列出带该错误的已审场次以及同条件下未记该错误的场次，后者是反例线索。

通过、拒绝、废止、回滚分别创建 decision。仓库所有者需在本仓库审阅PR时批准该具体决策，在已批准的 review 正文独立一行写入 `NBA-APPROVE <digest>`。digest 为去掉 approval_url 后用 records.encode 规范序列化的 JSON 字节的 SHA-256，可用下面的命令计算。decision 的 approval_url 指向该 review，previous_decision 指向上一事件。校验人、审批状态和摘要；正式规则激活仍需明确批准对应的规则文件变更，历史版本始终可读。状态见 reports/rule-trials.json。

```sh
python -c "import sys,hashlib;sys.path.insert(0,'scripts');from records import read,encode;d=read('decision.json');d.pop('approval_url',None);print(hashlib.sha256(encode(d)).hexdigest())"
```

## 历史价格研究

quote 请求存入 market/quotes，含 game_id、market_id、观测时间、节次/本节剩余秒数、比分、犯规、球员状态、两队方向的 bid/ask、挂单量、费用和滑点。book、indicative、trade 三类分开。已结算赛果从 results 取得。用 UTC 预先指定入场/退出时点，执行 `python scripts/nba.py paper GAME MARKET home START_UTC --end EXIT_UTC --quantity 1 --delay 2 --max-wait 15`；省略 --end 即对比持有至结算。只有延迟后窗口中足量、费用及滑点齐全的订单簿才可模拟成交；未成交与持仓未结算单列。此版本假设标的为两方胜负、每张赔付1且结算无额外费用，缺少队列/撤单历史时只能做假设性回放。未连接账户或执行交易。

验收记录见 reports/acceptance.md；版本差异见 CHANGELOG.md。

## V1.2 运行验收与降级

`reports/automation/latest.json` 的 health 字段记录心跳、各场观测新鲜度、任务计数与研究执行路径。必须把心跳与当前 UTC 比较；文件中成功状态并不保证调度持续运行。定时工作流为尽力调度，比赛常见活跃时间每10分钟触发，按赛程开球前120分钟生成初版到期任务；45秒仅用于显式连续采样模式。无 API 配置时仍使用外部联网 AI，不会自动产生付费调用。官方比分与统计不可用时，严格匹配比赛和球队的 ESPN 备用比分仅供降级展示，不作为赛中预测或官方赛果。比赛显示 Final 但正式赛果尚未入库时，复盘为 awaiting_verified_result，不能假称完成。完整赛后解释仍需外部 AI 按 postgame 提示词执行。

## V1.2 运行闭环补丁 2

- `reports/automation/handoff.json` 是外部 ChatGPT 的交接入口：完整赛程分母、任务状态、每个未开球比赛的当时可用知识/历史赛果、每个正式完赛版本的数值复盘、缺采节点及知识读回。正式战术复盘仍按 postgame schema 另行导入。
- `context` 新增 recent_verified_games，只读取在研究截止前已经入库且与球队有关的官方赛果。单场事实不能当作通用战术规则。
- Final 已显示但正式赛果尚未通过核验的预测场次，在 72 小时有界窗口内持续重试。导入成功立即更新任务和交接报告，避免必须等待下一次采集。
- 禁用付费 API 研究路径；工作流不读取 API 密钥。ChatGPT 既有每日及小时任务为外部研究执行者；小时任务发现有应处理比赛且心跳超过阈值时，若无正在运行的采集任务，则通过独立 jobs/requests 请求触发一次恢复。GitHub Actions 使用量受账户额度限制；无秒级或永不中断保证。
- 历史回放必须显式选择，恢复请求只采集当前可见数据，不补造过去的赛中节点。

## V1.3 结构化数据仓库（增量模块）
`config/warehouse.json` 注册 SportsDataverse 和 BoxScore Lab 的实际下载地址；默认 permission_pending，只有记录了适用范围和可核验权限依据才能启用自动下载。`scripts/warehouse.py` 校验逐场双边比分、投篮与唯一性，生成赛季/15/10/5场及主客场窗口、球员日志、官方高级统计、五人阵容和球员战术证据。估算效率与官方口径分别保留。`warehouse/index.json` 定位最新不可变快照和 `match_packets`，每场研究必须实际读取并引用 SHA-256。授权未确认时仍生成明确降级的本场数据包，不产生虚构统计；实时伤病与首发必须另核验。`python scripts/warehouse.py --download` 仅下载获批准的数据源，需额外安装 requirements-warehouse.txt；无付费API。当前赛季配置为结束年2027，下一赛季需更新资产清单。此模块并非已验证的预测优势。

### V1.3.2 情境特征
新增日期型休息、主客场转换、连胜/连败、投篮区域和双人组合四格交互（未调整）的分析模块；仅在相应授权源有数据时填充。BALLDONTLIE 免费赛果适配器需要用户自己的免费 API key（GitHub Actions secret BALLDONTLIE_API_KEY）、变量 NBA_BDL_ENABLED=true 及对第三方权利的审核；默认不启用。绝不调用付费端点。赛前模板要求引用实际样本及缺失原因。连续胜负不自动产生预测反转，组合交互不等于因果效应。正式效果必须进行同场、同截止时点的前瞻配对比较，不能以处理测试代替预测验收。

[数据包前瞻验收方案](docs/warehouse-validation.md)。运行 `python scripts/packet_quality.py` 核查正式预测数据包覆盖与完赛评价；不同比赛的覆盖组不能当作配对因果比较。

### Initial populated research snapshot
The explicitly requested first private descriptive snapshot uses publisher-stated CC BY 4.0 and attribution, not a claim of NBA consent. It persists calculated team/player/lineup/play-type/shot summaries, not full source files. See `warehouse/index.json` (`team_paths`, `packets`, original snapshot UTC and source manifest). Automatic comprehensive refresh remains permission-gated; normal empty runs cannot replace populated data. Never use this snapshot as gambling data or pretend that its underlying source date has refreshed. Obtain appropriate upstream rights for ongoing collection.

### V1.3.3 大胜路径与分差分布
新增三方向研究及 scripts/blowout.py。新正式预测必须包含 blowout_analysis，旧预测完全保留。尾部概率仅在同规则首次合格冻结预测的时间分割达到60/20/40最小样本且各事件验证和测试分别至少5正5负、优于历史无条件Brier时给出研究估计；分节另做区间覆盖验证。不自动激活正式模型。样本不足时所有数值为null。

持续检查 `reports/blowout/latest.json`，区分新模块正式预测数量、合格完赛样本、数字概率与真实评分。60/20/40 为三个集合的最低数量，固定60/20/20日期分割通常需要约200场或更多；尾部类别不足时还要增加样本。重复滚动检查不代表独立复证，不自动激活规则。

### V1.3.4 媒体情报与教练意图
新预测的 media_intelligence 记录双方四类渠道检索、采访摘要、来源、时间、可观察指标及使用方式；关联复盘逐条核验。媒体证据保存于原有不可变 prediction/review bundle，下一场 context 和 handoff 回读 prior_media_intelligence。没有采访不等于没有风险，明确记录不可用。此模块没有自动爬取视频、付费新闻或定量情绪模型，实际取证由既有联网研究任务执行。历史冻结记录不变。

### V1.4 数据充分利用与多阶段研究
`warehouse/research_index.json` 指向每场 `research_briefs`，自动抽取九类真实锚点、同口径差值和投篮对位。新正式预测引用 PACKET+BRIEF，逐字段数值对账；不能证明 AI 语义推理完全充分。`prompts/modules/` 十阶段独立清单，采访情报为第6阶段且必做，后续复盘回读。仓库发布/赛中交接/导入自动重建索引与交接；原始时间仍严格36小时，授权未解决时明确阻塞，不伪装更新。现有规则不升级，不新增付费API。

V1.4 媒体强化：双方四类来源之外，四个赛前时段及四个赛后时段分别核验，明确检索时间、来源、状态。所有新复盘也包括旧预测的首次复盘；未发布不虚构、不阻止客观复盘。赛前采访与赛后自述只在明确证据范围内影响研究。

初版研究采用逐场 T-120 滚动调度，不再前一天批量预测。ChatGPT 小时扫描是尽力调度，不能保证每场恰好提前120分钟；先到期开球的比赛优先，临场与赛后任务保持独立。数据准备和赛程发现可提前运行。

### V1.4.1 证据追踪
每个新预测保存 evidence_trace，所有数据模块、来源与采访逐项关联影响；已知分差的基础值与量化调整对账。赛后逐条 evidence_review，对预注册数值阈值按真实结果自动核对。`reports/evidence/latest.json` 随账本 refresh 汇总版本覆盖，旧记录不回填；数值一致性不等于因果证明。

证据生命周期：`config/research_pipeline.json` 的 `lifecycle_prompts` 是阶段入口，包含共同契约、初版、临场、赛中、赛后、知识回读及阶段性验证。临场及赛中说明为解释性研究记录，正式预测和复盘仍使用原有冻结 schema。阶段性评价不自动提升规则。

V1.4.2 新预测的 Player Role Transition 覆盖双方七类角色，区分历史实际、教练意图、预计分工和真实执行；关联现有 evidence_trace 与采访。对应赛后检查及下一场 prior_role_transitions 回读。新增的是结构化研究与验证，不是追踪数据采集器，不自动量化角色变化影响。

V1.5 数据层：新增 `reports/warehouse/longitudinal.json`（逐场档案、事件/观测覆盖、已入库媒体与角色时间线）及 `reports/warehouse/source_attempt.json`（实际更新尝试）。新赛程可从原不可变快照补包，原始时效及权限门禁不变。该索引不补造历史 BoxScore、追踪数据或未验证赛果。

V1.5.1 多源候选目录：`config/source_candidates.json`，每日公开元数据核验 `reports/warehouse/source_inventory.json`，来源及接入门禁见 `docs/source-onboarding.md`。候选资产可访问并非获得数据使用权或正式导入；原仓库的源时效和授权门禁保持不变。

### V1.6.0 free data engine (staging)
`config/free_source_engine.json` + `scripts/free_source_engine.py` extend daily free-source inventory with approval-gated Parquet validation, NBA team/player game summaries, Bill Mill rotation/event coverage, same-namespace score/minute reconciliation and quarantine. See `reports/warehouse/free_source_engine.json` and `docs/source-onboarding.md`. SportsLeader schema mapping and production packet integration require actual approved sample validation. The existing immutable warehouse, permissions, formal results, prediction rules and no-paid-API policy are unchanged.

### V1.6.1 Archived official-result recovery
If final official box/PBP removes UTC timestamps, `scripts/archive_result_recovery.py --apply` can reproduce the final score, periods, named player statistics and exact opening jump from earlier immutable official snapshots. It requires final box and PBP period-score reconciliation, per-team player points and minutes, and exact stable-ID name mapping. When the exact buzzer time is absent, `final_time_bounds` records the last timestamped in-game action and the first verified official final box acquisition; `final_at_utc` is the upper bound in this explicitly marked case. It is not an invented actual finish time. Pregame eligibility uses the exact archived opening jump; live scoring uses the conservative lower bound. Missing starters and other facts remain null. No new source permissions or backdating. The cloud courtside workflow runs recovery before and after collection; results still use Ledger.put and immutable receipts. This is not comprehensive third-party database approval.

### V1.6.2–V1.6.3 operational reliability and review
See docs/operations-v162-v163.md, reports/automation/reliability.json and formal inbox receipts. Distinct-game coverage, expiring CAS claims, cross-date review backlog, bounded transient import retry, unique same-team diacritic matching, and prospective candidate trial. Production weights remain unchanged. Third-party permission is independently gated.

Free source rights recheck: docs/source-rights-review-20261125.md. Import retries can be triggered through jobs/import-requests when explicitly retryable; registered shadow trial arithmetic can be independently reproduced via scripts/shadow_trial.py. No automatic production promotion.

### V1.7.0 / V1.8.0 first implementation
`reports/quantitative/game_mart.json` is a time-safe logical game/team/player/period data mart derived from admitted results. `python scripts/quantitative.py --team DEN --as-of <UTC>` queries only known rows. `reports/quantitative/latest.json` contains independent fixed-parameter Elo and efficiency previews, strictly chronological ridge readiness and 14-day operations measures. Bounded aggregate snapshots are not reconstructed historical rows. Upcoming forecasts may be archived in `warehouse/quant_forecasts` during T-120; only exact remote readback in a later fetched snapshot before actual tip permits scoring. No automatic model promotion; source approval stays unchanged. See prompts/quantitative_research.md.

External benchmark: `reports/quantitative/external_benchmark.json` stores only Clutch's expressly CC BY 4.0 publisher-produced probabilities for future games, attribution and readback time; no scores or third-party feed. A bounded free workflow checks the published API; compare through exact team/scheduled tip match and actual pretip receipt, not retrospective publisher timestamps. Not a training data feed.

### V1.7.1 fixed historical research lane
See docs/historical-training.md, config/historical_training.json, reports/historical/latest.json. The workflow audits a pinned public fact-only EGE release and checks BoxScore Lab metadata. BDL free Games adapter requires secret and documented scope approval. Full 2021–22 through 2025–26 regular seasons only; 3/1/1 season split, same-day batching, warmup, no training/test leakage. Historical research records do not enter the official ledger or activate production.

### V1.7.2 zero-account static research
See docs/no-key-history.md. The separate pinned historical research job requires no credentials and reports retrospective models in reports/historical/no_key_static.json. Only aggregate research output, no raw statistical mirror or production use. Weekly metadata audit in reports/historical/no_key_inventory.json; no recurring stats download. BDL remains optional fallback.

### V1.8.3 market benchmark
See docs/market-benchmark-v183.md, config/market_benchmark.json and reports/market/{historical,prospective}.json. Historical open/close retrospective reference and strict prospective paired time-cutoff research are separate; no production change or financial transactions.

### V1.8.4 market residual and virtual exposure laboratory
See docs/market-residual-v184.md and reports/market/residual_v184.json. Frozen two-season historical exploration, regularized market-logit offset, equal-exposure synthetic payoff risk experiment, no production deployment or real-money transactions.

### V1.8.5 totals and live shadow research
See reports/market/totals_v185.json, live_dynamic_v185.json and live_source_inventory.json. Fixed historical total distribution and separate live remaining possessions shadow; no production change, no real-money or current market collection. Historical totals-side prices are unavailable; centered line baseline is assumed, not a measured market probability.

### V1.8.6 scoring mechanism readiness
See docs/pace-efficiency-v186.md. Separate research-only possession/PPP and opponent-adjusted model primitives, exact error decomposition. Synthetic tests and data scope audit only; advanced historical fitting blocked. No new data collection or production integration.

### V1.8.6.2 historical data quality gate
See docs/historical-quality-v1862.md. Full-season checks, reproducible stratified official reconciliation, explicit scope prerequisite and isolated evaluation functions; no advanced-data permission inferred. Fixed small score-only sample is independent of advanced acceptance.
