/**
 * [C 负责] 应用骨架：底部导航 + 全局状态
 *
 * 全局状态目前用 props 下发三个关键数据（谁生产谁写入）：
 *   trip       —— 当前旅行计划（HomePage 表单创建）
 *   assessment —— AI 风险评估结果（HomePage 调 A 的 analyzeTrip 得到）
 *   portfolio  —— 当前保险组合（PortfolioPage 调 B 的组合函数维护）
 *
 * TODO(C)：页面骨架已放好，复杂后可换 Context/zustand。
 */
import { useState } from "react";
import type { Portfolio, RiskAssessment, TripPlan } from "./types";
import HomePage from "./pages/HomePage";
import AssistantPage from "./pages/AssistantPage";
import PortfolioPage from "./pages/PortfolioPage";
import PoliciesPage from "./pages/PoliciesPage";
import ClaimsPage from "./pages/ClaimsPage";

export type PageKey = "home" | "assistant" | "portfolio" | "policies" | "claims";

const TABS: { key: PageKey; label: string }[] = [
  { key: "home", label: "首页" },
  { key: "assistant", label: "AI 顾问" },
  { key: "portfolio", label: "保险组合" },
  { key: "policies", label: "我的保单" },
  { key: "claims", label: "理赔中心" },
];

export default function App() {
  const [page, setPage] = useState<PageKey>("home");
  const [trip, setTrip] = useState<TripPlan | null>(null);
  const [assessment, setAssessment] = useState<RiskAssessment | null>(null);
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null);

  return (
    <div className="app">
      <header className="topbar">
        <span className="brand">Beacon</span>
        <span className="brand-sub">AI 智能旅行保险</span>
      </header>

      <main className="content">
        {page === "home" && (
          <HomePage
            trip={trip}
            onTripCreated={(t, a) => {
              setTrip(t);
              setAssessment(a);
              setPage("portfolio");
            }}
          />
        )}
        {page === "assistant" && <AssistantPage trip={trip} assessment={assessment} />}
        {page === "portfolio" && (
          <PortfolioPage
            assessment={assessment}
            portfolio={portfolio}
            onPortfolioChange={setPortfolio}
          />
        )}
        {page === "policies" && <PoliciesPage trip={trip} />}
        {page === "claims" && <ClaimsPage trip={trip} />}
      </main>

      <nav className="tabbar">
        {TABS.map((t) => (
          <button
            key={t.key}
            className={page === t.key ? "tab active" : "tab"}
            onClick={() => setPage(t.key)}
          >
            {t.label}
          </button>
        ))}
      </nav>
    </div>
  );
}
