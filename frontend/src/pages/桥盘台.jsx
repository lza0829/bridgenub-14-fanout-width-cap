import React, { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { 取, 发 } from "../api.js";

export default function 桥盘台() {
  const [rows, setRows] = useState([]);
  const [缆, set缆] = useState([]);
  const [证, set证] = useState([]);
  const [料, set料] = useState([]);
  const [错, set错] = useState("");
  const [信, set信] = useState("");
  const navigate = useNavigate();

  const 刷新 = useCallback(async () => {
    set错("");
    try {
      const [桥行, 缆行, 证行, 料行] = await Promise.all([
        取("/桥盘台"),
        取("/挂缆单"),
        取("/扇闸册"),
        取("/料头"),
      ]);
      setRows(桥行);
      set缆(缆行);
      set证(证行);
      set料(料行);
    } catch (e) {
      set错(String(e.message || e));
    }
  }, []);

  useEffect(() => { 刷新(); }, [刷新]);

  const 跑 = async (fn) => {
    set错(""); set信("");
    try {
      const 包 = await fn();
      set信(JSON.stringify(包));
      await 刷新();
    } catch (e) {
      set错(`${e.错码 ? "[" + e.错码 + "] " : ""}${e.message || e}`);
    }
  };

  const 上限 = 料.find((r) => r.料键 === "扇出上限")?.料值;
  const 父桥 = rows.filter((r) => r.桥级 === "父");
  const 子桥 = rows.filter((r) => r.桥级 !== "父");
  const 证态 = (桥号) => {
    const 票 = 证.filter((r) => r.父桥号 === 桥号);
    const 有效 = 票.filter((r) => r.态 === "有效").length;
    const 残 = 票.filter((r) => r.态 === "残");
    return { 有效, 残 };
  };

  return (
    <div className="卡">
      <h2>桥盘台 · 父子树</h2>
      <p>扇出上限钉料头：{上限 ?? "…"}。立父桥后挂支，每支一张「扇闸」证；点父桥行进桥纽核看支数。</p>
      <div className="钮行">
        <button className="主" onClick={() => 跑(() => 发("/演示建桥", { 域号: "域甲" }))}>演示建桥</button>
        <button className="次主" onClick={() => 跑(() => 发("/立父桥", {}))}>最新桥立父桥</button>
        <button onClick={刷新}>刷新</button>
      </div>
      {错 && <p className="错">{错}</p>}
      {信 && <p className="过">{信}</p>}

      <h2 style={{ marginTop: 16 }}>父桥（{父桥.length}）</h2>
      {父桥.length === 0 && <p className="空">暂无父桥</p>}
      {父桥.map((桥) => {
        const { 有效, 残 } = 证态(桥.桥号);
        const 子缆 = 缆.filter((r) => r.桥号 === 桥.桥号 && r.态 !== "卸");
        return (
          <div className="表壳" key={桥.桥号} style={{ marginBottom: 14 }}>
            <table>
              <thead>
                <tr>
                  <th>父桥号（点行进核）</th><th>支数</th><th>闸证有无</th><th>残票</th><th>桥态</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  style={{ cursor: "pointer" }}
                  onClick={() => navigate(`/桥纽核?父桥号=${encodeURIComponent(桥.桥号)}`)}
                >
                  <td>{桥.桥号}</td>
                  <td><b>{桥.支数}</b>/{上限}</td>
                  <td>{有效 ? `有(${有效})` : "无"}</td>
                  <td className={残.length ? "漂" : ""}>{残.length || ""}</td>
                  <td>{桥.态}</td>
                </tr>
              </tbody>
            </table>
            <table>
              <thead><tr><th>子缆</th><th>口名</th><th>闸证号</th><th>态</th></tr></thead>
              <tbody>
                {子缆.length === 0 && <tr><td colSpan={4} className="空">未挂支</td></tr>}
                {子缆.map((r) => (
                  <tr key={r.缆号}><td>{r.缆号}</td><td>{r.口名}</td><td>{r.闸证号}</td><td>{r.态}</td></tr>
                ))}
              </tbody>
            </table>
            <div className="钮行" style={{ padding: 8 }}>
              <button onClick={() => 跑(() => 发("/演闸证半写", { 父桥号: 桥.桥号 }))}>演闸证半写</button>
              {残.map((票) => (
                <button
                  key={票.证号}
                  className="次主"
                  onClick={() => 跑(() => 发("/清闸证残", { 证号: 票.证号 }))}
                >
                  清残 {票.证号.slice(-6)}
                </button>
              ))}
            </div>
          </div>
        );
      })}

      <h2 style={{ marginTop: 16 }}>子桥（{子桥.length}）</h2>
      <div className="表壳">
        <table>
          <thead><tr><th>桥号</th><th>名</th><th>所属域</th><th>态</th><th>建时</th></tr></thead>
          <tbody>
            {子桥.length === 0 && <tr><td colSpan={5} className="空">暂无子桥</td></tr>}
            {子桥.map((r) => (
              <tr key={r.桥号}><td>{r.桥号}</td><td>{r.名}</td><td>{r.所属域}</td><td>{r.态}</td><td>{r.建时}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
