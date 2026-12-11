# Beacon · AI-Powered Travel Insurance Platform

> AI 驱动的一站式智能旅行保险平台 —— FinTech 期末项目 · High-Fidelity Functional Demo
>
> **技术栈（2026-12-10 团队确认）：Python + Streamlit**。仓库里的 React/TS 目录为决策前的参考实现，不参与 Demo 运行。

**Beacon（灯塔）**：让保险跟随旅行场景，而不是让用户为了旅行去研究保险。

用户输入旅行计划，AI 自动识别旅途风险、生成保险需求清单，整合多家（模拟）保险公司的产品供用户自由组合，一键（模拟）投保，并在旅行结束后主动提醒可能存在的理赔权益。

| 文档 | 位置 |
|---|---|
| 完整产品介绍 | [docs/product-overview.pdf](docs/product-overview.pdf) |
| 三人分工与三天时间表 | [docs/division-of-labor.pdf](docs/division-of-labor.pdf) |
| 汇报演示脚本（9 步） | [docs/demo-script.md](docs/demo-script.md) |
| A/B 接口对接指南（C 撰写） | [travel_insurance_C_final/A_B接口对接指南.docx](travel_insurance_C_final/A_B接口对接指南.docx) |

---

## 0. 快速开始

```bash
cd travel_insurance_C_final
pip install -r requirements.txt        # streamlit
streamlit run app.py                   # 打开终端显示的 Local URL
```

无后端、无数据库、无真实 API：保险公司、购买、理赔全部使用模拟数据。

## 1. Demo 唯一要跑通的事

**创建旅行计划 → AI 风险分析 → 保险需求清单 → 多公司产品对比 → 自由组合 → 模拟购买 → 保单 → 理赔 → 主动理赔提醒**

汇报演示场景：**深圳 → 哈尔滨，5 天 4 晚，飞机往返，滑雪，预算 100 元。**

## 2. 仓库结构

```
travel_insurance_C_final/     ★ Demo 应用根目录（Streamlit）
├── app.py                    [C] 五页面主应用（首页/AI 顾问/组合/保单/理赔）
├── team_a_service.py         [A] ✅ A 引擎：风险识别 + 保险推荐 + AI 聊天顾问
├── team_b_service.py         [B] 🚧 待交付：产品数据 + 订单（放这里即自动接入）
├── services/                 [C] 适配层：自动识别队友模块，未接入时降级演示数据
│   ├── adapters.py          [C] 唯一调用入口 + 字段归一化
│   ├── demo_data.py          [C] 内置 9 款演示产品（B 交付前的兜底）
│   └── claims.py             [C] 模拟理赔记录
├── tests/                    单元测试（A 引擎 17 + 适配层 3 + 页面冒烟 1）
├── README.md / requirements.txt / A_B接口对接指南.docx   [C]
src/                          React/TS 参考实现（决策前契约版，不参与 Demo；B 的种子产品数据在 src/data/products.json）
docs/                         原始 PDF + 演示脚本
scripts/smokeTest.ts          React 版引擎测试（参考）
```

## 3. 三人分工与当前状态

| 成员 | 模块 | 交付物 | 状态 |
|---|---|---|---|
| **A** | AI 风险识别 / 保险推荐 / AI 聊天顾问 | `team_a_service.py`（21 条风险规则 + 10 类顾问话术，单文件无依赖） | ✅ 已交付并实测接入 |
| **B** | 保险产品数据库 / 匹配 / 组合 / 模拟购买 | `team_b_service.py`（13 款产品覆盖 9 类 + `get_products` / `create_order`，含保额档位 `coverage_options`） | ✅ 已交付并实测接入（2026-12-11） |
| **C** | 五页面 UI / 适配层 / 理赔 Demo / 主动提醒 / 整合 | `app.py` + `services/` | ✅ 已交付（A 代解包入库，署名 C） |

侧边栏"模块连接状态"实时显示四项接口：文件放对位置就变 🟢，删掉就回落演示数据。

