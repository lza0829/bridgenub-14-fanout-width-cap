import React, { useEffect, useState } from "react";
import { 取 } from "../api.js";
import Table from "../Table.jsx";

export default function 拆缆账() {
  const [rows, setRows] = useState([]);
  const [桥, set桥] = useState([]);
  const [父桥号, set父桥号] = useState("");
  const [错, set错] = useState("");

  const 刷新 = async () => {
    set错("");
    try {
      setRows(await 取("/拆缆账", 父桥号 ? { 父桥号 } : {}));
      set桥(await 取("/桥盘台"));
    } catch (e) {
      set错(String(e.message || e));
    }
  };
  useEffect(() => { 刷新(); }, [父桥号]);

  return (
    <div className="卡">
      <h2>拆缆账</h2>
      <p>忙点强拆与扇出失败闭都在此落行；拒行样张按父桥号过滤。</p>
      <div className="钮行">
        <select value={父桥号} onChange={(e) => set父桥号(e.target.value)}>
          <option value="">全部父桥</option>
          {桥.filter((r) => r.桥级 === "父").map((r) => (
            <option key={r.桥号} value={r.桥号}>{r.桥号}</option>
          ))}
        </select>
        <button onClick={刷新}>刷新</button>
      </div>
      {错 && <p className="错">{错}</p>}
      <Table rows={rows} />
    </div>
  );
}
