import {
  Bot,
  Check,
  Clock3,
  FileCheck2,
  MessageSquareText,
  Pause,
  ShieldCheck,
  X
} from "lucide-react";
import { FormEvent, useEffect, useMemo, useState } from "react";
import "./styles.css";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

type ApprovalCard = {
  id: number;
  subject_table: string;
  subject_id: number;
  title: string;
  body: string;
  status: "pending" | "approved" | "rejected" | "deferred" | "cancelled";
  write_path: string;
};

type ChatMessage = {
  id: number;
  role: "operator" | "assistant" | "tool";
  text: string;
};

type ActiveView = "queue" | "detail" | "chat";

const fallbackCards: ApprovalCard[] = [
  {
    id: 1001,
    subject_table: "companies",
    subject_id: 1,
    title: "Review Acme account",
    body: "Approve a seeded follow-up task after checking source rows.",
    status: "pending",
    write_path: "assistant"
  },
  {
    id: 1002,
    subject_table: "transactions",
    subject_id: 2,
    title: "Confirm Globex transaction",
    body: "Evidence packet proposes a status change and requires attestation.",
    status: "pending",
    write_path: "assistant"
  }
];

function App() {
  const [cards, setCards] = useState<ApprovalCard[]>(fallbackCards);
  const [selectedId, setSelectedId] = useState<number>(fallbackCards[0].id);
  const [apiOnline, setApiOnline] = useState(false);
  const [activeView, setActiveView] = useState<ActiveView>("queue");
  const [receiptId, setReceiptId] = useState<number | null>(null);
  const [chatInput, setChatInput] = useState("Give me a company brief");
  const [messages, setMessages] = useState<ChatMessage[]>([
    { id: 1, role: "tool", text: "company_brief READ ready" },
    { id: 2, role: "assistant", text: "Source-backed answers only." }
  ]);

  const selectedCard = useMemo(
    () => cards.find((card) => card.id === selectedId) ?? cards[0],
    [cards, selectedId]
  );
  const viewCopy = {
    queue: {
      title: "Approval Queue",
      body: `${cards.filter((card) => card.status === "pending").length} pending cards`
    },
    detail: {
      title: "Card Detail",
      body: selectedCard ? `${selectedCard.subject_table} #${selectedCard.subject_id}` : "No card selected"
    },
    chat: {
      title: "Chat",
      body: apiOnline ? "Connected to OpsGate API" : "Offline fallback visible"
    }
  } satisfies Record<ActiveView, { title: string; body: string }>;

  useEffect(() => {
    let ignore = false;
    async function load() {
      try {
        const health = await fetch(`${API_BASE}/health`);
        if (!health.ok) throw new Error("offline");
        const response = await fetch(`${API_BASE}/approvals`);
        if (!response.ok) throw new Error("approvals unavailable");
        const data = (await response.json()) as ApprovalCard[];
        if (!ignore) {
          setApiOnline(true);
          if (data.length > 0) {
            setCards(data);
            setSelectedId(data[0].id);
          }
        }
      } catch {
        if (!ignore) setApiOnline(false);
      }
    }
    void load();
    return () => {
      ignore = true;
    };
  }, []);

  async function act(action: "approve" | "reject" | "defer") {
    if (!selectedCard) return;
    const localStatus = action === "defer" ? "deferred" : action === "approve" ? "approved" : "rejected";
    const body =
      action === "approve"
        ? { attestation: "I reviewed the evidence and approve this action." }
        : action === "reject"
          ? { reason: "Evidence does not support the proposed action." }
          : { note: "Waiting for a second source." };

    try {
      const response = await fetch(`${API_BASE}/approvals/${selectedCard.id}/${action}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body)
      });
      if (!response.ok) throw new Error("action failed");
      const payload = await response.json();
      setReceiptId(payload.receipt_id ?? null);
      setCards((current) =>
        current.map((card) => (card.id === selectedCard.id ? { ...card, status: payload.status } : card))
      );
    } catch {
      setReceiptId(action === "approve" ? 9001 : null);
      setCards((current) =>
        current.map((card) => (card.id === selectedCard.id ? { ...card, status: localStatus } : card))
      );
    }
  }

  async function submitChat(event: FormEvent) {
    event.preventDefault();
    const nextId = messages.length + 1;
    setMessages((current) => [...current, { id: nextId, role: "operator", text: chatInput }]);
    try {
      const response = await fetch(`${API_BASE}/assistant/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: chatInput })
      });
      if (!response.ok) throw new Error("assistant unavailable");
      const payload = await response.json();
      setMessages((current) => [
        ...current,
        { id: nextId + 1, role: "tool", text: `${payload.tool ?? "menu"} ${payload.risk_class ?? "READ"}` },
        { id: nextId + 2, role: "assistant", text: payload.type === "menu" ? "Choose a lane." : "Tool resolved." }
      ]);
    } catch {
      setMessages((current) => [
        ...current,
        { id: nextId + 1, role: "tool", text: "deterministic fallback" },
        { id: nextId + 2, role: "assistant", text: "API offline. Local queue state remains visible." }
      ]);
    }
  }

  return (
    <main className="app-shell">
      <aside className="sidebar" aria-label="OpsGate navigation">
        <div className="brand">
          <ShieldCheck size={24} />
          <span>OpsGate</span>
        </div>
        <nav>
          <button className={activeView === "queue" ? "nav-item active" : "nav-item"} onClick={() => setActiveView("queue")}>
            <FileCheck2 size={18} /> Approval Queue
          </button>
          <button className={activeView === "detail" ? "nav-item active" : "nav-item"} onClick={() => setActiveView("detail")}>
            <Clock3 size={18} /> Card Detail
          </button>
          <button className={activeView === "chat" ? "nav-item active" : "nav-item"} onClick={() => setActiveView("chat")}>
            <MessageSquareText size={18} /> Chat
          </button>
        </nav>
        <div className={apiOnline ? "status online" : "status offline"}>
          <Bot size={17} />
          <span>{apiOnline ? "AI online" : "AI offline"}</span>
        </div>
      </aside>

      <section className="workspace">
        <header className="topbar">
          <div>
            <h1>{viewCopy[activeView].title}</h1>
            <p>{viewCopy[activeView].body}</p>
          </div>
          <span className="rail-label">Human commit rail</span>
        </header>

        <section className="grid page-grid">
          {activeView === "queue" && (
          <section className="queue-panel" id="queue" aria-label="Approval queue page">
            <div className="table-head">
              <span>Card</span>
              <span>Status</span>
              <span>Path</span>
            </div>
            {cards.map((card) => (
              <button
                className={card.id === selectedId ? "queue-row selected" : "queue-row"}
                key={card.id}
                onClick={() => {
                  setSelectedId(card.id);
                  setReceiptId(null);
                  setActiveView("detail");
                }}
              >
                <span>
                  <strong>{card.title}</strong>
                  <small>{card.subject_table} #{card.subject_id}</small>
                </span>
                <span className={`state ${card.status}`}>{card.status}</span>
                <span>{card.write_path}</span>
              </button>
            ))}
          </section>
          )}

          {activeView === "detail" && (
          <section className="detail-panel" id="detail" aria-label="Approval card detail page">
            <div className="detail-header">
              <h2>{selectedCard?.title}</h2>
              <span className={`state ${selectedCard?.status}`}>{selectedCard?.status}</span>
            </div>
            <pre>{JSON.stringify({
              subject: selectedCard?.subject_table,
              id: selectedCard?.subject_id,
              evidence: selectedCard?.body,
              confidence: 0.82
            }, null, 2)}</pre>
            <div className="actions">
              <button className="approve" onClick={() => void act("approve")}><Check size={17} /> Approve</button>
              <button className="reject" onClick={() => void act("reject")}><X size={17} /> Reject</button>
              <button className="defer" onClick={() => void act("defer")}><Pause size={17} /> Defer</button>
            </div>
            <div className="receipt">
              <span>Receipt</span>
              <strong>{receiptId ? `#${receiptId}` : "Not issued"}</strong>
            </div>
          </section>
          )}

          {activeView === "chat" && (
          <section className="chat-panel" id="chat" aria-label="Assistant chat page">
            <div className="chat-stream">
              {messages.map((message) => (
                <div className={`message ${message.role}`} key={message.id}>
                  <span>{message.role}</span>
                  <p>{message.text}</p>
                </div>
              ))}
            </div>
            <form onSubmit={(event) => void submitChat(event)}>
              <input value={chatInput} onChange={(event) => setChatInput(event.target.value)} />
              <button type="submit">Run</button>
            </form>
          </section>
          )}
        </section>
      </section>
    </main>
  );
}

export default App;
