/** [C 负责] 模拟理赔 —— 纯内存数据，无需真实接口
 *
 * TODO(C)：实现以下函数，流程见 src/pages/README.md"理赔 Demo"一节。
 */
import type { ClaimMaterial, ClaimRecord } from "../types";

/** 内存存储，刷新即重置（演示够用） */
const CLAIMS: ClaimRecord[] = [];

/** 提交理赔申请：生成 CLMyyyyMMddNNN 编号，初始状态"审核中" */
export function submitClaim(input: {
  policy_id: string;
  incident_time: string;
  incident_place: string;
  description: string;
  materials: ClaimMaterial[];
}): ClaimRecord {
  throw new Error("TODO(C): 实现 submitClaim（Day2 交付）");
}

/** 可选：材料完整性检查，缺材料时返回提醒文案 */
export function checkMaterials(materials: ClaimMaterial[]): string | null {
  throw new Error("TODO(C): 实现 checkMaterials（Day2 交付）");
}

export function getAllClaims(): ClaimRecord[] {
  return CLAIMS;
}

export function getClaimById(claimId: string): ClaimRecord | undefined {
  return CLAIMS.find((c) => c.claim_id === claimId);
}
