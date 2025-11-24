"""
Minimal Flask Test App - Verify production deployment works
Runs on port 5001 (other app on different port)
"""

from flask import Flask, jsonify
from datetime import datetime
import sys
from pathlib import Path

app = Flask(__name__)

@app.route('/')
def home():
    """Landing page."""
    return """
    <html>
    <head><title>ETL Studio - Test Deployment</title></head>
    <body style="font-family: Arial; max-width: 800px; margin: 50px auto; padding: 20px;">
        <h1>✅ ETL Studio - Test Deployment Successful!</h1>
        <p>This is a minimal test page to verify deployment works.</p>
        
        <h2>Server Info:</h2>
        <ul>
            <li>Python version: {python_version}</li>
            <li>Server time: {server_time}</li>
            <li>App running on port: 5001</li>
        </ul>
        
        <h2>Test Endpoints:</h2>
        <ul>
            <li><a href="/api/health">/api/health</a> - Health check (JSON)</li>
            <li><a href="/api/info">/api/info</a> - System info (JSON)</li>
        </ul>
        
        <h2>Next Steps:</h2>
        <ol>
            <li>✅ Deployment successful</li>
            <li>✅ Port 5001 accessible</li>
            <li>✅ No conflict with existing app</li>
            <li>⏳ Ready for full ETL Studio deployment</li>
        </ol>
    </body>
    </html>
    """.format(
        python_version=sys.version,
        server_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

@app.route('/api/health')
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "ok",
        "service": "ETL Studio Test",
        "timestamp": datetime.now().isoformat(),
        "version": "0.1-test"
    })

@app.route('/api/info')
def info():
    """System information endpoint."""
    return jsonify({
        "python_version": sys.version,
        "python_path": sys.executable,
        "working_directory": str(Path.cwd()),
        "port": 5001,
        "timestamp": datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("="*60)
    print("ETL STUDIO - TEST DEPLOYMENT")
    print("="*60)
    print(f"Python: {sys.version}")
    print(f"Starting Flask on http://0.0.0.0:5001")
    print(f"Test URL: http://37.97.190.49:5001")
    print("")
    print("Press CTRL+C to stop")
    print("="*60)
    
    # Run on all interfaces, port 5001
    app.run(host='0.0.0.0', port=5001, debug=False)
