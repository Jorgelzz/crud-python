from fastapi import FastAPI
from pydantic import BaseModel
import psycopg2
from psycopg2.extras import RealDictCursor

app = FastAPI()


class BookCreate(BaseModel):
    name: str
    price: int


def get_conn():
    return psycopg2.connect(
        dbname="postgres",
        user="postgres",
        password="root",
        host="localhost",
    )


def init_db():
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "CREATE TABLE IF NOT EXISTS books (id serial PRIMARY KEY, name VARCHAR NOT NULL, price INTEGER)"
                )
    finally:
        conn.close()


init_db()


@app.get("/")
def home():
    return {"status": "ok"}


@app.get("/books")
def get_all_books():
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM books")
            return cur.fetchall()
    finally:
        conn.close()


@app.post("/books/create")
def create_book(book: BookCreate):
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "INSERT INTO books (name, price) VALUES (%s, %s)",
                (book.name, book.price),
            )
        conn.commit()
    finally:
        conn.close()
    return {"message": "Livro cadastrado."}


@app.patch("/books/update/{id}")
def create_book(book: BookCreate, id):
    conn = get_conn()

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "UPDATE books SET name = %s, price = %s WHERE id= %s",
                (book.name, book.price, id),
            )
        conn.commit()
    finally:
        conn.close()
    return {"message": "Livro atualizado"}


@app.delete("/books/delete/{id}")
def delete_books(id: int):
    conn = get_conn()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("DELETE FROM books WHERE id = %s", (id,))
        conn.commit()
    finally:
        conn.close()
    return {"message": "Livro deletado"}
