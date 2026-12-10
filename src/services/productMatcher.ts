/**
 * [B 负责] 产品查询与匹配
 * 种子实现仅供 Day1 联调跑通，请按 src/services/README.md 检查清单完善。
 */
import type { InsuranceProduct, InsuranceType, ProductCatalog, RiskAssessment } from "../types";
import productsJson from "../data/products.json";

const PRODUCTS = productsJson as InsuranceProduct[];

/** 按保险类型查询所有公司的产品（对比卡片用） */
export function getProductsByType(type: InsuranceType): InsuranceProduct[] {
  return PRODUCTS.filter((p) => p.type === type);
}

/** 按产品 ID 精确查询 */
export function getProductById(id: string): InsuranceProduct | undefined {
  return PRODUCTS.find((p) => p.id === id);
}

/** 根据 A 的推荐结果一次性取出产品目录（key = 保险类型） */
export function matchProducts(assessment: RiskAssessment): ProductCatalog {
  const catalog: ProductCatalog = {};
  for (const t of assessment.recommended_types) {
    catalog[t] = getProductsByType(t);
  }
  return catalog;
}
