"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";

type Message = { role: "user" | "assistant" | "error"; text: string };

const EXAMPLES = [
  "How many days of annual leave do I get after 5 years?",
  "If I'm fired during probation, do I get end-of-service pay?",
  "كم يوم إجازة سنوية أستحق بعد خمس سنوات عند نفس صاحب العمل؟",
  "ما أقصى مدة لفترة التجربة؟",
];

const ERROR_TEXT =
  "Sorry, something went wrong and I couldn't get an answer. Please try again in a moment.";

const MESSAGE_STYLES = {
  user: "self-end bg-emerald-50",
  assistant: "self-start",
  error: "self-start border border-zinc-300 text-zinc-600",
};

// Gemini writes bullets as "*   text" and bold as **text**. Splitting on a
// captured group puts the bold parts at the odd positions.
function renderAnswer(text: string) {
  return text
    .replace(/^( *)\* +/gm, "$1• ")
    .split(/\*\*(.+?)\*\*/)
    .map((part, i) => (i % 2 === 1 ? <strong key={i}>{part}</strong> : part));
}

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const chatId = useRef("");
  const latest = useRef<HTMLDivElement>(null);

  // Made in an effect because Next.js also renders this page at build time, where
  // random values are not allowed. ||= keeps the first ID if the effect runs again.
  useEffect(() => {
    chatId.current ||= crypto.randomUUID();
  }, []);

  // Scroll to the start of the newest message, so long answers read from the top.
  useEffect(() => {
    latest.current?.scrollIntoView();
  }, [messages]);

  async function send(question: string) {
    const text = question.trim();
    if (!text || loading) return;

    setMessages((previous) => [...previous, { role: "user", text }]);
    setInput("");
    setLoading(true);

    try {
      const response = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ chat_id: chatId.current, text }),
      });
      if (!response.ok) throw new Error(`Request failed: ${response.status}`);

      const { answer } = await response.json();
      if (typeof answer !== "string") throw new Error("No answer in response");

      setMessages((previous) => [...previous, { role: "assistant", text: answer }]);
    } catch (error) {
      console.error(error);
      setMessages((previous) => [...previous, { role: "error", text: ERROR_TEXT }]);
      // Give the question back, unless they have already started a new one.
      setInput((current) => current || text);
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    send(input);
  }

  return (
    <div className="h-dvh bg-white text-zinc-900">
      <div className="mx-auto flex h-full max-w-2xl flex-col px-5">
        <header className="pt-10 pb-6">
          <h1 className="text-2xl font-semibold">
            Daleel <span lang="ar">دليل</span>
          </h1>
          <p className="mt-1 text-zinc-600">
            Ask about Saudi labour law. Every answer names its article.
          </p>
        </header>

        <main className="min-h-0 flex-1 overflow-y-auto py-4">
          {messages.length === 0 && (
            <div className="flex flex-col gap-3">
              {EXAMPLES.map((example) => (
                <button
                  key={example}
                  type="button"
                  dir="auto"
                  onClick={() => send(example)}
                  className="cursor-pointer rounded-xl border border-zinc-200 px-4 py-3 text-start hover:border-emerald-700"
                >
                  {example}
                </button>
              ))}
            </div>
          )}

          {/* role="log" makes screen readers announce new messages. */}
          <div role="log" className="flex flex-col gap-5">
            {messages.map((message, i) => (
              <div
                key={i}
                ref={i === messages.length - 1 ? latest : null}
                dir="auto"
                className={`max-w-[85%] rounded-xl px-4 py-3 leading-relaxed wrap-anywhere whitespace-pre-wrap ${MESSAGE_STYLES[message.role]}`}
              >
                {message.role === "assistant" ? renderAnswer(message.text) : message.text}
              </div>
            ))}
            {loading && <p className="px-4 text-zinc-500">Searching the law...</p>}
          </div>
        </main>

        <form onSubmit={handleSubmit} className="flex gap-2 pt-4">
          <input
            dir="auto"
            value={input}
            onChange={(event) => setInput(event.target.value)}
            maxLength={500} // the API rejects anything longer
            aria-label="Your question"
            placeholder="Ask a question"
            className="min-w-0 flex-1 rounded-xl border border-zinc-300 px-4 py-3 outline-none placeholder:text-zinc-500 focus:border-emerald-700 focus:ring-1 focus:ring-emerald-700"
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="cursor-pointer rounded-xl bg-emerald-700 px-5 py-3 font-medium text-white hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-50"
          >
            Send
          </button>
        </form>

        <footer className="py-4 text-center text-sm text-zinc-500">
          Covers Articles 50 to 118. Not legal advice. Don&apos;t enter personal details.
        </footer>
      </div>
    </div>
  );
}
