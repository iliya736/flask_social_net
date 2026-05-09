from flask import Flask,request, render_template,redirect, url_for
import sqlite3
from flask import g

app = Flask(__name__)

DATABASE = 'databases/socialnet.db'

def get_db():
    """ Возвращает объект соединения с БД"""
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    """Закрывает соединение с с БД"""
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def query_db(query, args=(), one=False):
    cur_db = get_db()
    cur = cur_db.execute(query, args)
    rv = cur.fetchall()
    cur.close()
    return (rv[0] if rv else None) if one else rv

def save_query_db(query, args=()):
    cur_db = get_db()
    cur = cur_db.execute(query, args)
    cur_db.commit()
    cur.close()



@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register', methods=['post','get'])
def register():
    if request.method == 'POST':
        username_from_site = request.form.get('username')
        password_from_site = request.form.get('password')

        username_from_db = query_db(
            'SELECT username FROM users WHERE username == ?',
            [username_from_site],one = True
        )

        if username_from_db is not None:
            return render_template('error_account.html', message="Такой аккаунт уже есть!")
        else:
            save_query_db(
                'INSERT INTO users (username, password) VALUES (?,?)',
                [username_from_site, password_from_site]
            )
            return redirect(url_for('index_with_name', name=username_from_site, password=password_from_site))

    return render_template('register.html')


@app.route('/<string:name>/<string:password>', methods=['post','get'])
def index_with_name(name,password):
    return render_template('index_with_name.html',name=name,password=password)

@app.route('/error_wrong_account')
def error_wrong_account():
    return render_template('error_account.html', message='Такого аккаунта нет!')

@app.route('/error_exists_account')
def error_exists_account():
    return render_template('error_account.html', message="Такой аккаунт уже есть!")

@app.route('/login', methods=['post','get'])
def login():
    if request.method == 'POST':
        username_from_site = request.form.get('username')
        password_from_site = request.form.get('password')

        correct_password = query_db(
            'SELECT password FROM users WHERE username == ?',
            [username_from_site],one = True
        )

        if correct_password is not None:
            correct_password = correct_password['password']
            if correct_password == password_from_site:
                return redirect(url_for('index_with_name', name=username_from_site, password=correct_password))
        else:
            return redirect(url_for('error_wrong_account'))

    return render_template('login.html')


if __name__ == '__main__':
    app.run(debug=True)
