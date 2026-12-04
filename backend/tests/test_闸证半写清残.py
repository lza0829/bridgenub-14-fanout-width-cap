"""闸证半写清残：残票不抬支数、核证漂移禁假支绿；清残单独可点后回绿。"""
import importlib

from tests.conftest import 起步


def test_闸证半写清残(client, tmp_path, monkeypatch):
    父桥号, 口们 = 起步(client)
    # 先挂两支，挂前水位 = 2。
    for i in range(2):
        assert client.post(
            "/挂缆入桥", json={"桥号": 父桥号, "口名": 口们[i]}
        ).status_code == 200
    父 = next(r for r in client.get("/桥盘台").json() if r["桥号"] == 父桥号)
    assert 父["支数"] == 2

    # 模拟发证后、抬支数前崩会话。
    半写 = client.post("/演闸证半写", json={"父桥号": 父桥号}).json()
    残号 = 半写["证号"]
    assert 残号.startswith("扇闸-")
    assert 半写["支数"] == 2

    # 残票单独可点：会话拉起后再核，支数停在挂前水位，禁假支绿。
    import app.db as dbmod
    from app import seed

    monkeypatch.setenv("数据目录", str(tmp_path))
    dbmod.数据目录 = tmp_path
    dbmod.库路径 = tmp_path / "桥纽.db"
    seed.初始化库()
    import app.main as mainmod
    importlib.reload(mainmod)
    拉起 = client.__class__(mainmod.app)

    父 = next(r for r in 拉起.get("/桥盘台").json() if r["桥号"] == 父桥号)
    assert 父["支数"] == 2
    残票 = next(r for r in 拉起.get("/扇闸册").json() if r["证号"] == 残号)
    assert 残票["态"] == "残"

    核 = 拉起.get("/桥纽核").json()
    assert 核["核对位"] == "漂移"
    assert any(残号 in p for p in 核["问题"])
    扇 = next(r for r in 核["扇出"] if r["父桥号"] == 父桥号)
    assert 扇["支数"] == 2 and 残号 in 扇["残票"]

    # 清残不碰支数，清完单独回绿。
    清 = 拉起.post("/清闸证残", json={"证号": 残号})
    assert 清.status_code == 200
    assert 清.json()["ok"] is True and 清.json()["态"] == "已清"
    父 = next(r for r in 拉起.get("/桥盘台").json() if r["桥号"] == 父桥号)
    assert 父["支数"] == 2
    assert 拉起.get("/桥纽核").json()["核对位"] == "通过"

    # 清掉残票后挂支仍按挂前水位继续，下一张是第 3 支。
    挂 = 拉起.post("/挂缆入桥", json={"桥号": 父桥号, "口名": 口们[2]})
    assert 挂.status_code == 200
    assert 挂.json()["支数"] == 3
    assert 拉起.get("/桥纽核").json()["核对位"] == "通过"
