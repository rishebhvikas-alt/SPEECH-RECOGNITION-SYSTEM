from flask import Flask, request, render_template, jsonify
import speech_recognition as sr
import os
import tempfile

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/transcribe', methods=['POST'])
def transcribe():
    if 'audio_file' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    file = request.files['audio_file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if file:
        # Save to a temporary file
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, file.filename)
        file.save(temp_path)

        recognizer = sr.Recognizer()
        
        try:
            with sr.AudioFile(temp_path) as source:
                audio_data = recognizer.record(source)
                # Using Google Web Speech API
                text = recognizer.recognize_google(audio_data)
                
            os.remove(temp_path)
            return jsonify({'text': text})
        
        except sr.UnknownValueError:
            os.remove(temp_path)
            return jsonify({'error': 'Speech Recognition could not understand audio'}), 400
        except sr.RequestError as e:
            os.remove(temp_path)
            return jsonify({'error': f'Could not request results from Google Speech Recognition service; {e}'}), 500
        except Exception as e:
            os.remove(temp_path)
            return jsonify({'error': f'Error processing audio: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)
    
