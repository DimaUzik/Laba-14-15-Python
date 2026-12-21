"""Точка входу: python src/run.py"""
from shortener.app import create_app

if __name__ == "__main__":
    create_app().run(debug=True)
