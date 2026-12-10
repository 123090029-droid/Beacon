# A 模块 · AI 风险识别 / 保险推荐 / AI 聊天顾问

> 你的目标：**证明 AI 能够理解旅行场景，并合理生成保险需求。**

| 文件 | 职责 |
|---|---|
| `riskRules.ts` | 风险规则库（场景→风险→保险类型），所有"智能"的来源 |
| `riskEngine.ts` | `analyzeTrip(trip)` 主接口，规则库 → 结构化输出 |
| `advisor.ts` | `chatAdvisor(messages)` 聊天顾问接口 |
| `advisorQA.ts`（自建） | 建议把顾问话术库放这里 |

## 你提供的接口（B、C 依赖）

```ts
analyzeTrip(trip: TripPlan): RiskAssessment   // C 在首页表单提交后调用
chatAdvisor(messages: ChatMessage[]): AdvisorReply  // C 在 AI 顾问页调用
```

输入输出类型全部来自 `src/types/index.ts`，**不要自造结构**。
特别注意：`risks[].insurance_type` 必须是 `InsuranceType` 联合类型里的值——
B 的产品库靠这个字段匹配产品，两边对不上产品就查不出来。

## 检查清单

### Day 1（晚上联调前必须完成）
- [x] `riskRules.ts` 补全核心规则 —— **20 条**：交通 6（飞机 4 / 自驾租车 1 / 高铁 1）+ 基础保障 2 + 雪上 3 + 水上 4 + 户外 5。城市观光/购物不设专项规则（避免过度推销）；大巴同高铁由综合意外险兜底
- [x] `analyzeTrip` 跑通：演示行程输出 7 项风险（`npm test` 可复验）
- [ ] 输出能被 B 的 `matchProducts()` 正常消费 —— 格式已由冒烟测试验证；**待 B 补齐 航空意外险 / 航班取消险 / 行李延误险 / 综合意外险 / 旅行医疗险 的产品后复验**（`npm test` 输出中标 ⚠️ 的就是 B 还缺的类型）

### Day 2
- [x] 风险等级评定逻辑：写在 `riskRules.ts` 顶部注释（低=概率低或后果可控 / 中=较常见或需技巧 / 高=高速、高空、水下、极限）
- [x] 每条推荐理由能直接展示给用户（一句话说清"为什么需要"）
- [ ] `chatAdvisor` 话术库覆盖：条款解释 / 产品对比 / 理赔咨询 三类问题 ← **下一步，建议放 `advisorQA.ts`**
- [x] `summary` 报告按场景分段、含高风险统计与预算提示（预算 0 时自动省略）

### Day 3
- [ ] 用演示行程（深圳→哈尔滨 5 天 4 晚滑雪，预算 100 元）+ 2 个备用行程做测试
- [ ] 边界情况：活动为空、预算为 0、往返同城，不崩溃
