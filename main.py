# type: ignore
import os
from datetime import date, timedelta
import MySQLdb
from dotenv import load_dotenv
from flask import Flask, request, jsonify, send_from_directory
from flask.json.provider import DefaultJSONProvider
from flask_mysqldb import MySQL
from flask_jwt_extended import JWTManager, create_access_token, jwt_required
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv(override=True)

app = Flask(__name__, static_folder=None)


class FechaJSON(DefaultJSONProvider):
    """Envia las fechas como AAAA-MM-DD."""
    @staticmethod
    def default(o):
        if isinstance(o, date):
            return o.isoformat()
        return DefaultJSONProvider.default(o)


app.json = FechaJSON(app)

# Conexion a la base de datos desde variables de entorno
app.config["MYSQL_HOST"] = os.environ.get("DB_HOST", "127.0.0.1")
app.config["MYSQL_PORT"] = int(os.environ.get("DB_PORT", 3307))
app.config["MYSQL_USER"] = os.environ.get("DB_USER", "root")
app.config["MYSQL_PASSWORD"] = os.environ.get("DB_PASSWORD", "")
app.config["MYSQL_DB"] = os.environ.get("DB_NAME", "concurso_innovacion")
app.config["MYSQL_CURSORCLASS"] = "DictCursor"
app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET", "clave_secreta_del_concurso_de_innovacion_2026")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=2)

mysql = MySQL(app)
jwt = JWTManager(app)


# Errores en formato {"error": ...}, que es lo que lee app.js
@jwt.unauthorized_loader
def sin_token(motivo):
    return jsonify({"error": "Debe iniciar sesion"}), 401


@jwt.invalid_token_loader
def token_invalido(motivo):
    return jsonify({"error": "Token invalido"}), 401


@jwt.expired_token_loader
def token_expirado(cabecera, contenido):
    return jsonify({"error": "La sesion expiro"}), 401


@app.errorhandler(MySQLdb.Error)
def error_bd(excepcion):
    app.logger.error(excepcion)
    return jsonify({"error": "Error en la base de datos"}), 400


@app.route("/")
def inicio():
    return send_from_directory(app.root_path, "index.html")


@app.route("/<any(css, js):carpeta>/<path:archivo>")
def archivos_estaticos(carpeta, archivo):
    return send_from_directory(os.path.join(app.root_path, carpeta), archivo)


@app.route("/api/login", methods=["POST"])
def login():
    datos = request.get_json(silent=True) or {}
    username = datos.get("username")
    password = str(datos.get("password", ""))

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM usuario WHERE username = %s", (username,))
    usuario = cursor.fetchone()
    cursor.close()

    if not usuario or not check_password_hash(usuario["password_hash"], password):
        return jsonify({"error": "Credenciales incorrectas"}), 401

    token = create_access_token(identity=username)
    return jsonify({"access_token": token, "token": token}), 200


# ---------------- CONCURSOS ----------------
@app.route("/api/concursos", methods=["GET"])
def listar_concursos():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM concurso ORDER BY Id_concurso")
    filas = cursor.fetchall()
    cursor.close()
    return jsonify(filas), 200


@app.route("/api/concursos/<int:id>", methods=["GET"])
def obtener_concurso(id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM concurso WHERE Id_concurso = %s", (id,))
    fila = cursor.fetchone()
    cursor.close()
    if fila is None:
        return jsonify({"error": "Concurso no encontrado"}), 404
    return jsonify(fila), 200


@app.route("/api/concursos", methods=["POST"])
@jwt_required()
def crear_concurso():
    datos = request.get_json(silent=True) or {}
    nombre = datos.get("nombre")
    edicion = datos.get("edicion")

    if not nombre or edicion in (None, ""):
        return jsonify({"error": "Faltan campos: nombre, edicion"}), 400

    cursor = mysql.connection.cursor()
    cursor.execute(
        "INSERT INTO concurso (nombre, edicion) VALUES (%s, %s)",
        (nombre, edicion),
    )
    mysql.connection.commit()
    nuevo_id = cursor.lastrowid
    cursor.close()
    return jsonify({"mensaje": "Registro creado", "id": nuevo_id}), 201


@app.route("/api/concursos/<int:id>", methods=["PUT"])
@jwt_required()
def actualizar_concurso(id):
    datos = request.get_json(silent=True) or {}
    nombre = datos.get("nombre")
    edicion = datos.get("edicion")

    if not nombre or edicion in (None, ""):
        return jsonify({"error": "Faltan campos: nombre, edicion"}), 400

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT Id_concurso FROM concurso WHERE Id_concurso = %s", (id,))
    if cursor.fetchone() is None:
        cursor.close()
        return jsonify({"error": "No existe"}), 404

    cursor.execute(
        "UPDATE concurso SET nombre = %s, edicion = %s WHERE Id_concurso = %s",
        (nombre, edicion, id),
    )
    mysql.connection.commit()
    cursor.close()
    return jsonify({"mensaje": "Registro actualizado"}), 200


@app.route("/api/concursos/<int:id>", methods=["DELETE"])
@jwt_required()
def eliminar_concurso(id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT Id_concurso FROM concurso WHERE Id_concurso = %s", (id,))
    if cursor.fetchone() is None:
        cursor.close()
        return jsonify({"error": "No existe"}), 404

    cursor.execute("DELETE FROM concurso WHERE Id_concurso = %s", (id,))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"mensaje": "Registro eliminado"}), 200


