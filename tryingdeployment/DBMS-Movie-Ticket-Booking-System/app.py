from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this to a random secret key

# Database functions (adapted from MiniProject_Backend.py)
def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect('movie1.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database"""
    conn = get_db_connection()
    conn.execute('''CREATE TABLE IF NOT EXISTS book (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        Movie_ID TEXT,
        Movie_Name TEXT,
        Release_Date TEXT,
        Director TEXT,
        Cast TEXT,
        Budget TEXT,
        Duration TEXT,
        Rating TEXT
    )''')
    conn.commit()
    conn.close()

def add_movie_rec(movie_id, movie_name, release_date, director, cast, budget, duration, rating):
    """Add a new movie record"""
    conn = get_db_connection()
    conn.execute('''INSERT INTO book (Movie_ID, Movie_Name, Release_Date, Director, Cast, Budget, Duration, Rating)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                 (movie_id, movie_name, release_date, director, cast, budget, duration, rating))
    conn.commit()
    conn.close()

def view_movie_data():
    """View all movie data"""
    conn = get_db_connection()
    movies = conn.execute('SELECT * FROM book').fetchall()
    conn.close()
    return movies

def delete_movie_rec(movie_id):
    """Delete a movie record"""
    conn = get_db_connection()
    conn.execute('DELETE FROM book WHERE id = ?', (movie_id,))
    conn.commit()
    conn.close()

def search_movie_data(search_term):
    """Search movie data"""
    conn = get_db_connection()
    movies = conn.execute('''SELECT * FROM book WHERE 
                            Movie_ID LIKE ? OR 
                            Movie_Name LIKE ? OR 
                            Release_Date LIKE ? OR 
                            Director LIKE ? OR 
                            Cast LIKE ? OR 
                            Budget LIKE ? OR 
                            Duration LIKE ? OR 
                            Rating LIKE ?''',
                         tuple(['%' + search_term + '%'] * 8)).fetchall()
    conn.close()
    return movies

def update_movie_data(movie_id, movie_name, release_date, director, cast, budget, duration, rating, record_id):
    """Update movie data"""
    conn = get_db_connection()
    conn.execute('''UPDATE book SET 
                    Movie_ID = ?, Movie_Name = ?, Release_Date = ?, Director = ?, 
                    Cast = ?, Budget = ?, Duration = ?, Rating = ?
                    WHERE id = ?''',
                 (movie_id, movie_name, release_date, director, cast, budget, duration, rating, record_id))
    conn.commit()
    conn.close()

def get_movie_by_id(record_id):
    """Get a specific movie by ID"""
    conn = get_db_connection()
    movie = conn.execute('SELECT * FROM book WHERE id = ?', (record_id,)).fetchone()
    conn.close()
    return movie

# Routes
@app.route('/')
def index():
    """Home page showing all movies"""
    movies = view_movie_data()
    return render_template('index.html', movies=movies)

@app.route('/add', methods=['GET', 'POST'])
def add_movie():
    """Add a new movie"""
    if request.method == 'POST':
        movie_id = request.form['movie_id']
        movie_name = request.form['movie_name']
        release_date = request.form['release_date']
        director = request.form['director']
        cast = request.form['cast']
        budget = request.form['budget']
        duration = request.form['duration']
        rating = request.form['rating']
        
        if movie_id and movie_name:
            add_movie_rec(movie_id, movie_name, release_date, director, cast, budget, duration, rating)
            flash('Movie added successfully!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Movie ID and Movie Name are required!', 'error')
    
    return render_template('add_movie.html')

@app.route('/edit/<int:record_id>', methods=['GET', 'POST'])
def edit_movie(record_id):
    """Edit an existing movie"""
    movie = get_movie_by_id(record_id)
    
    if request.method == 'POST':
        movie_id = request.form['movie_id']
        movie_name = request.form['movie_name']
        release_date = request.form['release_date']
        director = request.form['director']
        cast = request.form['cast']
        budget = request.form['budget']
        duration = request.form['duration']
        rating = request.form['rating']
        
        if movie_id and movie_name:
            update_movie_data(movie_id, movie_name, release_date, director, cast, budget, duration, rating, record_id)
            flash('Movie updated successfully!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Movie ID and Movie Name are required!', 'error')
    
    return render_template('edit_movie.html', movie=movie)

@app.route('/delete/<int:record_id>')
def delete_movie(record_id):
    """Delete a movie"""
    delete_movie_rec(record_id)
    flash('Movie deleted successfully!', 'success')
    return redirect(url_for('index'))

@app.route('/search', methods=['GET', 'POST'])
def search_movies():
    """Search for movies"""
    movies = []
    search_term = ''
    
    if request.method == 'POST':
        search_term = request.form['search_term']
        if search_term:
            movies = search_movie_data(search_term)
        else:
            movies = view_movie_data()
    
    return render_template('search.html', movies=movies, search_term=search_term)

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
