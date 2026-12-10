/**
 * [A 负责] 风险规则库 —— 场景 → 风险 → 推荐保险类型
 *
 * 规则总览（共 20 条）：
 *   交通出行 6 条：飞机 4（延误/取消/意外/行李）、自驾租车 1、高铁 1
 *   基础保障 2 条：综合意外险、旅行医疗险（恒命中 —— 任何旅程都建议配置）
 *   雪上活动 3 条：滑雪、滑冰、雪地摩托 → 滑雪专项险
 *   水上活动 4 条：潜水、冲浪、游泳、漂流 → 水上运动险
 *   户外活动 5 条：登山、徒步、攀岩、蹦极、骑行 → 户外运动险
 *
 * 有意为之的例外（避免过度推销，符合产品介绍"AI 不能夸大风险"的要求）：
 *   - 城市观光、购物不设专项规则 —— 风险由综合意外险覆盖即可；
 *   - 大巴同高铁，由综合意外险兜底，不单独设规则。
 *
 * 风险等级评定标准（对应 Day2 检查清单"风险等级有明确评定逻辑"）：
 *   低 —— 概率低或后果可控（航空意外、行李延误、徒步、骑行等），用低保费兜底极端情况
 *   中 —— 较常见，或需要一定技巧/体能（航班延误、滑冰、登山、漂流、自驾等）
 *   高 —— 高速度 / 高空 / 水下 / 极限运动（滑雪、雪地摩托、潜水、攀岩、蹦极）
 */
import type { Activity, InsuranceType, RiskLevel, Transport, TripPlan } from "../types";

export interface RiskRule {
  /** 旅行场景，如 "航空出行"、"滑雪活动" */
  scene: string;
  /** 潜在风险，如 "航班延误"、"滑雪摔伤" */
  risk: string;
  /** 推荐保险类型（必须 ∈ types 的 InsuranceType）★ */
  insurance_type: InsuranceType;
  /** 风险等级 */
  level: RiskLevel;
  /** 推荐理由（直接展示给用户） */
  reason: string;
  /** 命中条件：根据完整旅行计划判断（可读出行方式、活动、日期等） */
  match: (trip: TripPlan) => boolean;
}

// ---------- 匹配辅助函数，避免规则里重复写 includes ----------

const byTransport = (...modes: Transport[]) => (trip: TripPlan) =>
  modes.some((m) => trip.transport.includes(m));

const byActivity = (...acts: Activity[]) => (trip: TripPlan) =>
  acts.some((a) => trip.activities.includes(a));

