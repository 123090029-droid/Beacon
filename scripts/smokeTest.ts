/**
 * 冒烟测试：A 引擎规则覆盖验证 + Day1 联调链路
 * 运行：npm test
 *
 * 覆盖四组场景：
 *   ① 演示行程（深圳→哈尔滨，飞机+滑雪）—— 完整联调链路：analyzeTrip → matchProducts → 组合总价
 *   ② 水上场景（三亚，潜水+游泳）—— 水上运动险
 *   ③ 户外场景（成都，高铁+登山徒步）—— 户外运动险 / 出行方式识别（不推航班险）
 *   ④ 边界情况（无活动 + 预算 0）—— 不崩溃、不过度推销
 */
import { analyzeTrip } from "../src/engine/riskEngine";
import { chatAdvisor } from "../src/engine/advisor";
import {
  matchProducts,
  buildPortfolio,
  addItem,
  calcTotalPrice,
  getProductById,
} from "../src/services";
import type {
  ChatMessage,
  InsuranceType,
  Portfolio,
  PortfolioItem,
  TripPlan,
} from "../src/types";

let failures = 0;
function expect(cond: boolean, msg: string): void {
  if (cond) {
    console.log(`   ✅ ${msg}`);
  } else {
    failures++;
    console.error(`   ❌ ${msg}`);
  }
}

function makeTrip(over: Partial<TripPlan>): TripPlan {
  return {
    trip_id: "TRP20261220001",
    departure: "深圳",
    destination: "哈尔滨",
    departure_date: "2026-12-20",
    return_date: "2026-12-24",
    duration: 5,
    transport: ["飞机"],
    activities: ["滑雪"],
    budget: 100,
    ...over,
  };
}

// ================= ① 演示行程：完整 Day1 联调链路 =================
console.log("① 演示行程：深圳 → 哈尔滨，飞机 + 滑雪，预算 ¥100");
const demo = makeTrip({});
const demoA = analyzeTrip(demo);
demoA.risks.forEach((r) =>
  console.log(`   [${r.level}] ${r.scene} · ${r.risk} → ${r.insurance_type}`),
);
console.log(`   报告：${demoA.summary}`);

expect(demoA.risks.length >= 6, `识别出 ${demoA.risks.length} 项风险（≥6）`);
expect(
  ["综合意外险", "旅行医疗险"].every((t) =>
    (demoA.recommended_types as string[]).includes(t),
  ),
  "基础保障（综合意外险 + 旅行医疗险）始终在列",
);
expect(demoA.recommended_types.includes("滑雪专项险"), "滑雪场景推荐滑雪专项险");
expect(
  new Set(demoA.recommended_types).size === demoA.recommended_types.length,
  "recommended_types 无重复",
);

const catalog = matchProducts(demoA);
console.log("   产品目录匹配：");
for (const [type, products] of Object.entries(catalog)) {
  const names = (products ?? []).map((p) => `${p.company} ${p.name}(¥${p.price})`);
  console.log(
    names.length > 0
      ? `   - ${type}: ${names.join(" / ")}`
      : `   - ${type}: ⚠️ 空（B 待补产品）`,
  );
}

let items: PortfolioItem[] = [];
for (const [type, products] of Object.entries(catalog)) {
  if (products && products.length > 0) {
    items = addItem(items, {
      insurance_type: type as InsuranceType,
      product_id: products[0].id,
    });
  }
}
const portfolio = buildPortfolio(demo.trip_id, items);
console.log(
  `   默认组合：${items
    .map((i) => `${getProductById(i.product_id)?.name} ¥${getProductById(i.product_id)?.price}`)
    .join(" + ")}`,
);
expect(
  calcTotalPrice(items) > 0,
  `联调链路（推荐 → 匹配 → 组合）计算总价 ¥${portfolio.total_price}`,
);

// ================= ② 水上场景 =================
console.log("② 水上场景：深圳 → 三亚，飞机 + 潜水/游泳");
const sanyaA = analyzeTrip(
  makeTrip({ trip_id: "TRP20261221001", destination: "三亚", activities: ["潜水", "游泳"], budget: 150 }),
);
expect(sanyaA.recommended_types.includes("水上运动险"), "潜水/游泳推荐水上运动险");
expect(!sanyaA.recommended_types.includes("滑雪专项险"), "不误推滑雪专项险");
expect(sanyaA.recommended_types.includes("航班延误险"), "飞机出行推荐航班延误险");

