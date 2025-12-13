from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import sqlite3
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Allow frontend to connect from different port

# Database setup
DATABASE = 'jobs.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                location TEXT NOT NULL,
                salary TEXT,
                experience TEXT,
                job_type TEXT,
                remote BOOLEAN,
                tags TEXT,
                description TEXT,
                posted_date TEXT,
                benefits TEXT,
                applications_count INTEGER DEFAULT 0
            )
        ''')

def seed_sample_data():
    """Add sample jobs to database"""
    sample_jobs = [
        {
            'title': 'Senior Software Engineer',
            'company': 'TechCorp Inc.',
            'location': 'San Francisco, CA',
            'salary': '$120,000 - $180,000',
            'experience': 'senior',
            'job_type': 'fulltime',
            'remote': True,
            'tags': ['Python', 'React', 'AWS', 'Machine Learning'],
            'description': 'Join our innovative team building next-gen AI solutions.',
            'benefits': ['Health Insurance', '401k', 'Stock Options', 'Unlimited PTO'],
            'posted_date': '2024-08-10'
        },
        {
            'title': 'Frontend Developer',
            'company': 'StartupXYZ',
            'location': 'New York, NY',
            'salary': '$90,000 - $130,000',
            'experience': 'mid',
            'job_type': 'fulltime',
            'remote': False,
            'tags': ['JavaScript', 'Vue.js', 'CSS', 'Node.js'],
            'description': 'Build beautiful, responsive web applications.',
            'benefits': ['Health Insurance', 'Flexible Hours', 'Learning Budget'],
            'posted_date': '2024-08-12'
        },
        {
            'title': 'DevOps Engineer',
            'company': 'CloudSolutions LLC',
            'location': 'Austin, TX',
            'salary': '$100,000 - $150,000',
            'experience': 'mid',
            'job_type': 'contract',
            'remote': True,
            'tags': ['Docker', 'Kubernetes', 'CI/CD', 'Terraform'],
            'description': 'Manage cloud infrastructure and deployment pipelines.',
            'benefits': ['High Hourly Rate', 'Flexible Schedule'],
            'posted_date': '2024-08-11'
        },
        {
            'title': 'Data Scientist',
            'company': 'DataInsights Corp',
            'location': 'Seattle, WA',
            'salary': '$110,000 - $160,000',
            'experience': 'mid',
            'job_type': 'fulltime',
            'remote': True,
            'tags': ['Python', 'Machine Learning', 'SQL', 'TensorFlow'],
            'description': 'Analyze large datasets to derive actionable insights.',
            'benefits': ['Health Insurance', '401k', 'Professional Development'],
            'posted_date': '2024-08-09'
        },
        {
            'title': 'Product Manager',
            'company': 'InnovateTech',
            'location': 'Boston, MA',
            'salary': '$130,000 - $170,000',
            'experience': 'senior',
            'job_type': 'fulltime',
            'remote': False,
            'tags': ['Product Strategy', 'Analytics', 'User Research', 'Agile'],
            'description': 'Lead product development from conception to launch.',
            'benefits': ['Health Insurance', '401k', 'Stock Options'],
            'posted_date': '2024-08-13'
        },
        {
            'title': 'UX Designer',
            'company': 'DesignStudio',
            'location': 'Los Angeles, CA',
            'salary': '$85,000 - $120,000',
            'experience': 'mid',
            'job_type': 'fulltime',
            'remote': True,
            'tags': ['Figma', 'User Research', 'Prototyping', 'Design Systems'],
            'description': 'Create intuitive and engaging user experiences.',
            'benefits': ['Health Insurance', 'Creative Freedom', 'Remote Work'],
            'posted_date': '2024-08-14'
        }
    ]
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM jobs")
        if cursor.fetchone()[0] == 0:  # Only seed if empty
            for job in sample_jobs:
                cursor.execute('''
                    INSERT INTO jobs (title, company, location, salary, experience, 
                                    job_type, remote, tags, description, benefits, posted_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    job['title'], job['company'], job['location'], job['salary'],
                    job['experience'], job['job_type'], job['remote'],
                    json.dumps(job['tags']), job['description'], 
                    json.dumps(job['benefits']), job['posted_date']
                ))
            conn.commit()

