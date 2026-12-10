/**
 * [A 负责] AI 风险识别与保险推荐引擎
 *
 * 核心接口①：analyzeTrip —— 旅行计划 → 风险评估 + 保险需求清单
 * Day1 晚联调时，C 在首页表单提交后调用本函数，把结果渲染到 AI 推荐区。
 */
import type { RiskAssessment, RiskItem, TripPlan } from "../types";
import { RISK_RULES } from "./riskRules";

export function analyzeTrip(trip: TripPlan): RiskAssessment {
  // TODO(A)：Day1 先保证跑通；Day2 完善风险等级评定、推荐理由和 summary 文案质量
  const risks: RiskItem[] = RISK_RULES.filter((r) =>
    r.match(trip.transport, trip.activities),
  ).map(({ scene, risk, insurance_type, level, reason }) => ({
    scene,
    risk,
    insurance_type,
    level,
    reason,
  }));

  // 同一保险类型可能由多条规则推出，这里去重
  const recommended_types = [...new Set(risks.map((r) => r.insurance_type))];

  // TODO(A)：summary 可以写得更"顾问化"，例如按场景分段、点出预算匹配情况
  const summary =
    `已识别 ${trip.departure} → ${trip.destination}（${trip.duration} 天）行程中的 ` +
    `${risks.length} 个风险场景，建议配置：${recommended_types.join("、")}。`;

  return { trip_id: trip.trip_id, risks, recommended_types, summary };
}
