/**
 * [A 负责] 风险规则库 —— 场景 → 风险 → 推荐保险类型
 *
 * 每条规则由 match 函数判断是否命中用户的旅行计划；
 * 命中的规则会被 riskEngine 组装进 RiskAssessment 输出。
 */
import type { Activity, InsuranceType, RiskLevel, Transport } from "../types";

export interface RiskRule {
  /** 旅行场景，如 "航空出行" */
  scene: string;
  /** 潜在风险，如 "航班延误" */
  risk: string;
  /** 推荐保险类型（必须 ∈ types 的 InsuranceType）★ */
  insurance_type: InsuranceType;
  /** 风险等级 */
  level: RiskLevel;
  /** 推荐理由（直接展示给用户） */
  reason: string;
  /** 命中条件：根据出行方式和活动列表判断 */
  match: (transport: Transport[], activities: Activity[]) => boolean;
}

/**
 * TODO(A)：以下只放了 3 条种子规则保证 Day1 联调跑通。
 * 请补全到覆盖 types 中全部 Transport / Activity 组合，详见本目录 README.md 检查清单。
 */
export const RISK_RULES: RiskRule[] = [
  {
    scene: "航空出行",
    risk: "航班延误",
    insurance_type: "航班延误险",
    level: "中",
    reason: "冬季冰雪、雷雨等天气容易造成航班延误，延误后可能产生额外食宿费用",
    match: (t) => t.includes("飞机"),
  },
  {
    scene: "航空出行",
    risk: "航空意外",
    insurance_type: "航空意外险",
    level: "低",
    reason: "航空意外概率极低，但这类保险保额高、保费便宜，适合作为基础保障",
    match: (t) => t.includes("飞机"),
  },
  {
    scene: "滑雪活动",
    risk: "滑雪摔伤 / 运动意外",
    insurance_type: "滑雪专项险",
    level: "高",
    reason: "滑雪属于高风险运动，普通意外险通常不承保，需要明确包含滑雪的专项保险",
    match: (_t, a) => a.includes("滑雪"),
  },
];
