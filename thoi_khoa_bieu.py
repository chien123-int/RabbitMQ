"""Subscriber Thời khóa biểu: thêm môn, in danh sách môn của sinh viên."""
from chung import mo_db, nhan_thong_bao, tham_so

db = mo_db("thoi_khoa_bieu", """
    CREATE TABLE IF NOT EXISTS tkb (ma_sv TEXT, ma_mon TEXT, PRIMARY KEY (ma_sv, ma_mon));
""")


def xu_ly(tb):
    # Khóa chính (SV, môn) nên thêm lại cùng một môn không tạo dòng thứ hai
    with db:
        db.execute("INSERT OR IGNORE INTO tkb VALUES (?, ?)", (tb["ma_sv"], tb["ma_mon"]))
    ds = [r[0] for r in db.execute("SELECT ma_mon FROM tkb WHERE ma_sv = ? ORDER BY rowid",
                                   (tb["ma_sv"],))]
    print(f"[Thời khóa biểu] {tb['ma_sv']}: {', '.join(ds)}")


nhan_thong_bao("Thời khóa biểu", tham_so("q.thoi_khoa_bieu").parse_args(), xu_ly)
