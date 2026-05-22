import os
import sqlite3
import math
from collections import defaultdict
from flask import Flask, render_template, request, session, jsonify

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'devmatch-dev-secret')

DB_PATH = 'devmatch.db'

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            description TEXT,
            url TEXT,
            tags TEXT,
            difficulty TEXT,
            stars INTEGER DEFAULT 0,
            category TEXT
        );
        CREATE TABLE IF NOT EXISTS issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER,
            title TEXT,
            url TEXT,
            tags TEXT,
            difficulty TEXT,
            FOREIGN KEY(project_id) REFERENCES projects(id)
        );
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            project_id INTEGER,
            issue_id INTEGER,
            vote INTEGER,  -- 1 thumbs up, -1 thumbs down
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    conn.commit()

    # Seed data if empty
    cur = conn.execute('SELECT COUNT(*) FROM projects')
    if cur.fetchone()[0] == 0:
        seed_data()
    conn.close()

def seed_data():
    projects = [
        {
            'name': 'First Contributions',
            'description': 'A guide to making your first open source contribution. Perfect for beginners learning git and GitHub workflow.',
            'url': 'https://github.com/firstcontributions/first-contributions',
            'tags': 'beginner,git,github,guide,tutorial',
            'difficulty': 'beginner',
            'stars': 45000,
            'category': 'learning'
        },
        {
            'name': 'Appwrite',
            'description': 'Backend server for web and mobile developers. Provides auth, database, storage, and functions.',
            'url': 'https://github.com/appwrite/appwrite',
            'tags': 'backend,fullstack,flutter,react,docker,auth,baaS',
            'difficulty': 'intermediate',
            'stars': 45000,
            'category': 'backend'
        },
        {
            'name': 'TensorFlow',
            'description': 'An end-to-end open source platform for machine learning. Build and deploy ML models.',
            'url': 'https://github.com/tensorflow/tensorflow',
            'tags': 'machine-learning,deep-learning,python,cpp,ml,ai',
            'difficulty': 'advanced',
            'stars': 188000,
            'category': 'ml-ai'
        },
        {
            'name': 'React Query',
            'description': 'Hooks for fetching, caching and updating asynchronous data in React. Also known as TanStack Query.',
            'url': 'https://github.com/TanStack/query',
            'tags': 'react,typescript,data-fetching,caching,frontend',
            'difficulty': 'intermediate',
            'stars': 43000,
            'category': 'frontend'
        },
        {
            'name': 'OpenCV',
            'description': 'Open Source Computer Vision Library. Real-time computer vision and image processing.',
            'url': 'https://github.com/opencv/opencv',
            'tags': 'computer-vision,cpp,python,image-processing,ml',
            'difficulty': 'advanced',
            'stars': 81000,
            'category': 'ml-ai'
        },
        {
            'name': 'EddieHubCommunity',
            'description': 'A community-driven open source project for developers to collaborate, learn, and contribute.',
            'url': 'https://github.com/EddieHubCommunity',
            'tags': 'community,beginners,hacktoberfest,collaboration',
            'difficulty': 'beginner',
            'stars': 3500,
            'category': 'community'
        },
        {
            'name': 'Web Dev Simplified Projects',
            'description': 'Collection of web development projects from beginner to advanced. Great for portfolio building.',
            'url': 'https://github.com/WebDevSimplified',
            'tags': 'javascript,css,html,react,node,projects',
            'difficulty': 'beginner',
            'stars': 2500,
            'category': 'learning'
        },
        {
            'name': 'Rocket',
            'description': 'A web framework for Rust that makes it simple to write fast, secure web applications.',
            'url': 'https://github.com/SergioBenitez/Rocket',
            'tags': 'rust,web-framework,backend,async',
            'difficulty': 'advanced',
            'stars': 25000,
            'category': 'backend'
        },
        {
            'name': 'Cal.com',
            'description': 'An open source scheduling platform. Alternative to Calendly with modern tech stack (Next.js, TypeScript, Prisma).',
            'url': 'https://github.com/calcom/cal.com',
            'tags': 'nextjs,typescript,prisma,scheduling,fullstack,react',
            'difficulty': 'intermediate',
            'stars': 35000,
            'category': 'fullstack'
        },
        {
            'name': 'Homebrew',
            'description': 'The missing package manager for macOS (and Linux). Manage software installations via command line.',
            'url': 'https://github.com/Homebrew/brew',
            'tags': 'ruby,macos,package-manager,devops,cli',
            'difficulty': 'intermediate',
            'stars': 42000,
            'category': 'devops'
        },
    ]

    issues = [
        # First Contributions
        {'project_id': 1, 'title': 'Add a new language translation', 'url': 'https://github.com/firstcontributions/first-contributions/issues', 'tags': 'documentation,translation,beginner', 'difficulty': 'beginner'},
        {'project_id': 1, 'title': 'Improve README instructions', 'url': 'https://github.com/firstcontributions/first-contributions/issues', 'tags': 'documentation,beginner', 'difficulty': 'beginner'},
        # Appwrite
        {'project_id': 2, 'title': 'Add OAuth integration for GitLab', 'url': 'https://github.com/appwrite/appwrite/issues', 'tags': 'auth,backend,oauth', 'difficulty': 'intermediate'},
        {'project_id': 2, 'title': 'Improve Flutter SDK documentation', 'url': 'https://github.com/appwrite/appwrite/issues', 'tags': 'documentation,flutter,beginner-friendly', 'difficulty': 'beginner'},
        # TensorFlow
        {'project_id': 3, 'title': 'Optimize model loading for mobile', 'url': 'https://github.com/tensorflow/tensorflow/issues', 'tags': 'mobile,optimization,cpp,ml', 'difficulty': 'advanced'},
        {'project_id': 3, 'title': 'Add new dataset loader for TFDS', 'url': 'https://github.com/tensorflow/tensorflow/issues', 'tags': 'python,data,ml', 'difficulty': 'intermediate'},
        # React Query
        {'project_id': 4, 'title': 'Add React Native support for query hooks', 'url': 'https://github.com/TanStack/query/issues', 'tags': 'react-native,typescript', 'difficulty': 'intermediate'},
        {'project_id': 4, 'title': 'Improve TypeScript types for mutations', 'url': 'https://github.com/TanStack/query/issues', 'tags': 'typescript,types,beginner-friendly', 'difficulty': 'beginner'},
        # OpenCV
        {'project_id': 5, 'title': 'Add Python bindings for new DNN module', 'url': 'https://github.com/opencv/opencv/issues', 'tags': 'python,cpp,dnn,ml', 'difficulty': 'advanced'},
        {'project_id': 5, 'title': 'Fix memory leak in video capture', 'url': 'https://github.com/opencv/opencv/issues', 'tags': 'cpp,memory,debugging', 'difficulty': 'advanced'},
        # EddieHubCommunity
        {'project_id': 6, 'title': 'Create beginner-friendly issue templates', 'url': 'https://github.com/EddieHubCommunity/issues', 'tags': 'community,documentation,beginner', 'difficulty': 'beginner'},
        {'project_id': 6, 'title': 'Add contributor guide', 'url': 'https://github.com/EddieHubCommunity/issues', 'tags': 'documentation,community', 'difficulty': 'beginner'},
        # Web Dev Simplified
        {'project_id': 7, 'title': 'Add new project: expense tracker', 'url': 'https://github.com/WebDevSimplified/issues', 'tags': 'javascript,react,project', 'difficulty': 'intermediate'},
        {'project_id': 7, 'title': 'Fix CSS layout issues in old projects', 'url': 'https://github.com/WebDevSimplified/issues', 'tags': 'css,layout,beginner-friendly', 'difficulty': 'beginner'},
        # Rocket
        {'project_id': 8, 'title': 'Improve async request handling', 'url': 'https://github.com/SergioBenitez/Rocket/issues', 'tags': 'rust,async,performance', 'difficulty': 'advanced'},
        {'project_id': 8, 'title': 'Add more examples in docs', 'url': 'https://github.com/SergioBenitez/Rocket/issues', 'tags': 'documentation,rust', 'difficulty': 'intermediate'},
        # Cal.com
        {'project_id': 9, 'title': 'Add dark mode support', 'url': 'https://github.com/calcom/cal.com/issues', 'tags': 'ui,nextjs,typescript,beginner-friendly', 'difficulty': 'beginner'},
        {'project_id': 9, 'title': 'Improve booking page performance', 'url': 'https://github.com/calcom/cal.com/issues', 'tags': 'performance,nextjs,frontend', 'difficulty': 'intermediate'},
        # Homebrew
        {'project_id': 10, 'title': 'Add formula for new CLI tool', 'url': 'https://github.com/Homebrew/brew/issues', 'tags': 'ruby,package,beginner-friendly', 'difficulty': 'beginner'},
        {'project_id': 10, 'title': 'Improve bottle caching', 'url': 'https://github.com/Homebrew/brew/issues', 'tags': 'ruby,performance,bottles', 'difficulty': 'intermediate'},
    ]

    conn = get_db()
    for p in projects:
        conn.execute(
            'INSERT INTO projects (name, description, url, tags, difficulty, stars, category) VALUES (?,?,?,?,?,?,?)',
            (p['name'], p['description'], p['url'], p['tags'], p['difficulty'], p['stars'], p['category'])
        )
    for i in issues:
        conn.execute(
            'INSERT INTO issues (project_id, title, url, tags, difficulty) VALUES (?,?,?,?,?)',
            (i['project_id'], i['title'], i['url'], i['tags'], i['difficulty'])
        )
    conn.commit()
    conn.close()

