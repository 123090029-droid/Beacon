/**
 * [A 负责] AI 聊天保险顾问
 *
 * 核心接口②：chatAdvisor —— 对话历史 → 顾问回复
 * C 在 AI 顾问页调用本函数，把 trip / assessment / portfolio 附在最后一条消息上。
 *
 * 实现方式：关键词意图匹配 + 上下文增强（作业允许纯规则模拟，无需接大模型 API）。
 * 话术库与意图规则见 advisorQA.ts。
 */
import type { AdvisorReply, ChatMessage } from "../types";
import { answerQuestion } from "./advisorQA";

export function chatAdvisor(messages: ChatMessage[]): AdvisorReply {
  // 从历史中取最后一条用户消息作为当前问题
  const lastUser = [...messages].reverse().find((m) => m.role === "user");
  if (!lastUser) {
    return {
      reply: "你好！告诉我你的旅行计划或保险问题，我来帮你分析。",
    };
  }

  // 上下文取自最后一条消息（C 按契约附带）
  const last = messages[messages.length - 1];
  return answerQuestion(lastUser.content, {
    trip: last?.trip,
    assessment: last?.assessment,
    portfolio: last?.portfolio,
  });
}
