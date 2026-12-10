import type { Portfolio, RiskAssessment } from "../types";

/** [C 负责] 保险组合页：产品对比 + 自由组合 + 一键购买
 *
 * TODO(C)：
 *  1. 用 B 的 matchProducts(assessment) 拿到各类型产品目录
 *  2. 每个保险类型渲染一组对比卡片（公司 / 价格 / 保额 / 免责要点）
 *  3. 选品 → addItem / removeItem / buildPortfolio，总价实时更新
 *  4. 底部按钮："确认保险组合，一键购买" → purchase(trip, portfolio)
 *     购买成功跳"我的保单"
 *  5. 展示 AI 推荐清单（risks[]）+ 用户预算对比
 */
export default function PortfolioPage({
  assessment,
  portfolio,
  onPortfolioChange,
}: {
  assessment: RiskAssessment | null;
  portfolio: Portfolio | null;
  onPortfolioChange: (p: Portfolio) => void;
}) {
  return (
    <section>
      <h1>我的保险组合</h1>
      <p className="hint">
        TODO(C)：产品对比卡片 + 组合选择。总价：{portfolio?.total_price ?? 0} 元
      </p>
    </section>
  );
}
