import { wsBaseUrl } from "./endpoints";

export interface AnalysisProgressEvent {
  status?: string;
  progress_pct?: number;
  message?: string;
  likelihood?: number;
  band?: string;
  type?: string;
}

export function subscribeAnalysisEvents(
  analysisId: string,
  onEvent: (event: AnalysisProgressEvent) => void,
): () => void {
  const url = `${wsBaseUrl()}/analyses/${analysisId}/events`;
  let socket: WebSocket | null = null;
  try {
    socket = new WebSocket(url);
    socket.onmessage = (evt) => {
      try {
        const parsed = JSON.parse(evt.data) as AnalysisProgressEvent;
        if (parsed.type !== "heartbeat") onEvent(parsed);
      } catch {
        /* ignore malformed frame */
      }
    };
  } catch {
    /* WebSocket optional; UI still polls */
  }
  return () => {
    try {
      socket?.close();
    } catch {
      /* ignore */
    }
  };
}
