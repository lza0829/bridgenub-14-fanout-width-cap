"""扇出宽度闸：父桥子挂上限写料头（默认 3）。

权威钉在父桥行（桥盘台.支数），扇闸册只发快照证、不另立计数册：
行内与册并行各涨即错。每成功挂一支子缆，发一张「扇闸」前缀闸证，
证上带父桥号、挂后支数、证号；满支再挂失败闭，固定错码桥扇出。
"""
from __future__ import annotations

from app.modules.桥纽栈 import 桥纽异常, 新号, 现在

错码 = "桥扇出"
闸证前缀 = "扇闸"
料键 = "扇出上限"
默认上限 = 3


class 扇出异常(桥纽异常):
    def __init__(self, msg: str):
        super().__init__(msg)
        self.错码 = 错码


def 取上限(c) -> int:
    r = c.execute("SELECT 料值 FROM 料头 WHERE 料键=?", (料键,)).fetchone()
    return int(r[0]) if r else 默认上限


def 读父桥(c, 父桥号: str):
    桥 = c.execute("SELECT * FROM 桥盘台 WHERE 桥号=?", (父桥号,)).fetchone()
    if not 桥:
        raise 桥纽异常("父桥不存在")
    if 桥["桥级"] != "父":
        raise 桥纽异常(f"桥{父桥号}非父桥，不挂支")
    return 桥


def 读支数(c, 父桥号: str) -> int:
    return 读父桥(c, 父桥号)["支数"]


def _落拒账(c, 父桥号: str, 因: str, 缆号: str = "") -> None:
    c.execute(
        "INSERT INTO 拆缆账(账号,缆号,父桥号,仍忙因,错码,记时) VALUES(?,?,?,?,?,?)",
        (新号("拆"), 缆号, 父桥号, 因, 错码, 现在()),
    )


def 满支闭(c, 父桥号: str, 因: str) -> None:
    """失败闭：拒行落拆缆账（按父桥号可过滤），不挂缆不发证不抬支数。"""
    _落拒账(c, 父桥号, 因)
    c.commit()
    raise 扇出异常(因)


def 立父桥(c, 桥号: str = "") -> dict:
    if not 桥号:
        桥 = c.execute(
            "SELECT * FROM 桥盘台 WHERE 态='开' ORDER BY 建时 DESC LIMIT 1"
        ).fetchone()
    else:
        桥 = c.execute("SELECT * FROM 桥盘台 WHERE 桥号=?", (桥号,)).fetchone()
    if not 桥:
        raise 桥纽异常("无可用桥盘")
    c.execute("BEGIN IMMEDIATE")
    try:
        c.execute("UPDATE 桥盘台 SET 桥级='父' WHERE 桥号=?", (桥["桥号"],))
        c.commit()
    except BaseException:
        c.rollback()
        raise
    return {"桥号": 桥["桥号"], "桥级": "父", "支数": 读支数(c, 桥["桥号"])}


def 挂支(c, 桥, 口名: str, 域号: str, ts: str):
    """调用方须已 BEGIN IMMEDIATE。

    满支 → 落拒账后抛扇出异常；未满 → 挂缆、发扇闸证、父桥行支数加一，
    三者同一事务同涨同落，返回 (缆号, 证号, 挂后支数)。
    """
    父桥号 = 桥["桥号"]
    上限 = 取上限(c)
    支数 = 读支数(c, 父桥号)
    if 支数 >= 上限:
        满支闭(c, 父桥号, f"父桥{父桥号}扇出已满{上限}支，再挂闭")
    缆号 = 新号("缆")
    c.execute(
        "INSERT INTO 挂缆单(缆号,口名,桥号,域号,态,挂时,闸证号) "
        "VALUES(?,?,?,?,?,?,?)",
        (缆号, 口名, 父桥号, 域号, "挂", ts, ""),
    )
    新支数 = 支数 + 1
    证号 = 新号(闸证前缀)
    # 先写证、后抬父桥行支数：中途崩即闸证半写，残证不抬支数。
    c.execute(
        "INSERT INTO 扇闸册(证号,父桥号,缆号,支数,态,记时) VALUES(?,?,?,?,?,?)",
        (证号, 父桥号, 缆号, 新支数, "有效", ts),
    )
    c.execute("UPDATE 桥盘台 SET 支数=? WHERE 桥号=?", (新支数, 父桥号))
    c.execute("UPDATE 挂缆单 SET 闸证号=? WHERE 缆号=?", (证号, 缆号))
    return 缆号, 证号, 新支数