# ---------------- EQUIPOS ----------------
@app.route("/api/equipos", methods=["GET"])
def listar_equipos():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM equipo ORDER BY Id_equipo")
    filas = cursor.fetchall()
    cursor.close()
    return jsonify(filas), 200


@app.route("/api/equipos/<int:id>", methods=["GET"])
def obtener_equipo(id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM equipo WHERE Id_equipo = %s", (id,))
    fila = cursor.fetchone()
    cursor.close()
    if fila is None:
        return jsonify({"error": "Equipo no encontrado"}), 404
    return jsonify(fila), 200


@app.route("/api/equipos", methods=["POST"])
@jwt_required()
def crear_equipo():
    datos = request.get_json(silent=True) or {}
    propuesta = datos.get("propuesta")
    integrante_1 = datos.get("integrante_1")
    integrante_2 = datos.get("integrante_2") or None
    integrante_3 = datos.get("integrante_3") or None
    integrante_4 = datos.get("integrante_4") or None

    if not propuesta or not integrante_1:
        return jsonify({"error": "Faltan campos: propuesta, integrante_1"}), 400

    cursor = mysql.connection.cursor()
    cursor.execute(
        """INSERT INTO equipo (propuesta, integrante_1, integrante_2, integrante_3, integrante_4)
           VALUES (%s, %s, %s, %s, %s)""",
        (propuesta, integrante_1, integrante_2, integrante_3, integrante_4),
    )
    mysql.connection.commit()
    nuevo_id = cursor.lastrowid
    cursor.close()
    return jsonify({"mensaje": "Registro creado", "id": nuevo_id}), 201


@app.route("/api/equipos/<int:id>", methods=["PUT"])
@jwt_required()
def actualizar_equipo(id):
    datos = request.get_json(silent=True) or {}
    propuesta = datos.get("propuesta")
    integrante_1 = datos.get("integrante_1")
    integrante_2 = datos.get("integrante_2") or None
    integrante_3 = datos.get("integrante_3") or None
    integrante_4 = datos.get("integrante_4") or None

    if not propuesta or not integrante_1:
        return jsonify({"error": "Faltan campos: propuesta, integrante_1"}), 400

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT Id_equipo FROM equipo WHERE Id_equipo = %s", (id,))
    if cursor.fetchone() is None:
        cursor.close()
        return jsonify({"error": "No existe"}), 404

    cursor.execute(
        """UPDATE equipo
           SET propuesta = %s, integrante_1 = %s, integrante_2 = %s,
               integrante_3 = %s, integrante_4 = %s
           WHERE Id_equipo = %s""",
        (propuesta, integrante_1, integrante_2, integrante_3, integrante_4, id),
    )
    mysql.connection.commit()
    cursor.close()
    return jsonify({"mensaje": "Registro actualizado"}), 200


@app.route("/api/equipos/<int:id>", methods=["DELETE"])
@jwt_required()
def eliminar_equipo(id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT Id_equipo FROM equipo WHERE Id_equipo = %s", (id,))
    if cursor.fetchone() is None:
        cursor.close()
        return jsonify({"error": "No existe"}), 404

    cursor.execute("DELETE FROM equipo WHERE Id_equipo = %s", (id,))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"mensaje": "Registro eliminado"}), 200


# ---------------- EVALUACIONES ----------------
@app.route("/api/evaluaciones", methods=["GET"])
def listar_evaluaciones():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM evaluacion ORDER BY Id_evaluacion")
    filas = cursor.fetchall()
    cursor.close()
    return jsonify(filas), 200
