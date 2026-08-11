from flask import Flask
import redis
import os

app = Flask(__name__)
# Connects to Redis using an environment variable
redis_host = os.getenv('REDIS_HOST', 'redis')
r = redis.Redis(host=redis_host, port=6379, db=0, socket_timeout=2)

@app.route('/')
def hello():
    try:
        r.incr('hits')
        hits = r.get('hits').decode('utf-8')
        return f"Hello! This page has been viewed {hits} times.\n"
    except Exception as e:
        return f"Database connection failed: {e}\n", 500

@app.route('/health')
def health():
    try:
        r.ping() # Verifies database connection
        return "OK", 200
    except Exception:
        return "Unhealthy", 503

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)