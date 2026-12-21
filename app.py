import os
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
import mysql.connector
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
@app.context_processor
def inject_shop_name():
    return {"shop_name": app.config.get("SHOP_NAME", "DM Boutique🛍️")}

# S'assure que le dossier uploads existe
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


def get_db_connection():
  return mysql.connector.connect(
      host=app.config["DB_HOST"],
      user=app.config["DB_USER"],
      password=app.config["DB_PASSWORD"],
      database=app.config["DB_NAME"],
  )


def allowed_file(filename):
  return (
      "." in filename
      and filename.rsplit(".", 1)[1].lower()
      in app.config["ALLOWED_EXTENSIONS"]
  )


def login_required(f):
  @wraps(f)
  def decorated_function(*args, **kwargs):
    if "admin_id" not in session:
      flash(
          "Veuillez vous connecter pour accéder à l'espace admin.", "warning"
      )
      return redirect(url_for("login"))
    return f(*args, **kwargs)

  return decorated_function


# --- ROUTES PUBLIQUES ---


@app.route("/")
def index():
  conn = get_db_connection()
  cursor = conn.cursor(dictionary=True)

  cursor.execute("SELECT id, nom FROM categories ORDER BY nom ASC")
  categories = cursor.fetchall()

  cursor.execute("""
        SELECT p.*, c.nom AS categorie_nom
        FROM produits p
        JOIN categories c ON p.categorie_id = c.id
        ORDER BY p.cree_le DESC
    """)
  produits = cursor.fetchall()

  cursor.close()
  conn.close()
  return render_template("index.html", produits=produits, categories=categories)


@app.route("/confidentialite")
def confidentialite():
  return render_template("confidentialite.html")


# --- ROUTES ADMIN (SÉCURISÉES) ---


@app.route("/login", methods=["GET", "POST"])
def login():
  if request.method == "POST":
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM admins WHERE username = %s", (username,))
    admin = cursor.fetchone()
    cursor.close()
    conn.close()

    if admin and check_password_hash(admin["password_hash"], password):
      session["admin_id"] = admin["id"]
      session["admin_username"] = admin["username"]
      return redirect(url_for("admin"))
    else:
      flash("Nom d'utilisateur ou mot de passe incorrect.", "danger")

  return render_template("login.html")


@app.route("/logout")
def logout():
  session.clear()
  flash("Vous êtes déconnecté.", "info")
  return redirect(url_for("index"))


@app.route("/changer-mot-de-passe", methods=["GET", "POST"])
@login_required
def changer_mot_de_passe():
  if request.method == "POST":
    ancien_mdp = request.form.get("ancien_mdp", "")
    nouveau_mdp = request.form.get("nouveau_mdp", "")
    confirmer_mdp = request.form.get("confirmer_mdp", "")

    if len(nouveau_mdp) < 6:
      flash(
          "Le nouveau mot de passe doit contenir au moins 6 caractères.",
          "danger",
      )
      return redirect(url_for("changer_mot_de_passe"))

    if nouveau_mdp != confirmer_mdp:
      flash(
          "La confirmation ne correspond pas au nouveau mot de passe.",
          "danger",
      )
      return redirect(url_for("changer_mot_de_passe"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM admins WHERE id = %s", (session["admin_id"],))
    admin = cursor.fetchone()

    if admin and check_password_hash(admin["password_hash"], ancien_mdp):
      nouveau_hash = generate_password_hash(nouveau_mdp)
      cursor.execute(
          "UPDATE admins SET password_hash = %s WHERE id = %s",
          (nouveau_hash, session["admin_id"]),
      )
      conn.commit()
      cursor.close()
      conn.close()
      flash("Votre mot de passe a été mis à jour avec succès !✨", "success")
      return redirect(url_for("admin"))
    else:
      cursor.close()
      conn.close()
      flash("Mot de passe actuel incorrect.", "danger")

  return render_template("changer_mot_de_passe.html")


@app.route("/recuperation-admin", methods=["GET", "POST"])
def recuperation_admin():
  if request.method == "POST":
    username = request.form.get("username", "").strip()
    cle_secours = request.form.get("cle_secours", "").strip()
    nouveau_mdp = request.form.get("nouveau_mdp", "")

    if cle_secours != app.config["ADMIN_RECOVERY_KEY"]:
      flash(
          "Clé de secours invalide. Contactez l'administrateur technique.",
          "danger",
      )
      return redirect(url_for("recuperation_admin"))

    if len(nouveau_mdp) < 6:
      flash(
          "Le nouveau mot de passe doit contenir au moins 6 caractères.",
          "danger",
      )
      return redirect(url_for("recuperation_admin"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM admins WHERE username = %s", (username,))
    admin = cursor.fetchone()

    if admin:
      nouveau_hash = generate_password_hash(nouveau_mdp)
      cursor.execute(
          "UPDATE admins SET password_hash = %s WHERE id = %s",
          (nouveau_hash, admin["id"]),
      )
      conn.commit()
      cursor.close()
      conn.close()
      flash(
          "Mot de passe réinitialisé ! Vous pouvez maintenant vous connecter.",
          "success",
      )
      return redirect(url_for("login"))
    else:
      cursor.close()
      conn.close()
      flash("Compte admin introuvable.", "danger")

  return render_template("recuperation_admin.html")


@app.route("/admin", methods=["GET", "POST"])
@login_required
def admin():
  conn = get_db_connection()
  cursor = conn.cursor(dictionary=True)

  if request.method == "POST":
    nom = request.form.get("nom", "").strip()
    description = request.form.get("description", "").strip()
    prix = request.form.get("prix", "0").strip()
    devise = request.form.get("devise", "FC").strip()
    statut = request.form.get("statut", "disponible")
    categorie_id = request.form.get("categorie_id")

    image_url = None
    if "image" in request.files:
      file = request.files["image"]
      if file and file.filename and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)
        image_url = f"uploads/{filename}"

    if nom and prix and categorie_id:
      cursor.execute(
          """
                INSERT INTO produits (categorie_id, nom, description, prix, devise, statut, image_url)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
          (categorie_id, nom, description, prix, devise, statut, image_url),
      )
      conn.commit()
      flash("Produit ajouté avec succès !", "success")
      return redirect(url_for("admin"))

  cursor.execute("SELECT id, nom FROM categories ORDER BY nom ASC")
  categories = cursor.fetchall()

  cursor.execute("""
        SELECT p.*, c.nom AS categorie_nom
        FROM produits p
        JOIN categories c ON p.categorie_id = c.id
        ORDER BY p.cree_le DESC
    """)
  produits = cursor.fetchall()

  cursor.close()
  conn.close()
  return render_template("admin.html", produits=produits, categories=categories)


@app.route("/admin/supprimer/<int:produit_id>", methods=["POST"])
@login_required
def supprimer_produit(produit_id):
  conn = get_db_connection()
  cursor = conn.cursor()
  cursor.execute("DELETE FROM produits WHERE id = %s", (produit_id,))
  conn.commit()
  cursor.close()
  conn.close()
  flash("Produit supprimé.", "info")
  return redirect(url_for("admin"))

@app.route("/robots.txt")
def robots_txt():
    return app.send_static_file("robots.txt")

@app.after_request
def add_security_headers(response):
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response

if __name__ == "__main__":
  app.run(debug=True)