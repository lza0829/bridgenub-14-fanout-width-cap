"""未满挂支绿：每挂一支，父桥行支数加一，核证读到同号扇闸证。"""
from tests.conftest import 起步


def test_未满挂支(client):
    父桥号, 口们 = 起步(client)

    def 父行():
        for r in client.get("/桥盘台").json():
            if r["桥号"] == 父桥号:
                return r
        raise AssertionError("父桥不在桥盘台")

    上限 = next(
        int(r["料值"]) for r in client.get("/料头").json() if r["料键"] == "扇出上限"
    )
    assert 上限 == 3

    for i in range(上限):
        回 = client.post(
            "/挂缆入桥", json={"桥号": 父桥号, "口名": 口们[i]}
        )
        assert 回.status_code == 200, 回.text
        包 = 回.json()
        assert 包["ok"] is True
        assert 包["父桥号"] == 父桥号
        assert 包["支数"] == i + 1
        assert 包["闸证号"].startswith("扇闸-")
        assert 父行()["支数"] == i + 1

        册 = client.get("/扇闸册", params={"父桥号": 父桥号}).json()
        证 = next(r for r in 册 if r["证号"] == 包["闸证号"])
        assert 证["父桥号"] == 父桥号
        assert 证["支数"] == i + 1

    核 = client.get("/桥纽核").json()
    assert 核["核对位"] == "通过"
    扇 = next(r for r in 核["扇出"] if r["父桥号"] == 父桥号)
    assert (扇["父桥号"], 扇["支数"], 扇["闸证有无"]) == (父桥号, 3, "有")
    assert 父行()["支数"] == 扇["支数"]