# ---------- TF-IDF recommendation engine ----------

class TfidfEngine:
    def __init__(self):
        self.documents = []  # list of (id, text)
        self.vocab = {}
        self.idf = {}
        self.vectors = []

    def load_corpus(self, conn):
        rows = conn.execute('SELECT id, name, description, tags FROM projects').fetchall()
        self.documents = []
        for r in rows:
            text = f"{r['name']} {r['description']} {r['tags']}".lower()
            self.documents.append((r['id'], text))
        self._build_vocab()
        self._compute_idf()
        self.vectors = [self._tfidf_vec(doc) for _, doc in self.documents]

    def _build_vocab(self):
        word_set = set()
        for _, doc in self.documents:
            tokens = doc.split()
            word_set.update(tokens)
        self.vocab = {w: i for i, w in enumerate(sorted(word_set))}

    def _compute_idf(self):
        N = len(self.documents)
        self.idf = {}
        for word, idx in self.vocab.items():
            df = 0
            for _, doc in self.documents:
                if word in doc.split():
                    df += 1
            self.idf[word] = math.log((N + 1) / (df + 1)) + 1

    def _tf(self, word, doc):
        tokens = doc.split()
        return tokens.count(word) / len(tokens) if len(tokens) > 0 else 0

    def _tfidf_vec(self, doc):
        vec = [0.0] * len(self.vocab)
        for word, idx in self.vocab.items():
            tf = self._tf(word, doc)
            vec[idx] = tf * self.idf.get(word, 0)
        return vec

    def _cosine_sim(self, v1, v2):
        dot = sum(a * b for a, b in zip(v1, v2))
        n1 = math.sqrt(sum(a * a for a in v1))
        n2 = math.sqrt(sum(a * a for a in v2))
        if n1 * n2 == 0:
            return 0.0
        return dot / (n1 * n2)

    def recommend(self, user_text, top_n=8):
        user_vec = self._tfidf_vec(user_text.lower())
        scores = []
        for i, (proj_id, _) in enumerate(self.documents):
            sim = self._cosine_sim(user_vec, self.vectors[i])
            scores.append((proj_id, sim))
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_n]

