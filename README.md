**codigos para descargar dependencias, ingresarlos en un cmd con el env o venv activados :**
pip install Flask
pip install flask python-dotenv
pip install flask pymysql
pip install Flask Flask-JWT-Extended
**¿como ejecutar las migraciones?, de ser necesario cambiar la ruta de mysql y el puerto (ademas de la conexion a la BD en el codigo de main.py) por el que se tenga en el equipo :**
c:\xampp\mysql\bin\mysql.exe -u root -h 127.0.0.1 -p 3307 < database.sql
**correr el servidor ingresando el siguiente codigo en cmd :**
python main.py
**o alternativamente :**
py main.py
