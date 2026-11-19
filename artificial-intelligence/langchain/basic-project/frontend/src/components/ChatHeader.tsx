/** Header actions and a small, honest view of backend memory state. */

import type { MemoryInfo } from "../types/chat";

interface ChatHeaderProps {
  memory: MemoryInfo | null;
  onNewChat: () => void;
}

/** Render the product title, memory status, and reset action. */
export function ChatHeader({ memory, onNewChat }: ChatHeaderProps) {
  const memoryLabel = memory?.summary_available
    ? "Older context summarized"
    : "Recent context active";

  return (
    <header className="chat-header">
      <div className="brand">
        <div className="brand-mark" aria-hidden="true">
          L
        </div>
        <div>
          <p className="eyebrow">LOCAL OLLAMA</p>
          <h1>Memory Chat</h1>
        </div>
      </div>

      <div className="header-actions">
        <div className="memory-status" title="Conversation memory is managed by the backend">
          <span className="status-dot" aria-hidden="true" />
          <span>{memoryLabel}</span>
        </div>
        <button className="secondary-button" type="button" onClick={onNewChat}>
          New conversation
        </button>
      </div>
    </header>
  );
}

