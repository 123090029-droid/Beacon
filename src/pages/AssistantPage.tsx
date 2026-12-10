import type { RiskAssessment, TripPlan } from "../types";

/** [C 负责] AI 保险顾问页：聊天式咨询
 *
 * TODO(C)：
 *  1. 聊天界面（气泡 + 输入框），调用 A 的 chatAdvisor(messages)
 *  2. 调用时把 trip / assessment 放进最后一条 ChatMessage 的上下文字段
 *  3. AdvisorReply.suggested_types 可渲染成"去配置"快捷按钮，跳转保险组合页
 *  4. 预置两条演示问题按钮："滑雪受伤普通意外险能赔吗？" / "延误了怎么理赔？"
 */
export default function AssistantPage({
  trip,
  assessment,
}: {
  trip: TripPlan | null;
  assessment: RiskAssessment | null;
}) {
  return (
    <section>
      <h1>AI 保险顾问</h1>
      <p className="hint">TODO(C)：聊天界面，调用 chatAdvisor(messages)。</p>
    </section>
  );
}
