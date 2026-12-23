"""Subscriber Email. (Không đặt tên email.py vì trùng thư viện chuẩn của Python.)"""
from chung import nhan_thong_bao, tham_so


def xu_ly(tb):
    print(f"[Email] Đã gửi email cho SV {tb['ma_sv']}: đăng ký môn {tb['ma_mon']} thành công")


nhan_thong_bao("Email", tham_so("q.email").parse_args(), xu_ly)
