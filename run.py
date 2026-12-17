"""Punto de entrada. Ejecuta:  python run.py  y abre http://127.0.0.1:5000"""
from meubem import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
