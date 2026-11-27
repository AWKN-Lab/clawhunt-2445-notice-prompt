# clawhunt-2445-notice-prompt

ClawHunt #2445（S5-OPS-022）最小可验证样品：会员空间平台 · 小程序订阅消息与站内通知提示词：字段级字数约束。

模板 `prompts/ops/copy_notice/v1.md`（feature_code=`ops.copy.notice`）与调用代码、模板定义 `config/ops/notice_templates.yaml`、5 组虚构样例的调用结果、单元测试。

## 一键复跑

```bash
bash setup.sh
```

预期输出末尾为 `SELFTEST: PASS`。自测分五步：加载器校验、生成 5 组样例结果、pytest、变异自证、MANIFEST 核验；任一步失败即退出非零。

环境：Python >= 3.11；依赖只有 pytest 与 pyyaml（`requirements.txt`），找不到可用解释器时 `setup.sh` 会建本地 `.venv` 安装。

## 结构

```text
prompts/ops/copy_notice/v1.md  提示词：5 种通知类型、字段级字数约束、变更类禁推测原因、禁直发
config/ops/notice_templates.yaml  模板定义：template_key、字段 key、类型、label、max_len（编号虚构）
src/notice_prompt/
  loader.py                   加载器：校验模板定义（5 种类型、thing ≤ 20、action_text = 6）
  checker.py                  检查器：字数约束、事实逐字一致、变更原因与费用检查
  mock_llm.py                 确定性 mock（不调真实模型）：只写提示类字段与站内通知
  client.py                   调用：系统填事实字段 → mock 写提示字段 → 全量校验；禁直发
data/samples.json             5 组虚构输入（每种类型 1 组）
data/results.json             5 组调用结果（由 scripts/generate_results.py 生成）
scripts/
  generate_results.py         生成 data/results.json 与 examples/*.md，附检查器输出
  mutation_check.py           变异自证：M1/M2/M3 各应让对应测试变红
  make_manifest.py            重算 MANIFEST.sha256
tests/                        68 项：AC1 12、AC2 21、AC3 14、AC4 8、提示词 9、禁直发 4
examples/                     5 组样例的输入与输出（每种类型 1 个文件）
evidence/                     原始测试与自测日志
```

## 规则（提示词、模板定义与代码共同执行）

- 事实字段（活动名称、时间、地点等）由系统直接填入，不交给模型；模型不得改写、不得缩写、不得换算。
- 模型只撰写提示类字段：thing 类型「温馨提示」≤ 20 字；站内通知 title ≤ 30 字、body ≤ 200 字、action_text ≤ 6 字。
- 活动变更类必须如实说明变更项，变更内容由输入给出，不得推测原因；输入里没有的变更原因一个字也不许写。
- 不得出现费用计算，AI 不计算任何金额；输出中不得出现「元」「费用」「金额」。
- 输出为 L2 草稿，进入复核队列；真正的推送由通知模块在主管批准后由人工触发，本功能不得直接对外发送。

## 交付物对照

- 模板文件 v1：`prompts/ops/copy_notice/v1.md`
- notice_templates.yaml 示例（虚构模板编号）：`config/ops/notice_templates.yaml`
- 5 组虚构样例：`data/samples.json`、`data/results.json`、`examples/`
- 规则说明：本 README 与 `prompts/ops/copy_notice/v1.md`
- 依赖 S5-GW（模型网关与 AI 复核队列）：本样品用确定性 mock 先行，未接真实网关；README 已写明对接点（`src/notice_prompt/mock_llm.py` 替换为网关调用，`client.py` 的 `generate_notice` 签名不变）。

## MANIFEST 说明

`MANIFEST.sha256` 覆盖全部入仓文件，但不含两项：`MANIFEST.sha256` 自身，以及自测输出日志 `evidence/selftest-setup-sh-20261127.log`——后者是自测的输出文件，写入即改变自身哈希，无法列入清单自证。