export const RISK_RULES: RiskRule[] = [
  // ============ 交通出行：飞机 ============
  {
    scene: "航空出行",
    risk: "航班延误",
    insurance_type: "航班延误险",
    level: "中",
    reason: "冬季冰雪、雷雨等天气容易造成航班延误，延误后的额外食宿费用可以用延误险覆盖",
    match: byTransport("飞机"),
  },
  {
    scene: "航空出行",
    risk: "航班取消",
    insurance_type: "航班取消险",
    level: "低",
    reason: "极端天气或航空管制可能导致航班取消，临时改签和住宿损失可用取消险补偿",
    match: byTransport("飞机"),
  },
  {
    scene: "航空出行",
    risk: "航空意外",
    insurance_type: "航空意外险",
    level: "低",
    reason: "航空意外概率极低，但这类保险保额高、保费便宜，适合作为基础保障",
    match: byTransport("飞机"),
  },
  {
    scene: "航空出行",
    risk: "行李延误 / 行李丢失",
    insurance_type: "行李延误险",
    level: "低",
    reason: "中转较多或天气异常时行李延误并不少见，延误期间购置必需品的支出可获得补偿",
    match: byTransport("飞机"),
  },

  // ============ 交通出行：自驾 / 租车 ============
  {
    scene: "自驾/租车出行",
    risk: "交通事故 / 路况不熟",
    insurance_type: "综合意外险",
    level: "中",
    reason: "异地驾驶对路况和交规不熟悉，长途疲劳驾驶风险高于日常，建议把综合意外险保额配足",
    match: byTransport("自驾", "租车"),
  },

  // ============ 交通出行：高铁 ============
  {
    scene: "高铁出行",
    risk: "车站及车厢内意外伤害",
    insurance_type: "综合意外险",
    level: "低",
    reason: "高铁准点率和安全性都很高，综合意外险即可覆盖途中意外，无需额外专项保险",
    match: byTransport("高铁"),
  },

  // ============ 基础保障：任何旅程都建议配置 ============
  {
    scene: "整个旅程",
    risk: "日常意外伤害（跌倒、碰撞等）",
    insurance_type: "综合意外险",
    level: "中",
    reason: "旅行期间长时间处于陌生环境，跌倒、碰撞等日常意外始终存在，综合意外险是基础配置",
    match: () => true,
  },
  {
    scene: "整个旅程",
    risk: "突发疾病 / 意外医疗支出",
    insurance_type: "旅行医疗险",
    level: "中",
    reason: "异地就医的挂号住院费用高、医保报销比例可能下降，旅行医疗险能覆盖突发医疗支出",
    match: () => true,
  },

  // ============ 雪上活动 → 滑雪专项险 ============
  {
    scene: "滑雪活动",
    risk: "滑雪摔伤 / 运动意外",
    insurance_type: "滑雪专项险",
    level: "高",
    reason: "滑雪属于高风险运动，普通意外险通常不承保，需要明确包含滑雪的专项保险",
    match: byActivity("滑雪"),
  },
  {
    scene: "滑冰活动",
    risk: "滑冰摔伤",
    insurance_type: "滑雪专项险",
    level: "中",
    reason: "冰面摔倒是最常见的滑冰意外，可能造成骨折或脑震荡，普通意外险通常不承保冰上运动",
    match: byActivity("滑冰"),
  },
  {
    scene: "雪地摩托",
    risk: "雪地摩托碰撞 / 翻车",
    insurance_type: "滑雪专项险",
    level: "高",
    reason: "雪地摩托速度快、雪况多变，碰撞与翻车风险高，且多数普通意外险将其列为免责运动",
    match: byActivity("雪地摩托"),
  },

  // ============ 水上活动 → 水上运动险 ============
  {
    scene: "潜水活动",
    risk: "潜水意外 / 减压病",
    insurance_type: "水上运动险",
    level: "高",
    reason: "潜水是高风险水下活动，耳气压伤、减压病等后果严重，务必确认保单明确承保潜水项目",
    match: byActivity("潜水"),
  },
  {
    scene: "冲浪活动",
    risk: "冲浪受伤 / 溺水",
    insurance_type: "水上运动险",
    level: "中",
    reason: "冲浪对体能和技巧要求较高，海浪与礁石都可能造成受伤，普通意外险通常不承保海上运动",
    match: byActivity("冲浪"),
  },
  {
    scene: "游泳活动",
    risk: "游泳溺水 / 意外受伤",
    insurance_type: "水上运动险",
    level: "低",
    reason: "开放水域游泳存在溺水风险，泳池湿滑摔倒也时有发生，可用低保费的水上运动险补充覆盖",
    match: byActivity("游泳"),
  },
  {
    scene: "漂流活动",
    risk: "漂流落水 / 磕碰受伤",
    insurance_type: "水上运动险",
    level: "中",
    reason: "漂流全程落水概率高，岩石磕碰可能造成外伤，建议确认保单将漂流列入保障范围",
    match: byActivity("漂流"),
  },

  // ============ 户外活动 → 户外运动险 ============
  {
    scene: "登山活动",
    risk: "登山坠落 / 失温",
    insurance_type: "户外运动险",
    level: "中",
    reason: "山地天气多变、路面湿滑，坠落与失温是登山的主要风险，建议选择含紧急救援的户外运动险",
    match: byActivity("登山"),
  },
  {
    scene: "徒步活动",
    risk: "徒步扭伤 / 迷路",
    insurance_type: "户外运动险",
    level: "低",
    reason: "长时间徒步容易扭伤脚踝，山区迷路可能需要救援，户外运动险通常包含救援保障",
    match: byActivity("徒步"),
  },
  {
    scene: "攀岩活动",
    risk: "攀岩坠落",
    insurance_type: "户外运动险",
    level: "高",
    reason: "攀岩属于高空极限运动，坠落后果严重，普通意外险基本不承保，需要专项户外保障",
    match: byActivity("攀岩"),
  },
  {
    scene: "蹦极",
    risk: "蹦极装备 / 高空风险",
    insurance_type: "户外运动险",
    level: "高",
    reason: "蹦极对装备和操作规范要求极高，通常被普通意外险列为免责，建议专项保障",
    match: byActivity("蹦极"),
  },
  {
    scene: "骑行活动",
    risk: "骑行摔伤 / 交通事故",
    insurance_type: "户外运动险",
    level: "低",
    reason: "骑行摔伤及与车辆碰撞的风险高于步行，建议为含骑行的旅程补充户外运动保障",
    match: byActivity("骑行"),
  },
];
