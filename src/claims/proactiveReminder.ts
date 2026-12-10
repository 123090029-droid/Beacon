/** [C 负责] 主动理赔提醒 —— 旅行结束后主动发现可能的理赔机会
 *
 * 这是产品的特色功能：从"用户主动申请理赔"变成"平台主动提醒理赔权益"。
 * TODO(C)：Day2 实现一个简单的模拟即可，不值得投入太多时间。
 */
import type { ClaimReminder, Policy, TripPlan } from "../types";

/**
 * 根据旅行计划和已购保单生成提醒。
 * 提示文案（产品介绍文档原话）：
 * "你的哈尔滨之旅已经结束！请确认旅行期间是否发生过：
 *  航班延误或取消 / 滑雪过程中意外受伤 / 因意外产生医疗费用……"
 */
export function generateReminder(_trip: TripPlan, _policies: Policy[]): ClaimReminder {
  throw new Error("TODO(C): 实现 generateReminder（Day2 交付）");
}
