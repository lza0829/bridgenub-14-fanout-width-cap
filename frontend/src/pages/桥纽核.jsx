import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { 取 } from "../api.js";

export default function 桥纽核() {
  const [核, set核] = useState(null);
  const [错, set错] = useState("");
  const [params] = useSearchParams();
  const 过滤父桥 = params.get("父桥号") || "";

  const 刷新 = async () => {
    set错("");
    try { set核(await 取("/桥纽核")); } catch (e) { set错(String(e.message || e)); }
  };
  useEffect(() => { 刷新(); }, []);

  const 扇出 = 核?.扇出?.filter((r) => !过滤父桥 || r.父桥号 === 过滤父桥) || [];

  return (
    <div className="卡">
      <h2>桥纽核{过滤父桥 ? ` · 父桥 ${过滤父桥}` : ""}</h2>
      <p>桥纽核字段：父桥号、支数、闸证有无；父子树支数与本核同源（父桥行）。</p>
      <div className="钮行"><button className="主" onClick={刷新}>再核</button></div>
      {错 && <p className="错">{错}</p>}
      {核 && (
        <>
          <p className={核.核对位 === "通过" ? "过" : "漂"}>核对位：{核.核对位}</p>
          {核.问题?.length > 0 && (
            <ul>{核.问题.map((x, i) => <li key={i} className="漂">{x}</li>)}</ul>
          )}
          <h2 style={{ marginTop: 12 }}>扇出闸核</h2>
          <div className="表壳">
            <table>
              <thead>
                <tr><th>父桥号</th><th>支数</th><th>实挂子缆</th><th>有效票数</th><th>闸证有无</th><th>残票</th></tr>
              </thead>
              <tbody>
                {扇出.length === 0 && <tr><td colSpan={6} className="空">暂无父桥</td></tr>}
                {扇出.map((r) => (
                  <tr key={r.父桥号}>
                    <td>{r.父桥号}</td>
                    <td><b>{r.支数}</b></td>
                    <td>{r.实挂子缆}</td>
                    <td>{r.有效票数}</td>
                    <td className={r.闸证有无 === "有" ? "过" : "空"}>{r.闸证有无}</td>
                    <td className={r.残票.length ? "漂" : ""}>{r.残票.join("，")}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="格" style={{ marginTop: 12 }}>
            {Object.entries(核.总览 || {}).map(([k, v]) => (
              <div className="项" key={k}><span>{k}</span><b>{v}</b></div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
