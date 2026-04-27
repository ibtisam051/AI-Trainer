import mimetypes
import os
from flask import Flask, render_template, Response, request, redirect, url_for
from werkzeug.utils import secure_filename

import camera
from camera import Video

app = Flask(__name__)
app.secret_key = 'ai-trainer-secret-key'  # Required for session management

# Ensure upload folder exists
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route('/')
def index():
    return render_template(
        'index.html',
        current_exercise=camera.current_exercise,
        current_count=camera.exercise_counters[camera.current_exercise]['count']
    )


def gen(camera):
    while True:
        frame = camera.get_frame()

        # ✅ Handle video end or errors
        if frame is None:
            break

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')


# ✅ Webcam OR video file via URL param
@app.route('/video')
def video():
    video_path = request.args.get('file')

    if video_path:
        return Response(gen(Video(video_path)),
                        mimetype='multipart/x-mixed-replace; boundary=frame')
    else:
        return Response(gen(Video(0)),
                        mimetype='multipart/x-mixed-replace; boundary=frame')


# ✅ Upload video file
@app.route('/upload', methods=['POST'])
def upload():
    file = request.files.get('file')

    if file and file.filename != "":
        filename = secure_filename(file.filename)
        path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(path)

        return Response(gen(Video(path)),
                        mimetype='multipart/x-mixed-replace; boundary=frame')

    return "No file uploaded"


# ✅ Set exercise type
@app.route('/set_exercise', methods=['POST'])
def set_exercise():
    exercise = request.form.get('exercise')
    if exercise in ['bicep_curls', 'push_ups', 'squats', 'shoulder_press']:
        camera.current_exercise = exercise
    return redirect(url_for('index'))


# ✅ Reset exercise counter
@app.route('/reset', methods=['POST'])
def reset_counter():
    camera.exercise_counters[camera.current_exercise]['count'] = 0
    camera.exercise_counters[camera.current_exercise]['pos'] = None
    return redirect(url_for('index'))


if __name__ == "__main__":
    app.run(debug=True)