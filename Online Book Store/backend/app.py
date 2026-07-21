# ============================================================
# app.py — Online Book Store Backend
# Updated: book images stored as filenames, served from /images/
# ============================================================

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3, os, hashlib, base64, uuid

app = Flask(__name__)
app.secret_key = 'bookstore_secret_key_2026'
CORS(app, supports_credentials=True)

DB_PATH   = os.path.join(os.path.dirname(__file__), 'bookstore.db')
IMG_FOLDER = os.path.join(os.path.dirname(__file__), 'images')
os.makedirs(IMG_FOLDER, exist_ok=True)

BOOK_DESCRIPTIONS = {
    'Lord of the Flies': "A group of British schoolboys are stranded on a deserted island after their plane is shot down during wartime. What begins as an adventure quickly descends into savagery as the boys struggle to maintain order without adult supervision. A haunting allegory of civilization versus primal human nature.",
    'Catch-22': "Set during World War II, this darkly comic novel follows Captain John Yossarian, a US Air Force bombardier desperate to be discharged. The catch is Catch-22: a man is considered insane if he willingly continues to fly dangerous missions, but a request to stop flying is proof of sanity. A masterpiece of satire and absurdist fiction.",
    'David Copperfield': "Charles Dickens's most autobiographical novel traces the life of young David Copperfield from his unhappy childhood through his adventures as a young man in Victorian England. Rich with memorable characters, it is a sweeping story of love, loss, ambition, and the resilience of the human spirit.",
    'The Great Gatsby': "Set in the Jazz Age of 1920s America, this iconic novel follows the mysterious millionaire Jay Gatsby and his obsession with the beautiful Daisy Buchanan. Narrated by Nick Carraway, it explores themes of wealth, class, love, and the corruption of the American Dream.",
    'Ulysses': "James Joyce's groundbreaking modernist novel follows Leopold Bloom, Stephen Dedalus, and Molly Bloom through a single day in Dublin — June 16, 1904. Mirroring Homer's Odyssey, it is celebrated as one of the most important works in world literature for its revolutionary use of stream of consciousness.",
    'The Call of the Wild': "Buck, a large and powerful dog living comfortably in California, is stolen and sold into service as a sled dog in the harsh Yukon territory during the Klondike Gold Rush. A primal adventure story about survival, instinct, and what it means to answer nature's deepest call.",
    'The Catcher in the Rye': "Sixteen-year-old Holden Caulfield narrates this influential coming-of-age novel over a few days following his expulsion from prep school. Wandering New York City, he rails against the phoniness of the adult world in a voice that has resonated with generations of readers.",
    'Heart of Darkness': "Charles Marlow travels up the Congo River into the African interior to meet the legendary ivory trader Kurtz, encountering the dark realities of European colonialism along the way. Joseph Conrad's novella is a profound meditation on the nature of evil and the moral ambiguity of imperialism.",
    'Lolita': "Humbert Humbert, a European scholar with a disturbing obsession, narrates his infatuation with twelve-year-old Dolores Haze, whom he calls Lolita. Vladimir Nabokov's controversial novel is simultaneously a dark comedy, a tragic love story, and a searing critique of self-deception and manipulation.",
    'True History of the Kelly Gang': "Told through fictional letters written by the notorious Australian outlaw Ned Kelly to his daughter, this Booker Prize-winning novel reimagines the life of the most celebrated and controversial figure in Australian history — a man forced into crime by poverty and injustice."
}

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS Users (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        fullname TEXT    NOT NULL,
        email    TEXT    NOT NULL UNIQUE,
        password TEXT    NOT NULL,
        gender   TEXT    NOT NULL,
        is_admin INTEGER NOT NULL DEFAULT 0
    )''')

    try:
        c.execute('ALTER TABLE Users ADD COLUMN is_admin INTEGER NOT NULL DEFAULT 0')
    except: pass

    c.execute('''CREATE TABLE IF NOT EXISTS Books (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        title       TEXT    NOT NULL,
        author      TEXT    NOT NULL,
        genre       TEXT    NOT NULL,
        price       REAL    NOT NULL,
        image       TEXT    DEFAULT '',
        description TEXT    DEFAULT ''
    )''')

    try: c.execute('ALTER TABLE Books ADD COLUMN image TEXT DEFAULT ""')
    except: pass
    try: c.execute('ALTER TABLE Books ADD COLUMN description TEXT DEFAULT ""')
    except: pass

    c.execute('SELECT COUNT(*) FROM Books')
    if c.fetchone()[0] == 0:
        books = [
            ('Lord of the Flies',             'William Golding',     'Classic', 1100, 'book_lord_of_the_flies.png'),
            ('Catch-22',                       'Joseph Heller',       'Satire',  1400, 'book_catch22.png'),
            ('David Copperfield',             'Charles Dickens',     'Classic', 1250, 'book_david_copperfield.png'),
            ('The Great Gatsby',              'F. Scott Fitzgerald', 'Fiction',  950, 'book_great_gatsby.png'),
            ('Ulysses',                        'James Joyce',         'Classic', 1600, 'book_ulysses.png'),
            ('The Call of the Wild',          'Jack London',         'Classic', 1050, 'book_call_of_the_wild.png'),
            ('The Catcher in the Rye',        'J.D. Salinger',       'Fiction', 1150, 'book_catcher_in_the_rye.png'),
            ('Heart of Darkness',             'Joseph Conrad',       'Classic',  900, 'book_heart_of_darkness.png'),
            ('Lolita',                         'Vladimir Nabokov',    'Fiction', 1300, 'book_lolita.png'),
            ('True History of the Kelly Gang', 'Peter Carey',         'Fiction', 1200, 'book_kelly_gang.png'),
        ]
        for b in books:
            desc = BOOK_DESCRIPTIONS.get(b[0], '')
            c.execute('INSERT INTO Books (title,author,genre,price,image,description) VALUES (?,?,?,?,?,?)',
                      (b[0], b[1], b[2], b[3], b[4], desc))

    c.execute('SELECT COUNT(*) FROM Users WHERE is_admin = 1')
    if c.fetchone()[0] == 0:
        hashed = hashlib.sha256('admin123'.encode()).hexdigest()
        try:
            c.execute('INSERT INTO Users (fullname,email,password,gender,is_admin) VALUES (?,?,?,?,?)',
                      ('Admin', 'admin@bookstore.com', hashed, 'male', 1))
            print('Default admin: admin@bookstore.com / admin123')
        except: pass

    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()

# Serve book images
@app.route('/images/<filename>')
def serve_image(filename):
    return send_from_directory(IMG_FOLDER, filename)

# POST /api/register
@app.route('/api/register', methods=['POST'])
def register():
    d = request.json
    fullname = d.get('fullname','').strip()
    email    = d.get('email','').strip()
    password = d.get('password','')
    gender   = d.get('gender','')
    if not fullname or not email or not password or not gender:
        return jsonify({'error':'All fields are required.'}), 400
    conn = get_db()
    try:
        conn.execute('INSERT INTO Users (fullname,email,password,gender,is_admin) VALUES (?,?,?,?,?)',
                     (fullname, email, hash_password(password), gender, 0))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'error':'Email already registered.'}), 409
    conn.close()
    return jsonify({'message':'Account created successfully!'}), 201

# POST /api/login
@app.route('/api/login', methods=['POST'])
def login():
    d = request.json
    email    = d.get('email','').strip()
    password = d.get('password','')
    if not email or not password:
        return jsonify({'error':'Email and password are required.'}), 400
    conn = get_db()
    user = conn.execute('SELECT * FROM Users WHERE email=? AND password=?',
                        (email, hash_password(password))).fetchone()
    conn.close()
    if not user:
        return jsonify({'error':'Invalid email or password.'}), 401
    return jsonify({'message':'Login successful!','user':{
        'id':user['id'],'fullname':user['fullname'],
        'email':user['email'],'gender':user['gender'],'is_admin':user['is_admin']
    }}), 200

# GET /api/books
@app.route('/api/books', methods=['GET'])
def get_books():
    genre  = request.args.get('genre','')
    author = request.args.get('author','')
    search = request.args.get('search','')
    conn   = get_db()
    q = 'SELECT * FROM Books WHERE 1=1'
    params = []
    if genre and genre != 'All':
        q += ' AND genre=?'; params.append(genre)
    if author and author != 'All':
        q += ' AND author=?'; params.append(author)
    if search:
        q += ' AND (title LIKE ? OR author LIKE ?)'; params += [f'%{search}%',f'%{search}%']
    rows = conn.execute(q + ' ORDER BY id', params).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

# GET /api/books/<id>
@app.route('/api/books/<int:id>', methods=['GET'])
def get_book(id):
    conn = get_db()
    row  = conn.execute('SELECT * FROM Books WHERE id=?',(id,)).fetchone()
    conn.close()
    if not row: return jsonify({'error':'Not found'}), 404
    return jsonify(dict(row))

# POST /api/books  (supports base64 image upload)
@app.route('/api/books', methods=['POST'])
def add_book():
    d      = request.json
    title  = d.get('title','').strip()
    author = d.get('author','').strip()
    genre  = d.get('genre','').strip()
    price  = d.get('price', 0)
    desc   = d.get('description','').strip()
    img_b64= d.get('image_b64','')
    img_filename = ''

    if not title or not author or not genre or not price:
        return jsonify({'error':'All fields are required.'}), 400

    if img_b64:
        ext = 'png' if 'png' in img_b64[:30] else 'jpg'
        img_filename = f'book_{uuid.uuid4().hex[:8]}.{ext}'
        data = img_b64.split(',')[-1]
        with open(os.path.join(IMG_FOLDER, img_filename), 'wb') as f:
            f.write(base64.b64decode(data))

    if not desc and title in BOOK_DESCRIPTIONS:
        desc = BOOK_DESCRIPTIONS[title]

    conn   = get_db()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO Books (title,author,genre,price,image,description) VALUES (?,?,?,?,?,?)',
                   (title, author, genre, float(price), img_filename, desc))
    conn.commit()
    new_id = cursor.lastrowid
    book   = dict(conn.execute('SELECT * FROM Books WHERE id=?',(new_id,)).fetchone())
    conn.close()
    return jsonify(book), 201

# PUT /api/books/<id>
@app.route('/api/books/<int:id>', methods=['PUT'])
def update_book(id):
    d      = request.json
    title  = d.get('title','').strip()
    author = d.get('author','').strip()
    genre  = d.get('genre','').strip()
    price  = d.get('price', 0)
    desc   = d.get('description','').strip()
    img_b64= d.get('image_b64','')

    conn = get_db()
    old  = dict(conn.execute('SELECT * FROM Books WHERE id=?',(id,)).fetchone())
    img_filename = old.get('image','')

    if img_b64:
        ext = 'png' if 'png' in img_b64[:30] else 'jpg'
        img_filename = f'book_{uuid.uuid4().hex[:8]}.{ext}'
        data = img_b64.split(',')[-1]
        with open(os.path.join(IMG_FOLDER, img_filename), 'wb') as f:
            f.write(base64.b64decode(data))

    conn.execute('UPDATE Books SET title=?,author=?,genre=?,price=?,image=?,description=? WHERE id=?',
                 (title, author, genre, float(price), img_filename, desc, id))
    conn.commit()
    updated = dict(conn.execute('SELECT * FROM Books WHERE id=?',(id,)).fetchone())
    conn.close()
    return jsonify(updated)

# DELETE /api/books/<id>
@app.route('/api/books/<int:id>', methods=['DELETE'])
def delete_book(id):
    conn = get_db()
    conn.execute('DELETE FROM Books WHERE id=?',(id,))
    conn.commit()
    conn.close()
    return jsonify({'message':'Book deleted.'})

if __name__ == '__main__':
    init_db()
    print('DB ready. API at http://localhost:5000')
    print('Admin: admin@bookstore.com / admin123')
    app.run(debug=True, port=5000)
