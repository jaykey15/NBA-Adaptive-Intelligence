# NBA Adaptive Intelligence · V1.0

联网 AI 负责当场研究，Git 私有仓库保存有版本的研究记录，Python 校验时间和证据、生成报告并统计误差。第一阶段的交付目标是一场比赛从赛前冻结到赛后复盘，再到下一场能读回经验。正式账本初始为零场。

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
2. 在默认分支添加 inbox/<唯一名称>.json，外层仅有 kind 与 data 两键。kind 为 prediction、result、review、knowledge 或 candidate；data 值是符合相应 schema 的完整对象。JSON 标准不允许注释。预测的完整 Markdown 放入 analysis_markdown，冻结时自动生成可阅读的 .md 文件。
3. 推送请求触发 **File import**；也可从 Actions 手动选择同一工作流，输入已存在的 inbox 文件名。对有依赖的记录按预测→结果→复盘→知识/候选顺序提交，等前一条入账，再提交下一条。批次内按文件名排序，可以用 01、02 等前缀表达依赖。推送请求和真正冻结是两个时点；为排队和校验留出时间。
4. 检查默认分支的记录包及回执。相同内容重试幂等；同 ID 不同内容会被拒绝。修改 inbox 草稿不能更改冻结记录。Actions 排队、权限或并发推送冲突时先核对是否已有回执；缺失且仍在赛前则在默认分支最新提交上手动调度原文件。过时预测不可补记。严禁强推解决冲突。

## 本地或云端命令行

Python 3.10+（已测试 3.12），Git，直接 Python 依赖 jsonschema。首次安装依赖需要软件包来源；安装后所有导入、验证、统计、上下文和演示均可断网运行。命令从项目根目录执行。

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
| config、schemas、prompts、AGENTS.md | 版本、全套分类、五类输入 schema、三份工作提示词与操作规范 |
| predictions/<prediction_id>/ | 冻结 JSON、Markdown 和 SHA-256 回执，按版本追加 |
| results/<game_id>/、reviews/<prediction_id>/ | 最终赛果、每个版本的独立审计 |
| knowledge/{teams,players,tactics}/<subject>/<entry_id>/ | 有来源、有效期和类型的观察或假设；teams 下另有30个球队入口 |
| knowledge/rules/、evolution/{candidates,validated,rejected}/ | 当前正式规则、候选及未来受审升级记录 |
| SYSTEM_STATE.json、reports/、calibration/ | 由原始记录重建；各指标单独记录有效分母 |
| market/ | 预留历史研究数据；可在赛前记录当时市场快照 |
| scripts/、tests/、.github/workflows/、inbox/ | CLI、离线验收、云端自动校验和文件入口 |

所有时间使用带 Z 的 UTC ISO 8601。证据依次记录 source_id、URL、标题、发布时间、取证时间、适用场次或窗口、grade 和 covers（字段名数组）。没有公布精确发布时间时，published_at_utc 填 null 并注明原因，以实际检索时间作为最早可证实的已知时点。完整分析中再用 source_id 对应具体数字与判断。查不到数据以 null 和 missing_data 中的 JSON 路径说明，示例为 `"/team_form/home/last10": "官方接口不可用，备用来源只有赛季汇总"`。空数组表示有依据的空集合。未知首发不能用空列表伪装完整阵容。示例中的 example.invalid 与所有球队统计都属于合成数据。

得分、球员数据均含加时，分差为主减客，四节走势只对应常规时间。概率、命中率和篮板率用 0–1，小数形式；交流时可转为百分数。效率单位为每100回合得失分；节奏为每48分钟回合数，罚球率采用 FTA/FGA，球队总篮板率为本队总篮板除以双方合计。来源定义不一致应注明并留空不可比值。

## 冻结、计分与经验复用

- 只有 evidence published ≤ retrieved ≤ cutoff ≤ created ≤ recorded < scheduled tipoff 的赛前记录可进入账本。冻结时间由执行程序生成，CLI 无回填时钟选项。实际提前开球时按 actual_tipoff 再剔除迟到版本。每场只选剩余合格版本中最后冻结的一份，无合格版本的比赛不进入成绩。
- 预测结果中包含 accuracy、二元 Brier（主队胜为1）、主客队得分 MAE、分差及总分 MAE。Brier 为 (p−y)² 的均值。每个预测区间单独检查命中，逐场保留球员区间中点误差。0.5 胜率保留 Brier、胜负弃判；缺失字段只影响相应指标分母。分箱为未经拟合的描述统计。
- 分析人员逐一撰写复盘九项判断、每个假设及六种压力测试。score 命令提供可复现数值，定性归因需证据支持。程序检查项目完整、来源关联和数据一致性，人工负责核验网页真伪、自然语言结论及比分以外的战术判断。
- 经验更新按同一 subject_type、subject、topic 追加新 entry_id，新记录可用 retired 显式废止旧判断。球队交易或教练变更时应标记相关条目；context 只选到查询时间为止最新且未过期的有效条目。历史案例仍可回看。候选仅存 Proposed，单独存放；V1.0 没有自动晋升正式规则的入口。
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

## MVP 验收与路线图

运行 tests 和 demo 即可复现。演示在临时目录的合成时钟中冻结、导入赛果、复盘、更新知识、登记候选并读取下一场上下文。演示主队预测112–106，实际110–108；胜负命中，篮板假设失败，Brier 0.09、分差绝对误差4分、总分误差0分。正式报表初始样本数为0。详见 reports/acceptance.md。

| 版本 | 已有基础 | 后续交付 |
|---|---|---|
| V1.0 | 预测和复盘双格式、冻结、来源/时点验证、E01–E15、知识条目、候选、基础分箱和统计、上下文与云端工作流 | 部署后的首次真实冻结及官方赛果核验 |
| V1.1 | 30队入口、球员/战术条目、错误计数 | 建立赛季与交易事件失效机制、积累可复用案例 |
| V1.2 | 基础指标与固定版本选择 | 时间切分、主场/Elo/效率/市场去水基准、配对比较、Log Loss、ECE、RMSE、分层及独立校准 |
| V1.3 | 可存赛前市场快照 | 逐时点报价、可成交量和费用，含价差、滑点、延迟及未成交的模拟 |
| V2.0 | 有来源的候选登记 | 独立验证、同样本版本比较、审核升级与回滚 |

没有配置定时预测或模型调用。自动化工作流接收已经完成研究的文件。真实的预测优势需要与预先固定的基准、独立样本作比较。
