web: gunicorn --timeout 300 --workers 2 --worker-class sync --bind 0.0.0.0:$PORT --log-level info --access-logfile - --error-logfile - web.app:app
