import assert from "node:assert/strict";
import test from "node:test";
import { askChat } from "../lib/api";

function mockFetch(status: number, body: unknown) {
  const calls: { url: string; init: RequestInit }[] = [];
  globalThis.fetch = (async (url: string, init: RequestInit) => {
    calls.push({ url, init });
    return new Response(JSON.stringify(body), { status });
  }) as typeof fetch;
  return calls;
}

test("질문 하나만 Bearer 토큰과 함께 보낸다", async () => {
  const answer = { answer: "답", citations: [], activities: [] };
  const calls = mockFetch(200, answer);
  assert.deepEqual(await askChat("housing", "보증금 질문"), answer);
  assert.equal(calls[0].url, "http://localhost:8000/v1/chat");
  assert.match(
    (calls[0].init.headers as Record<string, string>).Authorization,
    /^Bearer .+/,
  );
  assert.deepEqual(JSON.parse(calls[0].init.body as string), {
    domain: "housing",
    messages: [{ role: "user", content: "보증금 질문" }],
  });
});

test("백엔드 detail 문자열을 에러로 보여준다", async () => {
  mockFetch(401, { detail: "인증 토큰이 올바르지 않습니다." });
  await assert.rejects(askChat("housing", "q"), {
    message: "인증 토큰이 올바르지 않습니다.",
  });
});

test("422 배열 detail은 일반 메시지로 바꾼다", async () => {
  mockFetch(422, { detail: [{ msg: "too long" }] });
  await assert.rejects(askChat("housing", "q"), {
    message: "요청에 실패했습니다.",
  });
});

test("연결 실패는 백엔드 확인 안내로 바꾼다", async () => {
  globalThis.fetch = (async () => {
    throw new TypeError("fetch failed");
  }) as typeof fetch;
  await assert.rejects(askChat("housing", "q"), /백엔드가 켜져 있는지/);
});