@app.route("/api/evaluaciones/<int:id>", methods=["GET"])
def obtener_evaluacion(id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM evaluacion WHERE Id_evaluacion = %s", (id,))
    fila = cursor.fetchone()
    cursor.close()
    if fila is None:
        return jsonify({"error": "Evaluacion no encontrada"}), 404
    return jsonify(fila), 200


@app.route("/api/evaluaciones", methods=["POST"])
@jwt_required()
def crear_evaluacion():
    datos = request.get_json(silent=True) or {}
    evaluador = datos.get("evaluador")
    nota = datos.get("nota")

    if not evaluador or nota in (None, ""):
        return jsonify({"error": "Faltan campos: evaluador, nota"}), 400

    try:
        nota_num = int(nota)
        if not 0 <= nota_num <= 100:
            return jsonify({"error": "La nota debe estar entre 0 y 100"}), 400
    except (ValueError, TypeError):
        return jsonify({"error": "La nota debe ser un numero"}), 400

    cursor = mysql.connection.cursor()
    cursor.execute(
        "INSERT INTO evaluacion (evaluador, nota) VALUES (%s, %s)",
        (evaluador, nota_num),
    )
    mysql.connection.commit()
    nuevo_id = cursor.lastrowid
    cursor.close()
    return jsonify({"mensaje": "Registro creado", "id": nuevo_id}), 201


@app.route("/api/evaluaciones/<int:id>", methods=["PUT"])
@jwt_required()
def actualizar_evaluacion(id):
    datos = request.get_json(silent=True) or {}
    evaluador = datos.get("evaluador")
    nota = datos.get("nota")

    if not evaluador or nota in (None, ""):
        return jsonify({"error": "Faltan campos: evaluador, nota"}), 400

    try:
        nota_num = int(nota)
        if not 0 <= nota_num <= 100:
            return jsonify({"error": "La nota debe estar entre 0 y 100"}), 400
    except (ValueError, TypeError):
        return jsonify({"error": "La nota debe ser un numero"}), 400

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT Id_evaluacion FROM evaluacion WHERE Id_evaluacion = %s", (id,))
    if cursor.fetchone() is None:
        cursor.close()
        return jsonify({"error": "No existe"}), 404

    cursor.execute(
        "UPDATE evaluacion SET evaluador = %s, nota = %s WHERE Id_evaluacion = %s",
        (evaluador, nota_num, id),
    )
    mysql.connection.commit()
    cursor.close()
    return jsonify({"mensaje": "Registro actualizado"}), 200


@app.route("/api/evaluaciones/<int:id>", methods=["DELETE"])
@jwt_required()
def eliminar_evaluacion(id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT Id_evaluacion FROM evaluacion WHERE Id_evaluacion = %s", (id,))
    if cursor.fetchone() is None:
        cursor.close()
        return jsonify({"error": "No existe"}), 404

    cursor.execute("DELETE FROM evaluacion WHERE Id_evaluacion = %s", (id,))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"mensaje": "Registro eliminado"}), 200


# ---------------- REGISTROS (INSCRIPCIONES Y PRESENTACIONES) ----------------
@app.route("/api/registros", methods=["GET"])
def listar_registros():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM registro ORDER BY Id_registro")
    filas = cursor.fetchall()
    cursor.close()
    return jsonify(filas), 200


@app.route("/api/registros/<int:id>", methods=["GET"])
def obtener_registro(id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM registro WHERE Id_registro = %s", (id,))
    fila = cursor.fetchone()
    cursor.close()
    if fila is None:
        return jsonify({"error": "Registro no encontrado"}), 404
    return jsonify(fila), 200


@app.route("/api/registros", methods=["POST"])
@jwt_required()
def crear_registro():
    datos = request.get_json(silent=True) or {}
    id_concurso = datos.get("Id_concurso")
    id_equipo = datos.get("Id_equipo")
    fecha_inscripcion = datos.get("fecha_inscripcion")
    fecha_presentacion = datos.get("fecha_presentacion") or None
    id_evaluacion = datos.get("Id_evaluacion") or None

    if not id_concurso or not id_equipo or not fecha_inscripcion:
        return jsonify({"error": "Faltan campos obligatorios"}), 400

    cursor = mysql.connection.cursor()
    cursor.execute(
        """INSERT INTO registro (Id_concurso, Id_equipo, fecha_inscripcion, fecha_presentacion, Id_evaluacion)
           VALUES (%s, %s, %s, %s, %s)""",
        (id_concurso, id_equipo, fecha_inscripcion, fecha_presentacion, id_evaluacion),
    )
    mysql.connection.commit()
    nuevo_id = cursor.lastrowid
    cursor.close()
    return jsonify({"mensaje": "Registro creado", "id": nuevo_id}), 201


@app.route("/api/registros/<int:id>", methods=["PUT"])
@jwt_required()
def actualizar_registro(id):
    datos = request.get_json(silent=True) or {}
    id_concurso = datos.get("Id_concurso")
    id_equipo = datos.get("Id_equipo")
    fecha_inscripcion = datos.get("fecha_inscripcion")
    fecha_presentacion = datos.get("fecha_presentacion") or None
    id_evaluacion = datos.get("Id_evaluacion") or None

    if not id_concurso or not id_equipo or not fecha_inscripcion:
        return jsonify({"error": "Faltan campos obligatorios"}), 400

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT Id_registro FROM registro WHERE Id_registro = %s", (id,))
    if cursor.fetchone() is None:
        cursor.close()
        return jsonify({"error": "No existe"}), 404

    cursor.execute(
        """UPDATE registro
           SET Id_concurso = %s, Id_equipo = %s, fecha_inscripcion = %s,
               fecha_presentacion = %s, Id_evaluacion = %s
           WHERE Id_registro = %s""",
        (id_concurso, id_equipo, fecha_inscripcion, fecha_presentacion, id_evaluacion, id),
    )
    mysql.connection.commit()
    cursor.close()
    return jsonify({"mensaje": "Registro actualizado"}), 200


@app.route("/api/registros/<int:id>", methods=["DELETE"])
@jwt_required()
def eliminar_registro(id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT Id_registro FROM registro WHERE Id_registro = %s", (id,))
    if cursor.fetchone() is None:
        cursor.close()
        return jsonify({"error": "No existe"}), 404

    cursor.execute("DELETE FROM registro WHERE Id_registro = %s", (id,))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"mensaje": "Registro eliminado"}), 200