# API Routes

@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    """Get all jobs with optional filtering"""
    try:
        # Get filter parameters from query string
        title = request.args.get('title', '').lower()
        location = request.args.get('location', '').lower()
        experience = request.args.get('experience', '')
        remote = request.args.get('remote')
        job_type = request.args.get('job_type', '')
        
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM jobs ORDER BY posted_date DESC")
            rows = cursor.fetchall()
            
            jobs = []
            for row in rows:
                job = {
                    'id': row['id'],
                    'title': row['title'],
                    'company': row['company'],
                    'location': row['location'],
                    'salary': row['salary'],
                    'experience': row['experience'],
                    'job_type': row['job_type'],
                    'remote': bool(row['remote']),
                    'tags': json.loads(row['tags'] or '[]'),
                    'description': row['description'],
                    'benefits': json.loads(row['benefits'] or '[]'),
                    'posted_date': row['posted_date'],
                    'applications_count': row['applications_count'] or 0
                }
                
                # Apply filters
                if title and title not in job['title'].lower():
                    continue
                if location and location not in job['location'].lower():
                    continue
                if experience and experience != job['experience']:
                    continue
                if remote is not None and job['remote'] != (remote.lower() == 'true'):
                    continue
                if job_type and job_type != job['job_type']:
                    continue
                
                jobs.append(job)
            
            return jsonify({
                'success': True,
                'data': jobs,
                'count': len(jobs)
            })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/jobs/<int:job_id>', methods=['GET'])
