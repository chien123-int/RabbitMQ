"""Subscriber Thống kê sĩ số (câu 4): thêm mới mà không sửa dang_ky.py."""
from chung import mo_db, nhan_thong_bao, tham_so

db = mo_db("thong_ke", """
    CREATE TABLE IF NOT EXISTS si_so (ma_mon TEXT, ma_sv TEXT, PRIMARY KEY (ma_mon, ma_sv));
""")


def xu_ly(tb):
    with db:
        db.execute("INSERT OR IGNORE INTO si_so VALUES (?, ?)", (tb["ma_mon"], tb["ma_sv"]))
    n = db.execute("SELECT COUNT(*) FROM si_so WHERE ma_mon = ?", (tb["ma_mon"],)).fetchone()[0]
    print(f"[Thống kê] Môn {tb['ma_mon']}: {n} sinh viên")


nhan_thong_bao("Thống kê", tham_so("q.thong_ke").parse_args(), xu_ly)
