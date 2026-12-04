"""满支双挂对撞：父桥挂前水位 2，两路线程同争最后一支，只许一路进。

直接打库层（每线程自带连接），BEGIN IMMEDIATE 串行化；
单人连点是顺序事务，不在本脚本的双线程对撞范围。

用法：
  python -I scripts/满支双挂对撞.py [数据目录]
退出码 0 = 对撞收口正确，1 = 出现双进、支数越限等漂移。
"""
from __future__ import annotations

import os
import sys
import tempfile
import threading

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.db import 连接  # noqa: E402
from app.modules import 桥纽栈  # noqa: E402
from app.modules.桥纽栈 import 桥纽异常  # noqa: E402


def 备库(目录: str) -> str:
    from pathlib import Path

    import app.db as dbmod

    dbmod.数据目录 = Path(目录)
    dbmod.库路径 = Path(目录) / "桥纽.db"
    c = 连接()
    桥纽栈.演示清台(c)
    口们 = []
    for _ in range(6):
        对 = 桥纽栈.演示成对(c)
        口们.append(对["甲端"])
    父桥号 = 桥纽栈.演示建桥(c, "域甲")["桥号"]
    from app.modules.扇出宽度闸 import 立父桥

    立父桥(c, 父桥号)
    for i in range(2):  # 挂前水位 2，第 3 支由双线程对撞争位
        桥纽栈.挂缆入桥(c, 父桥号, 口们[i])
    c.close()
    return 父桥号, 口们[2], 口们[3]


def 撞一路(父桥号: str, 口名: str, 结局: list, 序号: int) -> None:
    c = 连接()
    try:
        包 = 桥纽栈.挂缆入桥(c, 父桥号, 口名)
        结局.append((序号, "进", 包.get("支数")))
    except 桥纽异常 as e:
        结局.append((序号, "闭", getattr(e, "错码", ""), str(e)))
    finally:
        c.close()


def main() -> int:
    目录 = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="fanout-撞-")
    父桥号, 口甲, 口乙 = 备库(目录)

    结局: list = []
    线 = [
        threading.Thread(target=撞一路, args=(父桥号, 口甲, 结局, 1)),
        threading.Thread(target=撞一路, args=(父桥号, 口乙, 结局, 2)),
    ]
    for t in 线:
        t.start()
    for t in 线:
        t.join()

    c = 连接()
    支数 = c.execute(
        "SELECT 支数 FROM 桥盘台 WHERE 桥号=?", (父桥号,)
    ).fetchone()[0]
    在册 = c.execute(
        "SELECT COUNT(*) FROM 挂缆单 WHERE 桥号=? AND 态!='卸'", (父桥号,)
    ).fetchone()[0]
    票 = c.execute(
        "SELECT COUNT(*) FROM 扇闸册 WHERE 父桥号=? AND 态='有效'", (父桥号,)
    ).fetchone()[0]
    拒行 = c.execute(
        "SELECT COUNT(*) FROM 拆缆账 WHERE 父桥号=? AND 错码='桥扇出'",
        (父桥号,),
    ).fetchone()[0]
    c.close()

    print("对撞结局：", 结局)
    print(f"父桥行支数={支数} 在册子缆={在册} 有效扇闸证={票} 桥扇出拒行={拒行}")

    进 = [x for x in 结局 if x[1] == "进"]
    闭 = [x for x in 结局 if x[1] == "闭"]
    好 = (
        len(进) == 1
        and len(闭) == 1
        and 闭[0][2] == "桥扇出"
        and 支数 == 3
        and 在册 == 3
        and 票 == 3
        and 拒行 == 1
    )
    print("PASS：双挂只许一支，满支失败闭，支数停在挂前水位" if 好 else "FAIL：对撞收口漂移")
    return 0 if 好 else 1


if __name__ == "__main__":
    raise SystemExit(main())
