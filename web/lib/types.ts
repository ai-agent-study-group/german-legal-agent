export type Domain = "housing" | "visa";
export interface Source {
  id: string;
  domain: Domain;
  title: string;
  body: string;
  url: string;
  keywords: string[];
  collectedAt: string;
  reviewedAt: string;
  reviewed: boolean;
  language: string;
  kind: "editorial_summary" | "scraped";
}
export interface SourceHit {
  id: string;
  title: string;
  excerpt: string;
  score: number;
}
export interface Citation {
  id: string;
  title: string;
  url: string;
  reviewedAt: string;
  kind: Source["kind"];
}
export interface Turn {
  role: "user" | "assistant";
  content: string;
}
export interface Activity {
  type: "search" | "read" | "answer" | "error" | "limit";
  label: string;
  detail: string;
}
export interface ChatResult {
  mode: "demo";
  answer: string;
  citations: Citation[];
  activities: Activity[];
}
// 백엔드 POST /v1/chat 응답 (backend/src/law_project/schemas/chat.py)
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
