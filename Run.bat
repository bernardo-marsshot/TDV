@echo off
REM Cria e ativa venv, instala requisitos e faz migrate
python -m venv .venv
call .\.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver