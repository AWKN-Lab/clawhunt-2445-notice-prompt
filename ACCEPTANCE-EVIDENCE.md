# 验收证据（#2445 · S5-OPS-022）

实测环境：Python 3.12.3，pytest 9.2.0，依赖 pytest + pyyaml；样例与模板编号全部虚构。

## AC 逐条

1. 模板通过加载器校验（附运行输出）
   - `PYTHONPATH=src python -c "from notice_prompt.loader import main; ..."` 输出 `LOADER CHECK: PASS（5 种模板，feature_code=ops.copy.notice）`（见 evidence/loader-20261127.log）。
   - 5 种模板：signup_success、waitlist_promoted、activity_changed、start_reminder、post_event_survey；模板编号 TMPL-FICT-0001 至 0005 全部虚构。
   - 测试：`tests/test_ac1_loader.py` 12 项（含重复 key、非法类型、thing 超 20、action_text 上限非 6 等 9 项拒绝用例）。
2. 5 组样例中每个 thing 类型字段不超过 20 字、action_text 不超过 6 字（检查器输出）
   - 5 组 thing 温馨提示分别为 10、11、11、12、10 字，全部 ≤ 20 字；action_text 全部 4 字，≤ 6 字；title 全部 6 字 ≤ 30 字；body 分别为 59、57、91、55、45 字，全部 ≤ 200 字（见 evidence/checker-20261127.log）。
   - 测试：`tests/test_ac2_lengths.py` 21 项（含 20 字整通过、21 字拒绝、action_text 7 字拒绝、title 31 字拒绝、body 201 字拒绝）。
3. 样例输出中事实字段的值与系统输入逐字一致（脚本比对输出）
   - 5 组样例事实字段逐字比对全部一致；body 逐字包含全部事实字段值与全部变更项原文（见 evidence/checker-20261127.log，`事实逐字一致`）。
   - 测试：`tests/test_ac3_facts.py` 14 项（含篡改事实被抓、缺事实字段报错、时间字段未被重排版）。
4. 活动变更样例中未出现输入里没有的变更原因（人工核对记录）
   - 变更样例 body 全文：「虚构会员开放日有变更：活动时间由 2026-12-06 14:00 调整为 2026-12-06 15:30；活动地点由虚构会客厅 A 厅调整为虚构路演厅 B 厅。请以最新通知为准。」——两条变更项均为输入原文，未出现「讲师临时有事」「场地维修」「天气原因」「主办方临时调整」中任何一项，也未出现「因为」「由于」「原因」。
   - 人工核对：2026-11-27 逐字核对 body 与输入 change_items，确认无新增原因表述；程序检查 `checker.check_change_reason` 同样通过。
   - 测试：`tests/test_ac4_change_reason.py` 8 项（含两条编造原因被抓、缺 change_items 报错、无费用表述）。

## 测试与自测

- pytest：68 passed（见 evidence/pytest-20261127.log）
- 变异自证：MUTATION CHECK: PASS（见 evidence/mutation-20261127.log）
  - M1：thing 生效上限改成 100000 → test_ac2 2 项变红。
  - M2：事实填入末尾加字 → test_ac3 13 项变红。
  - M3：变更 body 末尾加一句输入里没有的原因 → test_ac4 7 项变红。
  - C 相：原文件 SHA256 未变，重跑 68 passed。
- 一键复跑：`bash setup.sh`，实测 SELFTEST: PASS（见 evidence/selftest-setup-sh-20261127.log）
- MANIFEST：`sha256sum -c MANIFEST.sha256` 全 OK（不含 MANIFEST 自身与自测输出日志，见 README）。

## 全新克隆验证

- 克隆目录：`~/.cache/clawhunt-tmp/2445-clone-verify`（家目录临时目录，验完已删；未用 /tmp）。
- 克隆 HEAD：50f6229546012cd5c9c079023b72d28f4c2e0ffa（与远端一致）。
- 全新克隆后 `bash setup.sh` 实测 SELFTEST: PASS（pytest 68 passed in 0.55s，MUTATION CHECK: PASS，MANIFEST 全 OK；见 2445-clone-verify-20261127.log）。
- 第二笔提交只改 ACCEPTANCE-EVIDENCE.md 本节与重算的 MANIFEST，本地重跑 SELFTEST: PASS。