engine = TfidfEngine()

# ---------- Feedback-aware re-ranking ----------

def apply_feedback_bias(scores, session_id, conn):
    fb_map = defaultdict(float)
    rows = conn.execute(
        'SELECT project_id, SUM(vote) as net FROM feedback WHERE session_id=? GROUP BY project_id',
        (session_id,)
    ).fetchall()
    for r in rows:
        fb_map[r['project_id']] = r['net']

    biased = []
    for proj_id, score in scores:
        bias = fb_map.get(proj_id, 0) * 0.15  # each upvote adds 0.15 to similarity
        biased.append((proj_id, score + bias))
    biased.sort(key=lambda x: x[1], reverse=True)
    return biased

# ---------- Explanation generator ----------

def generate_explanation(proj, user_text, sim_score):
    user_tags = set(user_text.lower().split())
    proj_tags = set(proj['tags'].lower().split(','))
    overlap = user_tags & proj_tags

    if overlap:
        common = ', '.join(sorted(overlap))
        return f"You're interested in {common}, and this project covers exactly those topics. (match strength: {sim_score:.0%})"
    elif sim_score > 0.3:
        return f"The description and technologies align well with your learning goals. (match strength: {sim_score:.0%})"
    else:
        return f"A high-quality project with {proj['stars']:,}+ stars that matches your experience level ({proj['difficulty']}). (match strength: {sim_score:.0%})"

def generate_issue_explanation(issue, sim_score):
    return f"This issue ({issue['title']}) matches your skill profile and is tagged as '{issue['difficulty']}'. A great place to start contributing."

# ---------- Routes ----------

@app.route('/')
def index():
    conn = get_db()
    categories = [r['category'] for r in conn.execute('SELECT DISTINCT category FROM projects').fetchall()]
    difficulties = ['beginner', 'intermediate', 'advanced']
    conn.close()
    return render_template('index.html', categories=categories, difficulties=difficulties)

@app.route('/recommend', methods=['POST'])
def recommend():
    tech_tags = request.form.getlist('tags')
    difficulty = request.form.get('difficulty', '')
    goal_text = request.form.get('goal', '')

    if not tech_tags and not goal_text:
        return render_template('index.html', error='Please select at least one tag or enter a learning goal.')

    user_text = ' '.join(tech_tags) + ' ' + goal_text

    conn = get_db()
    engine.load_corpus(conn)

    scores = engine.recommend(user_text)

    # Filter by difficulty if selected
    if difficulty:
        scores = [(pid, s) for pid, s in scores if conn.execute('SELECT difficulty FROM projects WHERE id=?', (pid,)).fetchone()['difficulty'] == difficulty]

    # Apply feedback bias
    session_id = session.get('session_id', 'anonymous')
    scores = apply_feedback_bias(scores, session_id, conn)

    results = []
    for pid, sim in scores[:8]:
        proj = conn.execute('SELECT * FROM projects WHERE id=?', (pid,)).fetchone()
        if not proj:
            continue
        # Get one recommended issue for this project
        issues = conn.execute('SELECT * FROM issues WHERE project_id=? LIMIT 2', (pid,)).fetchall()
        rec_issues = []
        for iss in issues:
            rec_issues.append({
                'title': iss['title'],
                'url': iss['url'],
                'difficulty': iss['difficulty'],
                'explanation': generate_issue_explanation(iss, sim)
            })
        results.append({
            'id': proj['id'],
            'name': proj['name'],
            'description': proj['description'],
            'url': proj['url'],
            'tags': proj['tags'],
            'difficulty': proj['difficulty'],
            'stars': proj['stars'],
            'score': round(sim, 3),
            'explanation': generate_explanation(proj, user_text, sim),
            'issues': rec_issues
        })

    conn.close()
    return render_template('index.html', results=results, categories=None, difficulties=None)

@app.route('/feedback', methods=['POST'])
def feedback():
    project_id = request.form.get('project_id', type=int)
    issue_id = request.form.get('issue_id', type=int, default=None)
    vote = request.form.get('vote', type=int)
    session_id = session.get('session_id', 'anonymous')

    if not project_id or vote not in (1, -1):
        return jsonify({'error': 'Invalid feedback'}), 400

    conn = get_db()
    conn.execute(
        'INSERT INTO feedback (session_id, project_id, issue_id, vote) VALUES (?,?,?,?)',
        (session_id, project_id, issue_id, vote)
    )
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok'})

@app.route('/regenerate', methods=['POST'])
def regenerate():
    # Shuffle the results around by inverting the user text order
    tech_tags = request.form.getlist('tags')
    goal_text = request.form.get('goal', '')
    # Reverse iter for variation
    user_text = ' '.join(reversed(tech_tags)) + ' ' + ' '.join(reversed(goal_text.split()))

    conn = get_db()
    engine.load_corpus(conn)
    scores = engine.recommend(user_text)

    session_id = session.get('session_id', 'anonymous')
    scores = apply_feedback_bias(scores, session_id, conn)

    results = []
    for pid, sim in scores[:8]:
        proj = conn.execute('SELECT * FROM projects WHERE id=?', (pid,)).fetchone()
        if not proj:
            continue
        issues = conn.execute('SELECT * FROM issues WHERE project_id=? LIMIT 2', (pid,)).fetchall()
        rec_issues = []
        for iss in issues:
            rec_issues.append({
                'title': iss['title'],
                'url': iss['url'],
                'difficulty': iss['difficulty'],
                'explanation': generate_issue_explanation(iss, sim)
            })
        results.append({
            'id': proj['id'],
            'name': proj['name'],
            'description': proj['description'],
            'url': proj['url'],
            'tags': proj['tags'],
            'difficulty': proj['difficulty'],
            'stars': proj['stars'],
            'score': round(sim, 3),
            'explanation': generate_explanation(proj, user_text, sim),
            'issues': rec_issues
        })
    conn.close()
    return render_template('index.html', results=results, categories=None, difficulties=None)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
# adjust
# works
