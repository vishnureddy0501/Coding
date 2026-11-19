/** Compose the chatbot screen from focused UI components and the chat state hook. */

import { ChatComposer } from "./components/ChatComposer";
import { ChatHeader } from "./components/ChatHeader";
import { MessageList } from "./components/MessageList";
import { useChat } from "./hooks/useChat";

/** Render the complete single-page chatbot experience. */
export default function App() {
  const {
    messages,
    memory,
    error,
    isLoading,
    isRestoring,
    sendMessage,
    startNewConversation,
  } = useChat();

  return (
    <div className="app-shell">
      <div className="chat-surface">
        <ChatHeader memory={memory} onNewChat={() => void startNewConversation()} />
        <MessageList
          messages={messages}
          isLoading={isLoading}
          isRestoring={isRestoring}
        />
        <ChatComposer disabled={isLoading || isRestoring} error={error} onSend={sendMessage} />
      </div>
    </div>
  );
}

