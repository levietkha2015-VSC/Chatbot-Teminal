import time
import sys
import re
import socket
from ddgs import DDGS
import translators as ts

# Nơi lưu trữ lịch sử cuộc trò chuyện
lich_su_chat = []

def in_tung_chu(van_ban, toc_do=0.015):
    """Hàm hiệu ứng máy đánh chữ"""
    for ky_tu in van_ban:
        sys.stdout.write(ky_tu)
        sys.stdout.flush()
        time.sleep(toc_do)
    print()

def kiem_tra_internet():
    """Kiểm tra kết nối mạng trước khi thực hiện các tác vụ online"""
    try:
        # Thử kết nối đến DNS của Google (8.8.8.8) trong 2 giây
        socket.create_connection(("8.8.8.8", 53), timeout=2)
        return True
    except OSError:
        return False

def dich_sang_tieng_viet(van_ban):
    """Dịch tự động sang tiếng Việt"""
    try:
        return ts.translate_text(van_ban, from_language='auto', to_language='vi', translator='google')
    except:
        return van_ban

def tra_cuu_internet(tu_khoa):
    """Hàm tra mạng có bảo vệ Offline"""
    if not kiem_tra_internet():
        return "⚠️ Thất bại: Máy tính của bạn đang KHÔNG có mạng. Vui lòng kiểm tra lại kết nối!"

    try:
        with DDGS() as ddgs:
            results = ddgs.text(tu_khoa, max_results=2, region="wt-wt")
            
            if results:
                phan_hoi = "🌐 KẾT QUẢ TRA CỨU:\n"
                for idx, result in enumerate(results, 1):
                    title_vi = dich_sang_tieng_viet(result.get('title', ''))
                    body_vi = dich_sang_tieng_viet(result.get('body', ''))
                    phan_hoi += f"\n📌 [Nguồn {idx}]: {title_vi}\n👉 {body_vi}\n"
                return phan_hoi
            else:
                return "Tôi đã tìm nhưng không thấy kết quả phù hợp trên Internet."
    except Exception as e:
        return f"Hệ thống tra cứu gặp lỗi: {e}"

def hien_thi_lich_su():
    print("\n" + "="*20 + " LỊCH SỬ " + "="*20)
    for STT, tin_nhan in enumerate(lich_su_chat, 1):
        print(f"[{STT}] {tin_nhan['nguoi_gui']}: {tin_nhan['noi_dung']}")
    print("=" * 50 + "\n")

def xu_ly_bot(cau_hoi):
    cau_hoi_clean = cau_hoi.lower().strip()
    
    # 1. Giải toán
    phep_tinh = re.findall(r'[0-9]+[\s]*[\+\-\*\/][\s]*[0-9]+', cau_hoi_clean)
    if phep_tinh:
        return f"Kết quả: {eval(phep_tinh[0])}"

    # 2. Trò chuyện cơ bản (Đã dọn dẹp tên gọi)
    if "xin chào" in cau_hoi_clean or "hello" in cau_hoi_clean:
        return "Chào bạn! Chatbot Terminal đã sẵn sàng trợ giúp."
    elif "mấy giờ" in cau_hoi_clean:
        return f"Bây giờ là: {time.strftime('%H:%M:%S', time.localtime())}."
    elif "tên" in cau_hoi_clean or "ai đó" in cau_hoi_clean:
        return "Tôi là Chatbot Terminal."
    elif "khỏe không" in cau_hoi_clean:
        return "Tôi hoạt động ổn định, bộ nhớ mượt mà!"

    # 3. Tra mạng
    sys.stdout.write("(Đang kiểm tra kết nối & tra cứu...)\nBot AI: ")
    sys.stdout.flush()
    return tra_cuu_internet(cau_hoi)

# Giao diện chào mừng chính thức
print("=" * 50)
in_tung_chu("=== CHATBOT TERMINAL ===")
in_tung_chu("💡 Mẹo: Gõ 'lịch sử' để xem lại chat. Gõ 'exit' để thoát.")
print("=" * 50)

while True:
    user_input = input("\nBạn: ").strip()
    if not user_input: continue
    if user_input.lower() == "exit": 
        in_tung_chu("Bot AI: Tạm biệt!")
        break
    if user_input.lower() in ["lịch sử", "ls"]:
        hien_thi_lich_su()
        continue
        
    lich_su_chat.append({"nguoi_gui": "Bạn", "noi_dung": user_input})
    chuoi_tra_loi = xu_ly_bot(user_input)
    in_tung_chu(chuoi_tra_loi)
    lich_su_chat.append({"nguoi_gui": "Bot AI", "noi_dung": chuoi_tra_loi})