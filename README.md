# Word Defense (Pygame + SQLite)

Bài tập lớn môn học xây dựng trò chơi **Word Defense — Vừa chơi vừa học từ vựng tiếng Anh** bằng **Pygame** kết hợp cơ sở dữ liệu quan hệ **SQLite**. Giao diện được thiết kế tươi sáng, thân thiện (bầu trời xanh, cầu vồng, mây trôi, đồi cỏ hoa và chữ cái bay) giúp người chơi luyện gõ và ghi nhớ từ vựng qua cơ chế thủ thành (Tower Defense).

## 1. Cài đặt & Chạy game

'''bash
pip install pygame
python main.py
'''

*(Không cần cài thêm thư viện CSDL vì 'sqlite3' có sẵn trong Python; file 'word_defense.db' sẽ tự động được tạo và nạp sẵn 300 từ vựng thuộc 3 chủ đề Animals, Food, School ở lần chạy đầu tiên).*

## 2. Cấu trúc dự án

- 'main.py': Vòng lặp game, state machine ('MENU', 'TOPIC', 'TUTORIAL', 'PLAY', 'PAUSE', 'GAMEOVER', 'REVIEW', 'LEADERBOARD'), xử lý combo, gợi ý, kỹ năng và âm thanh.
- 'database.py': Quản lý CSDL SQLite với 5 bảng quan hệ ('topics', 'words', 'word_synonyms', 'game_sessions', 'wrong_words'), lưu bảng xếp hạng ('HIGH SCORE', 'WAVE', 'COMBO', 'THỜI GIAN') và tự động xóa từ sai khi trả lời đúng ở chế độ Ôn từ sai.
- 'game_entities.py': Các lớp đồ họa và hiệu ứng ('BackgroundGrid', 'CyberCore' — nhân vật học sinh đeo ba lô cầm sách, 'Enemy' — quái vật/icon từ vựng kèm ô chữ cái, 'LaserBeam', 'Particle', 'Shockwave', 'FloatText', 'NeonButton').
- 'audio.py': Lớp 'SoundManager' quản lý nhạc nền ('bgm_menu.wav', 'bgm.wav'), tạm dừng/tiếp tục nhạc khi Pause, hiệu ứng âm thanh và tắt/bật tiếng.
- 'icons/' *(tùy chọn)*: Thư mục chứa ảnh icon khớp tên từ vựng tiếng Việt ('.png', '.jpg', '.webp').
- 'assets/' *(tùy chọn)*: Thư mục chứa ảnh sprite dự phòng theo độ khó.

## 3. Các màn hình & Tính năng chính

- **Màn hình Menu:** Hiển thị chủ đề đang chọn, độ khó, điểm cao (High Score) và 4 nút chính: *Bắt đầu chơi*, *Chọn chủ đề & độ khó*, *Hướng dẫn chơi*, *Bảng xếp hạng (SQL)*.
- **Chọn Chủ đề & Độ khó:**
  - **5 chế độ chủ đề:** Animals (100), Food (100), School (100), Random (300 từ), và **Ôn từ sai (SQL)** (tự đếm số từ đang sai trong CSDL).
  - **3 mức độ thử thách:** Easy (chậm hơn, tặng sẵn 1 Freeze), Normal (cân bằng), Hard (nhanh hơn, đông quái hơn, khóa gợi ý).
- **Lối chơi (Gameplay):**
  - Nhân vật học sinh bảo vệ căn cứ bên trái với thanh máu HP '100/100'.
  - Quái vật mang icon minh họa, bong bóng nghĩa tiếng Việt phía trên và dãy ô chữ cái tiếng Anh phía dưới (tự động ẩn một phần để người chơi điền).
  - Khi gõ đúng và nhấn **Enter**, tia laser sẽ bắn hạ mục tiêu kèm hiệu ứng nổ vòng tròn (Shockwave) và điểm bay ('+10', '+15'...).
  - Khi gõ sai, game báo lỗi và gợi ý chữ cái đầu + tổng số chữ (ở chế độ Normal), reset combo và lưu từ sai vào SQLite.
  - Khi để quái chạm căn cứ, màn hình nháy đỏ, trừ máu, hiện thông báo đáp án (ví dụ: '-14 HP! Đáp án: gorilla') và lưu từ đó vào danh sách ôn tập.
- **Hệ thống Combo & Kỹ năng:**
  - **Combo 5+:** nhân điểm 'x1.5' & tặng '+1 FREEZE'.
  - **Combo 10+:** nhân điểm 'x2.0' & tặng '+1 EMP' + Khiên (Shield).
  - **Combo 15+:** nhân điểm 'x2.5'.
- **Hỗ trợ từ đồng nghĩa:** Nhiều từ chấp nhận nhiều đáp án đúng (ví dụ: lợn → 'pig' / 'pork' / 'hog').
- **Chế độ Ôn từ sai (Review):** Mọi từ gõ sai hoặc bỏ lỡ đều được lưu vào SQLite. Khi chơi lại ở chủ đề Ôn từ sai, gõ đúng từ nào thì từ đó sẽ tự động được xóa khỏi danh sách cần ôn.
- **Bảng xếp hạng (SQLite):** Lưu và hiển thị top 7 lượt chơi cao điểm nhất gồm: Hạng, Chủ đề, Độ khó, Điểm, Wave, Combo, Thời gian.

## 4. Phím tắt khi chơi

- 'Enter': Gửi đáp án cho mục tiêu đang khóa (viền vàng).
- 'TAB' hoặc **Click chuột**: Đổi mục tiêu sang quái khác.
- '1': Kích hoạt **FREEZE** (đóng băng quái 5 giây — nhận ở Combo 5).
- '2': Kích hoạt **EMP** (quét sạch quái trên màn hình — nhận ở Combo 10, kèm Khiên Shield).
- 'F1' hoặc bấm nút **GỢI Ý (F1)**: Mở thêm 1 chữ cái chưa hiện. Điểm thưởng của từ đó sẽ giảm dần theo số chữ đã mở; hiện hết chữ thì còn 0 điểm (khóa ở chế độ Hard).
- 'F2': Tắt / bật âm thanh nhanh.
- 'ESC' hoặc bấm nút **PAUSE**: Tạm dừng / tiếp tục game (tự động tạm dừng nhạc nền).