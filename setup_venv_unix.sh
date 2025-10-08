
#!/usr/bin/env bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
echo
echo "(Opcional) criar superuser: python manage.py createsuperuser"
echo "Arrancar: python manage.py runserver"