# ---------------- CONSULTAS Y REPORTES ----------------
@app.route("/api/consultas/clasificacion", methods=["GET"])
def clasificacion():
    concurso = request.args.get("concurso", type=int)
    cursor = mysql.connection.cursor()
    cursor.execute(
        """SELECT c.nombre AS concurso, c.edicion, e.propuesta, ev.evaluador, ev.nota
           FROM registro r
           INNER JOIN concurso c ON r.Id_concurso = c.Id_concurso
           INNER JOIN equipo e ON r.Id_equipo = e.Id_equipo
           INNER JOIN evaluacion ev ON r.Id_evaluacion = ev.Id_evaluacion
           WHERE c.Id_concurso = %s
           ORDER BY ev.nota DESC""",
        (concurso,),
    )
    filas = cursor.fetchall()
    cursor.close()
    return jsonify(filas), 200


@app.route("/api/consultas/participantes", methods=["GET"])
def participantes():
    concurso = request.args.get("concurso", type=int)
    cursor = mysql.connection.cursor()
    cursor.execute(
        """SELECT e.propuesta,
                  CONCAT_WS(', ', e.integrante_1, e.integrante_2,
                            e.integrante_3, e.integrante_4) AS integrantes,
                  r.fecha_inscripcion, r.fecha_presentacion, ev.nota
           FROM registro r
           INNER JOIN equipo e ON r.Id_equipo = e.Id_equipo
           LEFT JOIN evaluacion ev ON r.Id_evaluacion = ev.Id_evaluacion
           WHERE r.Id_concurso = %s
           ORDER BY e.propuesta""",
        (concurso,),
    )
    filas = cursor.fetchall()
    cursor.close()
    return jsonify(filas), 200
@app.route("/api/consultas/resumen", methods=["GET"])
def resumen():
    cursor = mysql.connection.cursor()
    cursor.execute(
        """SELECT c.nombre AS concurso, c.edicion,
                  COUNT(r.Id_registro) AS inscritos,
                  COUNT(ev.Id_evaluacion) AS evaluados,
                  ROUND(AVG(ev.nota), 2) AS promedio,
                  MAX(ev.nota) AS maxima, MIN(ev.nota) AS minima
           FROM concurso c
           LEFT JOIN registro r ON r.Id_concurso = c.Id_concurso
           LEFT JOIN evaluacion ev ON r.Id_evaluacion = ev.Id_evaluacion
           GROUP BY c.Id_concurso, c.nombre, c.edicion"""
    )
    filas = cursor.fetchall()
    cursor.close()
    return jsonify(filas), 200


def crear_admin_si_no_existe():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT Id_usuario FROM usuario LIMIT 1")
    if cursor.fetchone() is None:
        cursor.execute(
            "INSERT INTO usuario (username, password_hash) VALUES (%s, %s)",
            ("admin", generate_password_hash("admin123")),
        )
        mysql.connection.commit()
    cursor.close()


if __name__ == "__main__":
    with app.app_context():
        crear_admin_si_no_existe()
    app.run(debug=False, port=5000)