// ================= ③ 户外场景（高铁，无飞机）=================
console.log("③ 户外场景：深圳 → 成都，高铁 + 登山/徒步/城市观光");
const chengduA = analyzeTrip(
  makeTrip({
    trip_id: "TRP20261222001",
    destination: "成都",
    transport: ["高铁"],
    activities: ["登山", "徒步", "城市观光"],
    budget: 80,
  }),
);
expect(chengduA.recommended_types.includes("户外运动险"), "登山/徒步推荐户外运动险");
expect(!chengduA.recommended_types.includes("航班延误险"), "未乘飞机不推航班延误险（出行方式识别）");
expect(chengduA.recommended_types.includes("综合意外险"), "高铁场景由综合意外险兜底");
expect(
  !chengduA.recommended_types.includes("滑雪专项险") &&
    !chengduA.recommended_types.includes("水上运动险"),
  "城市观光不触发任何运动专项险",
);

// ================= ④ 边界情况 =================
console.log("④ 边界情况：无活动 + 预算 0");
const edgeA = analyzeTrip(makeTrip({ activities: [], budget: 0 }));
expect(
  !["滑雪专项险", "水上运动险", "户外运动险"].some((t) =>
    (edgeA.recommended_types as string[]).includes(t),
  ),
  "无活动时不推荐任何运动专项险（不过度推销）",
);
expect(edgeA.summary.length > 0, "预算 0 也能正常生成报告");
expect(edgeA.risks.length >= 2, "基础保障至少 2 项风险");

// ================= ⑤ AI 顾问话术库 =================
console.log("⑤ AI 顾问话术库");
function ask(text: string, ctx?: Partial<ChatMessage>): string {
  const messages: ChatMessage[] = [{ role: "user", content: text, ...ctx }];
  const reply = chatAdvisor(messages);
  expect(reply.reply.length > 10, `「${text.slice(0, 14)}…」正常回复`);
  return reply.reply;
}

// C 预置的演示问题①：条款解释（应引用 B 的真实产品）
const ski = ask("滑雪摔伤普通意外险能赔吗？");
expect(ski.includes("滑雪专项险"), "滑雪条款问题 → 指向滑雪专项险");
expect(ski.includes("基础滑雪险"), "回复引用了 B 产品库中的真实产品");
const skiSug = chatAdvisor([{ role: "user", content: "滑雪摔伤能赔吗" }]).suggested_types;
expect(
  (skiSug ?? []).includes("滑雪专项险"),
  "suggested_types 含滑雪专项险（C 可渲染快捷按钮）",
);

// C 预置的演示问题②：延误理赔 → 自动理赔特色
const delay = ask("延误了怎么理赔？");
expect(delay.includes("自动"), "延误理赔 → 强调自动理赔特色");

// 通用理赔流程
const claims = ask("怎么申请理赔？");
expect(claims.includes("理赔中心") && claims.includes("发票"), "理赔流程 → 5 步 + 材料清单");

// 产品对比 → 引用 B 的真实产品
const cmp = ask("三家公司的滑雪险哪个好？");
expect(
  cmp.includes("基础滑雪险") && cmp.includes("综合滑雪险"),
  "产品对比 → 列出 B 产品库中的真实产品",
);

// 上下文感知：有评估结果时，推荐问题引用 AI 分析
const recCtx = ask("我需要买什么保险？", { trip: demo, assessment: demoA });
expect(
  recCtx.includes("航班延误险") && recCtx.includes("深圳"),
  "推荐问题（含上下文）→ 引用行程与 AI 评估结果",
);

// 上下文缺失：引导用户先创建行程
const recNoCtx = ask("推荐一下保险");
expect(
  recNoCtx.includes("首页") || recNoCtx.includes("行程"),
  "推荐问题（无上下文）→ 引导先创建旅行计划",
);

// 预算问题（含组合上下文）→ 报总价
const price = ask("我这套组合多少钱？", { trip: demo, portfolio });
expect(
  price.includes(`¥${portfolio.total_price}`),
  `价格问题（含组合上下文）→ 报总价 ¥${portfolio.total_price}`,
);

// 兜底：无关问题 → 能力引导
const fb = ask("今天天气怎么样");
expect(fb.includes("还在学习") || fb.includes("擅长"), "无关问题 → 能力引导兜底");

// ================= 结果 =================
console.log("");
if (failures > 0) {
  console.error(`❌ ${failures} 项断言失败`);
  process.exit(1);
} else {
  console.log("✅ A 引擎规则覆盖 + 联调链路 + 顾问话术库全部通过");
}
