/** HTTP adapter that keeps backend details outside React components. */

import type { ChatResponse, ConversationResponse } from "../types/chat";

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8020/api/v1"
).replace(/\/$/, "");
const REQUEST_TIMEOUT_MS = 130_000;

/** Represent a backend error with an HTTP status that callers can inspect. */
export class ApiError extends Error {
  /** Preserve a useful message and status while behaving like a normal Error. */
  constructor(
    message: string,
    public readonly status: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

/** Execute one request with a timeout and convert error responses into ApiError. */
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  try {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...init?.headers,
      },
      signal: controller.signal,
    });

    if (!response.ok) {
      const body = (await response.json().catch(() => null)) as { detail?: string } | null;
      throw new ApiError(body?.detail ?? "The request could not be completed.", response.status);
    }

    if (response.status === 204) {
      return undefined as T;
    }
    return (await response.json()) as T;
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") {
      throw new ApiError("The local model took too long to respond.", 408);
    }
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError("Cannot reach the chatbot backend.", 0);
  } finally {
    window.clearTimeout(timeoutId);
  }
}

/** Send one user turn to a new or existing conversation. */
export function sendChatMessage(
  message: string,
  conversationId: string | null,
): Promise<ChatResponse> {
  return request<ChatResponse>("/chat", {
    method: "POST",
    body: JSON.stringify({
      message,
      conversation_id: conversationId,
    }),
  });
}

/** Restore the recent verbatim window for a conversation. */
export function fetchConversation(conversationId: string): Promise<ConversationResponse> {
  return request<ConversationResponse>(`/conversations/${conversationId}`);
}

/** Remove backend memory when the user starts a new conversation. */
export function deleteConversation(conversationId: string): Promise<void> {
  return request<void>(`/conversations/${conversationId}`, { method: "DELETE" });
}

