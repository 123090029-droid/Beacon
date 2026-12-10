/**
 * [A 负责] AI 保险顾问话术库 —— 关键词意图匹配 + 上下文增强回复
 *
 * 设计说明：
 *  1. 规则按优先级从上到下排列，第一条命中的规则生效。顺序本身就是匹配逻辑的一部分：
 *     "延误了怎么理赔" 要先于通用理赔规则，"对比" 要先于 "条款解释"，否则会被截胡。
 *     新增规则时注意插入位置。
 *  2. 匹配逻辑：anyOf（主关键词，任一命中）+ anyOf2（副关键词，若设置则任一也需命中）。
 *     例："滑雪摔伤能赔吗" = anyOf 命中"滑雪" + anyOf2 命中"赔"。
 *  3. 回复尽量引用真实数据：产品对比、条款问题直接读 B 的产品库，
 *     推荐问题读当前行程的 AI 评估结果 —— 演示时这是"真 AI"观感的关键。
 *  4. 话术遵守产品介绍要求：不夸大风险、结论始终提醒以保险合同为准。
 *  5. ALL_TYPES 与 types/index.ts 的 InsuranceType 保持同步（演示规模下可接受）。
 */
import type {
  AdvisorReply,
  InsuranceType,
  Portfolio,
  RiskAssessment,
  TripPlan,
} from "../types";
import { getProductsByType } from "../services/productMatcher";

// ---------------- 上下文（由 C 在最后一条 ChatMessage 里附带）----------------

export interface AdvisorContext {
  trip?: TripPlan;
  assessment?: RiskAssessment;
  portfolio?: Portfolio;
}

// ---------------- 常量与工具 ----------------

/** 与 types/index.ts 的 InsuranceType 保持同步 */
const ALL_TYPES: InsuranceType[] = [
  "航班延误险",
  "航班取消险",
  "航空意外险",
  "行李延误险",
  "综合意外险",
  "旅行医疗险",
  "滑雪专项险",
  "水上运动险",
  "户外运动险",
];

/** 活动 → 专项保险（与 riskRules 的映射一致） */
const ACTIVITY_SPECIALTY: Record<string, { type: InsuranceType; nature: string }> = {
  滑雪: { type: "滑雪专项险", nature: "高风险运动" },
  滑冰: { type: "滑雪专项险", nature: "冰上运动" },
  雪地摩托: { type: "滑雪专项险", nature: "高速雪上运动" },
  潜水: { type: "水上运动险", nature: "水下高风险活动" },
  冲浪: { type: "水上运动险", nature: "海上运动" },
  游泳: { type: "水上运动险", nature: "水上活动" },
  漂流: { type: "水上运动险", nature: "激流运动" },
  登山: { type: "户外运动险", nature: "山地运动" },
  徒步: { type: "户外运动险", nature: "长时间户外运动" },
  攀岩: { type: "户外运动险", nature: "高空极限运动" },
  蹦极: { type: "户外运动险", nature: "高空极限运动" },
  骑行: { type: "户外运动险", nature: "道路运动" },
};

/** 金额展示：50000 → "5万"，15 → "15" */
function fmtMoney(n: number): string {
  return n >= 10000 ? `${n / 10000}万` : `${n}`;
}

/** 把某类在售产品整理成一行行可读文案 */
function productLines(type: InsuranceType): string[] {
  return getProductsByType(type).map(
    (p) =>
      `· ${p.company}《${p.name}》¥${p.price}：意外医疗保额 ${fmtMoney(p.medical_coverage)}，` +
      `意外身故/伤残 ${fmtMoney(p.accident_coverage)}；免责：${p.exclusions.join("、")}`,
  );
}

/** 从问题文本中识别提到的保险类型 */
function findTypeIn(text: string): InsuranceType | undefined {
  return ALL_TYPES.find(
    (t) => text.includes(t) || text.includes(t.replace("专项险", "")),
  );
}

// ---------------- 各意图的回复生成器 ----------------

function greetReply(): AdvisorReply {
  return {
    reply:
      "你好！我是 Beacon AI 保险顾问 ✨\n我可以帮你：\n" +
      "· 解读保险条款（如\"滑雪摔伤，普通意外险能赔吗？\"）\n" +
      "· 对比不同公司的产品\n" +
      "· 解答理赔流程问题\n" +
      "也可以直接告诉我你的旅行计划，我来帮你分析需要什么保障。",
  };
}

function delayClaimReply(ctx: AdvisorContext): AdvisorReply {
  const dest = ctx.trip ? `${ctx.trip.destination}的行程` : "你的行程";
  return {
    reply:
      "航班延误险的理赔是全自动的，这也是 Beacon 的特色之一：\n" +
      `1. 购买后平台持续追踪${dest}的航班状态；\n` +
      "2. 一旦识别到延误达到赔付标准，系统自动发起理赔并通知你；\n" +
      "3. 无需手动申请，赔付进展可在\"理赔中心\"实时查看。\n" +
      "全程只有材料补充需要人工参与，其余由 AI 完成。",
    suggested_types: ["航班延误险"],
  };
}

