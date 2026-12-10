/**
 * ============================================================
 *  Beacon 数据契约 —— 三人共同对齐的唯一定义处（Single Source of Truth）
 * ============================================================
 *  规则：
 *  1. 任何人不允许在没有三人一致同意的情况下修改本文件。
 *  2. 需要新增/修改字段、类型时，先在群里提出，同意后修改并立刻通知大家 pull。
 *  3. 所有模块间传递的数据必须 import 本文件中的类型，禁止在别处重复定义同构结构。
 */

// ---------------- 枚举 ----------------

/** 出行方式 */
export type Transport = "飞机" | "高铁" | "自驾" | "租车" | "大巴";

/** 旅行活动（与产品介绍中的场景分类对齐） */
export type Activity =
  | "城市观光"
  | "购物"
  | "滑雪"
  | "滑冰"
  | "雪地摩托"
  | "潜水"
  | "冲浪"
  | "游泳"
  | "登山"
  | "徒步"
  | "攀岩"
  | "漂流"
  | "蹦极"
  | "骑行";

/**
 * 保险类型 —— A 和 B 的对齐关键字 ★
 * A 的 risks[].insurance_type 与 B 的 products[].type 都必须是此联合类型中的值。
 * 新增类型必须先改这里并群里同步。
 */
export type InsuranceType =
  | "航班延误险"
  | "航班取消险"
  | "航空意外险"
  | "综合意外险"
  | "滑雪专项险"
  | "水上运动险"
  | "户外运动险"
  | "旅行医疗险"
  | "行李延误险";

export type RiskLevel = "低" | "中" | "高";

// ---------------- 1. 旅行计划（C 表单收集 → A 引擎输入）----------------

export interface TripPlan {
  /** 旅行计划 ID，格式 TRPyyyyMMddNNN（C 生成） */
  trip_id: string;
  /** 出发城市，如 "深圳" */
  departure: string;
  /** 目的地，如 "哈尔滨" */
  destination: string;
  /** 出发日期 "yyyy-MM-dd" */
  departure_date: string;
  /** 返程日期 "yyyy-MM-dd" */
  return_date: string;
  /** 旅行天数（C 在表单里算好传入） */
  duration: number;
  /** 出行方式（可多选） */
  transport: Transport[];
  /** 旅行活动（可多选） */
  activities: Activity[];
  /** 保险预算（元） */
  budget: number;
}

// ---------------- 2. AI 风险识别与推荐结果（A 输出 → B 匹配 → C 展示）----------------

/** 单条风险项 */
export interface RiskItem {
  /** 旅行场景，如 "航空出行"、"滑雪活动" */
  scene: string;
  /** 潜在风险，如 "航班延误"、"滑雪摔伤" */
  risk: string;
  /** 推荐的保险类型 —— B 按此字段去产品库匹配产品 ★ */
  insurance_type: InsuranceType;
  /** 风险等级 */
  level: RiskLevel;
  /** 推荐理由（直接展示给用户的文案） */
  reason: string;
}

/** A 引擎的完整输出 */
export interface RiskAssessment {
  trip_id: string;
  /** 风险 + 保险需求清单 */
  risks: RiskItem[];
  /** 去重后的推荐保险类型列表（B 的 matchProducts 以此为输入） */
  recommended_types: InsuranceType[];
  /** 风险分析报告（一段可直接展示的文字） */
  summary: string;
}

// ---------------- 3. 保险产品（B 的产品库，全流程使用）----------------

export interface InsuranceProduct {
  /** 产品 ID，格式 INS001 起全局唯一（B 分配） */
  id: string;
  /** 保险公司名："Company A" | "Company B" | "Company C" */
  company: string;
  /** 产品名称，如 "基础滑雪险" */
  name: string;
  /** 保险类型 —— 与 A 输出的 insurance_type 对齐 ★ */
  type: InsuranceType;
  /** 价格（元） */
  price: number;
  /** 意外医疗保额（元），不适用填 0 */
  medical_coverage: number;
  /** 意外身故/伤残保额（元），不适用填 0 */
  accident_coverage: number;
  /** 保障范围，如 ["普通滑雪意外医疗", "雪场内紧急救援"] */
  coverage: string[];
  /** 免责条款，如 ["专业竞赛", "酒精影响"] */
  exclusions: string[];
  /** 适用场景（展示用），如 ["滑雪", "滑冰"] */
  applicable_scenes: string[];
}

/** B 按推荐类型输出的产品目录（对比页按 key 渲染） */
export type ProductCatalog = Partial<Record<InsuranceType, InsuranceProduct[]>>;

// ---------------- 4. 保险组合 Portfolio（B 维护，C 展示）----------------

/** 组合中的一项：同一保险类型默认只选一款产品 */
export interface PortfolioItem {
  insurance_type: InsuranceType;
  product_id: string;
}

export interface Portfolio {
  trip_id: string;
  items: PortfolioItem[];
  /** 由 B 的 calcTotalPrice 计算 */
  total_price: number;
}

// ---------------- 5. 订单与保单（B 生成）----------------

export interface Order {
  /** 格式 ORDyyyyMMddNNN */
  order_id: string;
  trip_id: string;
  product_ids: string[];
  total_price: number;
  /** ISO 8601，如 "2026-12-10T14:30:00+08:00" */
  created_at: string;
}

export interface Policy {
  /** 格式 POLyyyyMMddNNN */
  policy_id: string;
  order_id: string;
  product_id: string;
  product_name: string;
  company: string;
  type: InsuranceType;
  /** 生效时间（= 出发日期） */
  effective_date: string;
  /** 结束时间（= 返程日期） */
  expiry_date: string;
  status: "生效中" | "已结束" | "已退保";
}

// ---------------- 6. 理赔（C 的模拟理赔）----------------

export interface ClaimMaterial {
  kind: "诊断证明" | "医疗发票" | "病历/检查报告" | "事故证明" | "其他";
  /** 模拟上传的文件名 */
  filename: string;
}

export interface ClaimRecord {
  /** 格式 CLMyyyyMMddNNN */
  claim_id: string;
  policy_id: string;
  incident_time: string;
  incident_place: string;
  description: string;
  materials: ClaimMaterial[];
  status: "待补充材料" | "审核中" | "已赔付" | "已拒绝";
  created_at: string;
}

/** 主动理赔提醒（旅行结束后弹出） */
export interface ClaimReminder {
  trip_id: string;
  /** 展示给用户的通知文案 */
  message: string;
  /** 提示用户确认是否发生的事故事项 */
  possible_events: string[];
}

// ---------------- 7. AI 聊天顾问（A）----------------

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  /** 以下上下文由 C 在调用时附带（顾问需要据此回答条款/组合问题） */
  trip?: TripPlan;
  assessment?: RiskAssessment;
  portfolio?: Portfolio;
}

export interface AdvisorReply {
  /** 展示给用户的回复文本 */
  reply: string;
  /** 可选：顾问建议的保险类型（C 可渲染为快捷跳转按钮） */
  suggested_types?: InsuranceType[];
}
