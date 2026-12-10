/**
 * [B 负责] 保险组合（Portfolio）：添加 / 删除 / 更换 / 总价
 * 种子实现仅供 Day1 联调跑通，请按 src/services/README.md 检查清单完善。
 */
import type { InsuranceType, Portfolio, PortfolioItem } from "../types";
import { getProductById } from "./productMatcher";

/** 计算组合总价（元） */
export function calcTotalPrice(items: PortfolioItem[]): number {
  return items.reduce(
    (sum, it) => sum + (getProductById(it.product_id)?.price ?? 0),
    0,
  );
}

/**
 * 添加或更换产品：同一保险类型只保留一款（换品 = 替换）。
 * TODO(B)：确认这个"每类一款"的业务规则，如需一类多款请同步改 types 和 README。
 */
export function addItem(items: PortfolioItem[], item: PortfolioItem): PortfolioItem[] {
  const rest = items.filter((i) => i.insurance_type !== item.insurance_type);
  return [...rest, item];
}

/** 删除某保险类型 */
export function removeItem(items: PortfolioItem[], type: InsuranceType): PortfolioItem[] {
  return items.filter((i) => i.insurance_type !== type);
}

/** 组装成 Portfolio（带总价） */
export function buildPortfolio(tripId: string, items: PortfolioItem[]): Portfolio {
  return { trip_id: tripId, items, total_price: calcTotalPrice(items) };
}
