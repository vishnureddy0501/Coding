/** Shared frontend types matching the public FastAPI contracts. */

export type ChatRole = "user" | "assistant";

export interface ChatMessage {
  id: string;
  role: ChatRole;
  content: string;
}

export interface MemoryInfo {
  summary_available: boolean;
  recent_message_count: number;
  compacted_this_turn: boolean;
}

export interface ChatResponse {
  conversation_id: string;
  answer: string;
  memory: MemoryInfo;
}

export interface ConversationResponse {
  conversation_id: string;
  messages: Array<{
    role: ChatRole;
    content: string;
  }>;
  summary_available: boolean;
  updated_at: string;
}

