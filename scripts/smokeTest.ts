/**
 * 冒烟测试：模拟 Day1 晚联调的完整调用链
 * 表单数据 → analyzeTrip(A) → matchProducts(B) → buildPortfolio(B)
 * 运行：npm test
 */
import { analyzeTrip } from "../src/engine/riskEngine";
import { matchProducts, buildPortfolio, addItem, calcTotalPrice } from "../src/services";
import type { PortfolioItem, TripPlan } from "../src/types";

const trip: TripPlan = {
  trip_id: "TRP20261220001",
  departure: "深圳",
  destination: "哈尔滨",
  departure_date: "2026-12-20",
  return_date: "2026-12-24",
  duration: 5,
  transport: ["飞机"],
  activities: ["滑雪"],
  budget: 100,
};

const assessment = analyzeTrip(trip);
console.log("① AI 风险分析：");
assessment.risks.forEach((r) =>
  console.log(`   [${r.level}] ${r.scene} · ${r.risk} → ${r.insurance_type}`),
);
if (assessment.risks.length === 0) throw new Error("风险识别结果为空");

const catalog = matchProducts(assessment);
console.log("② 产品目录匹配：");
for (const [type, products] of Object.entries(catalog)) {
  console.log(`   ${type}: ${products?.map((p) => p.company).join(" / ") ?? "（空）"}`);
}

let items: PortfolioItem[] = [];
for (const [type, products] of Object.entries(catalog)) {
  if (products && products.length > 0) {
    items = addItem(items, {
      insurance_type: type as PortfolioItem["insurance_type"],
      product_id: products[0].id,
    });
  }
}
const portfolio = buildPortfolio(trip.trip_id, items);
console.log(`③ 组合总价：¥${calcTotalPrice(items)}（预算 ¥${trip.budget}）`);

if (portfolio.total_price === 0) throw new Error("组合总价为 0，联调链路不通");
console.log("✅ Day1 联调链路全部打通");
