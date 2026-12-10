/**
 * [A 负责] AI 风险识别与保险推荐引擎
 *
 * 核心接口①：analyzeTrip —— 旅行计划 → 风险评估 + 保险需求清单
 * C 在首页表单提交后调用本函数，把结果渲染到 AI 推荐区。
 *
 * 推荐结果的质量取决于 riskRules.ts 的规则覆盖度（共 20 条，见该文件注释）。
 */
import type { InsuranceType, RiskAssessment, RiskItem, TripPlan } from "../types";
import { RISK_RULES } from "./riskRules";

export function analyzeTrip(trip: TripPlan): RiskAssessment {
  const risks: RiskItem[] = RISK_RULES.filter((r) => r.match(trip)).map(
    ({ scene, risk, insurance_type, level, reason }) => ({
      scene,
      risk,
      insurance_type,
      level,
      reason,
    }),
  );

  // 同一保险类型可能由多条规则推出（如综合意外险），推荐列表需要去重
  const recommended_types: InsuranceType[] = [
    ...new Set(risks.map((r) => r.insurance_type)),
  ];

  return {
    trip_id: trip.trip_id,
    risks,
    recommended_types,
    summary: buildSummary(trip, risks, recommended_types),
  };
}

/**
 * 生成可直接展示的风险分析报告：
 * 按场景分段 → 建议配置清单 → 高风险提示 → 预算提示（预算 0 时自动省略）。
 */
function buildSummary(
  trip: TripPlan,
  risks: RiskItem[],
  types: InsuranceType[],
): string {
  if (risks.length === 0) {
    return "本次行程未识别到明显风险场景。如仍有顾虑，可保留综合意外险与旅行医疗险作为基础保障。";
  }

  const sceneParts = [...new Set(risks.map((r) => r.scene))]
    .map((scene) => {
      const items = risks.filter((r) => r.scene === scene);
      return `${scene}（${items.map((i) => i.risk).join("、")}）`;
    })
    .join("；");

  const highCount = risks.filter((r) => r.level === "高").length;

  let summary =
    `${trip.departure} → ${trip.destination}（${trip.duration} 天）行程识别出 ${risks.length} 项风险：${sceneParts}。` +
    `建议配置：${types.join("、")}。`;

  if (highCount > 0) {
    summary += `其中 ${highCount} 项为高风险，建议优先保证对应保障的保额。`;
  }
  if (trip.budget > 0) {
    summary += `你的预算为 ¥${trip.budget}，可在保险组合页对比各公司产品并自由调整档位。`;
  }
  return summary;
}
