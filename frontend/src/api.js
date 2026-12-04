const 基 = "/api";

export async function 取(path) {
  const r = await fetch(基 + path);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export async function 发(path, body = {}) {
  const r = await fetch(基 + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const t = await r.text();
  let data;
  try {
    data = t ? JSON.parse(t) : {};
  } catch {
    data = { raw: t };
  }
  if (!r.ok) {
    // 满支回包固定错码桥扇出：detail 为 {错码, detail} 结构化袋。
    const 错码 = data?.detail?.错码 || "";
    const 文 = data?.detail?.detail || data?.detail || t || r.statusText;
    const e = new Error(文);
    e.错码 = 错码;
    e.状态 = r.status;
    throw e;
  }
  return data;
}
