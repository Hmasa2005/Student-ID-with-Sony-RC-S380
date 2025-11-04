import nfc
from typing import cast
import jaconv

def on_connect(tag):
    try:
        sys_code = 0xFE00
        service_code = 0x1A8B
        idm, pmm = tag.polling(system_code=sys_code)
        tag.idm, tag.pmm, tag.sys = idm, pmm, sys_code
        sc = nfc.tag.tt3.ServiceCode(service_code >> 6, service_code & 0x3F)

        # student_num
        bc = nfc.tag.tt3.BlockCode(0, service=0)
        student_num = cast(bytearray, tag.read_without_encryption([sc], [bc]))
        student_num = student_num.decode("shift_jis").strip()
        student_num = student_num[2:-2]
        print("student number : " + str(student_num))

        # name
        bc = nfc.tag.tt3.BlockCode(1, service=0)
        name = cast(bytearray, tag.read_without_encryption([sc], [bc]))
        name = name.decode("shift_jis").strip()
        name = jaconv.h2z(name, kana=True)
        print("name : " + str(name))

        # 結果をグローバル変数に保存
        global last_student_num, last_name
        last_student_num = student_num
        last_name = name

        return student_num, name  # これは `clf.connect()` の内部で使われるだけなので `read_card()` には戻らない

    except nfc.tag.tt3.Type3TagCommandError:
        print("エラー: NFCタグの読み取りに失敗しました")
        return None, None  # 失敗時は None を返す
    except Exception as e:
        print(f"予期しないエラー: {e}")
        return None, None

def read_card():
    global last_student_num, last_name
    last_student_num, last_name = None, None  # 変数を初期化

    try:
        with nfc.ContactlessFrontend("usb") as clf:
            clf.connect(rdwr={"on-connect": on_connect})  # ここで `on_connect` が実行される
    except Exception as e:
        print(f"NFCリーダーの接続エラー: {e}")

    # `on_connect()` のグローバル変数を使って値を取得
    return last_student_num, last_name