## 4. B 模块（✅ 已交付）

`team_b_service.py` 已入库：13 款产品覆盖全部 9 个保险类型，`get_products`（支持按类型筛选）/ `create_order`（含保额档位价格合并）符合接口契约，空组合校验与价格容错均正确。字段陷阱（`death_coverage`）已正确使用。README 保留施工图章节供参考，不再赘述。

## 5. 数据契约要点（三方对齐轴）

- **保险类型词汇表（A 推荐与 B 产品 type 的对齐关键字，必须逐字一致）：**
  `航班延误险 / 航班取消险 / 航空意外险 / 行李延误险 / 综合意外险 / 旅行医疗险 / 滑雪专项险 / 水上运动险 / 户外运动险`
- **旅行计划字段（C 表单 → A）：** `departure / destination / start_date / end_date / duration / transport / activities / budget / description`（A 兼容 TS 契约的 `departure_date / return_date`）
- **A 的分析输出：** `summary / risk_level / needs / risks[{scene, risk, insurance_type, level, reason}]`——B 的 `get_products(required_types)` 会收到 `needs` 列表
- **ID 规范：** A 不生成 ID；B 的订单 `ORD-…`、保单 `POL-…`；C 的理赔 `CLM-…`（详见各自代码）
- 界面与数据文案一律中文；金额单位元。

## 6. 运行与测试

```bash
cd travel_insurance_C_final
python -m unittest tests.test_team_a_service tests.test_adapters   # 不需要装 streamlit
python -m unittest tests.test_app_smoke                           # 页面冒烟（需要 streamlit）
```

当前基线：20 项单元测试全过；干净环境按 requirements.txt 安装后五页面渲染验证通过；演示行程输出 7 项风险 / 7 类保险需求。

## 7. 协作规范

- **分支**：`main` 永远保持可运行状态；各自在 `feature/b-xxx`、`feature/c-xxx` 上开发，联调节点（Day1、Day2 晚）必须合并回 main。
- **commit 前缀**：`[A]` / `[B]` / `[C]` 开头，方便期末统计各自贡献。
- **别人模块的文件不要直接改**：接口问题群里说，各自修各自的模块。
- 每天开工第一件事 `git pull origin main`。
- 交付即测试：改完自己跑第 6 节的测试命令。

## 8. 里程碑（自 2026-12-10 定栈起算）

| 节点 | 内容 | 状态 |
|---|---|---|
| Day 1 晚 | 定栈（Streamlit）+ A 引擎接入 + C 前端入库 + B 交付产品数据与订单接口 | ✅ **全部完成**（B 于 12-11 交付，四接口全绿） |
| Day 2 | 全流程跑通（推荐→对比→组合→购买→保单→理赔→提醒）；AI 顾问话术打磨；演示数据准备 | 🚧 接口层已全通（实测：7 风险 → 13 款产品 → 订单 100 元整）；待 C 在 UI 里联调全流程 |
| Day 3 | 只做整合、测试、排练，**不开发新功能**：完整 Demo + PPT + 按 docs/demo-script.md 彩排 | |

**Day1 联调验收已达成**（2026-12-11 实测）：侧边栏四项接口 🟢；A 分析 7 项风险 → B 按需筛出 13 款产品 → 选档下单总价 100 元整（正好卡中预算）；AI 顾问引用 B 真实产品回答对比问题；23 项单元测试全绿。

## 9. 明确不做的事

- ❌ 真实保险公司 API、真实支付、真实自动理赔、真实航班数据接口
- ❌ 后端服务、数据库（内存 + 模拟数据足够）
- ❌ AI 塞满所有页面——AI 只集中在**风险分析、保险推荐、条款解释**，其余是普通业务逻辑
- ❌ 主动理赔提醒只做 C 的手动触发弹窗（首页"模拟触发旅行结束提醒"）

## 10. 汇报分工（见 docs/demo-script.md）

A 讲 AI 技术与风险分析，B 讲保险业务与产品整合，C 讲产品演示与整体方案。
