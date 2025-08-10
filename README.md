# Flask + MySQL eCommerce Starter

This project is a minimal **production-ready starter** for an eCommerce website:
- Frontend: HTML, CSS, JavaScript (vanilla)
- Backend: Python + Flask (REST endpoints + template pages)
- Database: MySQL (SQL schema included)

## Features included
- Product listing, product detail
- Cart endpoints (client-side cart + API support)
- Admin panel (product CRUD, order list)
- User authentication (simple register/login)
- Multiple images support (file upload to `static/uploads/`)
- Basic Stripe / payment integration points (no keys included)
- MySQL schema and sample seed
- README with setup & deploy instructions

## Quick setup (local)
1. Install Python 3.10+ and MySQL.
2. Create & activate a virtualenv:
   ```bash
   python -m venv venv
   source venv/bin/activate   # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```
3. Create MySQL database and user. Example:
   ```sql
   CREATE DATABASE shopdb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   CREATE USER 'shopuser'@'localhost' IDENTIFIED BY 'shop_pass';
   GRANT ALL PRIVILEGES ON shopdb.* TO 'shopuser'@'localhost';
   FLUSH PRIVILEGES;
   ```
4. Copy `.env.example` to `.env` and set your DB URI and SECRET_KEY:
   ```
   SECRET_KEY=change-me
   DATABASE_URL=mysql+pymysql://shopuser:shop_pass@localhost:3306/shopdb
   ```
5. Initialize DB (the project uses SQLAlchemy; you may run the provided SQL file):
   ```bash
   mysql -u shopuser -p shopdb < database/schema.sql
   ```
6. Run the app:
   ```bash
   export FLASK_APP=backend/app.py
   export FLASK_ENV=development
   flask run
   ```
   Or:
   ```bash
   python -m backend.app
   ```

## Deploy notes
- Use Render, Railway, or similar. Set environment variables:
  - SECRET_KEY
  - DATABASE_URL (MySQL remote connection string)
  - STRIPE_SECRET_KEY (if integrating Stripe)
- Ensure `static/uploads` is writable. For production, use S3 or other object storage for images.

## What to customize next
- Add payment gateway credentials and server-side webhook handling.
- Replace the file-upload storage with S3 (recommended).
- Harden authentication & admin access checks (use roles & permissions).
- Add unit tests & CI pipeline.

Enjoy! If you want, I can now customize this starter to add Stripe or bKash integration, or produce a Render deployment guide with exact steps.
