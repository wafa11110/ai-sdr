import { Suspense } from "react";
import { connection } from "next/server";

async function Greeting() {
  await connection();
  const res = await fetch("http://127.0.0.1:8000/hello", { cache: "no-store" });
  const data = await res.json();
  return <p>{data.reply}</p>;
}

export default function Home() {
  return (
    <main>
      <Suspense fallback={<p>Loading...</p>}>
        <Greeting />
      </Suspense>
    </main>
  );
}