import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template
from flask_mysqldb import MySQL

load_dotenv(override=True)

app = Flask(__name__)

# Conexion a la BD
app.config['MYSQL_HOST'] = os.environ['DB_HOST']
app.config['MYSQL_USER']= os.environ['DB_USER']
app.config['MYSQL_PASSWORD'] = os.environ['DB_PASSWORD']
app.config['MYSQL_DB'] = os.environ['DB_NAME']
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

mysql = MySQL(app)

@app.route('/')
def inicio():
    #return f"Conexion  BD biblioteca funcionando!!!!"
    return jsonify({"mensaje":"API Biblioteca funcionando"})


if __name__ == '__main__':
    app.run(debug=True)    