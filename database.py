import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "word_defense.db")

SEED_DATA = {
    "Animals": {
        "description": "Từ vựng về các loài động vật phổ biến",
        "words": [
            ("chó", ["dog"], 1),
            ("mèo", ["cat"], 1),
            ("chim", ["bird"], 1),
            ("cá", ["fish"], 1),
            ("bò", ["cow", "ox"], 1),
            ("lợn", ["pig", "pork", "hog"], 1),
            ("vịt", ["duck"], 1),
            ("dê", ["goat"], 1),
            ("ngựa", ["horse"], 1),
            ("cừu", ["sheep"], 1),
            ("sư tử", ["lion"], 2),
            ("hổ", ["tiger"], 2),
            ("thỏ", ["rabbit", "bunny"], 1),
            ("khỉ", ["monkey"], 1),
            ("voi", ["elephant"], 2),
            ("gấu", ["bear"], 1),
            ("cáo", ["fox"], 1),
            ("sói", ["wolf"], 2),
            ("ngựa vằn", ["zebra"], 2),
            ("hươu cao cổ", ["giraffe"], 3),
            ("hươu", ["deer", "stag"], 2),
            ("chuột", ["mouse", "rat"], 1),
            ("rắn", ["snake"], 1),
            ("ếch", ["frog"], 1),
            ("rùa", ["turtle", "tortoise"], 2),
            ("lạc đà", ["camel"], 2),
            ("chuột túi", ["kangaroo"], 3),
            ("gấu trúc", ["panda"], 2),
            ("gấu koala", ["koala"], 2),
            ("chim cánh cụt", ["penguin"], 3),
            ("đại bàng", ["eagle"], 2),
            ("cú", ["owl"], 1),
            ("vẹt", ["parrot"], 2),
            ("cá mập", ["shark"], 2),
            ("cá voi", ["whale"], 2),
            ("cá heo", ["dolphin"], 2),
            ("bạch tuộc", ["octopus"], 3),
            ("cua", ["crab"], 1),
            ("bướm", ["butterfly"], 3),
            ("ong", ["bee"], 1),
            ("gà trống", ["rooster", "cock"], 2),
            ("gà mái", ["hen"], 1),
            ("gà con", ["chick"], 1),
            ("ngỗng", ["goose"], 2),
            ("gà tây", ["turkey"], 2),
            ("chim bồ câu", ["pigeon", "dove"], 2),
            ("quạ", ["crow"], 1),
            ("thiên nga", ["swan"], 2),
            ("chim công", ["peacock"], 2),
            ("chim hồng hạc", ["flamingo"], 3),
            ("đà điểu", ["ostrich"], 2),
            ("dơi", ["bat"], 1),
            ("sóc", ["squirrel"], 2),
            ("nhím", ["hedgehog"], 2),
            ("hải ly", ["beaver"], 2),
            ("rái cá", ["otter"], 2),
            ("gấu trúc đỏ", ["red panda"], 3),
            ("báo", ["leopard"], 2),
            ("báo săn", ["cheetah"], 2),
            ("hà mã", ["hippo", "hippopotamus"], 3),
            ("tê giác", ["rhino", "rhinoceros"], 3),
            ("trâu", ["buffalo"], 2),
            ("lừa", ["donkey"], 2),
            ("lạc đà không bướu", ["llama"], 2),
            ("linh dương", ["antelope"], 3),
            ("chồn", ["weasel", "ferret"], 2),
            ("gấu mèo", ["raccoon"], 2),
            ("cá sấu", ["crocodile", "alligator"], 3),
            ("thằn lằn", ["lizard"], 2),
            ("tắc kè", ["gecko"], 2),
            ("kỳ nhông", ["chameleon"], 3),
            ("cóc", ["toad"], 1),
            ("cá vàng", ["goldfish"], 2),
            ("cá ngừ", ["tuna"], 1),
            ("cá hồi", ["salmon"], 2),
            ("sứa", ["jellyfish"], 3),
            ("sao biển", ["starfish"], 2),
            ("cá ngựa", ["seahorse"], 2),
            ("tôm hùm", ["lobster"], 2),
            ("ốc sên", ["snail"], 1),
            ("sò", ["clam", "shell"], 1),
            ("mực", ["squid"], 1),
            ("hải cẩu", ["seal"], 1),
            ("sư tử biển", ["sea lion"], 2),
            ("kiến", ["ant"], 1),
            ("nhện", ["spider"], 2),
            ("muỗi", ["mosquito"], 2),
            ("ruồi", ["fly"], 1),
            ("chuồn chuồn", ["dragonfly"], 3),
            ("châu chấu", ["grasshopper"], 3),
            ("dế", ["cricket"], 2),
            ("bọ rùa", ["ladybug", "ladybird"], 2),
            ("bọ cánh cứng", ["beetle"], 2),
            ("giun", ["worm"], 1),
            ("sâu", ["caterpillar"], 3),
            ("bò cạp", ["scorpion"], 2),
            ("rết", ["centipede"], 3),
            ("khỉ đột", ["gorilla"], 2),
            ("tinh tinh", ["chimpanzee"], 3),
            ("đười ươi", ["orangutan"], 3),
        ],
    },
    "Food": {
        "description": "Từ vựng về thức ăn, trái cây và đồ uống",
        "words": [
            ("táo", ["apple"], 1),
            ("chuối", ["banana"], 1),
            ("cam", ["orange"], 1),
            ("nho", ["grape", "grapes"], 1),
            ("dưa hấu", ["watermelon"], 3),
            ("cơm", ["rice"], 1),
            ("bánh mì", ["bread"], 1),
            ("trứng", ["egg"], 1),
            ("sữa", ["milk"], 1),
            ("phô mai", ["cheese"], 2),
            ("thịt gà", ["chicken"], 2),
            ("thịt bò", ["beef"], 1),
            ("cá", ["fish"], 1),
            ("súp", ["soup"], 1),
            ("bánh ngọt", ["cake"], 1),
            ("pizza", ["pizza"], 1),
            ("hamburger", ["burger", "hamburger"], 2),
            ("salad", ["salad"], 1),
            ("mì", ["noodle", "noodles"], 2),
            ("bánh sandwich", ["sandwich"], 2),
            ("lê", ["pear"], 1),
            ("đào", ["peach"], 1),
            ("dứa", ["pineapple"], 3),
            ("dâu tây", ["strawberry"], 3),
            ("chanh", ["lemon", "lime"], 1),
            ("xoài", ["mango"], 1),
            ("dừa", ["coconut"], 2),
            ("khoai tây", ["potato"], 2),
            ("cà chua", ["tomato"], 2),
            ("cà rốt", ["carrot"], 2),
            ("hành tây", ["onion"], 2),
            ("bắp cải", ["cabbage"], 2),
            ("ngô", ["corn", "maize"], 1),
            ("đậu", ["bean", "beans"], 1),
            ("xúc xích", ["sausage"], 2),
            ("tôm", ["shrimp", "prawn"], 2),
            ("kem", ["ice cream", "cream"], 2),
            ("bánh quy", ["cookie", "biscuit"], 2),
            ("sô cô la", ["chocolate"], 3),
            ("nước ép", ["juice"], 1),
            ("mận", ["plum"], 1),
            ("anh đào", ["cherry"], 2),
            ("việt quất", ["blueberry"], 3),
            ("mâm xôi", ["raspberry"], 3),
            ("ổi", ["guava"], 1),
            ("đu đủ", ["papaya"], 2),
            ("vải", ["lychee"], 2),
            ("nhãn", ["longan"], 2),
            ("chôm chôm", ["rambutan"], 2),
            ("sầu riêng", ["durian"], 2),
            ("bơ", ["avocado"], 2),
            ("dưa lưới", ["melon", "cantaloupe"], 2),
            ("kiwi", ["kiwi"], 1),
            ("dưa chuột", ["cucumber"], 2),
            ("bí ngô", ["pumpkin"], 2),
            ("bí đao", ["squash"], 2),
            ("súp lơ", ["broccoli"], 2),
            ("rau diếp", ["lettuce"], 2),
            ("rau chân vịt", ["spinach"], 2),
            ("tỏi", ["garlic"], 1),
            ("gừng", ["ginger"], 2),
            ("ớt", ["chili", "pepper"], 1),
            ("nấm", ["mushroom"], 2),
            ("cà tím", ["eggplant"], 2),
            ("khoai lang", ["sweet potato"], 3),
            ("củ cải", ["radish"], 2),
            ("măng tây", ["asparagus"], 3),
            ("cần tây", ["celery"], 2),
            ("thịt lợn", ["pork"], 1),
            ("thịt cừu", ["lamb"], 1),
            ("thịt vịt", ["duck"], 1),
            ("thịt xông khói", ["bacon"], 2),
            ("giăm bông", ["ham"], 1),
            ("bít tết", ["steak"], 2),
            ("cá viên", ["fish ball"], 2),
            ("đậu phụ", ["tofu"], 1),
            ("cháo", ["porridge"], 2),
            ("phở", ["pho"], 1),
            ("bún", ["vermicelli"], 3),
            ("cơm chiên", ["fried rice"], 2),
            ("bánh bao", ["dumpling", "bun"], 2),
            ("bánh kếp", ["pancake"], 2),
            ("bánh quế", ["waffle"], 2),
            ("bánh rán", ["donut", "doughnut"], 2),
            ("kẹo", ["candy", "sweet"], 1),
            ("kẹo mút", ["lollipop"], 2),
            ("bắp rang bơ", ["popcorn"], 2),
            ("khoai tây chiên", ["fries", "french fries"], 2),
            ("sữa chua", ["yogurt"], 2),
            ("bơ sữa", ["butter"], 2),
            ("mật ong", ["honey"], 1),
            ("mứt", ["jam"], 1),
            ("đường", ["sugar"], 1),
            ("muối", ["salt"], 1),
            ("hạt tiêu", ["black pepper"], 2),
            ("nước", ["water"], 1),
            ("trà", ["tea"], 1),
            ("cà phê", ["coffee"], 2),
            ("sinh tố", ["smoothie"], 2),
            ("nước ngọt", ["soda"], 1),
        ],
    },
    "School": {
        "description": "Từ vựng về trường học, dụng cụ và môn học",
        "words": [
            ("trường học", ["school"], 1),
            ("giáo viên", ["teacher"], 2),
            ("học sinh", ["student", "pupil"], 2),
            ("lớp học", ["classroom", "class"], 2),
            ("sách", ["book"], 1),
            ("vở", ["notebook"], 2),
            ("bút chì", ["pencil"], 1),
            ("bút", ["pen"], 1),
            ("cục tẩy", ["eraser", "rubber"], 2),
            ("thước", ["ruler"], 1),
            ("ba lô", ["backpack", "bag"], 2),
            ("bàn học", ["desk"], 1),
            ("ghế", ["chair"], 1),
            ("bảng", ["board"], 1),
            ("bài học", ["lesson"], 2),
            ("bài tập về nhà", ["homework"], 2),
            ("thư viện", ["library"], 2),
            ("máy tính", ["computer", "pc"], 2),
            ("giấy", ["paper"], 1),
            ("bài kiểm tra", ["exam", "test", "quiz"], 1),
            ("bút lông", ["marker"], 2),
            ("máy tính bỏ túi", ["calculator"], 3),
            ("từ điển", ["dictionary"], 3),
            ("máy chiếu", ["projector"], 3),
            ("kéo", ["scissors"], 2),
            ("keo dán", ["glue"], 1),
            ("bìa hồ sơ", ["folder"], 2),
            ("đồng hồ", ["clock", "watch"], 1),
            ("bản đồ", ["map"], 1),
            ("quả địa cầu", ["globe"], 2),
            ("bảng đen", ["blackboard"], 2),
            ("bảng trắng", ["whiteboard"], 2),
            ("bạn cùng lớp", ["classmate"], 2),
            ("hiệu trưởng", ["principal", "headmaster"], 3),
            ("môn học", ["subject"], 2),
            ("toán", ["math", "maths", "mathematics"], 1),
            ("tiếng Anh", ["english"], 2),
            ("khoa học", ["science"], 2),
            ("lịch sử", ["history"], 2),
            ("âm nhạc", ["music"], 1),
            ("kẹp giấy", ["paperclip"], 2),
            ("dập ghim", ["stapler"], 2),
            ("ghim bấm", ["staple"], 2),
            ("gọt bút chì", ["sharpener"], 2),
            ("compa", ["compass"], 2),
            ("ê ke", ["set square"], 2),
            ("thước đo góc", ["protractor"], 3),
            ("bút highlight", ["highlighter"], 3),
            ("bút xóa", ["correction pen"], 3),
            ("phấn", ["chalk"], 1),
            ("khăn lau bảng", ["board eraser"], 2),
            ("ghế đẩu", ["stool"], 1),
            ("tủ khóa", ["locker"], 2),
            ("sân trường", ["schoolyard", "playground"], 2),
            ("căn tin", ["canteen", "cafeteria"], 2),
            ("phòng thí nghiệm", ["lab", "laboratory"], 2),
            ("phòng tin học", ["computer lab"], 3),
            ("phòng tập thể dục", ["gym"], 1),
            ("hội trường", ["hall", "auditorium"], 2),
            ("cổng trường", ["school gate"], 2),
            ("hành lang", ["hallway", "corridor"], 2),
            ("cầu thang", ["stairs"], 1),
            ("đồng phục", ["uniform"], 2),
            ("thẻ học sinh", ["student id"], 2),
            ("hộp bút", ["pencil case"], 2),
            ("cặp sách", ["schoolbag"], 2),
            ("thời khóa biểu", ["timetable", "schedule"], 2),
            ("giáo án", ["lesson plan"], 2),
            ("sổ điểm", ["gradebook"], 2),
            ("bằng tốt nghiệp", ["diploma"], 2),
            ("chứng chỉ", ["certificate"], 3),
            ("học bổng", ["scholarship"], 3),
            ("kỳ thi", ["examination"], 3),
            ("điểm số", ["score", "grade", "mark"], 1),
            ("bài luận", ["essay"], 2),
            ("báo cáo", ["report"], 2),
            ("thuyết trình", ["presentation"], 3),
            ("thí nghiệm", ["experiment"], 3),
            ("dự án", ["project"], 2),
            ("nhóm", ["group", "team"], 1),
            ("vật lý", ["physics"], 2),
            ("hóa học", ["chemistry"], 2),
            ("sinh học", ["biology"], 2),
            ("địa lý", ["geography"], 2),
            ("văn học", ["literature"], 3),
            ("thể dục", ["pe", "physical education"], 2),
            ("mỹ thuật", ["art"], 1),
            ("tin học", ["informatics", "it"], 2),
            ("triết học", ["philosophy"], 3),
            ("tâm lý học", ["psychology"], 3),
            ("máy in", ["printer"], 2),
            ("máy quét", ["scanner"], 2),
            ("bàn phím", ["keyboard"], 2),
            ("chuột máy tính", ["mouse"], 1),
            ("tai nghe", ["headphones"], 2),
            ("loa", ["speaker"], 1),
            ("kính hiển vi", ["microscope"], 3),
            ("ống nghiệm", ["test tube"], 2),
            ("lớp trưởng", ["monitor"], 2),
            ("câu lạc bộ", ["club"], 1),
        ],
    },
}


