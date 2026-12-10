import type { TripPlan } from "../types";

/** [C 负责] 我的保单页：集中管理已购保险
 *
 * TODO(C)：
 *  1. 调用 B 的 getPoliciesByTrip(trip.trip_id) 展示保单列表
 *  2. 每张保单卡：保险公司 / 产品名 / 保单号 POL… / 生效-结束日期 / 保障内容
 *  3. 每张卡片带"申请理赔"入口，跳转理赔中心
 */
export default function PoliciesPage({ trip }: { trip: TripPlan | null }) {
  return (
    <section>
      <h1>我的保单</h1>
      <p className="hint">TODO(C)：调用 getPoliciesByTrip 展示保单列表。</p>
    </section>
  );
}
