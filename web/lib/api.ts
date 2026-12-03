import type { ChatResponse, Domain } from "@/lib/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
// ponytail: 브라우저에 보이는 토큰. 로컬(백엔드 API_TOKEN 비움)용, 배포 전 인증 방식 다시 정하기
const API_TOKEN = process.env.NEXT_PUBLIC_API_TOKEN || "dev";

/** 질문 하나를 백엔드에 보내고 답 하나를 받는다. 이전 대화는 보내지 않는다. */
export async function askChat(
  domain: Domain,
  question: string,
  signal?: AbortSignal,
): Promise<ChatResponse> {
  let response: Response;
  try {
    response = await fetch(`${API_URL}/v1/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${API_TOKEN}`,
      },
      signal,
      body: JSON.stringify({
        domain,
        messages: [{ role: "user", content: question }],
      }),
    });
  } catch (e) {
    if (e instanceof Error && e.name === "AbortError") throw e;
    throw new Error(
      "서버에 연결할 수 없습니다. 백엔드가 켜져 있는지 확인해주세요.",
    );
  }
  const result = await response.json().catch(() => ({}));
  if (!response.ok)
    // 422 검증 오류는 detail이 배열이라 문자열일 때만 그대로 보여줌
    throw new Error(
      typeof result.detail === "string"
        ? result.detail
        : "요청에 실패했습니다.",
    );
  return result;
}
