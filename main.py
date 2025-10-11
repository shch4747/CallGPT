from flask import Flask
from routes.call_routes import call_bp
from routes.stream_routes import stream_bp

app = Flask(__name__)

# Register Blueprints
app.register_blueprint(call_bp)
app.register_blueprint(stream_bp)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
