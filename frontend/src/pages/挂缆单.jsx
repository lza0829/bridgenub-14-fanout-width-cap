import React, { useEffect, useState } from "react";
import { 取, 发 } from "../api.js";
import Table from "../Table.jsx";

export default function 挂缆单() {
  const [rows, setRows] = useState([]);
  const [桥, set桥] = useState([]);
  const [料, set料] = useState([]);
  const [错, set错] = useState("");
  // 满支后再挂袋与未满挂袋分键，互不覆盖。
  const [袋, set袋] = useState({ fan_br_ok: [], fan_br_full: [] });

  const 刷新 = async () => {
    set错("");
    try {
      setRows(await 取("/挂缆单"));
      set桥(await 取("/桥盘台"));
      set料(await 取("/料头"));
    } catch (e) {
      set错(String(e.message || e));
    }
  };
  useEffect(() => { 刷新(); }, []);

  const 最新 = rows.find((r) => r.态 === "挂" || r.态 === "忙");
  const 上限 = 料.find((r) => r.料键 === "扇出上限")?.料值;
  const 父桥 = 桥.filter((r) => r.桥级 === "父");

  const 挂 = async (桥号) => {
    set错("");
    try {
      const 包 = await 发("/挂缆入桥", 桥号 ? { 桥号 } : {});
      if (包.闸证号) {
        set袋((d) => ({ ...d, fan_br_ok: [包, ...d.fan_br_ok] }));
      }
      await 刷新();
    } catch (e) {
      if (e.错码 === "桥扇出") {
        // 满支再挂红：单独料袋分键。
        set袋((d) => ({
          ...d,
          fan_br_full: [{ 时: new Date().toISOString(), 错码: e.错码, 文: e.message }, ...d.fan_br_full],
        }));
      }
      set错(`${e.错码 ? "[" + e.错码 + "] " : ""}${e.message || e}`);
      await 刷新();
    }
  };

  return (
    <div className="卡">
      <h2>挂缆单</h2>
      <p>父桥挂支受扇出闸（上限 {上限 ?? "…"}）：未满挂支绿，满支再挂红，回包错码桥扇出。</p>
      <div className="钮行">
        <button className="主" onClick={() => 挂("")}>挂缆入桥（最新开桥）</button>
        <button className="次主" disabled={!最新} onClick={async () => {
          try { await 发("/占忙点", { 缆号: 最新.缆号 }); await 刷新(); }
          catch (e) { set错(String(e.message || e)); }
        }}>占忙点</button>
        <button disabled={!最新} onClick={async () => {
          try { await 发("/强拆挂缆", { 缆号: 最新.缆号 }); await 刷新(); }
          catch (e) { set错(String(e.message || e)); }
        }}>强拆</button>
        <button onClick={刷新}>刷新</button>
      </div>
      {父桥.map((r) => (
        <div className="钮行" key={r.桥号}>
          <button
            className={Number(r.支数) >= Number(上限) ? "" : "次主"}
            onClick={() => 挂(r.桥号)}
          >
            向父桥 {r.桥号.slice(-6)} 挂支（{r.支数}/{上限}）
          </button>
        </div>
      ))}
      {错 && <p className="错">{错}</p>}

      <h2 style={{ marginTop: 14 }}>料袋 fan_br_ok（未满挂支绿，{袋.fan_br_ok.length}）</h2>
      <Table rows={袋.fan_br_ok} cols={["缆号", "父桥号", "支数", "闸证号", "口名"]} />
      <h2 style={{ marginTop: 14 }}>料袋 fan_br_full（满支再挂红，{袋.fan_br_full.length}）</h2>
      <Table rows={袋.fan_br_full} cols={["时", "错码", "文"]} />
      <h2 style={{ marginTop: 14 }}>挂缆单全表</h2>
      <Table rows={rows} />
    </div>
  );
}
