/**
 * [B 负责] 模拟购买、订单与电子保单生成 —— 这是你的核心交付物，请自行实现。
 *
 * ID 规范：订单 ORDyyyyMMddNNN / 保单 POLyyyyMMddNNN
 * 业务规则：
 *  - 每款产品生成一张独立保单
 *  - 保单生效时间 = 旅行出发日期，结束时间 = 返程日期
 *  - 纯内存模拟即可，不需要真实支付、不需要本地存储
 */
import type { Order, Policy, Portfolio, TripPlan } from "../types";

/** 模拟一键购买：组合 → 订单 + 一组电子保单 */
export function purchase(
  _trip: TripPlan,
  _portfolio: Portfolio,
): { order: Order; policies: Policy[] } {
  throw new Error(
    "TODO(B): Day2 实现模拟购买与保单生成，见 src/services/README.md 检查清单",
  );
}

/** 查询某次旅行的全部保单（"我的保单"页使用） */
export function getPoliciesByTrip(_tripId: string): Policy[] {
  throw new Error("TODO(B): 尚未实现 getPoliciesByTrip");
}
