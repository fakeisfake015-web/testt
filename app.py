
from flask import Flask, request, render_template_string, send_from_directory
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = '/tmp/uploads'
app.config['MAX_CONTENT_LENGTH'] = 1 * 1024 * 1024  # 1MB max

# Create upload directory
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>Image Upload - Challenge 21</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f0f0f0;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
        }
        .upload-form {
            margin: 20px 0;
        }
        input[type="file"] {
            margin: 10px 0;
        }
        button {
            background-color: #4CAF50;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
        }
        button:hover {
            background-color: #45a049;
        }
        .message {
            margin: 20px 0;
            padding: 15px;
            border-radius: 5px;
        }
        .success {
            background-color: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
        }
        .error {
            background-color: #f8d7da;
            border: 1px solid #f5c6cb;
            color: #721c24;
        }
        .hint {
            color: #666;
            font-size: 14px;
            margin-top: 10px;
        }
        .files {
            margin-top: 20px;
        }
        .file-link {
            display: block;
            margin: 5px 0;
            color: #007bff;
            text-decoration: none;
        }
        .file-link:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📸 Image Upload Service</h1>
        <p>Upload your images here! Only JPG, PNG, and GIF files are allowed.</p>
        
        <form method="POST" enctype="multipart/form-data" class="upload-form">
            <input type="file" name="file" required>
            <button type="submit">Upload</button>
        </form>
        
        <p class="hint">💡 Hint: What if the file extension check isn't thorough enough?</p>
        
        {% if message %}
        <div class="message {{ msg_type }}">{{ message }}</div>
        {% endif %}
        
        <div class="files">
            <h3>Uploaded Files:</h3>
            {% for file in files %}
            <a href="/uploads/{{ file }}" class="file-link" target="_blank">{{ file }}</a>
            {% endfor %}
        </div>
    </div>
</body>
</html>
'''

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif'}

def allowed_file(filename):
    # Weak check - only looks at extension
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/', methods=['GET', 'POST'])
def index():
    message = None
    msg_type = None
    
    if request.method == 'POST':
        if 'file' not in request.files:
            message = "No file uploaded"
            msg_type = "error"
        else:
            file = request.files['file']
            if file.filename == '':
                message = "No file selected"
                msg_type = "error"
            elif allowed_file(file.filename):
                # Vulnerable: doesn't check file content, only extension
                # Also doesn't properly secure filename
                filename = file.filename
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                message = f"File uploaded successfully: {filename}"
                msg_type = "success"
            else:
                message = "Only JPG, PNG, and GIF files are allowed!"
                msg_type = "error"
    
    # List uploaded files
    files = os.listdir(app.config['UPLOAD_FOLDER']) if os.path.exists(app.config['UPLOAD_FOLDER']) else []
    
    return render_template_string(HTML, message=message, msg_type=msg_type, files=files)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# Hidden admin endpoint - accessible if you can upload a PHP/Python file
@app.route('/secret_admin_panel')
def admin():
    with open('/flag.txt', 'r') as f:
        flag = f.read()
    return f"Admin Panel - Flag: {flag}"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
