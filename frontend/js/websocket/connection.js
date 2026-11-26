/**
 * Creates an optional WebSocket connection. The current Flask application does
 * not expose a socket endpoint, so callers can use this only when one is set.
 */
export function connectWebSocket(url, onMessage = () => {}) {
  if (!url || typeof WebSocket === "undefined") return null;
  const socket = new WebSocket(url);
  socket.addEventListener("message", event => onMessage(event.data, event));
  return socket;
}
