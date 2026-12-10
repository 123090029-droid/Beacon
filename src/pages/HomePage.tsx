import type { RiskAssessment, TripPlan } from "../types";

/** [C 负责] 首页：旅行计划表单 + AI 风险分析结果
 *
 * TODO(C)：
 *  1. 表单收集 TripPlan 全部字段（出发地/目的地/日期/交通方式/活动/预算）
 *     —— 交通方式和活动用多选 chips，别用下拉框，演示效果更好
 *  2. 提交时调用 A 的 analyzeTrip(trip)
 *  3. 把 (trip, assessment) 通过 onTripCreated 传给全局，然后跳转保险组合页
 *  4. 首页文案（产品介绍原话）："告诉我你的旅行计划，剩下的交给 AI。"
 */
export default function HomePage({
  trip,
  onTripCreated,
}: {
  trip: TripPlan | null;
  onTripCreated: (trip: TripPlan, assessment: RiskAssessment) => void;
}) {
  return (
    <section>
      <h1>告诉我你的旅行计划，剩下的交给 AI。</h1>
      <p className="hint">
        TODO(C)：这里放旅行计划表单。提交后调用 analyzeTrip，展示风险清单。
      </p>
      {trip && (
        <p className="hint">
          当前计划：{trip.departure} → {trip.destination}（{trip.duration} 天）
        </p>
      )}
    </section>
  );
}
