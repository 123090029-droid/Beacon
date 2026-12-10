import type { TripPlan } from "../types";

/** [C 负责] 理赔中心：5 步理赔流程 + 历史记录 + 主动理赔提醒
 *
 * TODO(C)：
 *  1. 理赔 5 步（见 src/pages/README.md）：
 *     选保单 → 传诊断证明 → 传发票 → 提交 → 展示 CLM 编号 + "审核中"
 *  2. 材料完整性提示（checkMaterials）
 *  3. 主动理赔提醒弹窗（generateReminder）：旅行结束后弹出，
 *     按钮"没有发生事故" / "有事故，申请理赔 →"
 *  4. 历史理赔记录列表（getAllClaims）
 */
export default function ClaimsPage({ trip }: { trip: TripPlan | null }) {
  return (
    <section>
      <h1>理赔中心</h1>
      <p className="hint">TODO(C)：理赔 5 步流程 + 主动提醒弹窗。</p>
    </section>
  );
}
