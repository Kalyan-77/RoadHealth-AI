# 🛣️ Road Health AI – Automated Pavement Condition Assessment

## 📘 Overview
**Road Health AI** is an intelligent web-based system designed to automatically assess the condition of roads and pavements using Artificial Intelligence. By analyzing uploaded photographs, the system detects damages such as cracks, potholes, and surface irregularities.  
The goal is to assist authorities and engineers in road maintenance, monitoring, and decision-making — ensuring safer and more efficient infrastructure management.

---

## 🎯 Project Objectives
- Automate road health assessment using image-based AI analysis.  
- Provide a centralized platform for users to upload, view, and monitor road condition data.  
- Enhance decision-making for road maintenance and repair prioritization.  
- Store and visualize assessment data for efficient tracking and reporting.  

---

## 🧠 Key Features
- **AI-Based Image Analysis:** Detects pavement cracks, potholes, and surface wear using machine learning models.  
- **Image Upload System:** Allows users to upload road photographs for automated analysis.  
- **Dynamic Dashboard:** Displays analyzed data, images, and severity levels.  
- **Database Integration:** Stores all uploaded data and results in a MySQL database.  
- **User Management:** Supports secure login and user session tracking.  
- **Visualization:** Presents road health reports and condition summaries.  

---

## 🏗️ Tech Stack
| Component              | Technology Used                                       |
| ---------------------- | ----------------------------------------------------- |
| **Frontend**           | HTML, CSS, Bootstrap                                  |
| **Backend**            | Django (Python)                                       |
| **AI Model**           | Hugging Face - `keremberke/yolov8m-pothole-detection` |
| **Computer Vision**    | OpenCV, NumPy                                         |
| **Database**           | SQLite (default Django DB)                            |

---

## ⚙️ System Architecture
1. **User uploads a road image** via the web interface.  
2. The image is sent to the backend (Django).  
3. The **AI model** analyzes the photo to detect cracks/potholes.  
4. Results (condition score, detected issues, severity) are **stored in the MySQL database**.  
5. Users can view results and reports from the dashboard.  

---

## 🧩 Installation and Setup

### Prerequisites
- Python 3.10 or above  
- MySQL installed and configured  
- Git installed  
- A virtual environment tool (`venv` or `conda`)

### Steps
```bash
# 1️⃣ Clone the Repository
git clone https://github.com/Kalyan-77/RoadHealth-AI.git
cd RoadHealth-AI

# 2️⃣ Create and Activate Virtual Environment
python -m venv venv
venv\Scripts\activate   # (On Windows)
source venv/bin/activate  # (On Linux/Mac)

# 3️⃣ Install Dependencies
pip install -r requirements.txt

# 4️⃣ Setup Database
python manage.py makemigrations
python manage.py migrate

# 5️⃣ Run the Server
python manage.py runserver

🧪 Folder Structure
RoadHealth-AI/
│
├── analyzer/                 # AI model integration and views
├── roadhealth/               # Core Django project settings
├── templates/                # HTML templates
├── static/                   # CSS, JS, and image files
├── media/                    # Uploaded road images
├── manage.py                 # Django management script
└── requirements.txt          # Python dependencies

📊 Database Design
| Table                | Description                                               |
| -------------------- | --------------------------------------------------------- |
| **users**            | Stores user login credentials                             |
| **road_images**      | Stores uploaded road images and metadata                  |
| **analysis_results** | Contains AI-detected conditions, severity, and timestamps |