class DatabaseManager:
    """Quản lý cơ sở dữ liệu SQLite cho Word Defense Cyber Edition."""

    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self.init_schema()
        self.seed_if_empty()

    def init_schema(self):
        cur = self.conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT
            );

            CREATE TABLE IF NOT EXISTS words (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic_id INTEGER NOT NULL,
                vn_meaning TEXT NOT NULL,
                difficulty INTEGER NOT NULL DEFAULT 1,
                FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS word_synonyms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word_id INTEGER NOT NULL,
                en_text TEXT NOT NULL,
                FOREIGN KEY (word_id) REFERENCES words(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS game_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic_id INTEGER,
                difficulty TEXT NOT NULL,
                score INTEGER NOT NULL DEFAULT 0,
                wave_reached INTEGER NOT NULL DEFAULT 1,
                best_combo INTEGER NOT NULL DEFAULT 0,
                played_at TEXT NOT NULL,
                FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS wrong_words (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                word_id INTEGER NOT NULL,
                user_answer TEXT,
                FOREIGN KEY (session_id) REFERENCES game_sessions(id) ON DELETE CASCADE,
                FOREIGN KEY (word_id) REFERENCES words(id) ON DELETE CASCADE
            );
            """
        )
        self.conn.commit()

    def seed_if_empty(self):
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) AS cnt FROM topics")
        if cur.fetchone()["cnt"] > 0:
            return

        for topic_name, info in SEED_DATA.items():
            cur.execute(
                "INSERT INTO topics (name, description) VALUES (?, ?)",
                (topic_name, info["description"]),
            )
            topic_id = cur.lastrowid
            for vn_meaning, synonyms, diff in info["words"]:
                cur.execute(
                    "INSERT INTO words (topic_id, vn_meaning, difficulty) VALUES (?, ?, ?)",
                    (topic_id, vn_meaning, diff),
                )
                word_id = cur.lastrowid
                for syn in synonyms:
                    cur.execute(
                        "INSERT INTO word_synonyms (word_id, en_text) VALUES (?, ?)",
                        (word_id, syn.strip().lower()),
                    )
        self.conn.commit()

    def get_topics(self):
        cur = self.conn.cursor()
        cur.execute("SELECT id, name, description FROM topics ORDER BY id")
        return [dict(row) for row in cur.fetchall()]

    def get_topic_id(self, name):
        cur = self.conn.cursor()
        cur.execute("SELECT id FROM topics WHERE name = ?", (name,))
        row = cur.fetchone()
        return row["id"] if row else None

    def count_all_wrong_words(self):
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(DISTINCT word_id) AS cnt FROM wrong_words")
        return cur.fetchone()["cnt"]

    def get_words_for_topic(self, topic_name="Random"):
        """Trả về danh sách dict: {id, vn, synonyms, difficulty, topic}."""
        cur = self.conn.cursor()
        if topic_name == "Random":
            cur.execute(
                """
                SELECT w.id, w.vn_meaning, w.difficulty, t.name AS topic_name
                FROM words w
                JOIN topics t ON w.topic_id = t.id
                """
            )
        elif topic_name == "Review":
            cur.execute(
                """
                SELECT w.id, w.vn_meaning, w.difficulty, t.name AS topic_name,
                       COUNT(ww.id) AS wrong_cnt
                FROM wrong_words ww
                JOIN words w ON ww.word_id = w.id
                JOIN topics t ON w.topic_id = t.id
                GROUP BY w.id
                ORDER BY wrong_cnt DESC, MAX(ww.id) DESC
                """
            )
        else:
            cur.execute(
                """
                SELECT w.id, w.vn_meaning, w.difficulty, t.name AS topic_name
                FROM words w
                JOIN topics t ON w.topic_id = t.id
                WHERE t.name = ?
                """,
                (topic_name,),
            )
        words = cur.fetchall()
        result = []
        for w in words:
            cur.execute("SELECT en_text FROM word_synonyms WHERE word_id = ?", (w["id"],))
            syns = [r["en_text"].strip().lower() for r in cur.fetchall()]
            result.append(
                {
                    "id": w["id"],
                    "vn": w["vn_meaning"],
                    "synonyms": syns,
                    "difficulty": w["difficulty"],
                    "topic": w["topic_name"],
                }
            )
        return result

    def create_session(self, topic_name, difficulty):
        topic_id = None if topic_name == "Random" else self.get_topic_id(topic_name)
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT INTO game_sessions (topic_id, difficulty, score, wave_reached, best_combo, played_at)
            VALUES (?, ?, 0, 1, 0, ?)
            """,
            (topic_id, difficulty, now_str),
        )
        self.conn.commit()
        return cur.lastrowid

    def update_session(self, session_id, score, wave_reached, best_combo):
        cur = self.conn.cursor()
        cur.execute(
            """
            UPDATE game_sessions
            SET score = ?, wave_reached = ?, best_combo = ?
            WHERE id = ?
            """,
            (score, wave_reached, best_combo, session_id),
        )
        self.conn.commit()

    def record_wrong_word(self, session_id, word_id, user_answer):
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT INTO wrong_words (session_id, word_id, user_answer)
            VALUES (?, ?, ?)
            """,
            (session_id, word_id, user_answer.strip()),
        )
        self.conn.commit()

    def remove_wrong_word(self, word_id):
        cur = self.conn.cursor()
        cur.execute("DELETE FROM wrong_words WHERE word_id = ?", (word_id,))
        self.conn.commit()

    def get_session_wrong_words(self, session_id):
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT w.vn_meaning, ww.user_answer,
                   GROUP_CONCAT(ws.en_text, ' / ') AS answers
            FROM wrong_words ww
            JOIN words w ON ww.word_id = w.id
            JOIN word_synonyms ws ON w.id = ws.word_id
            WHERE ww.session_id = ?
            GROUP BY ww.id
            ORDER BY ww.id ASC
            """,
            (session_id,),
        )
        return [dict(r) for r in cur.fetchall()]

    def get_highscore(self):
        cur = self.conn.cursor()
        cur.execute("SELECT MAX(score) AS hs, MAX(best_combo) AS bc FROM game_sessions")
        row = cur.fetchone()
        return (row["hs"] or 0), (row["bc"] or 0)

    def get_top_sessions(self, limit=5):
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT COALESCE(t.name, 'Random') AS topic_name,
                   gs.difficulty, gs.score, gs.wave_reached, gs.best_combo, gs.played_at
            FROM game_sessions gs
            LEFT JOIN topics t ON gs.topic_id = t.id
            ORDER BY gs.score DESC, gs.best_combo DESC
            LIMIT ?
            """,
            (limit,),
        )
        return [dict(r) for r in cur.fetchall()]

    def close(self):
        self.conn.close()