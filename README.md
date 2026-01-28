# OmniQ - Intelligent Knowledge Base RAG System

OmniQ is a comprehensive Retrieval-Augmented Generation (RAG) application that enables users to upload various data sources and interact with them through an AI-powered chat interface. The system supports multiple data source types including PDFs, websites, CSV files, and databases (MongoDB, MySQL, PostgreSQL), providing intelligent answers based on your uploaded content.

## 🌟 Features

### Core Functionality
- **Multi-Source Data Ingestion**: Upload and process data from multiple sources
  - 📄 PDF documents
  - 🌐 Website scraping
  - 📊 CSV files
  - 🗄️ Database connections (MongoDB, MySQL, PostgreSQL)
- **AI-Powered Chat Interface**: Query your data using natural language
- **Vector Search**: Powered by Qdrant for efficient semantic search
- **Re-ranking**: Advanced result re-ranking for improved accuracy
- **User Authentication**: Google OAuth integration via NextAuth
- **Usage Tracking**: Monitor AI usage per user
- **Source Management**: Organize and manage all your data sources in one place

### Key Highlights
- 🚀 Fast and scalable architecture
- 🔒 Secure authentication and authorization
- 💾 Persistent data storage with Supabase
- 🎨 Modern, responsive UI with Next.js 16 and Tailwind CSS
- ⚡ Real-time chat interface
- 🔄 Automatic document chunking and embedding
- 🧠 Intelligent context retrieval

---

## 🏗️ Architecture

```
OmniQ/
├── frontend/          # Next.js 16 + React 19 application
│   ├── app/           # App router pages
│   ├── components/    # Reusable React components
│   ├── hooks/         # Custom React hooks
│   └── lib/           # Utility functions
│
└── backend/           # FastAPI Python application
    ├── app.py         # Main application entry point
    ├── db/            # Database configurations
    │   ├── QDRANT/    # Vector database client
    │   └── supabase/  # PostgreSQL database with auth
    ├── src/           # Core application logic
    │   ├── pdf/       # PDF processing
    │   ├── website/   # Web scraping
    │   ├── csv/       # CSV processing
    │   ├── database/  # Database ingestion
    │   ├── rag/       # RAG pipeline
    │   └── userQuery/ # Query processing
    └── utils/         # Helper utilities
```

---

## 🛠️ Tech Stack

### Frontend
- **Framework**: Next.js 16.1.1 (App Router)
- **UI Library**: React 19.2.3
- **Styling**: Tailwind CSS 4
- **Authentication**: NextAuth.js 4.24.13
- **UI Components**: 
  - Lucide React (icons)
  - Recharts (data visualization)
  - Three.js (3D effects)
  - styled-components
- **Language**: TypeScript 5
- **State Management**: React hooks & context

### Backend
- **Framework**: FastAPI 0.128.0
- **Language**: Python 3.x
- **Vector Database**: Qdrant 1.16.2
- **SQL Database**: Supabase (PostgreSQL)
- **ORM**: SQLAlchemy 2.0.45
- **LLM Integration**: Groq 1.0.0
- **Embeddings**: 
  - Sentence Transformers 5.2.0
  - HuggingFace Transformers 4.57.3
- **ML/AI**: 
  - PyTorch 2.9.1
  - scikit-learn 1.8.0
- **Document Processing**:
  - PyMuPDF 1.26.7 (PDF handling)
  - BeautifulSoup4 4.14.3 (web scraping)
  - pandas 2.3.3 (CSV processing)
- **Database Connectors**:
  - pymongo 4.16.0 (MongoDB)
  - mysql-connector-python 9.5.0 (MySQL)
  - psycopg2-binary 2.9.11 (PostgreSQL)

---

## 📋 Prerequisites

### System Requirements
- **Node.js**: v20 or higher
- **Python**: 3.10 or higher
- **npm** or **yarn**: Latest version
- **pip**: Latest version

### External Services
- **Supabase Account**: For PostgreSQL database and authentication
- **Qdrant**: Vector database (local or cloud)
- **Groq API Key**: For LLM integration
- **Google OAuth Credentials**: For authentication

---

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/OmniQ.git
cd OmniQ
```

### 2. Backend Setup

#### Navigate to Backend Directory
```bash
cd backend
```

#### Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### Install Dependencies
```bash
pip install -r requirements.txt
```

#### Environment Variables
Create a `.env` file in the `backend/` directory:

```env
# Supabase Configuration
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key

# Qdrant Configuration
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=your_qdrant_api_key  # Optional for local

# Groq API
GROQ_API_KEY=your_groq_api_key

# Database Configuration (for ingestion)
MONGODB_URI=your_mongodb_uri
MYSQL_HOST=your_mysql_host
MYSQL_USER=your_mysql_user
MYSQL_PASSWORD=your_mysql_password
POSTGRES_HOST=your_postgres_host
POSTGRES_USER=your_postgres_user
POSTGRES_PASSWORD=your_postgres_password

# Application Settings
BACKEND_PORT=8000
```

#### Run Backend Server
```bash
uvicorn app:app --reload --port 8000
```

The backend API will be available at `http://localhost:8000`

#### API Documentation
Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

### 3. Frontend Setup

#### Navigate to Frontend Directory
```bash
cd frontend
```

#### Install Dependencies
```bash
npm install
# or
yarn install
```

