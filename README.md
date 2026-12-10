# 🛒 CampusCart – Your Campus. Your Marketplace.

A Flask-based student e-commerce marketplace that connects campus buyers and sellers through a simple, secure and convenient online shopping experience.

CampusCart allows students to list products, discover items, manage shopping carts, place orders and track deliveries, while administrators manage product approvals and platform orders.

---

## 🌟 Features

### 👤 User Management
- User registration and login.
- Buyer and seller roles.
- Profile management.
- Secure password hashing.
- Session-based authentication.

### 🛍️ Buyer Features
- Browse approved products.
- View product details and images.
- Add products to cart.
- Manage cart quantities.
- Checkout and place orders.
- View order history.
- Track order status.

### 🏪 Seller Features
- Create product listings.
- Upload product images.
- Edit and manage products.
- Submit products for admin approval.
- View customer orders.
- Update individual order fulfillment statuses.
- Track seller earnings.

### 🛡️ Admin Features
- Admin dashboard.
- View platform statistics.
- Review pending product listings.
- Approve or reject products.
- Manage platform orders.
- Monitor marketplace activity.

### 💰 Commission System
- Platform commission: 5%.
- Seller earnings: 95% of the product amount.
- Automatic commission calculation during checkout.
- Order-level commission records.

### 💳 Checkout
- Cash on Delivery option.
- Mock online payment option for demonstration.
- Order confirmation.
- Delivery charge calculation.

> **Note:** The mock online payment option is for demonstration purposes only. No real payment gateway or money transfer is implemented.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML5, CSS3, JavaScript |
| Database | MySQL |
| ORM | Flask-SQLAlchemy |
| Authentication | Flask-Bcrypt, Flask Sessions |
| Database Driver | PyMySQL |
| Configuration | Python Dotenv |
| Image Processing | Pillow |
| Version Control | Git, GitHub |
| Deployment | Gunicorn, Render |

---

## 📂 Project Structure

```text
CampusCart/
│
├── models/
│   ├── __init__.py
│   ├── user.py
│   ├── profile.py
│   ├── category.py
│   ├── product.py
│   ├── cart.py
│   └── order.py
│
├── routes/
│   ├── __init__.py
│   ├── auth.py
│   ├── dashboard.py
│   ├── profile.py
│   ├── products.py
│   ├── cart.py
│   ├── checkout.py
│   ├── orders.py
│   └── admin.py
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── profile.html
│   ├── browse_products.html
│   ├── product_details.html
│   ├── cart.html
│   ├── checkout.html
│   ├── my_orders.html
│   ├── seller_orders.html
│   └── ...
│
├── static/
│   ├── css/
│   ├── js/
│   ├── images/
│   └── uploads/
│
├── app.py
├── config.py
├── extensions.py
├── create_admin.py
├── requirements.txt
├── .env
└── .gitignore
```

---

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/JeyKishore/CampusCart.git
cd CampusCart
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

Create a MySQL database:

```sql
CREATE DATABASE campuscart;
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your_secret_key

DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=campuscart
```

Replace the example values with your own credentials.

**Never upload your `.env` file to GitHub.**

### 6. Run the application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000/
```

---

## 💡 Business Model

CampusCart uses a simple commission-based marketplace model.

| Component | Percentage |
|---|---:|
| Platform Commission | 5% |
| Seller Earnings | 95% |

Example:

For a product worth ₹1,000:

- Product amount: ₹1,000
- Platform commission: ₹50
- Seller earnings: ₹950

---

## 🔐 Security Considerations

- Password hashing.
- Environment-based configuration.
- Role-based access control.
- Server-side form validation.
- Restricted product approval workflow.
- Protected seller and admin routes.
- Uploaded files excluded from Git tracking.

---

## 🚀 Future Enhancements

- Integration with Razorpay or another real payment gateway.
- Email and SMS notifications.
- Product reviews and ratings.
- Wishlist functionality.
- Advanced product search and filtering.
- Analytics dashboard.
- Cloud-based image storage.
- Mobile application.

---

## 👨‍💻 Developer

**JEY KISHORE K**

B.Tech – Artificial Intelligence and Data Science

LinkedIn : https://www.linkedin.com/in/jey-kishore-k

GitHub: https://github.com/JeyKishore

Portfolio: https://jeykishorek.netlify.app

---

## 📄 License

This project is developed for educational and portfolio purposes.