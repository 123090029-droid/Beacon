# Beacon · AI-Powered Travel Insurance Platform

> AI 驱动的一站式智能旅行保险平台 —— FinTech 期末项目 · High-Fidelity Functional Demo

**Beacon（灯塔）**：让保险跟随旅行场景，而不是让用户为了旅行去研究保险。

用户只要输入旅行计划，AI 自动识别旅途风险、生成保险需求清单，整合多家保险公司的产品供用户自由组合，一键（模拟）投保，并在旅行结束后主动提醒可能存在的理赔权益。

| 文档 | 位置 |
|---|---|
| 完整产品介绍 | [docs/product-overview.pdf](docs/product-overview.pdf) |
| 三人分工与三天时间表（原始方案） | [docs/division-of-labor.pdf](docs/division-of-labor.pdf) |
| 汇报演示脚本（9 步） | [docs/demo-script.md](docs/demo-script.md) |

---

## 0. 快速开始

```bash
npm install   # 需要 Node 18+
npm run dev   # 打开 http://localhost:5173
```

没有后端、没有数据库、没有真实 API：保险公司、购买、理赔全部使用模拟数据。

## 1. 这个 Demo 唯一要跑通的事

**创建旅行计划 → AI 风险分析 → 保险需求清单 → 多公司产品对比 → 自由组合 → 模拟购买 → 电子保单 → 模拟理赔 → 主动理赔提醒**

汇报演示场景：**深圳 → 哈尔滨，5 天 4 晚，飞机往返，滑雪，预算 100 元。**

## 2. 技术架构

单一 Vite + React + TypeScript 工程，**没有独立后端**：A、B 的逻辑都是 `src/` 下的纯 TS 模块，C 的页面直接 import 调用。这是为了把三天内最大的风险——接口联调——降到最低。

```
C 前端(表单)          A 引擎                B 服务                 C 前端
TripPlan ──analyzeTrip()──▶ RiskAssessment ──matchProducts()──▶ 产品对比/自由组合
                               │                                      │
                               └──(risks[].insurance_type 对齐)       purchase()
                                                                      ▼
                                                          保单 Policy[] ──▶ 理赔 Demo + 主动提醒
```

## 3. 三人分工总览 ★

| 成员 | 板块 | 你拥有的目录 | 核心交付物 | 任务清单 |
|---|---|---|---|---|
| **A** | AI 风险识别 + 保险推荐 + AI 聊天顾问 | `src/engine/` | `analyzeTrip`、`chatAdvisor` 两个可被前端调用的接口 | [src/engine/README.md](src/engine/README.md) |
| **B** | 保险产品数据库 + 产品匹配 + 保险组合 + 模拟购买 | `src/data/` `src/services/` | ~15 款模拟产品 JSON、匹配/组合/订单逻辑 | [src/services/README.md](src/services/README.md) |
| **C** | 五个页面 UI + 理赔 Demo + 主动提醒 + 最终整合 | `src/pages/` `src/components/` `src/claims/` `src/App.tsx` | 完整可演示的 App | [src/pages/README.md](src/pages/README.md) |

**目录所有权规则：**

- 只在自己拥有的目录里写代码；要改别人的文件 → 先在群里说。
- `src/types/index.ts` 是公共契约，**任何修改必须三人一致同意**（见下节）。
- 三个模块各自的目标（分工文档原话）：
  - A：证明 AI 能够理解旅行场景，并合理生成保险需求。
  - B：证明平台能够整合不同保险公司的产品，并让用户自由组合。
  - C：证明用户能够通过一个完整、流畅的 APP 完成整个服务流程。

## 4. 数据契约 —— 第一天就必须对齐的东西 ★★★

**唯一事实来源：[src/types/index.ts](src/types/index.ts)。**
所有跨模块数据结构从那里 import，禁止在任何其他位置重复定义同构结构。改动流程：群里提案 → 三人同意 → 修改 → 通知大家 pull。

### 4.1 旅行计划 `TripPlan`（C → A）

