/** Accessible conversation transcript with loading and empty states. */

import { useEffect, useRef } from "react";

import type { ChatMessage } from "../types/chat";

interface MessageListProps {
  messages: ChatMessage[];
  isLoading: boolean;
  isRestoring: boolean;
}

/** Render one user or assistant message without interpreting model content as HTML. */
function MessageBubble({ message }: { message: ChatMessage }) {
  return (
    <article className={`message-row ${message.role}`}>
      <div className="message-avatar" aria-hidden="true">
        {message.role === "assistant" ? "L" : "You"}
      </div>
      <div className="message-content">
        <p className="message-author">{message.role === "assistant" ? "Local assistant" : "You"}</p>
        <p className="message-text">{message.content}</p>
      </div>
    </article>
  );
}

/** Keep the newest message visible and explain what the empty chat can do. */
export function MessageList({ messages, isLoading, isRestoring }: MessageListProps) {
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, isLoading]);

  if (isRestoring) {
    return <main className="message-list centered-state">Restoring conversation…</main>;
  }

  return (
    <main className="message-list" aria-live="polite" aria-label="Conversation">
      {messages.length === 0 ? (
        <section className="empty-state">
          <p className="eyebrow">PRIVATE · LOCAL · REMEMBERING</p>
          <h2>Ask anything. Continue naturally.</h2>
          <p>
            The assistant uses recent turns and a compact summary of older context, all through
            your local Ollama model.
          </p>
          <div className="prompt-suggestions" aria-label="Example questions">
            <span>Explain vector databases simply</span>
            <span>Help me plan a study routine</span>
            <span>Remember my project requirements</span>
          </div>
        </section>
      ) : (
        messages.map((message) => <MessageBubble key={message.id} message={message} />)
      )}

      {isLoading ? (
        <div className="message-row assistant" aria-label="Assistant is responding">
          <div className="message-avatar" aria-hidden="true">
            L
          </div>
          <div className="typing-indicator" aria-hidden="true">
            <span />
            <span />
            <span />
          </div>
        </div>
      ) : null}
      <div ref={endRef} />
    </main>
  );
}

