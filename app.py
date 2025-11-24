from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# SQLite database in the same folder as this file
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///books.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# ---------- MODEL ----------


class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_name = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(200), nullable=False)
    publisher = db.Column(db.String(200), nullable=False)

    def to_json(self):
        return {
            "id": self.id,
            "book_name": self.book_name,
            "author": self.author,
            "publisher": self.publisher,
        }


# ---------- ROUTES ----------


@app.route("/")
def home():
    return "Book API is running!"


# CREATE a new book
@app.route("/books", methods=["POST"])
def create_book():
    data = request.get_json()

    # Basic validation
    if not data or not all(k in data for k in ("book_name", "author", "publisher")):
        return jsonify({"error": "Missing required fields"}), 400

    new_book = Book(
        book_name=data["book_name"],
        author=data["author"],
        publisher=data["publisher"],
    )
    db.session.add(new_book)
    db.session.commit()

    return jsonify(new_book.to_json()), 201


# READ all books
@app.route("/books", methods=["GET"])
def get_books():
    books = Book.query.all()
    return jsonify([book.to_json() for book in books])


# READ a single book by id
@app.route("/books/<int:book_id>", methods=["GET"])
def get_book(book_id):
    book = Book.query.get_or_404(book_id)
    return jsonify(book.to_json())


# UPDATE a book by id
@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    book = Book.query.get_or_404(book_id)
    data = request.get_json() or {}

    if "book_name" in data:
        book.book_name = data["book_name"]
    if "author" in data:
        book.author = data["author"]
    if "publisher" in data:
        book.publisher = data["publisher"]

    db.session.commit()
    return jsonify(book.to_json())


# DELETE a book by id
@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    db.session.delete(book)
    db.session.commit()
    return jsonify({"message": f"Book {book_id} deleted successfully"}), 200


if __name__ == "__main__":
    # Make sure tables exist before running
    with app.app_context():
        db.create_all()
    app.run(debug=True)
