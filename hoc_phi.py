"""Subscriber Học phí: cộng số tín chỉ x đơn giá, chống cộng trùng theo mã thông báo."""
from chung import mo_db, nhan_thong_bao, tham_so

DON_GIA = 500_000  # đồng / tín chỉ

p = tham_so("q.hoc_phi")
p.add_argument("--khong-chong-trung", action="store_true",
               help="bỏ kiểm tra trùng để thấy lỗi cộng 2 lần (câu 5)")
args = p.parse_args()

db = mo_db("hoc_phi", """
    CREATE TABLE IF NOT EXISTS da_xu_ly (ma_thong_bao TEXT PRIMARY KEY);
    CREATE TABLE IF NOT EXISTS hoc_phi (ma_sv TEXT PRIMARY KEY, tong INTEGER NOT NULL);
""")


def xu_ly(tb):
    tien = int(tb["so_tin_chi"]) * DON_GIA
    # Lưu mã thông báo và cộng tiền trong CÙNG một transaction
    with db:
        moi = db.execute("INSERT OR IGNORE INTO da_xu_ly VALUES (?)",
                         (tb["ma_thong_bao"],)).rowcount == 1
        if moi or args.khong_chong_trung:
            db.execute("INSERT INTO hoc_phi VALUES (?, ?) "
                       "ON CONFLICT(ma_sv) DO UPDATE SET tong = tong + excluded.tong",
                       (tb["ma_sv"], tien))
    tong = db.execute("SELECT tong FROM hoc_phi WHERE ma_sv = ?", (tb["ma_sv"],)).fetchone()[0]
    if moi or args.khong_chong_trung:
        print(f"[Học phí] {tb['ma_sv']} + {tien:,}đ ({tb['ma_mon']}) => tổng {tong:,}đ")
    else:
        print(f"[Học phí] Bỏ qua thông báo trùng {tb['ma_thong_bao']} => tổng vẫn {tong:,}đ")


nhan_thong_bao("Học phí", args, xu_ly)
