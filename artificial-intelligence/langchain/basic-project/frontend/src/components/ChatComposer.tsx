/** Controlled message composer with keyboard and length safeguards. */

import { type FormEvent, type KeyboardEvent, useState } from "react";

const MAX_MESSAGE_LENGTH = 8000;

interface ChatComposerProps {
  disabled: boolean;
  error: string | null;
  onSend: (message: string) => Promise<void>;
}

/** Submit on Enter, allow new lines with Shift+Enter, and expose API errors. */
export function ChatComposer({ disabled, error, onSend }: ChatComposerProps) {
  const [value, setValue] = useState("");

  /** Ignore empty submissions, clear accepted text, and delegate the request. */
  async function submitMessage() {
    const cleanValue = value.trim();
    if (!cleanValue || disabled) {
      return;
    }
    setValue("");
    await onSend(cleanValue);
  }

  /** Prevent the browser from reloading when the form is submitted. */
  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void submitMessage();
  }

  /** Use Enter for sending while preserving Shift+Enter for multiline input. */
  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      void submitMessage();
    }
  }

  return (
    <footer className="composer-shell">
      {error ? <p className="error-banner">{error}</p> : null}
      <form className="composer" onSubmit={handleSubmit}>
        <textarea
          aria-label="Message"
          maxLength={MAX_MESSAGE_LENGTH}
          onChange={(event) => setValue(event.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question or continue the conversation…"
          rows={1}
          value={value}
        />
        <button
          className="send-button"
          type="submit"
          disabled={disabled || !value.trim()}
          aria-label="Send message"
        >
          <span aria-hidden="true">↑</span>
        </button>
      </form>
      <p className="composer-note">
        Enter to send · Shift+Enter for a new line · Responses stay on your local model
      </p>
    </footer>
  );
}