def 演闸证半写(c, 父桥号: str = "") -> dict:
    """模拟发证后、抬支数前崩会话：只落残票，父桥行支数停在挂前水位。"""
    if not 父桥号:
        桥 = c.execute(
            "SELECT * FROM 桥盘台 WHERE 桥级='父' ORDER BY 建时 DESC LIMIT 1"
        ).fetchone()
        if not 桥:
            raise 桥纽异常("无父桥可演半写")
        父桥号 = 桥["桥号"]
    桥 = 读父桥(c, 父桥号)
    证号 = 新号(闸证前缀)
    支数 = 桥["支数"]
    c.execute(
        "INSERT INTO 扇闸册(证号,父桥号,缆号,支数,态,记时) VALUES(?,?,?,?,?,?)",
        (证号, 父桥号, "", 支数, "残", 现在()),
    )
    c.commit()
    return {"证号": 证号, "父桥号": 父桥号, "支数": 支数, "态": "残"}


def 清残(c, 证号: str) -> dict:
    """残票单独可点：清残不碰父桥行支数。"""
    票 = c.execute("SELECT * FROM 扇闸册 WHERE 证号=?", (证号,)).fetchone()
    if not 票:
        raise 桥纽异常("闸证不存在")
    if 票["态"] != "残":
        raise 桥纽异常("仅残票可清")
    c.execute("UPDATE 扇闸册 SET 态='已清' WHERE 证号=?", (证号,))
    c.commit()
    return {"ok": True, "证号": 证号, "父桥号": 票["父桥号"], "态": "已清"}


def 外桥证抬支(c, 父桥号: str, 证号: str) -> dict:
    """外桥证贴本父切开：证属他人则失败闭，本父支数不抬，拒行落账点名。"""
    读父桥(c, 父桥号)
    c.execute("BEGIN IMMEDIATE")
    票 = c.execute(
        "SELECT * FROM 扇闸册 WHERE 证号=?", (证号,)
    ).fetchone()
    if not 票 or 票["父桥号"] != 父桥号:
        因 = f"外桥证{证号}贴本父{父桥号}切开，支数不抬"
        _落拒账(c, 父桥号, 因, 票["缆号"] if 票 else "")
        c.commit()
        raise 扇出异常(因)
    c.rollback()
    raise 桥纽异常("证属本父，已入册不重抬")


def 核扇出(c):
    """回 (问题, 扇出明细)。父子树支数与本核同源：都读父桥行支数。"""
    问题: list[str] = []
    明细: list[dict] = []
    上限 = 取上限(c)
    父桥们 = c.execute("SELECT * FROM 桥盘台 WHERE 桥级='父'").fetchall()
    for 桥 in 父桥们:
        父桥号 = 桥["桥号"]
        支数 = 桥["支数"]
        实挂 = c.execute(
            "SELECT COUNT(*) FROM 挂缆单 WHERE 桥号=? AND 态!='卸'",
            (父桥号,),
        ).fetchone()[0]
        有效票 = c.execute(
            "SELECT COUNT(*) FROM 扇闸册 WHERE 父桥号=? AND 态='有效'",
            (父桥号,),
        ).fetchone()[0]
        残票 = [
            r["证号"]
            for r in c.execute(
                "SELECT 证号 FROM 扇闸册 WHERE 父桥号=? AND 态='残'",
                (父桥号,),
            ).fetchall()
        ]
        if 支数 != 实挂:
            问题.append(f"父桥{父桥号}支数{支数}与实挂子缆{实挂}不同源")
        if 支数 != 有效票:
            问题.append(f"父桥{父桥号}支数{支数}与有效闸证{有效票}不符")
        if 残票:
            问题.append(f"父桥{父桥号}有闸证半写残票{','.join(残票)}，禁假支绿")
        if 支数 > 上限:
            问题.append(f"父桥{父桥号}支数{支数}越上限{上限}")
        明细.append(
            {
                "父桥号": 父桥号,
                "支数": 支数,
                "实挂子缆": 实挂,
                "有效票数": 有效票,
                "残票": 残票,
                "闸证有无": "有" if 有效票 else "无",
            }
        )
    在册父桥 = {桥["桥号"] for 桥 in 父桥们}
    for 票 in c.execute("SELECT * FROM 扇闸册").fetchall():
        if 票["父桥号"] not in 在册父桥:
            问题.append(f"闸证{票['证号']}指向缺册父桥{票['父桥号']}")
        if 票["态"] == "有效":
            缆 = c.execute(
                "SELECT 1 FROM 挂缆单 WHERE 缆号=? AND 态!='卸'",
                (票["缆号"],),
            ).fetchone()
            if not 缆:
                问题.append(f"闸证{票['证号']}无在册子缆{票['缆号']}")
    return 问题, 明细