function claimsReply(): AdvisorReply {
  return {
    reply:
      "理赔分两种情况：\n" +
      "【自动理赔】航班延误险无需申请——平台自动识别、自动发起。\n" +
      "【辅助理赔】受伤或就医类事故，在\"理赔中心\"按 5 步操作：\n" +
      "1. 选择对应的保单；\n2. 上传医院诊断证明；\n3. 上传医疗费用发票；\n" +
      "4. 补充病历/检查报告（涉及交通事故另附事故证明）；\n5. 提交申请。\n" +
      "AI 会自动检查材料完整性、生成申请表并追踪进度；旅行结束后，平台还会主动提醒你可能遗漏的理赔权益。",
  };
}

function exclusionReply(): AdvisorReply {
  return {
    reply:
      "常见免责情形包括：专业竞赛、酒精影响、既往病症、承保范围外的高危活动（如无证驾驶、超出雪道等级）等。\n" +
      "每款产品的免责条款不同，具体以产品卡片的\"免责条款\"为准。\n" +
      "购买前建议把高风险活动告诉我，我帮你确认这些活动是否在承保范围内。",
  };
}

function compareReply(text: string): AdvisorReply {
  const type = findTypeIn(text);
  if (!type) {
    return {
      reply:
        "你想对比哪一类保险？目前平台在售的有：航班延误险、航空意外险、综合意外险、旅行医疗险、滑雪专项险、水上运动险、户外运动险等。\n" +
        "例如可以问我：\"三家公司的滑雪险哪个好？\"",
    };
  }
  const lines = productLines(type);
  if (lines.length === 0) {
    return {
      reply: `《${type}》的产品正在接入中，暂时无法对比。可以稍后再问，或先看看其他类型的产品。`,
      suggested_types: [type],
    };
  }
  return {
    reply:
      `为你对比平台在售的《${type}》：\n${lines.join("\n")}\n` +
      "选择建议：预算优先保高风险场景（保额优先），低风险场景选基础档即可。具体保障以保险合同条款为准。",
    suggested_types: [type],
  };
}

function activityCoverageReply(text: string): AdvisorReply {
  const activity = Object.keys(ACTIVITY_SPECIALTY).find((a) => text.includes(a));

  // 未指明具体活动 → 解释综合意外险的范围与边界
  if (!activity) {
    return {
      reply:
        "综合意外险承保日常意外伤害（跌倒、碰撞等），但通常把高风险运动列为免责。\n" +
        "如果行程里有滑雪、潜水、登山这类活动，需要对应专项保险才承保。\n" +
        "告诉我你的具体活动，我帮你确认能否承保。",
      suggested_types: ["综合意外险"],
    };
  }

  const { type, nature } = ACTIVITY_SPECIALTY[activity];
  const lines = productLines(type);
  const head = `普通意外险通常不承保${activity}这类${nature}，需要明确把${activity}列入保障范围的产品。\n`;
  const body = lines.length > 0 ? `平台在售的《${type}》：\n${lines.join("\n")}\n` : "";
  return {
    reply:
      head + body +
      `注意：正规场所、非竞赛性质通常是这类保障的前提，具体以保险合同条款为准。`,
    suggested_types: [type],
  };
}

function recommendReply(ctx: AdvisorContext): AdvisorReply {
  if (!ctx.assessment) {
    return {
      reply:
        "我还没有你的行程信息。请先在首页创建旅行计划（出发地、目的地、日期、出行方式和活动），\n" +
        "我会自动分析风险并生成一份保险需求清单，再帮你逐项讲解。",
    };
  }
  const { assessment, trip } = ctx;
  const detail = assessment.risks
    .map((r) => `· [${r.level}] ${r.risk} → 建议《${r.insurance_type}》：${r.reason}`)
    .join("\n");
  return {
    reply:
      (trip
        ? `根据你的${trip.departure} → ${trip.destination}（${trip.duration} 天）行程`
        : "根据你的行程") +
      `，建议配置以下 ${assessment.recommended_types.length} 类保障：\n${detail}\n` +
      (trip && trip.budget > 0
        ? `预算 ¥${trip.budget} 内可在保险组合页自由调整档位，高风险项优先保足保额。`
        : "可在保险组合页对比各公司产品并自由调整档位。"),
    suggested_types: assessment.recommended_types,
  };
}

function priceReply(ctx: AdvisorContext): AdvisorReply {
  if (ctx.portfolio && ctx.trip) {
    const diff = ctx.trip.budget - ctx.portfolio.total_price;
    return {
      reply:
        `你当前的保险组合共 ${ctx.portfolio.items.length} 款产品，总价 ¥${ctx.portfolio.total_price}。` +
        (diff >= 0
          ? `预算 ¥${ctx.trip.budget} 还剩 ¥${diff}，可以用来提升高风险项的档位。`
          : `已超出预算 ¥${ctx.trip.budget} 共 ¥${-diff}，建议先降低低风险项的档位。`),
    };
  }
  return {
    reply:
      "各类型产品价格在保险组合页实时显示，选择时总价自动计算。\n" +
      "一般原则：高风险活动（滑雪、潜水等）的专项险优先配足，低风险场景选基础档即可，核心组合通常 ¥100 左右就能配齐。",
  };
}

