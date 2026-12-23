"""Xóa queue và dữ liệu của bài này để bắt đầu lại. Tắt các subscriber trước khi chạy."""
from chung import DATA, EXCHANGE, ket_noi

conn, ch = ket_noi()
for q in ("q.email", "q.hoc_phi", "q.thoi_khoa_bieu", "q.thong_ke", "q.chung"):
    ch.queue_delete(q)
ch.exchange_delete(EXCHANGE)
conn.close()
for f in [*DATA.glob("*.db"), DATA / "da_gui.jsonl"]:
    f.unlink(missing_ok=True)
print("Đã xóa queue, exchange và dữ liệu cũ.")
