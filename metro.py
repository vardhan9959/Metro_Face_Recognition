from flask import Flask, request, jsonify, render_template
import face_recognition
import os
import time
from pymongo import MongoClient

class FaceRecognitionApp:
    def __init__(self):
        self.app = Flask(__name__)
        self.mongo_client = MongoClient('mongodb+srv://chkeshavardhan:Amma%409676@cluster0.rvsrv.mongodb.net/')  # Replace with your connection string if using Atlas
        self.db = self.mongo_client['face_recognition_db']  # Database name
        self.collection = self.db['face_data']  # Collection name

        self.known_face_encodings = []
        self.known_face_names = []

        self.load_known_faces()
        self.setup_routes()

    def load_known_faces(self):
        # Load known faces from the specified directory
        for filename in os.listdir('known_faces'):
            if filename.endswith('.jpg') or filename.endswith('.png'):
                image = face_recognition.load_image_file(f'known_faces/{filename}')
                encoding = face_recognition.face_encodings(image)[0]
                self.known_face_encodings.append(encoding)
                self.known_face_names.append(os.path.splitext(filename)[0])  # Use filename as name

                # Save face data to MongoDB
                self.collection.insert_one({
                    "name": os.path.splitext(filename)[0],
                    "encoding": encoding.tolist()  # Convert numpy array to list for storage
                })

    def setup_routes(self):
        @self.app.route('/')
        def index():
            return render_template('index.html')

        @self.app.route('/api/generate_id', methods=['POST'])
        def generate_id():
            data = request.json
            name = data.get('name')
            email = data.get('email')

            if not name or not email:
                return jsonify({"error": "Name and email are required."}), 400

            unique_id = f"{name.replace(' ', '_')}_{int(time.time())}"
            return jsonify({"generated_id": unique_id})

        @self.app.route('/api/passenger_details', methods=['POST'])
        def passenger_details():
            data = request.json
            selected_pass = data.get('pass_type')

            if not selected_pass:
                return jsonify({"error": "Pass type is required."}), 400

            return jsonify({"message": f"You have selected the {selected_pass.capitalize()}."})

        @self.app.route('/api/cancel_pass', methods=['POST'])
        def cancel_pass():
            data = request.json
            pass_type = data.get('pass_type')

            if not pass_type:
                return jsonify({"error": "Pass type is required."}), 400

            # Logic for cancellation can be added here
            return jsonify({"message": f"The {pass_type.capitalize()} has been cancelled."})

        @self.app.route('/upload', methods=['POST'])
        def upload_image():
            if 'file' not in request.files:
                return jsonify({"error": "No file part"}), 400
            
            file = request.files['file']
            if file.filename == '':
                return jsonify({"error": "No selected file"}), 400
            
            # Check if the uploaded file is an image
            if file.filename.endswith(('.jpg', '.png')):
                img = face_recognition.load_image_file(file)
                
                # Find all the faces in the uploaded image
                face_locations = face_recognition.face_locations(img)
                face_encodings = face_recognition.face_encodings(img, face_locations)
                results = []
                known_faces_found = False
                
                for face_encoding in face_encodings:
                    matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding)

                    # Check for matches
                    if True in matches:
                        first_match_index = matches.index(True)
                        name = self.known_face_names[first_match_index]
                        results.append(name)
                        known_faces_found = True  # At least one known face was found
                    else:
                        results.append("Unknown")  # No match found

                # Prepare response message
                if known_faces_found:
                    return jsonify({"message": "Known face", "face_identifications": results})
                else:
                    return jsonify({"message": "Unknown face", "face_identifications": results})

            else:
                return jsonify({"error": "Unsupported file type."}), 400

    def run(self):
        """Run the Flask app."""
        self.app.run(debug=True)

def create_app():
    """Create and configure the Flask application."""
    app_instance = FaceRecognitionApp()
    return app_instance


app_instance = create_app()
app_instance.run()
