"""Publisher. Chỉ biết exchange, không biết có những ai nhận.

  python dang_ky.py gui SV01 INT3105:3 INT2204:4   đăng ký một hoặc nhiều môn
  python dang_ky.py gui-lai                        gửi lại thông báo gần nhất
  python dang_ky.py gui-lai <mã thông báo>         gửi lại một thông báo cũ
"""
import argparse
import json
import uuid

import pika

from chung import DATA, EXCHANGE, ket_noi

NHAT_KY = DATA / "da_gui.jsonl"


def mon(chuoi):
    ma, _, tin_chi = chuoi.partition(":")
    if not ma or not tin_chi.isdigit() or int(tin_chi) == 0:
        raise argparse.ArgumentTypeError(f"'{chuoi}' phải có dạng MÃ_MÔN:SỐ_TÍN_CHỈ")
    return ma, int(tin_chi)


def gui(ch, tb, nhan):
    try:
        ch.basic_publish(
            exchange=EXCHANGE, routing_key="", body=json.dumps(tb).encode(),
            properties=pika.BasicProperties(
                content_type="application/json", message_id=tb["ma_thong_bao"],
                delivery_mode=pika.DeliveryMode.Persistent),  # ghi xuống đĩa
            mandatory=True)
    except pika.exceptions.UnroutableError:
        print("[Đăng ký] CẢNH BÁO: chưa có queue nào gắn vào exchange, thông báo bị mất")
        return
    print(f"[Đăng ký] {nhan}: {tb['ma_sv']} - {tb['ma_mon']} "
          f"({tb['so_tin_chi']} tín chỉ), mã {tb['ma_thong_bao']}")


p = argparse.ArgumentParser(description=__doc__,
                            formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(dest="lenh", required=True)
g = sub.add_parser("gui")
g.add_argument("ma_sv")
g.add_argument("mon", nargs="+", type=mon)
l = sub.add_parser("gui-lai")
l.add_argument("ma_thong_bao", nargs="?")
args = p.parse_args()

if args.lenh == "gui":
    ds = [{"ma_thong_bao": uuid.uuid4().hex[:8], "ma_sv": args.ma_sv,
           "ma_mon": ma, "so_tin_chi": tc} for ma, tc in args.mon]
    DATA.mkdir(exist_ok=True)
    with NHAT_KY.open("a", encoding="utf-8") as f:
        f.writelines(json.dumps(tb) + "\n" for tb in ds)
    nhan = "Đã gửi"
else:
    cu = [json.loads(d) for d in NHAT_KY.read_text("utf-8").splitlines()] if NHAT_KY.exists() else []
    if args.ma_thong_bao:
        cu = [tb for tb in cu if tb["ma_thong_bao"] == args.ma_thong_bao]
    if not cu:
        p.error("không tìm thấy thông báo cũ để gửi lại")
    ds = cu[-1:]
    nhan = "Đã GỬI LẠI"

conn, ch = ket_noi()
ch.confirm_delivery()  # chờ broker xác nhận đã nhận
for tb in ds:
    gui(ch, tb, nhan)
conn.close()
