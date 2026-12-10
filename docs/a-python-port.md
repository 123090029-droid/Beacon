# A 引擎 Python 接口版（已接入 C 的 Streamlit Demo）

> **本分支（`feature/streamlit-integration`）= C 的前端源码 + A 引擎就位。合并它 = 团队确认 Streamlit 栈。**
> 若团队坚持 React：不合本分支即可，A 的 TS 版引擎在 `src/engine/`，两边逻辑同源。
> 另：`feature/a-python-service` 分支已被本分支包含，无需单独合并。

## 目录结构（`travel_insurance_C_final/`）

| 文件 | 说明 |
|---|---|
| `app.py` | C 的五页面 Streamlit 应用（原 zip 解包，未改动） |
| `team_a_service.py` | **A 的引擎**：21 条风险规则 + 10 类顾问话术，单文件、无第三方依赖 |
| `requirements.txt` / `README.md` / `A_B接口对接指南.docx` | C 的原始文件 |
| `services/` | C 的适配层（自动识别队友模块，未接入时降级为演示数据） |
| `tests/test_adapters.py` | C 的适配层测试 |
| `tests/test_team_a_service.py` | A 的 17 项单元测试 |
| `tests/test_app_smoke.py` | Streamlit 五页面导航冒烟（未装 streamlit 自动跳过） |

## C 侧无需任何改动

`team_a_service.py` 已在 `app.py` 同级目录，重启 Streamlit 即接入：
侧边栏 "A 风险规划 / A 聊天顾问" 变 🟢；分析能力从 5 条演示规则升级为 21 条规则。

## B 的对接（栈确认后）

B 交付 `team_b_service.py` 放同级目录：`get_products` + `create_order`
（模板与字段表见 `A_B接口对接指南.docx`）。

★ **字段陷阱**：身故保额字段用 `death_coverage`——C 的适配层别名表不认 TS 契约的
`accident_coverage`，用错字段数据会静默丢失。

## 运行与测试

```bash
cd travel_insurance_C_final
pip install -r requirements.txt
streamlit run app.py                                  # 启动 Demo
python -m unittest tests.test_team_a_service tests.test_adapters   # A 引擎 + 适配层
python -m unittest tests.test_app_smoke                          # 页面冒烟（需 streamlit）
```

## 验证记录（2026-12-10）

- A 引擎 17 项 + C 适配层 3 项单元测试：全过
- 干净 venv 按 requirements.txt 安装 streamlit 后实测：
  - `integration_status()`：A 风险规划 / A 聊天顾问 = **True**
  - AppTest 五页面导航渲染：无异常
- 演示行程（深圳→哈尔滨，飞机+滑雪）：7 项风险 / 7 类保险需求 / risk_level 需重点关注

## 与 React/TS 版引擎的差异（有意为之）

1. 新增 **露营 → 户外运动险** 规则（C 的表单有露营选项，TS 契约暂无该活动）；
2. `description` 自然语言关键词合并进匹配（只增不减）——描述里写"滑雪"但忘勾选时仍能识别；
3. `risk_level` 使用 C 的 UI 词汇：需重点关注 / 中等 / 较低；
4. 字段兼容：`start_date/end_date`（C 表单）与 `departure_date/return_date`（TS 契约）都接受。
