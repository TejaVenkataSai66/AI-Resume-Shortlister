

import os
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from helpers import extract_text_from_file, preprocess_text

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['SECRET_KEY'] = 'supersecretkey'  # Needed for flashing messages

# Ensure the upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Checks if the file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # 1. Check if the post request has the job description part
        if 'job_description' not in request.form:
            flash('No job description provided')
            return redirect(request.url)
        
        job_description = request.form['job_description']
        
        # 2. Check if the post request has the file part
        if 'resumes' not in request.files:
            flash('No file part')
            return redirect(request.url)
            
        files = request.files.getlist('resumes')
        
        if not files or all(f.filename == '' for f in files):
            flash('No selected files')
            return redirect(request.url)

        # 3. Process Job Description and Resumes
        try:
            # Preprocess the job description
            processed_jd = preprocess_text(job_description)
            
            resume_data = []
            filepaths = []

            for file in files:
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    filepaths.append(filepath)
                    
                    # Extract and preprocess text
                    raw_text = extract_text_from_file(filepath)
                    if raw_text:
                        processed_text = preprocess_text(raw_text)
                        resume_data.append({'filename': filename, 'text': processed_text})
                    else:
                        flash(f'Could not extract text from {filename}')
                else:
                    flash(f'File type not allowed for {file.filename}')

            if not resume_data:
                flash('No valid resumes were processed.')
                return redirect(request.url)

            # 4. TF-IDF and Cosine Similarity
            # Create a corpus of all texts: [JD, resume1, resume2, ...]
            corpus = [processed_jd] + [resume['text'] for resume in resume_data]
            
            # Initialize and fit the TF-IDF Vectorizer
            tfidf_vectorizer = TfidfVectorizer(stop_words='english')
            tfidf_matrix = tfidf_vectorizer.fit_transform(corpus)
            
            # Calculate cosine similarity
            # This compares the first item (JD) with all other items (resumes)
            cosine_scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:])
            
            # 5. Format results
            # The scores are in cosine_scores[0]
            results = []
            for i, resume in enumerate(resume_data):
                results.append({
                    'filename': resume['filename'],
                    'score': cosine_scores[0][i] * 100  # Convert to percentage
                })
            
            # Sort results by score, descending
            results.sort(key=lambda x: x['score'], reverse=True)
            
            # Clean up uploaded files
            for path in filepaths:
                os.remove(path)

            # 6. Render results
            return render_template('index.html', results=results, jd=job_description)

        except ImportError as e:
            flash(str(e)) # Show spaCy download error if it occurs
            return redirect(request.url)
        except Exception as e:
            flash(f'An error occurred: {e}')
            return redirect(request.url)

    # For GET request
    return render_template('index.html', results=None)

if __name__ == '__main__':
    app.run(debug=True)


import os
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from helpers import extract_text_from_file, preprocess_text

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['SECRET_KEY'] = 'supersecretkey'  # Needed for flashing messages

# Ensure the upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Checks if the file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # 1. Check if the post request has the job description part
        if 'job_description' not in request.form:
            flash('No job description provided')
            return redirect(request.url)
        
        job_description = request.form['job_description']
        
        # 2. Check if the post request has the file part
        if 'resumes' not in request.files:
            flash('No file part')
            return redirect(request.url)
            
        files = request.files.getlist('resumes')
        
        if not files or all(f.filename == '' for f in files):
            flash('No selected files')
            return redirect(request.url)

        # 3. Process Job Description and Resumes
        try:
            # Preprocess the job description
            processed_jd = preprocess_text(job_description)
            
            resume_data = []
            filepaths = []

            for file in files:
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    filepaths.append(filepath)
                    
                    # Extract and preprocess text
                    raw_text = extract_text_from_file(filepath)
                    if raw_text:
                        processed_text = preprocess_text(raw_text)
                        resume_data.append({'filename': filename, 'text': processed_text})
                    else:
                        flash(f'Could not extract text from {filename}')
                else:
                    flash(f'File type not allowed for {file.filename}')

            if not resume_data:
                flash('No valid resumes were processed.')
                return redirect(request.url)

            # 4. TF-IDF and Cosine Similarity
            # Create a corpus of all texts: [JD, resume1, resume2, ...]
            corpus = [processed_jd] + [resume['text'] for resume in resume_data]
            
            # Initialize and fit the TF-IDF Vectorizer
            tfidf_vectorizer = TfidfVectorizer(stop_words='english')
            tfidf_matrix = tfidf_vectorizer.fit_transform(corpus)
            
            # Calculate cosine similarity
            # This compares the first item (JD) with all other items (resumes)
            cosine_scores = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:])
            
            # 5. Format results
            # The scores are in cosine_scores[0]
            results = []
            for i, resume in enumerate(resume_data):
                results.append({
                    'filename': resume['filename'],
                    'score': cosine_scores[0][i] * 100  # Convert to percentage
                })
            
            # Sort results by score, descending
            results.sort(key=lambda x: x['score'], reverse=True)
            
            # Clean up uploaded files
            for path in filepaths:
                os.remove(path)

            # 6. Render results
            return render_template('index.html', results=results, jd=job_description)

        except ImportError as e:
            flash(str(e)) # Show spaCy download error if it occurs
            return redirect(request.url)
        except Exception as e:
            flash(f'An error occurred: {e}')
            return redirect(request.url)

    # For GET request
    return render_template('index.html', results=None)

if __name__ == '__main__':
    app.run(debug=True)