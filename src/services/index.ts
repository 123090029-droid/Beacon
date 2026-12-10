/**
 * [B 负责] services 汇总出口 —— C 统一从这里 import
 * 例：import { matchProducts, buildPortfolio, purchase } from "./services";
 */
export {
  getProductsByType,
  getProductById,
  matchProducts,
} from "./productMatcher";
export {
  addItem,
  removeItem,
  calcTotalPrice,
  buildPortfolio,
} from "./portfolio";
export { purchase, getPoliciesByTrip } from "./orders";
