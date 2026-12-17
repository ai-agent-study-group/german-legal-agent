"use client";
import { useEffect, useRef, useState } from "react";
import {
  ArrowUp,
  ChevronDown,
  Compass,
  ExternalLink,
  SquarePen,
} from "lucide-react";
import { useChat } from "@/hooks/use-chat";
import Markdown from "react-markdown";

const examples = [
  "보증금은 어떻게 나눠 낼 수 있나요?",
  "임대계약 종료는 어떤 형식으로 알려야 하나요?",
  "보증금 반환 시점을 알려주세요",
];

export function ChatPanel() {
  const { messages, busy, error, send, reset } = useChat("housing");
  const [input, setInput] = useState("");
  const end = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (messages.length) end.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, busy]);

  function submit(text = input) {
    if (!text.trim() || busy) return;
    setInput("");
    void send(text);
  }

  const composer = (
    <form
      onSubmit={(event) => {
        event.preventDefault();
        submit();
      }}
      className="w-full"
    >
      <label htmlFor="question" className="sr-only">
        질문 입력
      </label>
      <div className="flex items-end gap-2 rounded-3xl border border-slate-200 bg-white p-2 pl-5 shadow-[0_8px_30px_-12px_rgb(15_23_42/0.18)] focus-within:border-slate-300">
        <textarea
          id="question"
          rows={1}
          value={input}
          onChange={(event) => setInput(event.target.value)}
          maxLength={2000}
          placeholder="독일 주거·임대에 대해 물어보세요"
          className="field-sizing-content max-h-48 min-h-10 flex-1 resize-none bg-transparent py-2 text-[15px] leading-6 outline-none placeholder:text-slate-400"
          onKeyDown={(event) => {
            if (
              event.key === "Enter" &&
              !event.shiftKey &&
              !event.nativeEvent.isComposing
            ) {
              event.preventDefault();
              submit();
            }
          }}
        />
        <button
          type="submit"
          disabled={busy || !input.trim()}
          aria-label="질문 보내기"
          className="flex size-10 shrink-0 items-center justify-center rounded-full bg-slate-900 text-white transition disabled:bg-slate-200 disabled:text-slate-400"
        >
          <ArrowUp size={18} />
        </button>
      </div>
    </form>
  );

  if (!messages.length)
    return (
      <div className="mx-auto flex w-full max-w-3xl flex-1 flex-col items-center justify-center px-4 pb-24">
        <h1 className="mb-8 text-center text-2xl font-semibold tracking-tight sm:text-3xl">
          무엇이 궁금하세요?
        </h1>
        {composer}
        {error && (
          <p role="alert" className="mt-3 text-sm text-red-600">
            {error}
          </p>
        )}
        <div className="mt-5 flex flex-wrap justify-center gap-2">
          {examples.map((q) => (
            <button
              key={q}
              onClick={() => submit(q)}
              disabled={busy}
              className="rounded-full border border-slate-200 bg-white px-4 py-2 text-sm text-slate-600 transition hover:bg-slate-50"
            >
              {q}
            </button>
          ))}
        </div>
      </div>
    );

  return (
    <div className="mx-auto flex w-full max-w-3xl flex-1 flex-col px-4">
      <div className="sticky top-14 z-10 flex justify-end bg-[var(--background)] py-2">
        <button
          onClick={() => {
            reset();
            setInput("");
          }}
          className="flex items-center gap-2 rounded-lg px-3 py-1.5 text-sm text-slate-500 hover:bg-slate-100"
        >
          <SquarePen size={15} />새 대화
        </button>
      </div>
      <div
        className="flex-1 space-y-8 pb-8"
        aria-live="polite"
        aria-busy={busy}
      >
        {messages.map((message) =>
          message.role === "user" ? (
            <div key={message.id} className="flex justify-end">
              <p className="max-w-[80%] whitespace-pre-wrap break-words rounded-3xl bg-slate-200/70 px-5 py-3 text-[15px] leading-7">
                {message.content}
              </p>
            </div>
          ) : (
            <article key={message.id} className="flex gap-4">
              <span className="flex size-8 shrink-0 items-center justify-center rounded-full border border-slate-200 bg-white">
                <Compass size={16} />
              </span>
              <div className="min-w-0 flex-1 pt-1">
                {/* react-markdown은 기본으로 HTML을 렌더링하지 않아 XSS에 안전 */}
                <div className="markdown break-words text-[15px] leading-7">
                  <Markdown
                    components={{
                      a: (props) => (
                        <a
                          {...props}
                          target="_blank"
                          rel="noopener noreferrer"
                        />
                      ),
                    }}
                  >
                    {message.content}
                  </Markdown>
                </div>
                {!!message.result?.citations.length && (
                  <div className="mt-4 flex flex-wrap gap-2">
                    {message.result.citations.map((source) => (
                      <a
                        key={source.id}
                        href={source.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1.5 rounded-full border border-slate-200 bg-white px-3 py-1.5 text-xs text-slate-600 hover:bg-slate-50"
                      >
                        <span className="text-slate-400">
                          {source.kind === "law" ? "법 조항" : "판례"}
                        </span>
                        {source.title}
                        {source.date && (
                          <span className="text-slate-400">{source.date}</span>
                        )}
                        <ExternalLink size={12} />
                      </a>
                    ))}
                  </div>
                )}
                {!!message.result?.activities.length && (
                  <details className="group mt-3 text-xs text-slate-500">
                    <summary className="flex cursor-pointer list-none items-center gap-1">
                      활동 기록 {message.result.activities.length}개
                      <ChevronDown
                        size={13}
                        className="transition group-open:rotate-180"
                      />
                    </summary>
                    <ol className="mt-2 space-y-1 border-l border-slate-200 pl-3">
                      {message.result.activities.map((activity, i) => (
                        <li key={i}>
                          <span className="font-medium text-slate-700">
                            {activity.label}
                          </span>{" "}
                          {activity.detail}
                        </li>
                      ))}
                    </ol>
                  </details>
                )}
              </div>
            </article>
          ),
        )}
        {busy && (
          <div className="flex gap-4" role="status">
            <span className="flex size-8 shrink-0 items-center justify-center rounded-full border border-slate-200 bg-white">
              <Compass size={16} className="animate-spin" />
            </span>
            <p className="animate-pulse pt-1.5 text-[15px] text-slate-400">
              답변을 만드는 중…
            </p>
          </div>
        )}
        <div ref={end} />
      </div>
      <div className="sticky bottom-0 bg-gradient-to-t from-[var(--background)] from-70% pt-4 pb-3">
        {error && (
          <p role="alert" className="mb-2 text-sm text-red-600">
            {error}
          </p>
        )}
        {composer}
        <p className="mt-2 text-center text-[11px] text-slate-400">
          일반 정보 안내이며 법률 자문이 아닙니다. 출처 원문을 꼭 확인하세요.
        </p>
      </div>
    </div>
  );
}
