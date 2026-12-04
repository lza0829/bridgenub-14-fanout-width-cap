from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.db import 连接
from app.modules import 桥纽栈
from app.modules.扇出宽度闸 import 扇出异常

api = APIRouter()


def 行(r):
    return dict(r) if r is not None else None


def 错包(e):
    """满支回包固定错码桥扇出；详情带结构化错码供前端分键。"""
    if isinstance(e, 扇出异常):
        return HTTPException(400, {"错码": e.错码, "detail": str(e)})
    return HTTPException(400, str(e))


@api.get("/健康")
def 健康():
    return {"ok": True, "服务": "桥纽"}


@api.get("/总览")
def 总览():
    c = 连接()
    try:
        return 桥纽栈.总览(c)
    finally:
        c.close()


@api.get("/空桩")
def 空桩列表():
    c = 连接()
    rows = [行(r) for r in c.execute("SELECT * FROM 空桩 ORDER BY 名").fetchall()]
    c.close()
    return rows


@api.get("/网域袋")
def 列域():
    c = 连接()
    rows = [行(r) for r in c.execute("SELECT * FROM 网域袋 ORDER BY 入册时, 域号").fetchall()]
    c.close()
    return rows


@api.get("/对端口")
def 列对():
    c = 连接()
    rows = [行(r) for r in c.execute("SELECT * FROM 对端口 ORDER BY 成对时 DESC").fetchall()]
    c.close()
    return rows


@api.get("/桥盘台")
def 列桥():
    c = 连接()
    rows = [行(r) for r in c.execute("SELECT * FROM 桥盘台 ORDER BY 建时 DESC").fetchall()]
    c.close()
    return rows


@api.get("/挂缆单")
def 列缆():
    c = 连接()
    rows = [行(r) for r in c.execute("SELECT * FROM 挂缆单 ORDER BY 挂时 DESC").fetchall()]
    c.close()
    return rows


@api.get("/通断试")
def 列试():
    c = 连接()
    rows = [行(r) for r in c.execute("SELECT * FROM 通断试 ORDER BY 记时 DESC").fetchall()]
    c.close()
    return rows


@api.get("/拆缆账")
def 列拆(父桥号: str = ""):
    c = 连接()
    if 父桥号:
        rows = [
            行(r)
            for r in c.execute(
                "SELECT * FROM 拆缆账 WHERE 父桥号=? ORDER BY 记时 DESC",
                (父桥号,),
            ).fetchall()
        ]
    else:
        rows = [行(r) for r in c.execute("SELECT * FROM 拆缆账 ORDER BY 记时 DESC").fetchall()]
    c.close()
    return rows


@api.get("/料头")
def 列料头():
    c = 连接()
    rows = [行(r) for r in c.execute("SELECT * FROM 料头 ORDER BY 料键").fetchall()]
    c.close()
    return rows


@api.get("/扇闸册")
def 列闸证(父桥号: str = ""):
    c = 连接()
    if 父桥号:
        rows = [
            行(r)
            for r in c.execute(
                "SELECT * FROM 扇闸册 WHERE 父桥号=? ORDER BY 记时 DESC",
                (父桥号,),
            ).fetchall()
        ]
    else:
        rows = [行(r) for r in c.execute("SELECT * FROM 扇闸册 ORDER BY 记时 DESC").fetchall()]
    c.close()
    return rows


@api.get("/桥纽核")
def 核():
    c = 连接()
    try:
        return 桥纽栈.桥纽核(c)
    finally:
        c.close()


@api.post("/演示清台")
def 清台():
    c = 连接()
    try:
        return 桥纽栈.演示清台(c)
    finally:
        c.close()


@api.post("/演示成对")
def 成对():
    c = 连接()
    try:
        return 桥纽栈.演示成对(c)
    except 桥纽栈.桥纽异常 as e:
        raise 错包(e) from e
    finally:
        c.close()


class 建桥体(BaseModel):
    域号: str = "域甲"


@api.post("/演示建桥")
def 建桥(body: 建桥体):
    c = 连接()
    try:
        return 桥纽栈.演示建桥(c, body.域号)
    except 桥纽栈.桥纽异常 as e:
        raise 错包(e) from e
    finally:
        c.close()


class 父桥体(BaseModel):
    桥号: str = ""


@api.post("/立父桥")
def 立父桥(body: 父桥体):
    from app.modules.扇出宽度闸 import 立父桥 as _立

    c = 连接()
    try:
        return _立(c, body.桥号)
    except 桥纽栈.桥纽异常 as e:
        raise 错包(e) from e
    finally:
        c.close()


class 挂缆体(BaseModel):
    桥号: str = ""
    口名: str = ""


@api.post("/挂缆入桥")
def 挂缆(body: 挂缆体):
    c = 连接()
    try:
        return 桥纽栈.挂缆入桥(c, body.桥号, body.口名)
    except 桥纽栈.桥纽异常 as e:
        raise 错包(e) from e
    finally:
        c.close()


class 父桥号体(BaseModel):
    父桥号: str = ""


@api.post("/演闸证半写")
def 演半写(body: 父桥号体):
    from app.modules.扇出宽度闸 import 演闸证半写 as _演

    c = 连接()
    try:
        return _演(c, body.父桥号)
    except 桥纽栈.桥纽异常 as e:
        raise 错包(e) from e
    finally:
        c.close()


class 清残体(BaseModel):
    证号: str


@api.post("/清闸证残")
def 清残(body: 清残体):
    from app.modules.扇出宽度闸 import 清残 as _清

    c = 连接()
    try:
        return _清(c, body.证号)
    except 桥纽栈.桥纽异常 as e:
        raise 错包(e) from e
    finally:
        c.close()


class 外桥证体(BaseModel):
    父桥号: str
    证号: str


@api.post("/外桥证抬支")
def 外桥证(body: 外桥证体):
    from app.modules.扇出宽度闸 import 外桥证抬支 as _抬

    c = 连接()
    try:
        return _抬(c, body.父桥号, body.证号)
    except 桥纽栈.桥纽异常 as e:
        raise 错包(e) from e
    finally:
        c.close()


class 忙体(BaseModel):
    缆号: str = ""


@api.post("/占忙点")
def 占忙(body: 忙体):
    c = 连接()
    try:
        return 桥纽栈.占忙点(c, body.缆号)
    except 桥纽栈.桥纽异常 as e:
        raise HTTPException(400, str(e)) from e
    finally:
        c.close()


class 拆体(BaseModel):
    缆号: str


@api.post("/强拆挂缆")
def 强拆(body: 拆体):
    c = 连接()
    try:
        return 桥纽栈.强拆挂缆(c, body.缆号)
    except 桥纽栈.桥纽异常 as e:
        raise HTTPException(400, str(e)) from e
    finally:
        c.close()


class 试体(BaseModel):
    源口: str = ""
    目标口: str = ""


@api.post("/通断一试")
def 一试(body: 试体):
    c = 连接()
    try:
        return 桥纽栈.通断一试(c, body.源口, body.目标口)
    except 桥纽栈.桥纽异常 as e:
        raise HTTPException(400, str(e)) from e
    finally:
        c.close()