```ts
interface TripPlan {
  trip_id: string;          // TRPyyyyMMddNNN，C 生成
  departure: string;        // "深圳"
  destination: string;     // "哈尔滨"
  departure_date: string;   // "2026-12-20"
  return_date: string;      // "2026-12-24"
  duration: number;         // 5
  transport: Transport[];   // ["飞机"]
  activities: Activity[];   // ["滑雪"]
  budget: number;           // 100
}
```

### 4.2 AI 推荐结果 `RiskAssessment`（A → B、C）

```ts
interface RiskAssessment {
  trip_id: string;
  risks: RiskItem[];          // 见下
  recommended_types: InsuranceType[];  // 去重后的保险类型，B 的匹配输入
  summary: string;            // 可直接展示的风险分析报告
}

interface RiskItem {
  scene: string;              // "滑雪活动"
  risk: string;               // "滑雪摔伤 / 运动意外"
  insurance_type: InsuranceType;  // "滑雪专项险" ★ 与 B 产品库对齐的关键
  level: "低" | "中" | "高";
  reason: string;             // 展示给用户的推荐理由
}
```

演示行程的期望输出示例：

```json
{
  "trip_id": "TRP20261220001",
  "risks": [
    { "scene": "航空出行", "risk": "航班延误", "insurance_type": "航班延误险",
      "level": "中", "reason": "冬季冰雪天气易造成航班延误……" },
    { "scene": "滑雪活动", "risk": "滑雪摔伤 / 运动意外", "insurance_type": "滑雪专项险",
      "level": "高", "reason": "滑雪属于高风险运动，普通意外险通常不承保……" }
  ],
  "recommended_types": ["航班延误险", "航空意外险", "综合意外险", "滑雪专项险", "旅行医疗险"],
  "summary": "已识别 深圳 → 哈尔滨（5 天）行程中的 6 个风险场景……"
}
```

### 4.3 保险产品 `InsuranceProduct`（B 的产品库）

存放位置：`src/data/products.json`（JSON 数组，字段见 types）：

```json
{
  "id": "INS001",
  "company": "Company A",
  "name": "基础滑雪险",
  "type": "滑雪专项险",
  "price": 20,
  "medical_coverage": 50000,
  "accident_coverage": 300000,
  "coverage": ["普通滑雪意外医疗", "雪场内紧急救援"],
  "exclusions": ["专业竞赛", "酒精影响"],
  "applicable_scenes": ["滑雪", "滑冰"]
}
```

### 4.4 其他流转结构（定义与说明见 types 文件）

| 类型 | 生产者 → 消费者 | 用途 |
|---|---|---|
| `ProductCatalog` | B → C | 按保险类型分组的产品对比目录 |
| `Portfolio` / `PortfolioItem` | B → C | 用户自由组合（每类一款）+ 总价 |
| `Order` / `Policy` | B → C | 模拟订单 / 电子保单 |
| `ClaimRecord` / `ClaimMaterial` | C | 模拟理赔记录与材料 |
| `ClaimReminder` | C | 旅行结束后的主动提醒弹窗 |
| `ChatMessage` / `AdvisorReply` | C → A → C | 聊天顾问输入/输出 |

### 4.5 全局对齐约定

- **保险类型枚举 `InsuranceType` 是 A 和 B 的对齐关键字**：A 输出的 `insurance_type` 与 B 产品的 `type` 必须取同一联合类型的值。要新增类型 → 先改 `types/index.ts` 并群里同步。
- **ID 规范**：`TRP`/`INS`/`ORD`/`POL`/`CLM` + `yyyyMMdd` + 3 位序号；产品 ID 由 B 统一分配、只增不改。
- 金额一律"元"的 `number`；日期 `yyyy-MM-dd`；日期时间 ISO 8601。
- 界面与数据文案一律中文。

## 5. 接口清单 —— 模块间函数签名 ★★

单一 TS 工程，"接口" = 各目录导出的纯函数。签名已在代码里，这里列调用关系：

### 5.1 A 提供（`src/engine/`）

| 函数 | 调用方 | 调用时机 |
|---|---|---|
| `analyzeTrip(trip: TripPlan): RiskAssessment` | C | 首页表单提交后 |
| `chatAdvisor(messages: ChatMessage[]): AdvisorReply` | C | AI 顾问页用户提问时 |