function effectiveReply(ctx: AdvisorContext): AdvisorReply {
  if (ctx.trip) {
    return {
      reply:
        `保单在出发日期（${ctx.trip.departure_date}）生效，保障至返程日期（${ctx.trip.return_date}）结束。\n` +
        "购买成功后即可在\"我的保单\"查看电子保单。",
    };
  }
  return {
    reply:
      "保单在你行程的出发日期生效、返程日期结束。购买成功后在\"我的保单\"查看电子保单。",
  };
}

function medicalReply(): AdvisorReply {
  return {
    reply:
      "旅行期间的突发疾病、意外医疗费用由《旅行医疗险》覆盖，异地就医的挂号、住院费用都能报销。\n" +
      "如果还计划滑雪、登山等活动，运动产生的意外医疗需要专项险，普通医疗险不包含运动伤害。\n" +
      "理赔时上传诊断证明、发票和病历即可，AI 会帮你检查材料完整性。",
    suggested_types: ["旅行医疗险"],
  };
}

function fallbackReply(): AdvisorReply {
  return {
    reply:
      "这个问题我还在学习中 😊 目前我最擅长解答：\n" +
      "· 保险条款（\"滑雪摔伤普通意外险能赔吗？\"）\n" +
      "· 产品对比（\"哪家公司的滑雪险好？\"）\n" +
      "· 理赔流程（\"延误了怎么理赔？\"）\n" +
      "换个方式试试，或告诉我你的旅行计划。",
  };
}

// ---------------- 意图规则表（按优先级排列，顺序即匹配逻辑）----------------

interface QARule {
  /** 主关键词：任一命中激活该规则 */
  anyOf: string[];
  /** 副关键词：若设置，任一也需命中（用于双条件意图，如"延误+理赔"） */
  anyOf2?: string[];
  reply: (text: string, ctx: AdvisorContext) => AdvisorReply;
}

const QA_RULES: QARule[] = [
  // 问候
  { anyOf: ["你好", "您好", "嗨", "hi", "hello", "在吗"], reply: () => greetReply() },

  // 延误/取消 + 理赔 → 自动理赔特色（必须先于通用理赔规则）
  {
    anyOf: ["延误", "取消"],
    anyOf2: ["理赔", "赔付", "申请"],
    reply: (_t, ctx) => delayClaimReply(ctx),
  },

  // 通用理赔流程
  {
    anyOf: ["理赔", "理赔流程", "理赔材料", "怎么申请", "赔付流程", "报销"],
    reply: () => claimsReply(),
  },

  // 免责条款
  { anyOf: ["免责", "不赔", "除外"], reply: () => exclusionReply() },

  // 产品对比（先于条款规则，避免"滑雪险哪个好"被截胡）
  {
    anyOf: ["对比", "哪个好", "哪家", "区别", "比较好", "推荐产品"],
    reply: (t) => compareReply(t),
  },

  // 保险推荐 / 需要买什么（先于活动条款规则，"滑雪需要买什么保险"走推荐）
  {
    anyOf: ["推荐", "需要买", "需要什么", "该买", "要买", "买什么保险", "配置什么"],
    reply: (_t, ctx) => recommendReply(ctx),
  },

  // 运动条款解释：具体活动/综合意外险 + 保障类疑问词
  {
    anyOf: [...Object.keys(ACTIVITY_SPECIALTY), "综合意外险", "普通意外险"],
    anyOf2: ["赔", "承保", "保障", "条款", "范围", "覆盖", "保吗", "保什么"],
    reply: (t) => activityCoverageReply(t),
  },

  // 价格 / 预算
  {
    anyOf: ["多少钱", "价格", "保费", "贵不贵", "超预算", "预算够"],
    reply: (_t, ctx) => priceReply(ctx),
  },

  // 生效时间 / 保单
  {
    anyOf: ["生效", "什么时候开始", "保障期", "有效期", "保单"],
    reply: (_t, ctx) => effectiveReply(ctx),
  },

  // 医疗/疾病
  { anyOf: ["生病", "感冒", "发烧", "住院", "医院", "医疗"], reply: () => medicalReply() },
];

/** 主入口：用户问题 + 上下文 → 顾问回复 */
export function answerQuestion(text: string, ctx: AdvisorContext): AdvisorReply {
  const q = text.trim().toLowerCase();
  if (!q) return fallbackReply();

  for (const rule of QA_RULES) {
    const anyHit = rule.anyOf.some((k) => q.includes(k));
    const subHit = !rule.anyOf2 || rule.anyOf2.some((k) => q.includes(k));
    if (anyHit && subHit) return rule.reply(q, ctx);
  }
  return fallbackReply();
}
