from flask import Flask, render_template, request, send_file, jsonify
import yt_dlp
import tempfile
import os
import uuid

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/download', methods=['POST'])
def download_video():
    url = request.form.get('url')
    if not url:
        return jsonify({"error": "Please enter a valid YouTube URL"}), 400

    try:
        # create a temporary folder for this download
        temp_dir = tempfile.gettempdir()
        file_id = str(uuid.uuid4())
        output_path = os.path.join(temp_dir, f"{file_id}.mp4")

        # yt_dlp options: merge best video+audio into mp4
        ydl_opts = {
            'format': 'bestvideo+bestaudio/best',
            'merge_output_format': 'mp4',
            'outtmpl': output_path,
            'quiet': True
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        # stream to user browser, then auto-delete
        response = send_file(output_path, as_attachment=True, download_name='video.mp4')

        @response.call_on_close
        def cleanup():
            try:
                if os.path.exists(output_path):
                    os.remove(output_path)
            except Exception as e:
                print("Cleanup error:", e)

        return response

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)
