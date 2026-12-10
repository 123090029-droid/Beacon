/**
 * [A 负责] AI 聊天保险顾问
 *
 * 核心接口②：chatAdvisor —— 对话历史 → 顾问回复
 *
 * TODO(A)：Day2 实现。作业允许纯规则模拟，不需要真的接大模型 API。
 * 推荐做法：关键词匹配 + 预设话术库，重点覆盖三类问题——
 *   1. 条款解释（"滑雪摔伤普通意外险能赔吗？"）
 *   2. 产品对比（"A 公司和 B 公司的滑雪险哪个好？"，可结合 context 里的 trip/portfolio）
 *   3. 理赔问题（"怎么申请理赔？"）
 * 建议把话术库单独放一个 advisorQA.ts 文件，方便维护。
 */
import type { AdvisorReply, ChatMessage } from "../types";

export function chatAdvisor(messages: ChatMessage[]): AdvisorReply {
  const last = messages[messages.length - 1]?.content ?? "";

  // 示例规则：演示场景"滑雪条款"问题，Day2 替换为完整话术库
  if (last.includes("滑雪") && (last.includes("赔") || last.includes("条款"))) {
    return {
      reply:
        "普通意外险通常不承保滑雪这类高风险运动。建议选择明确把滑雪列入保障范围的滑雪专项险，" +
        "同时注意免责条款：专业竞赛、酒精影响、离开正规雪场等情形通常除外。",
      suggested_types: ["滑雪专项险"],
    };
  }

  return {
    reply: "TODO(A)：顾问话术库尚未实现，详见 src/engine/README.md 检查清单（Day2 交付）。",
  };
}
