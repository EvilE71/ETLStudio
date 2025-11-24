"""
ETL Studio - Main Application Entry Point
A visual ETL tool for Excel file processing and transformation
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import logging
from pathlib import Path
import os

# Import ETL modules
from etl.excel_analyzer import ExcelAnalyzer
from etl.template_engine import TemplateEngine
from etl.transformation_engine import TransformationEngine
from etl.job_manager import JobManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('../logs/etl_studio.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = Path('../data/uploads')
TEMPLATE_FOLDER = Path('../data/templates')
PROCESSED_FOLDER = Path('../data/processed')

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# Initialize ETL components
excel_analyzer = ExcelAnalyzer()
template_engine = TemplateEngine(TEMPLATE_FOLDER)
transformation_engine = TransformationEngine()
job_manager = JobManager()


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'ETL Studio'})


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Upload Excel file for processing"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
            return jsonify({'error': 'Invalid file type. Only Excel/CSV files allowed'}), 400
        
        # Save file
        filepath = UPLOAD_FOLDER / file.filename
        file.save(filepath)
        
        # Analyze file structure
        analysis = excel_analyzer.analyze(filepath)
        
        logger.info(f"File uploaded and analyzed: {file.filename}")
        return jsonify({
            'message': 'File uploaded successfully',
            'filename': file.filename,
            'analysis': analysis
        })
    
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/templates', methods=['GET'])
def list_templates():
    """List available ETL templates"""
    try:
        templates = template_engine.list_templates()
        return jsonify({'templates': templates})
    except Exception as e:
        logger.error(f"Template listing error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/templates/<template_name>', methods=['GET'])
def get_template(template_name):
    """Get specific template details"""
    try:
        template = template_engine.get_template(template_name)
        return jsonify(template)
    except Exception as e:
        logger.error(f"Template retrieval error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/jobs', methods=['POST'])
def create_job():
    """Create new ETL job"""
    try:
        job_config = request.json
        job_id = job_manager.create_job(job_config)
        
        logger.info(f"Job created: {job_id}")
        return jsonify({
            'message': 'Job created successfully',
            'job_id': job_id
        })
    
    except Exception as e:
        logger.error(f"Job creation error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/jobs/<job_id>', methods=['GET'])
def get_job_status(job_id):
    """Get job status and results"""
    try:
        status = job_manager.get_status(job_id)
        return jsonify(status)
    except Exception as e:
        logger.error(f"Job status error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/jobs/<job_id>/execute', methods=['POST'])
def execute_job(job_id):
    """Execute ETL job"""
    try:
        result = job_manager.execute(job_id)
        logger.info(f"Job executed: {job_id}")
        return jsonify(result)
    except Exception as e:
        logger.error(f"Job execution error: {str(e)}")
        return jsonify({'error': str(e)}), 500


# Data Validation Endpoints (S4M Review Workflow)
@app.route('/api/validation/create', methods=['POST'])
def create_validation_session():
    """Create validation session for S4M review"""
    try:
        from etl.data_validation_manager import create_user_validation_session
        
        data = request.json
        client = data.get('client', 'tata')
        
        result = create_user_validation_session(client)
        
        logger.info(f"Validation session created: {result['session_id']}")
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Validation session creation error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/validation/<session_id>', methods=['GET'])
def get_validation_session(session_id):
    """Get validation session for UI display"""
    try:
        from etl.data_validation_manager import DataValidationManager
        
        client = request.args.get('client', 'tata')
        pipeline = request.args.get('pipeline', 'users')
        
        validator = DataValidationManager(client, pipeline)
        ui_data = validator.export_for_ui_review(session_id)
        
        return jsonify(ui_data)
    
    except Exception as e:
        logger.error(f"Validation session retrieval error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/validation/<session_id>/apply', methods=['POST'])
def apply_validation_decisions(session_id):
    """Apply S4M decisions to validation session"""
    try:
        from etl.data_validation_manager import DataValidationManager
        
        data = request.json
        client = data.get('client', 'tata')
        pipeline = data.get('pipeline', 'users')
        decisions = data.get('decisions', [])
        
        validator = DataValidationManager(client, pipeline)
        updated_session = validator.apply_s4m_decisions(session_id, decisions)
        
        logger.info(f"Applied {len(decisions)} decisions to session {session_id}")
        return jsonify({
            'message': 'Decisions applied successfully',
            'session': updated_session
        })
    
    except Exception as e:
        logger.error(f"Decision application error: {str(e)}")
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    # Ensure directories exist
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    TEMPLATE_FOLDER.mkdir(parents=True, exist_ok=True)
    PROCESSED_FOLDER.mkdir(parents=True, exist_ok=True)
    
    logger.info("Starting ETL Studio server...")
    app.run(host='0.0.0.0', port=5001, debug=True)
