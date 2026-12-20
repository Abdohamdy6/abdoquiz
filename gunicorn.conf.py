import os

bind = f"0.0.0.0:{os.environ.get('PORT', '5000')}"
workers = int(os.environ.get("WEB_CONCURRENCY", "2"))
threads = int(os.environ.get("GUNICORN_THREADS", "4"))
worker_class = "gthread"
timeout = int(os.environ.get("GUNICORN_TIMEOUT", "90"))
keepalive = 5

# CRITICAL: PyMongo's MongoClient is NOT fork-safe.
# Keep preload_app = False so each worker imports app.py after forking.
preload_app = False

forwarded_allow_ips = "*"
accesslog = "-"
errorlog = "-"
