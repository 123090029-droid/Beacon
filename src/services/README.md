# B 模块 · 保险产品数据库 / 匹配 / 组合 / 模拟购买

> 你的目标：**证明平台能够整合不同保险公司的产品，并让用户自由组合。**

| 文件 | 职责 |
|---|---|
| `../data/companies.json` | 3 家模拟保险公司 |
| `../data/products.json` | 产品库（目前 3 条示例，扩充到 ~15 款）★ |
| `productMatcher.ts` | 按类型查询/匹配产品 |
| `portfolio.ts` | 组合的增、删、换、总价计算 |
| `orders.ts` | 模拟购买、订单 + 电子保单生成 |

## 产品 JSON 格式（必须严格遵守，字段定义见 `src/types/index.ts`）

```json
{
  "id": "INS004",
  "company": "Company C",
  "name": "高级滑雪险",
  "type": "滑雪专项险",
  "price": 45,
  "medical_coverage": 200000,
  "accident_coverage": 1000000,
  "coverage": ["..."],
  "exclusions": ["..."],
  "applicable_scenes": ["滑雪"]
}
```

- `id` 从 INS001 起全局唯一、只增不改（保单和理赔都靠它关联）。
- `type` 必须是 `InsuranceType` 联合类型的值——A 引擎输出的 `insurance_type` 靠它匹配 ★
- 价格梯度建议：基础 / 中端 / 高端 ≈ 15~20 / 30 / 45+ 元。

## 产品分布建议（15 款左右）

| 保险类型 | A | B | C | 说明 |
|---|:-:|:-:|:-:|---|
| 航班延误险 | ✔ | ✔ | ✔ | 演示场景核心 |
| 航空意外险 | ✔ | ✔ | ✔ | 演示场景核心 |
| 综合意外险 | ✔ | ✔ | ✔ | 演示场景核心 |
| 滑雪专项险 | ✔ | ✔ | ✔ | 演示场景核心（已有 2 条示例） |
| 旅行医疗险 | ✔ | ✔ | ✔ | 演示场景核心 |
| 户外运动险 / 水上运动险 / 行李延误险 / 航班取消险 | 按需 1~2 款 | | | 非核心类型，做 1~2 款展示品类广度即可 |

## 你提供的接口（A、C 依赖）

| 函数 | 用途 | 调用方 |
|---|---|---|
| `getProductsByType(type)` | 查询某类型全部产品（对比卡片） | C |
| `matchProducts(assessment)` | 按 A 的推荐结果一次性取出产品目录 | C |
| `addItem / removeItem / calcTotalPrice / buildPortfolio` | 组合操作与总价 | C |
| `purchase(trip, portfolio)` | 模拟购买 → 订单 + 保单 | C |
| `getPoliciesByTrip(tripId)` | 我的保单页数据 | C |

`orders.ts` 目前是 TODO 占位 —— **模拟购买是你的核心交付物，请自行实现**：
- 生成 `ORDyyyyMMddNNN` 订单号与 `POLyyyyMMddNNN` 保单号
- 每款产品生成一张保单，生效时间 = 出发日期，结束时间 = 返程日期
- 纯内存模拟即可，不需要本地存储/支付

## 检查清单

### Day 1（晚上联调前）
- [ ] 产品库扩充到 ≥12 款，5 个核心类型每类 ≥2 家公司可对比
- [ ] `getProductsByType` / `matchProducts` 对演示行程返回非空
- [ ] 每个产品的 `coverage` / `exclusions` 文案写得像真产品（演示时大屏可见）

### Day 2
- [ ] 组合增删换 + 总价计算全部可用
- [ ] `purchase` 生成订单和保单，格式符合 types 定义
- [ ] 保单页能按旅行计划展示全部保单

### Day 3
- [ ] 订单/保单逻辑自测（重复购买、空组合等边界）
- [ ] 检查产品价格演示效果：默认组合总价应落在 100 元预算附近
