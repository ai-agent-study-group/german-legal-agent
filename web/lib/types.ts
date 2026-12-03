// 백엔드 POST /v1/chat 요청·응답 모양 (backend/src/law_project/schemas/chat.py)
export type Domain = "housing" | "visa";
export interface Activity {
  type: "search" | "read" | "answer" | "error" | "limit";
  label: string;
  detail: string;
}
export interface LawCitation {
  id: string;
  title: string;
  url: string;
  kind: "law" | "case";
  date: string | null;
}
export interface ChatResponse {
  answer: string;
  citations: LawCitation[];
  activities: Activity[];
}
