"use client";
import { useEffect, useRef, useState } from "react";
import type { ChatResponse, Domain, Turn } from "@/lib/types";
const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
// ponytail: 브라우저에 보이는 토큰. 로컬(API_TOKEN 비움)용, 배포 전 인증 방식 다시 정하기
const API_TOKEN = process.env.NEXT_PUBLIC_API_TOKEN || "dev";
export interface Message extends Turn {
  id: string;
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
      const response = await fetch(`${API_URL}/v1/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${API_TOKEN}`,
        },
        signal: abort.signal,
        body: JSON.stringify({
          domain,
          messages: next
            .slice(-11)
            .map(({ role, content }) => ({ role, content })),
        }),
      });
      const result = await response.json().catch(() => ({}));
      if (!response.ok)
        // 422 검증 오류는 detail이 배열이라 문자열일 때만 그대로 보여줌
        throw new Error(
          typeof result.detail === "string"
            ? result.detail
            : "요청에 실패했습니다.",
        );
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
          e instanceof TypeError
            ? "서버에 연결할 수 없습니다. 백엔드가 켜져 있는지 확인해주세요."
            : e instanceof Error && e.name !== "AbortError"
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
