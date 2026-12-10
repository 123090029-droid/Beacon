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
- [ ] `riskRules.ts` 补全核心规则：飞机/高铁/自驾、滑雪/滑冰、潜水/游泳、登山/徒步、综合意外、旅行医疗
- [ ] `analyzeTrip` 跑通：输入深圳→哈尔滨滑雪行程能输出 ≥4 条风险
- [ ] 输出能被 B 的 `matchProducts()` 正常消费（`insurance_type` 无拼写错误）

### Day 2
- [ ] 风险等级（低/中/高）有明确评定逻辑（如活动风险 × 出行方式）
- [ ] 每条推荐理由能直接展示给用户（一句话说清"为什么需要"）
- [ ] `chatAdvisor` 话术库覆盖：条款解释 / 产品对比 / 理赔咨询 三类问题
- [ ] `summary` 报告文案按场景分段、提到预算匹配

### Day 3
- [ ] 用演示行程（深圳→哈尔滨 5 天 4 晚滑雪，预算 100 元）+ 2 个备用行程做测试
- [ ] 边界情况：活动为空、预算为 0、往返同城，不崩溃
