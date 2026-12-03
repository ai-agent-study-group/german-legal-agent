"use client";
import { useEffect, useRef, useState } from "react";
import { askChat } from "@/lib/api";
import type { ChatResponse, Domain } from "@/lib/types";
// 화면에 보이는 대화 기록. 백엔드에는 마지막 질문 하나만 보낸다.
export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  result?: ChatResponse;
}
export function useChat(domain: Domain) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const controller = useRef<AbortController | null>(null);
  const version = useRef(0);
  useEffect(
    () => () => {
      version.current++;
      controller.current?.abort();
    },
    [],
  );
  function reset() {
    version.current++;
    controller.current?.abort();
    controller.current = null;
    setMessages([]);
    setError("");
    setBusy(false);
  }
  async function send(text: string) {
    if (busy || !text.trim()) return;
    const revision = ++version.current;
    const abort = new AbortController();
    controller.current = abort;
    const next = [
      ...messages,
      { id: crypto.randomUUID(), role: "user" as const, content: text.trim() },
    ];
    setMessages(next);
    setBusy(true);
    setError("");
    const timeout = setTimeout(() => abort.abort(), 20000);
    try {
      const result = await askChat(domain, text.trim(), abort.signal);
      if (revision !== version.current) return;
      setMessages([
        ...next,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: result.answer,
          result,
        },
      ]);
    } catch (e) {
      if (revision === version.current) {
        setMessages(messages);
        setError(
          e instanceof Error && e.name !== "AbortError"
            ? e.message
            : "응답 시간이 초과되었습니다. 다시 시도해주세요.",
        );
      }
    } finally {
      clearTimeout(timeout);
      if (revision === version.current) {
        setBusy(false);
        controller.current = null;
      }
    }
  }
  return { messages, busy, error, send, reset };
}