def get_job_by_id(job_id):
    """Get a specific job by ID"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
            row = cursor.fetchone()
            
            if row:
                job = {
                    'id': row['id'],
                    'title': row['title'],
                    'company': row['company'],
                    'location': row['location'],
                    'salary': row['salary'],
                    'experience': row['experience'],
                    'job_type': row['job_type'],
                    'remote': bool(row['remote']),
                    'tags': json.loads(row['tags'] or '[]'),
                    'description': row['description'],
                    'benefits': json.loads(row['benefits'] or '[]'),
                    'posted_date': row['posted_date'],
                    'applications_count': row['applications_count'] or 0
                }
                
                return jsonify({
                    'success': True,
                    'data': job
                })
            else:
                return jsonify({
                    'success': False,
                    'error': 'Job not found'
                }), 404
                
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/jobs', methods=['POST'])
def create_job():
    """Create a new job posting"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('title') or not data.get('company') or not data.get('location'):
            return jsonify({
                'success': False,
                'error': 'Title, company, and location are required'
            }), 400
        
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO jobs (title, company, location, salary, experience, 
                                job_type, remote, tags, description, benefits, posted_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                data['title'], data['company'], data['location'],
                data.get('salary', ''), data.get('experience', ''),
                data.get('job_type', 'fulltime'), data.get('remote', False),
                json.dumps(data.get('tags', [])), data.get('description', ''),
                json.dumps(data.get('benefits', [])), 
                datetime.now().strftime('%Y-%m-%d')
            ))
            
            job_id = cursor.lastrowid
            conn.commit()
        
        return jsonify({
            'success': True,
            'data': {'id': job_id},
            'message': 'Job created successfully'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/jobs/<int:job_id>/apply', methods=['POST'])
def apply_to_job(job_id):
    """Apply to a job (increment application count)"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            # Check if job exists
            cursor.execute("SELECT id FROM jobs WHERE id = ?", (job_id,))
            if not cursor.fetchone():
                return jsonify({
                    'success': False,
                    'error': 'Job not found'
                }), 404
            
            # Increment application count
            cursor.execute(
                "UPDATE jobs SET applications_count = applications_count + 1 WHERE id = ?", 
                (job_id,)
            )
            conn.commit()
        
        return jsonify({
            'success': True,
            'message': 'Application submitted successfully'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/jobs/search', methods=['POST'])
def search_jobs():
    """Advanced job search with multiple filters"""
    try:
        filters = request.get_json()
        
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM jobs")
            rows = cursor.fetchall()
            
            jobs = []
            for row in rows:
                job = {
                    'id': row['id'],
                    'title': row['title'],
                    'company': row['company'],
                    'location': row['location'],
                    'salary': row['salary'],
                    'experience': row['experience'],
                    'job_type': row['job_type'],
                    'remote': bool(row['remote']),
                    'tags': json.loads(row['tags'] or '[]'),
                    'description': row['description'],
                    'benefits': json.loads(row['benefits'] or '[]'),
                    'posted_date': row['posted_date'],
                    'applications_count': row['applications_count'] or 0
                }
                
                # Apply all filters
                include_job = True
                
                if filters.get('title') and filters['title'].lower() not in job['title'].lower():
                    include_job = False
                
                if filters.get('location') and filters['location'].lower() not in job['location'].lower():
                    include_job = False
                
                if filters.get('experience') and filters['experience'] != job['experience']:
                    include_job = False
                
                if 'remote' in filters and job['remote'] != filters['remote']:
                    include_job = False
                
                if filters.get('job_type') and filters['job_type'] != job['job_type']:
                    include_job = False
                
                # Filter by tags/skills
                if filters.get('skills'):
                    required_skills = [skill.lower() for skill in filters['skills']]
                    job_skills = [tag.lower() for tag in job['tags']]
                    if not any(skill in ' '.join(job_skills) for skill in required_skills):
                        include_job = False
                
                if include_job:
                    jobs.append(job)
            
            return jsonify({
                'success': True,
                'data': jobs,
                'count': len(jobs)
            })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_job_stats():
    """Get job statistics"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            # Total jobs
            cursor.execute("SELECT COUNT(*) FROM jobs")
            total_jobs = cursor.fetchone()[0]
            
            # Jobs by experience level
            cursor.execute("SELECT experience, COUNT(*) FROM jobs GROUP BY experience")
            experience_stats = dict(cursor.fetchall())
            
            # Jobs by type
            cursor.execute("SELECT job_type, COUNT(*) FROM jobs GROUP BY job_type")
            type_stats = dict(cursor.fetchall())
            
            # Remote vs on-site
            cursor.execute("SELECT remote, COUNT(*) FROM jobs GROUP BY remote")
            remote_data = cursor.fetchall()
            remote_stats = {
                'remote': sum(count for remote, count in remote_data if remote),
                'on_site': sum(count for remote, count in remote_data if not remote)
            }
            
            # Recent jobs (last 7 days)
            cursor.execute("SELECT COUNT(*) FROM jobs WHERE date(posted_date) >= date('now', '-7 days')")
            recent_jobs = cursor.fetchone()[0]
            
            return jsonify({
                'success': True,
                'data': {
                    'total_jobs': total_jobs,
                    'experience_levels': experience_stats,
                    'job_types': type_stats,
                    'remote_stats': remote_stats,
                    'recent_jobs': recent_jobs
                }
            })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/companies', methods=['GET'])
def get_companies():
    """Get unique companies from job postings"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT company, COUNT(*) as job_count 
                FROM jobs 
                GROUP BY company 
                ORDER BY job_count DESC
            ''')
            
            companies = [{'name': row[0], 'job_count': row[1]} for row in cursor.fetchall()]
            
            return jsonify({
                'success': True,
                'data': companies
            })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'success': True,
        'message': 'API is running',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    # Initialize database and add sample data
    init_db()
    seed_sample_data()
    
    print("🚀 JobCompare Pro Backend API")
    print("📍 Server: http://localhost:5000")
    print("📋 Available endpoints:")
    print(" GET  /api/jobs - Get all jobs")
    print(" GET  /api/jobs/<id> - Get specific job")
    print(" POST /api/jobs - Create new job")
    print(" POST /api/jobs/<id>/apply - Apply to job")
    print(" POST /api/jobs/search - Advanced search")
    print(" GET  /api/stats - Get statistics")
    print(" GET  /api/companies - Get companies")
    print(" GET  /api/health - Health check")
    print("\n✨ CORS enabled - Frontend can connect from any port")
    
    app.run(debug=True, host='0.0.0.0', port=5000)