"use client";

import { useState, type FormEvent } from "react";

const box = "block w-full border rounded p-2 mb-3";

const messages: Record<string, string> = {
  industry: "Industry: use at least 3 characters.",
  state: "State: enter a full US state name.",
  what_they_do: "What they do: use at least 5 characters.",
};

// the shape of what the backend can send back
type Reply = { query?: string; detail?: string | { loc: string[] }[] };

// turns the backend's answer into the text shown on the page
function toMessage(ok: boolean, data: Reply) {
  if (ok) return "Search: " + data.query;
  if (typeof data.detail === "string") return data.detail;
  return data.detail?.map((err) => messages[err.loc[1]]).join(" ") ?? "";
}

export default function Home() {
  const [icp, setIcp] = useState({ industry: "", state: "", what_they_do: "" });
  const [email, setEmail] = useState({ about: "", goal: "" });
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  async function search(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setMessage("Our agent is looking for companies...");
    try {
      const res = await fetch("http://127.0.0.1:8000/search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(icp),
      });
      setMessage(toMessage(res.ok, await res.json()));
    } catch {
      setMessage("Something went wrong, try again.");
    }
    setLoading(false);
  }

  return (
    <main className="max-w-md mx-auto p-6">
      <form onSubmit={search}>
        <h1 className="font-bold mb-3">Describe the company you want to find:</h1>
        <label>Industry
          <input className={box} required value={icp.industry}
            onChange={(e) => setIcp({ ...icp, industry: e.target.value })} />
        </label>
        <label>State
          <input className={box} required value={icp.state}
            onChange={(e) => setIcp({ ...icp, state: e.target.value })} />
        </label>
        <label>What they do
          <input className={box} required value={icp.what_they_do}
            onChange={(e) => setIcp({ ...icp, what_they_do: e.target.value })} />
        </label>

        <h2 className="font-bold my-3">About your email:</h2>
        <label>What the email is about
          <input className={box} required value={email.about}
            onChange={(e) => setEmail({ ...email, about: e.target.value })} />
        </label>
        <label>Goal
          <input className={box} required value={email.goal}
            placeholder="e.g. book a 20-minute call"
            onChange={(e) => setEmail({ ...email, goal: e.target.value })} />
        </label>

        <button className="border rounded px-4 py-2" disabled={loading}>Find companies</button>
      </form>
      <p className="mt-4">{message}</p>
    </main>
  );
}