# A 引擎 Python 接口版（对接 C 的 Streamlit Demo）

> 状态：**待团队确认**。仓库目前有两套栈（React+TS 契约版 + C 的 Python/Streamlit 版），
> 本分支把 A 的引擎移植成 Python，使 C 的 Demo 可以立即接入真实 A 模块。
> 团队确认技术栈后：采纳 Streamlit → 本文件成为正式交付；坚持 React → 本文件仅作参考。

## 文件

| 文件 | 说明 |
|---|---|
| `team_a_service.py` | A 引擎完整移植：20+1 条风险规则 + AI 顾问话术库，单文件无依赖 |
| `tests/test_team_a_service.py` | 独立单元测试（17 项断言），不依赖 C 的代码 |
| `docs/a-python-port.md` | 本文档 |

## C 怎么接入

把 `team_a_service.py` 复制到 `app.py` 同级目录即可，无需改任何代码：

- 侧边栏"A 风险规划 / A 聊天顾问"会变 🟢
- 分析结果从 C 内置的 5 条演示规则升级为 21 条规则（7 项风险、7 类保险需求）
- AI 顾问从 3 条硬编码回复升级为 10 类意图 + 上下文感知

## B 的注意点（对话术质量有影响，不阻塞接入）

`chat()` 中的产品对比/条款解释会**尽力**调用 `team_b_service.get_products()` 列出真实产品；
B 未接入时自动降级为通用话术，不会报错。B 交付后顾问回答会自动变"聪明"，无需改 A 的代码。

## 与 React/TS 版的差异（有意为之）

1. 新增 **露营 → 户外运动险** 规则（C 的表单有露营选项，TS 契约暂无该活动）；
2. `description` 自然语言关键词合并进匹配（只增不减）——用户描述里写"滑雪"但忘勾选时仍能识别；
3. `risk_level` 使用 C 的 UI 词汇：需重点关注 / 中等 / 较低；
4. 字段兼容：`start_date/end_date`（C）与 `departure_date/return_date`（TS 契约）都接受。

## 验证记录（2026-12-10）

- `python3 tests/test_team_a_service.py` → 17/17 通过
- 接入 C 的 Demo（adapters 适配层）→ A 两项接口 🟢；演示行程 7 项风险；三个演示问题回答正常
- C 自带的 `tests/test_adapters.py` → 3/3 通过（A 接入后）
