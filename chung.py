"""Phần dùng chung: kết nối RabbitMQ và vòng lặp nhận thông báo."""
import argparse
import json
import sqlite3
import sys
from pathlib import Path

import pika

EXCHANGE = "dang-ky"
DATA = Path(__file__).parent / "data"

# Để in được tiếng Việt trên terminal Windows
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
sys.stderr.reconfigure(encoding="utf-8")


def ket_noi():
    try:
        conn = pika.BlockingConnection(pika.ConnectionParameters("127.0.0.1"))
    except pika.exceptions.AMQPConnectionError:
        sys.exit("Không kết nối được RabbitMQ ở 127.0.0.1:5672. Đã chạy container chưa?")
    ch = conn.channel()
    # fanout: chép mỗi message vào MỌI queue đang gắn với exchange
    ch.exchange_declare(EXCHANGE, exchange_type="fanout", durable=True)
    return conn, ch


def mo_db(ten, cau_lenh_tao_bang):
    """Mỗi chương trình có một file SQLite riêng, tắt đi bật lại không mất dữ liệu."""
    DATA.mkdir(exist_ok=True)
    db = sqlite3.connect(DATA / f"{ten}.db")
    db.executescript(cau_lenh_tao_bang)
    return db


def tham_so(queue_mac_dinh):
    p = argparse.ArgumentParser()
    p.add_argument("--queue", default=queue_mac_dinh,
                   help="tên queue; cho 3 chương trình cùng một tên để thử câu 2")
    p.add_argument("--tam", action="store_true",
                   help="dùng queue tạm, tắt chương trình là queue bị xóa (câu 3)")
    return p


def nhan_thong_bao(ten, args, xu_ly):
    conn, ch = ket_noi()
    if args.tam:
        queue = ch.queue_declare("", exclusive=True).method.queue
    else:
        queue = ch.queue_declare(args.queue, durable=True).method.queue
    ch.queue_bind(queue, EXCHANGE)
    ch.basic_qos(prefetch_count=1)

    def callback(ch, method, _props, body):
        try:
            tb = json.loads(body)
            tb["ma_thong_bao"], tb["ma_sv"], tb["ma_mon"], int(tb["so_tin_chi"])
        except (ValueError, KeyError, TypeError):
            print(f"[{ten}] Bỏ message hỏng: {body!r}")
            ch.basic_nack(method.delivery_tag, requeue=False)
            return
        xu_ly(tb)
        # Ack thủ công SAU khi xử lý xong: chết giữa chừng thì broker giao lại
        ch.basic_ack(method.delivery_tag)

    ch.basic_consume(queue, callback, auto_ack=False)
    print(f"[{ten}] Đang chờ ở queue '{queue}'. Nhấn Ctrl+C để tắt.")
    try:
        while True:
            conn.process_data_events(time_limit=1)
    except KeyboardInterrupt:
        print(f"[{ten}] Đã tắt.")
        conn.close()
