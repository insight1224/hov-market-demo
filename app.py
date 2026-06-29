import os
import sqlite3
from datetime import datetime
from functools import wraps

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "hov-market-demo-secret-key")

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.environ.get(
    "DATABASE_PATH",
    os.path.join(BASE_DIR, "store.db"),
)

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "hovdemo123")


PRODUCTS = [
    {
        "name": "The Essential Tee",
        "slug": "essential-tee",
        "category": "T-Shirts",
        "price": 28.00,
        "description": (
            "A premium everyday tee designed with a relaxed fit, soft cotton "
            "construction and a clean minimal finish."
        ),
        "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=1200&q=85",
        "colors": "Black,White,Forest Green",
        "sizes": "S,M,L,XL,2XL",
        "featured": 1,
        "stock": 28,
    },
    {
        "name": "Creative Work Hoodie",
        "slug": "creative-work-hoodie",
        "category": "Hoodies",
        "price": 58.00,
        "description": (
            "A heavyweight fleece hoodie created for studio days, casual meetings "
            "and comfortable everyday wear."
        ),
        "image": "https://images.unsplash.com/photo-1556821840-3a63f95609a7?auto=format&fit=crop&w=1200&q=85",
        "colors": "Black,Cream,Heather Gray",
        "sizes": "S,M,L,XL,2XL",
        "featured": 1,
        "stock": 16,
    },
    {
        "name": "Studio Canvas Tote",
        "slug": "studio-canvas-tote",
        "category": "Accessories",
        "price": 22.00,
        "description": (
            "A structured canvas tote with plenty of room for daily essentials, "
            "client materials and creative supplies."
        ),
        "image": "https://images.unsplash.com/photo-1594223274512-ad4803739b7c?auto=format&fit=crop&w=1200&q=85",
        "colors": "Natural,Black",
        "sizes": "One Size",
        "featured": 1,
        "stock": 34,
    },
    {
        "name": "Everyday Crewneck",
        "slug": "everyday-crewneck",
        "category": "Hoodies",
        "price": 48.00,
        "description": (
            "A polished unisex crewneck with a soft interior and an elevated "
            "minimalist look."
        ),
        "image": "https://images.unsplash.com/photo-1576566588028-4147f3842f27?auto=format&fit=crop&w=1200&q=85",
        "colors": "Forest Green,Sand,Black",
        "sizes": "S,M,L,XL,2XL",
        "featured": 1,
        "stock": 21,
    },
    {
        "name": "Signature Trucker Hat",
        "slug": "signature-trucker-hat",
        "category": "Accessories",
        "price": 24.00,
        "description": (
            "A classic structured cap with an adjustable back and comfortable "
            "all-day fit."
        ),
        "image": "https://images.unsplash.com/photo-1588850561407-ed78c282e89b?auto=format&fit=crop&w=1200&q=85",
        "colors": "Black,Olive,Navy",
        "sizes": "Adjustable",
        "featured": 0,
        "stock": 40,
    },
    {
        "name": "Team Logo Polo",
        "slug": "team-logo-polo",
        "category": "Business Apparel",
        "price": 42.00,
        "description": (
            "A professional performance polo concept for businesses, teams and "
            "client-facing staff."
        ),
        "image": "https://images.unsplash.com/photo-1625910513413-5fc45e8c9808?auto=format&fit=crop&w=1200&q=85",
        "colors": "Black,Navy,White",
        "sizes": "S,M,L,XL,2XL",
        "featured": 0,
        "stock": 18,
    },
    {
        "name": "Event Staff Tee",
        "slug": "event-staff-tee",
        "category": "Event Merchandise",
        "price": 26.00,
        "description": (
            "A bold, easy-to-identify event shirt concept for staff members, "
            "vendors and production teams."
        ),
        "image": "https://images.unsplash.com/photo-1503341504253-dff4815485f1?auto=format&fit=crop&w=1200&q=85",
        "colors": "Black,Red,Royal Blue",
        "sizes": "S,M,L,XL,2XL,3XL",
        "featured": 0,
        "stock": 32,
    },
    {
        "name": "Minimal Zip Jacket",
        "slug": "minimal-zip-jacket",
        "category": "Business Apparel",
        "price": 64.00,
        "description": (
            "A lightweight full-zip jacket concept designed for branded uniforms "
            "and polished team apparel."
        ),
        "image": "https://images.unsplash.com/photo-1551028719-00167b16eac5?auto=format&fit=crop&w=1200&q=85",
        "colors": "Black,Charcoal,Navy",
        "sizes": "S,M,L,XL,2XL",
        "featured": 0,
        "stock": 12,
    },
]


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db()

    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            slug TEXT NOT NULL UNIQUE,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            description TEXT,
            image TEXT,
            colors TEXT,
            sizes TEXT,
            featured INTEGER DEFAULT 0,
            stock INTEGER DEFAULT 0,
            active INTEGER DEFAULT 1,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_number TEXT NOT NULL UNIQUE,
            customer_name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            address TEXT NOT NULL,
            city TEXT NOT NULL,
            state TEXT NOT NULL,
            zip_code TEXT NOT NULL,
            shipping_method TEXT NOT NULL,
            payment_method TEXT NOT NULL,
            subtotal REAL NOT NULL,
            shipping REAL NOT NULL,
            total REAL NOT NULL,
            payment_status TEXT NOT NULL DEFAULT 'Test Payment',
            order_status TEXT NOT NULL DEFAULT 'New',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            color TEXT,
            size TEXT,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            line_total REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id)
        );
        """
    )

    product_count = connection.execute(
        "SELECT COUNT(*) AS total FROM products"
    ).fetchone()["total"]

    if product_count == 0:
        for product in PRODUCTS:
            connection.execute(
                """
                INSERT INTO products (
                    name,
                    slug,
                    category,
                    price,
                    description,
                    image,
                    colors,
                    sizes,
                    featured,
                    stock,
                    active,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
                """,
                (
                    product["name"],
                    product["slug"],
                    product["category"],
                    product["price"],
                    product["description"],
                    product["image"],
                    product["colors"],
                    product["sizes"],
                    product["featured"],
                    product["stock"],
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )

    connection.commit()
    connection.close()


def admin_required(view_function):
    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Please log in to access the store dashboard.", "error")
            return redirect(url_for("admin_login"))
        return view_function(*args, **kwargs)

    return wrapped_view


def get_cart_details():
    cart = session.get("cart", [])
    items = []
    subtotal = 0.0

    if not cart:
        return items, subtotal

    connection = get_db()

    for cart_item in cart:
        product = connection.execute(
            "SELECT * FROM products WHERE id = ? AND active = 1",
            (cart_item["product_id"],),
        ).fetchone()

        if not product:
            continue

        quantity = max(1, int(cart_item.get("quantity", 1)))
        line_total = float(product["price"]) * quantity
        subtotal += line_total

        items.append(
            {
                "cart_key": cart_item["cart_key"],
                "product": product,
                "color": cart_item.get("color", ""),
                "size": cart_item.get("size", ""),
                "quantity": quantity,
                "line_total": line_total,
            }
        )

    connection.close()
    return items, subtotal


@app.context_processor
def inject_cart_count():
    cart = session.get("cart", [])
    cart_count = sum(int(item.get("quantity", 1)) for item in cart)
    return {"cart_count": cart_count}


@app.route("/")
def home():
    connection = get_db()

    featured_products = connection.execute(
        """
        SELECT *
        FROM products
        WHERE active = 1 AND featured = 1
        ORDER BY id ASC
        LIMIT 4
        """
    ).fetchall()

    categories = connection.execute(
        """
        SELECT category, COUNT(*) AS product_count, MIN(image) AS image
        FROM products
        WHERE active = 1
        GROUP BY category
        ORDER BY category ASC
        """
    ).fetchall()

    connection.close()

    return render_template(
        "index.html",
        featured_products=featured_products,
        categories=categories,
    )


@app.route("/shop")
def shop():
    selected_category = request.args.get("category", "").strip()
    sort = request.args.get("sort", "featured").strip()

    connection = get_db()

    query = "SELECT * FROM products WHERE active = 1"
    parameters = []

    if selected_category:
        query += " AND category = ?"
        parameters.append(selected_category)

    sort_options = {
        "featured": "featured DESC, id ASC",
        "newest": "id DESC",
        "price-low": "price ASC",
        "price-high": "price DESC",
        "name": "name ASC",
    }

    query += f" ORDER BY {sort_options.get(sort, sort_options['featured'])}"

    products = connection.execute(query, parameters).fetchall()

    categories = connection.execute(
        """
        SELECT DISTINCT category
        FROM products
        WHERE active = 1
        ORDER BY category ASC
        """
    ).fetchall()

    connection.close()

    return render_template(
        "shop.html",
        products=products,
        categories=categories,
        selected_category=selected_category,
        sort=sort,
    )


@app.route("/product/<slug>")
def product_detail(slug):
    connection = get_db()

    product = connection.execute(
        "SELECT * FROM products WHERE slug = ? AND active = 1",
        (slug,),
    ).fetchone()

    if not product:
        connection.close()
        return "Product not found", 404

    related_products = connection.execute(
        """
        SELECT *
        FROM products
        WHERE category = ?
          AND id != ?
          AND active = 1
        ORDER BY featured DESC, id ASC
        LIMIT 4
        """,
        (product["category"], product["id"]),
    ).fetchall()

    connection.close()

    colors = [item.strip() for item in product["colors"].split(",") if item.strip()]
    sizes = [item.strip() for item in product["sizes"].split(",") if item.strip()]

    return render_template(
        "product.html",
        product=product,
        related_products=related_products,
        colors=colors,
        sizes=sizes,
    )


@app.post("/cart/add")
def add_to_cart():
    product_id = request.form.get("product_id", type=int)
    color = request.form.get("color", "").strip()
    size = request.form.get("size", "").strip()
    quantity = request.form.get("quantity", 1, type=int)

    connection = get_db()
    product = connection.execute(
        "SELECT * FROM products WHERE id = ? AND active = 1",
        (product_id,),
    ).fetchone()
    connection.close()

    if not product:
        flash("That product is no longer available.", "error")
        return redirect(url_for("shop"))

    if not color or not size:
        flash("Please select a color and size before adding this item.", "error")
        return redirect(url_for("product_detail", slug=product["slug"]))

    quantity = max(1, min(quantity or 1, 10))
    cart = session.get("cart", [])

    matching_item = None
    for item in cart:
        if (
            item["product_id"] == product_id
            and item.get("color") == color
            and item.get("size") == size
        ):
            matching_item = item
            break

    if matching_item:
        matching_item["quantity"] = min(
            int(matching_item.get("quantity", 1)) + quantity,
            10,
        )
    else:
        cart_key = f"{product_id}-{color}-{size}-{datetime.now().timestamp()}"
        cart.append(
            {
                "cart_key": cart_key,
                "product_id": product_id,
                "color": color,
                "size": size,
                "quantity": quantity,
            }
        )

    session["cart"] = cart
    session.modified = True

    flash(f"{product['name']} was added to your cart.", "success")
    return redirect(url_for("cart"))


@app.route("/cart")
def cart():
    items, subtotal = get_cart_details()
    shipping = 0.0 if subtotal >= 75 or subtotal == 0 else 7.95
    total = subtotal + shipping

    return render_template(
        "cart.html",
        items=items,
        subtotal=subtotal,
        shipping=shipping,
        total=total,
    )


@app.post("/cart/update")
def update_cart():
    cart_key = request.form.get("cart_key", "")
    quantity = request.form.get("quantity", 1, type=int)
    cart = session.get("cart", [])

    for item in cart:
        if item["cart_key"] == cart_key:
            item["quantity"] = max(1, min(quantity or 1, 10))
            break

    session["cart"] = cart
    session.modified = True

    flash("Your cart was updated.", "success")
    return redirect(url_for("cart"))


@app.post("/cart/remove")
def remove_from_cart():
    cart_key = request.form.get("cart_key", "")
    cart = session.get("cart", [])

    session["cart"] = [
        item for item in cart if item.get("cart_key") != cart_key
    ]
    session.modified = True

    flash("The item was removed from your cart.", "success")
    return redirect(url_for("cart"))


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    items, subtotal = get_cart_details()

    if not items:
        flash("Your cart is empty.", "error")
        return redirect(url_for("shop"))

    shipping_method = request.form.get("shipping_method", "standard")
    shipping = 0.0 if subtotal >= 75 else 7.95

    if shipping_method == "express":
        shipping = 18.00

    total = subtotal + shipping

    if request.method == "POST":
        required_fields = {
            "customer_name": "Full name",
            "email": "Email address",
            "address": "Street address",
            "city": "City",
            "state": "State",
            "zip_code": "ZIP code",
        }

        missing_fields = [
            label
            for field, label in required_fields.items()
            if not request.form.get(field, "").strip()
        ]

        if missing_fields:
            flash(
                "Please complete: " + ", ".join(missing_fields) + ".",
                "error",
            )
            return render_template(
                "checkout.html",
                items=items,
                subtotal=subtotal,
                shipping=shipping,
                total=total,
                form=request.form,
            )

        order_number = "HOV-" + datetime.now().strftime("%Y%m%d%H%M%S")
        created_at = datetime.now().isoformat(timespec="seconds")

        connection = get_db()

        cursor = connection.execute(
            """
            INSERT INTO orders (
                order_number,
                customer_name,
                email,
                phone,
                address,
                city,
                state,
                zip_code,
                shipping_method,
                payment_method,
                subtotal,
                shipping,
                total,
                payment_status,
                order_status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                order_number,
                request.form["customer_name"].strip(),
                request.form["email"].strip(),
                request.form.get("phone", "").strip(),
                request.form["address"].strip(),
                request.form["city"].strip(),
                request.form["state"].strip(),
                request.form["zip_code"].strip(),
                shipping_method,
                request.form.get("payment_method", "Test Card"),
                subtotal,
                shipping,
                total,
                "Test Payment Approved",
                "New",
                created_at,
            ),
        )

        order_id = cursor.lastrowid

        for item in items:
            connection.execute(
                """
                INSERT INTO order_items (
                    order_id,
                    product_id,
                    product_name,
                    color,
                    size,
                    quantity,
                    unit_price,
                    line_total
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    item["product"]["id"],
                    item["product"]["name"],
                    item["color"],
                    item["size"],
                    item["quantity"],
                    item["product"]["price"],
                    item["line_total"],
                ),
            )

        connection.commit()
        connection.close()

        session["cart"] = []
        session.modified = True

        return redirect(
            url_for("order_success", order_number=order_number)
        )

    return render_template(
        "checkout.html",
        items=items,
        subtotal=subtotal,
        shipping=shipping,
        total=total,
        form={},
    )


@app.route("/order-success/<order_number>")
def order_success(order_number):
    connection = get_db()

    order = connection.execute(
        "SELECT * FROM orders WHERE order_number = ?",
        (order_number,),
    ).fetchone()

    if not order:
        connection.close()
        return "Order not found", 404

    order_items = connection.execute(
        "SELECT * FROM order_items WHERE order_id = ?",
        (order["id"],),
    ).fetchall()

    connection.close()

    return render_template(
        "order_success.html",
        order=order,
        order_items=order_items,
    )


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        password = request.form.get("password", "")

        if password == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            flash("Welcome to the HOV Market dashboard.", "success")
            return redirect(url_for("admin_dashboard"))

        flash("Incorrect password.", "error")

    return render_template("admin/login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("admin_login"))


@app.route("/admin")
@admin_required
def admin_dashboard():
    connection = get_db()

    metrics = connection.execute(
        """
        SELECT
            COUNT(*) AS total_orders,
            COALESCE(SUM(total), 0) AS total_revenue,
            COALESCE(AVG(total), 0) AS average_order_value,
            SUM(CASE WHEN order_status = 'New' THEN 1 ELSE 0 END) AS new_orders
        FROM orders
        """
    ).fetchone()

    recent_orders = connection.execute(
        """
        SELECT *
        FROM orders
        ORDER BY id DESC
        LIMIT 8
        """
    ).fetchall()

    low_stock_products = connection.execute(
        """
        SELECT *
        FROM products
        WHERE active = 1 AND stock <= 20
        ORDER BY stock ASC
        LIMIT 6
        """
    ).fetchall()

    connection.close()

    return render_template(
        "admin/dashboard.html",
        metrics=metrics,
        recent_orders=recent_orders,
        low_stock_products=low_stock_products,
    )


@app.route("/admin/orders")
@admin_required
def admin_orders():
    connection = get_db()

    orders = connection.execute(
        """
        SELECT *
        FROM orders
        ORDER BY id DESC
        """
    ).fetchall()

    connection.close()

    return render_template("admin/orders.html", orders=orders)


@app.post("/admin/orders/<int:order_id>/status")
@admin_required
def update_order_status(order_id):
    status = request.form.get("order_status", "New")

    allowed_statuses = {
        "New",
        "Paid",
        "Processing",
        "Ready for Pickup",
        "Shipped",
        "Delivered",
        "Cancelled",
        "Refunded",
    }

    if status not in allowed_statuses:
        flash("That order status is not valid.", "error")
        return redirect(url_for("admin_orders"))

    connection = get_db()
    connection.execute(
        "UPDATE orders SET order_status = ? WHERE id = ?",
        (status, order_id),
    )
    connection.commit()
    connection.close()

    flash("The order status was updated.", "success")
    return redirect(url_for("admin_orders"))


with app.app_context():
    init_db()


if __name__ == "__main__":
    app.run(debug=True, port=5055)
