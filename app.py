import os
import time
import cv2
import random
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Define paths
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def simulate_deepfake_detection(video_path):
    """
    Simulates a deepfake detection model using probability logic.
    In a real-world scenario, this would load a pre-trained Keras/PyTorch model,
    extract frames, run predictions, and average the results.
    """
    try:
        # Open the video to simulate processing and check if it's readable
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return None, None
            
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        # Simulate processing time based on video length (capped for better UX)
        duration = frame_count / fps if fps > 0 else 5
        processing_time = min(duration * 0.1, 3.0) 
        time.sleep(processing_time)
        
        # Random probability logic to simulate prediction
        # We give a slight bias so we see both REAL and FAKE results in tests.
        is_fake_prob = random.random()
        
        if is_fake_prob > 0.5:
            prediction = "FAKE"
            # Confidence score between 60.0% and 99.9%
            confidence = round(random.uniform(60.0, 99.9), 2)
        else:
            prediction = "REAL"
            # Confidence score between 60.0% and 99.9%
            confidence = round(random.uniform(60.0, 99.9), 2)
            
        cap.release()
        return prediction, confidence
    except Exception as e:
        print(f"Error during processing: {e}")
        return None, None

@app.route('/api/detect', methods=['POST'])
def detect_video():
    if 'video' not in request.files:
        return jsonify({'error': 'No video file part in the request'}), 400
        
    file = request.files['video']
    
    if file.filename == '':
        return jsonify({'error': 'No video selected for uploading'}), 400
        
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process the video
        prediction, confidence = simulate_deepfake_detection(filepath)
        
        # Cleanup uploaded file after processing
        try:
            os.remove(filepath)
        except OSError:
            pass
            
        if prediction is None:
            return jsonify({'error': 'Failed to process video'}), 500
            
        return jsonify({
            'prediction': prediction,
            'confidence': confidence,
            'message': 'Analysis complete'
        }), 200
    else:
        return jsonify({'error': 'Allowed video types are .mp4, .avi, .mov, .mkv'}), 400

if __name__ == '__main__':
    print("Starting Deepfake Detection Server...")
    app.run(debug=True, port=5000)