### 5.2 B 提供（`src/services/` + `src/data/`）

| 函数 | 调用方 | 调用时机 |
|---|---|---|
| `matchProducts(assessment): ProductCatalog` | C | 展示产品对比时 |
| `getProductsByType(type): InsuranceProduct[]` | C | 单类型查询 |
| `getProductById(id): InsuranceProduct \| undefined` | B/C | 保单/理赔关联 |
| `addItem / removeItem(items, …): PortfolioItem[]` | C | 用户增删换产品 |
| `calcTotalPrice(items): number` / `buildPortfolio(tripId, items): Portfolio` | C | 总价实时更新 |
| `purchase(trip, portfolio): { order, policies }` | C | 一键购买 |
| `getPoliciesByTrip(tripId): Policy[]` | C | 我的保单页 |

### 5.3 C 自己实现（`src/claims/`，不依赖他人）

`submitClaim(input): ClaimRecord`、`checkMaterials(materials): string | null`、
`getAllClaims(): ClaimRecord[]`、`generateReminder(trip, policies): ClaimReminder`

### 5.4 一条完整调用链（Day1 晚联调跑通的就是它）

```ts
import { analyzeTrip } from "./engine/riskEngine";        // A
import { matchProducts, buildPortfolio, addItem } from "./services";  // B
import type { PortfolioItem } from "./types";

const assessment = analyzeTrip(trip);               // ① C 表单提交 → AI 风险分析
const catalog = matchProducts(assessment);         // ② 按推荐类型取产品目录
let items: PortfolioItem[] = [];
for (const [type, products] of Object.entries(catalog)) {
  items = addItem(items, { insurance_type: type as any, product_id: products[0].id });
  // ③ 默认选每类第一款，用户在页面上自由增删换
}
const portfolio = buildPortfolio(trip.trip_id, items);  // ④ 组合 + 总价
// ⑤ 用户点"一键购买" → purchase(trip, portfolio) → 保单 → 理赔 Demo
```

## 6. 协作规范

- **分支**：`main` 永远保持可运行状态；各自在 `feature/a-xxx`、`feature/b-xxx`、`feature/c-xxx` 上开发，**Day1、Day2 晚上必须合并回 main 并联调**（这是分工文档的硬要求）。
- **commit 前缀**：以 `[A]` / `[B]` / `[C]` 开头，方便期末统计各自贡献。例：`[A] 补全水上运动风险规则`。
- **契约变更**：改 `src/types/index.ts` 必须三人同意后进行，改完立刻在群里喊大家 pull。
- 每天开工第一件事：`git pull origin main`。
- 冲突解不掉 → 群里拉人一起看，不要单独覆盖别人的代码。

## 7. 三天里程碑（严格执行，来自分工文档）

| | A | B | C | 当晚验收 |
|---|---|---|---|---|
| **Day 1** | 风险规则 + `analyzeTrip` 初版 | 产品库 + 匹配逻辑 | 五页面骨架 + 跳转 | **联调**：表单 → 风险清单 → 产品卡片渲染 |
| **Day 2** | 推荐理由/等级 + 聊天顾问 | 组合/总价/模拟购买/保单 | 理赔流程 + 保单页 + 提醒弹窗 | **主流程全通**：规划→推荐→组合→购买→保单 |
| **Day 3** | AI 推荐测试修复 | 订单逻辑自测 | 最终整合 + UI 打磨 + 排练 | 完整 Demo + PPT，**不再开发新功能** |

## 8. 明确不做的事（防止过度开发）

- ❌ 真实保险公司 API、真实支付、真实自动理赔、真实航班数据接口
- ❌ 后端服务、数据库（内存 + JSON 足够）
- ❌ 在每个页面都塞 AI——AI 只集中在**风险分析、保险推荐、条款解释**三处，其他用普通业务逻辑
- ❌ 主动理赔提醒只做简单弹窗模拟，不值得投入更多时间

## 9. 汇报分工（见 docs/demo-script.md）

A 讲 AI 技术与风险分析，B 讲保险业务与产品整合，C 讲产品演示与整体方案。
