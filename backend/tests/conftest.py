import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("数据目录", str(Path(__file__).resolve().parent / "_testdata"))

from app.main import app  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("数据目录", str(tmp_path))
    from app import seed
    import app.db as dbmod

    dbmod.数据目录 = Path(tmp_path)
    dbmod.库路径 = Path(tmp_path) / "桥纽.db"
    seed.初始化库()
    return TestClient(app)


def 起步(client):
    """清台 → 成对 → 建桥 → 立父桥，回 (父桥号, 端口列表)。"""
    client.post("/演示清台")
    口们 = []
    for _ in range(5):
        对 = client.post("/演示成对").json()
        口们.append(对["甲端"])
    父桥号 = client.post("/演示建桥", json={"域号": "域甲"}).json()["桥号"]
    client.post("/立父桥", json={"桥号": 父桥号})
    return 父桥号, 口们
