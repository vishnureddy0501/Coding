/** Own the browser-side chat state while delegating persistence to the backend. */

import { useCallback, useEffect, useState } from "react";

import {
  ApiError,
  deleteConversation,
  fetchConversation,
  sendChatMessage,
} from "../services/chatApi";
import type { ChatMessage, MemoryInfo } from "../types/chat";

const CONVERSATION_STORAGE_KEY = "local-memory-chatbot.conversation-id";

/** Create a render-safe message object with a local unique ID. */
function createMessage(role: ChatMessage["role"], content: string): ChatMessage {
  return { id: crypto.randomUUID(), role, content };
}

/** Coordinate send, restore, and reset operations for one browser conversation. */
export function useChat() {
  const [conversationId, setConversationId] = useState<string | null>(() =>
    localStorage.getItem(CONVERSATION_STORAGE_KEY),
  );
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [memory, setMemory] = useState<MemoryInfo | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isRestoring, setIsRestoring] = useState(Boolean(conversationId));
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    /** Restore recent history after a page refresh without duplicating a model call. */
    async function restoreConversation() {
      if (!conversationId) {
        setIsRestoring(false);
        return;
      }

      try {
        const conversation = await fetchConversation(conversationId);
        setMessages(
          conversation.messages.map((message) => createMessage(message.role, message.content)),
        );
        setMemory({
          summary_available: conversation.summary_available,
          recent_message_count: conversation.messages.length,
          compacted_this_turn: false,
        });
      } catch (restoreError) {
        if (restoreError instanceof ApiError && restoreError.status === 404) {
          localStorage.removeItem(CONVERSATION_STORAGE_KEY);
          setConversationId(null);
        } else {
          setError(restoreError instanceof Error ? restoreError.message : "Unable to restore chat.");
        }
      } finally {
        setIsRestoring(false);
      }
    }

    void restoreConversation();
  }, [conversationId]);

  const sendMessage = useCallback(
    async (content: string) => {
      const cleanContent = content.trim();
      if (!cleanContent || isLoading) {
        return;
      }

      setMessages((current) => [...current, createMessage("user", cleanContent)]);
      setError(null);
      setIsLoading(true);

      try {
        const response = await sendChatMessage(cleanContent, conversationId);
        setMessages((current) => [...current, createMessage("assistant", response.answer)]);
        setMemory(response.memory);
        if (response.conversation_id !== conversationId) {
          localStorage.setItem(CONVERSATION_STORAGE_KEY, response.conversation_id);
          setConversationId(response.conversation_id);
        }
      } catch (sendError) {
        setError(sendError instanceof Error ? sendError.message : "Unable to send the message.");
      } finally {
        setIsLoading(false);
      }
    },
    [conversationId, isLoading],
  );

  const startNewConversation = useCallback(async () => {
    const previousConversationId = conversationId;
    setConversationId(null);
    setMessages([]);
    setMemory(null);
    setError(null);
    localStorage.removeItem(CONVERSATION_STORAGE_KEY);

    if (previousConversationId) {
      try {
        await deleteConversation(previousConversationId);
      } catch {
        // Local UI reset should still succeed if the backend was already restarted.
      }
    }
  }, [conversationId]);

  return {
    messages,
    memory,
    error,
    isLoading,
    isRestoring,
    sendMessage,
    startNewConversation,
  };
}