#### Environment Variables
Create a `.env.local` file in the `frontend/` directory:

```env
# Backend API
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000

# NextAuth Configuration
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=your_nextauth_secret_key

# Google OAuth
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
```

#### Run Development Server
```bash
npm run dev
# or
yarn dev
```

The frontend will be available at `http://localhost:3000`

#### Build for Production
```bash
npm run build
npm start
```

---

## 📚 API Endpoints

### Authentication
- `POST /auth/login` - User login
- `POST /auth/register` - User registration
- `GET /auth/me` - Get current user

### PDF Processing
- `POST /pdf/upload` - Upload PDF file
- `POST /pdf/embed` - Generate embeddings for PDF

### Website Scraping
- `POST /website/scrape` - Scrape website content
- `POST /website/embed` - Generate embeddings for website

### CSV Processing
- `POST /csv/upload` - Upload CSV file
- `POST /csv/embed` - Generate embeddings for CSV

### Database Ingestion
- `POST /database/mongodb` - Ingest from MongoDB
- `POST /database/mysql` - Ingest from MySQL
- `POST /database/postgresql` - Ingest from PostgreSQL

### RAG Query
- `POST /rag/query` - Query the RAG system
  ```json
  {
    "query": "Your question here",
    "user_id": "user_id",
    "top_k_search": 10,
    "top_k_rerank": 3,
    "max_tokens": 1000
  }
  ```

### User Sources
- `GET /user-sources/{user_id}` - Get all sources for a user
- `POST /create/user-source` - Create new user source
- `DELETE /delete/user-source/{source_id}` - Delete user source

### AI Usage
- `GET /ai-usage/{user_id}` - Get AI usage statistics
- `POST /create/ai-usage` - Track AI usage

---

## 🗄️ Database Schema

### Users Table
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR NOT NULL,
    name VARCHAR,
    picture VARCHAR,
    google_id VARCHAR,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### User Sources Table
```sql
CREATE TABLE user_sources (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    source_id VARCHAR NOT NULL,
    source_type ENUM('url', 'pdf', 'database', 'csv'),
    source_title VARCHAR NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### AI Usage Table
```sql
CREATE TABLE ai_usage (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR NOT NULL,
    usage_amount INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

---

## 🔧 Configuration

### Qdrant Setup

#### Local Installation
```bash
docker run -p 6333:6333 qdrant/qdrant
```

#### Cloud Setup
Sign up at [Qdrant Cloud](https://cloud.qdrant.io/) and get your API key.

### Supabase Setup

1. Create a new project at [Supabase](https://supabase.com/)
2. Run the database migrations (tables will be auto-created on first run)
3. Set up Google OAuth in Supabase Authentication settings
4. Copy your project URL and API keys to `.env` files

---

## 🎨 Frontend Pages

- `/` - Landing page with hero section
- `/heroPage` - Extended hero/features page
- `/dashboard` - Main chat interface
- `/dashboard/sources` - Source management page
- `/profile` - User profile page

---

## 🔐 Authentication Flow

1. User clicks "Sign in with Google"
2. NextAuth handles OAuth flow with Google
3. Backend receives user info and creates/updates user in database
4. JWT token is generated and stored in session
5. Token is sent with each API request for authorization

---

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm run test
```

---

## 📦 Deployment

### Backend Deployment

#### Using Docker
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
docker build -t omniq-backend .
docker run -p 8000:8000 --env-file .env omniq-backend
```

#### Using Railway/Render
1. Connect your GitHub repository
2. Set environment variables
3. Deploy with auto-build

### Frontend Deployment

#### Using Vercel (Recommended)
```bash
npm install -g vercel
vercel --prod
```

#### Using Docker
```dockerfile
FROM node:20-alpine

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

CMD ["npm", "start"]
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Code Style

#### Frontend
- Follow TypeScript best practices
- Use functional components with hooks
- Use Tailwind CSS for styling
- Run `npm run lint` before committing

#### Backend
- Follow PEP 8 style guide
- Use type hints
- Document functions with docstrings
- Format code with `black`

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👥 Team

Created with ❤️ by the OmniQ Team

---

## 🐛 Known Issues & Troubleshooting

### Common Issues

**Issue**: Embeddings taking too long
- **Solution**: Reduce batch size or use GPU acceleration

**Issue**: CORS errors in frontend
- **Solution**: Verify `NEXT_PUBLIC_BACKEND_URL` is correct

**Issue**: Authentication not working
- **Solution**: Check Google OAuth credentials and callback URLs

**Issue**: Qdrant connection failed
- **Solution**: Ensure Qdrant is running and URL is correct

---

## 🔮 Future Enhancements

- [ ] Support for more file types (Word, Excel, PPT)
- [ ] Multi-language support
- [ ] Advanced analytics dashboard
- [ ] Collaborative workspaces
- [ ] Custom AI model fine-tuning
- [ ] Mobile app (React Native)
- [ ] Voice input/output
- [ ] Document comparison features
- [ ] Export conversations to PDF

---

## 📞 Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Email: support@omniq.com
- Discord: [Join our community](https://discord.gg/omniq)

---

## 📄 Changelog

### Version 0.1.0 (Initial Release)
- Multi-source data ingestion
- RAG-powered chat interface
- User authentication
- Source management
- Usage tracking

---

**Built with Next.js, FastAPI, Qdrant, and ❤️**
