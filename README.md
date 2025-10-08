
# TDV Costs — Plataforma Django (Bundle)

Este bundle inclui o **projeto Django**, templates HTML e **scripts de setup de venv**.
Por questões de compatibilidade, **não incluímos a venv binária**, mas fornecemos scripts para a criar em 1 passo.

## Setup no Windows
```bat
setup_venv_windows.bat
python manage.py createsuperuser  (opcional)
python manage.py loaddata  # se tiver fixtures, ou:
python manage.py load_sample  # carrega dados de exemplo
python manage.py runserver
```

## Setup em macOS/Linux
```bash
chmod +x setup_venv_unix.sh
./setup_venv_unix.sh
python manage.py createsuperuser    # opcional
python manage.py load_sample        # dados de exemplo
python manage.py runserver
```

## URLs úteis
- Admin: /admin
- Templates: /api/reservations/<code>/cost/ (API), /reservations/ (lista), /clients/1/ (resumo cliente)
