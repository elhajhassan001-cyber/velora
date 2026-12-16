from flask import Flask, render_template, request, redirect, session
import sqlite3
app = Flask(__name__)
app.secret_key = "velora-2026"
def db():
    c = sqlite3.connect("velora.db")
    c.row_factory = sqlite3.Row
    return c
def init():
    c = db()
    c.execute("""CREATE TABLE IF NOT EXISTS products
    (id INTEGER PRIMARY KEY, name TEXT, price REAL, image TEXT, sizes TEXT, desc TEXT, rating TEXT)""")
    if c.execute("SELECT count(*) FROM products").fetchone()[0] == 0:
        data = [
            ("بينوار وردي Rose", 0, "rose.jpg", "M,L,XL,XXL,3XL", "قطن 100% - ناعم و فاخر", "★★★★★ (128)"),
            ("بينوار أبيض بالاسم", 0, "white.jpg", "M,L,XL,XXL,3XL", "تطريز بالاسم ديالك", "★★★★★ (210)"),
            ("طقم فاطمة الملكي", 0, "fatima.jpg", "M,L,XL,XXL", "بينوار + منشفة + نعال + تاج", "★★★★★ (95)"),
            ("بينوار رمادي Waffle", 0, "grey.jpg", "M,L,XL,XXL,3XL", "قطن وافل خفيف", "★★★★☆ (86)"),
            ("بينوار أخضر Lux", 0, "green.jpg", "M,L,XL,XXL,3XL", "موديل Lux فاخر", "★★★★★ (142)"),
            ("طقم Velora كامل", 0, "set.jpg", "M,L,XL,XXL,3XL", "بينوار + منشفة + نعال", "★★★★★ (301)"),
        ]
        c.executemany("INSERT INTO products (name,price,image,sizes,desc,rating) VALUES (?,?,?,?,?,?)", data)
    c.commit(); c.close()
init()
@app.route("/")
def home():
    q = request.args.get("q", "")
    c = db()
    if q:
        prods = c.execute("SELECT * FROM products WHERE name LIKE ?", ('%'+q+'%',)).fetchall()
    else:
        prods = c.execute("SELECT * FROM products").fetchall()
    c.close()
    return render_template("index.html", products=prods)
@app.route("/product/<int:id>")
def product(id):
    c = db()
    p = c.execute("SELECT * FROM products WHERE id=?", (id,)).fetchone()
    c.close()
    return render_template("product.html", p=p)
@app.route("/cart")
def cart():
    return render_template("cart.html")
@app.route("/admin", methods=["GET","POST"])
def admin():
    if request.method == "POST":
        if request.form.get("password") == "velora123":
            session["admin"] = True
            return redirect("/admin")
    if not session.get("admin"):
        return render_template("login.html")
    c = db()
    prods = c.execute("SELECT * FROM products").fetchall()
    c.close()
    return render_template("admin.html", products=prods)
@app.route("/admin/edit/<int:id>", methods=["POST"])
def edit(id):
    if not session.get("admin"): return redirect("/admin")
    c = db()
    c.execute("UPDATE products SET price=? WHERE id=?", (request.form["price"], id))
    c.commit(); c.close()
    return redirect("/admin")
if __name__ == "__main__":
    app.run(debug=True)
