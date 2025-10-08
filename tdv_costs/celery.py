
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tdv_costs.settings")
app = Celery("tdv_costs")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
