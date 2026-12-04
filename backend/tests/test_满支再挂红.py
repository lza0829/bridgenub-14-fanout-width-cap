"""满支再挂红：满支瞬间两路再挂都失败闭，固定错码桥扇出，支数不抬。"""
from tests.conftest import 起步


def test_满支再挂红(client):
    父桥号, 口们 = 起步(client)
    上限 = next(
        int(r["料值"]) for r in client.get("/料头").json() if r["料键"] == "扇出上限"
    )

    for i in range(上限):
        挂 = client.post(
            "/挂缆入桥", json={"桥号": 父桥号, "口名": 口们[i]}
        )
        assert 挂.status_code == 200

    拒前账 = len(client.get("/拆缆账", params={"父桥号": 父桥号}).json())
    挂缆数 = len(client.get("/挂缆单").json())
    闸证数 = len(client.get("/扇闸册", params={"父桥号": 父桥号}).json())

    # 满支瞬间两路挂支，双双失败闭。
    for i in (上限, 上限 + 1):
        回 = client.post(
            "/挂缆入桥", json={"桥号": 父桥号, "口名": 口们[i]}
        )
        assert 回.status_code == 400
        包 = 回.json()["detail"]
        assert isinstance(包, dict)
        assert 包["错码"] == "桥扇出"

    # 拒行样张按父桥号过滤，点名两条，且错码固定。
    账 = client.get("/拆缆账", params={"父桥号": 父桥号}).json()
    assert len(账) == 拒前账 + 2
    assert all(r["错码"] == "桥扇出" and r["父桥号"] == 父桥号 for r in 账)

    # 不挂缆、不发证、不抬支数。
    assert len(client.get("/挂缆单").json()) == 挂缆数
    assert len(client.get("/扇闸册", params={"父桥号": 父桥号}).json()) == 闸证数
    父 = next(r for r in client.get("/桥盘台").json() if r["桥号"] == 父桥号)
    assert 父["支数"] == 上限

    核 = client.get("/桥纽核").json()
    扇 = next(r for r in 核["扇出"] if r["父桥号"] == 父桥号)
    assert 扇["支数"] == 上限
    assert 扇["闸证有无"] == "有"
    assert 核["核对位"] == "通过"


def test_外桥证贴本父切开(client):
    父桥号, 口们 = 起步(client)
    另一桥 = client.post("/演示建桥", json={"域号": "域甲"}).json()["桥号"]
    client.post("/立父桥", json={"桥号": 另一桥})
    票 = client.post(
        "/挂缆入桥", json={"桥号": 另一桥, "口名": 口们[0]}
    ).json()["闸证号"]
    本父支数 = next(
        r for r in client.get("/桥盘台").json() if r["桥号"] == 父桥号
    )["支数"]

    回 = client.post("/外桥证抬支", json={"父桥号": 父桥号, "证号": 票})
    assert 回.status_code == 400
    assert 回.json()["detail"]["错码"] == "桥扇出"

    # 失败闭：支数不抬，拆缆账旁听点名，按父桥号过滤得到该拒行。
    父 = next(r for r in client.get("/桥盘台").json() if r["桥号"] == 父桥号)
    assert 父["支数"] == 本父支数
    账 = client.get("/拆缆账", params={"父桥号": 父桥号}).json()
    assert any(r["错码"] == "桥扇出" and 票 in r["仍忙因"] for r in 账)


def test_单人连点顺序挂支不算双线程对撞(client):
    父桥号, 口们 = 起步(client)
    # 同一连接上连点四支：顺序事务，前三支逐支绿，第四支才红。
    果 = [
        client.post("/挂缆入桥", json={"桥号": 父桥号, "口名": 口们[i]}).status_code
        for i in range(4)
    ]
    assert 果 == [200, 200, 200, 400]
    父 = next(r for r in client.get("/桥盘台").json() if r["桥号"] == 父桥号)
    assert 父["支数"] == 3
    # 满支前不产生桥扇出拒行；仅第四支闭一条。
    账 = client.get("/拆缆账", params={"父桥号": 父桥号}).json()
    assert len(账) == 1 and 账[0]["错码"] == "桥扇出"
