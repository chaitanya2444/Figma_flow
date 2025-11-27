# AI-Driven SDLC Automation System

A complete production-ready system that automatically generates comprehensive SDLC documentation and workflows from Figma designs.

## 🚀 Features

- **Figma Integration**: Parse public Figma files and extract design metadata
- **AI-Powered Flow Generation**: Generate professional SDLC workflows
- **PDF Documentation**: Create beautiful PDF reports with design analysis
- **Async Processing**: Background tasks for long-running operations
- **RESTful API**: Complete FastAPI backend with OpenAPI documentation
- **Database Integration**: PostgreSQL with SQLAlchemy 2.0 and Alembic migrations
- **Containerized**: Docker and docker-compose ready

## 🛠 Tech Stack

- **Backend**: FastAPI, SQLAlchemy 2.0, PostgreSQL
- **PDF Generation**: ReportLab
- **HTTP Client**: httpx
- **Migrations**: Alembic
- **Validation**: Pydantic v2
- **Containerization**: Docker, docker-compose

## 📁 Project Structure

```
app/
├── main.py                     # FastAPI application entry point
├── api/v1/                     # API version 1
│   ├── router.py              # Main API router
│   └── routes/                # Route handlers
│       ├── users.py           # User management
│       ├── projects.py        # Project CRUD
│       ├── figma.py          # Figma parsing
│       └── generate.py       # Document generation
├── core/                      # Core configuration
│   ├── config.py             # Settings and environment
│   └── logger.py             # Logging configuration
├── db/                       # Database layer
│   ├── base.py              # SQLAlchemy base
│   ├── session.py           # Database session
│   └── models/              # Database models
├── schemas/                  # Pydantic schemas
├── services/                 # Business logic
│   ├── figma_parser.py      # Figma API integration
│   ├── flow_generator.py    # SDLC flow generation
│   └── pdf_service.py       # PDF document creation
└── utils/                   # Utility functions
```

## 🚀 Quick Start

### 1. Clone and Setup

```bash
git clone <repository>
cd figma_flow
```

### 2. Environment Configuration

```bash
cp .env.example .env
# Edit .env with your settings (optional Figma token)
```

### 3. Run with Docker

```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000`

### 4. Access Documentation

- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 📋 API Endpoints

### Users
- `POST /api/v1/users/` - Create user
- `GET /api/v1/users/{user_id}` - Get user

### Projects
- `POST /api/v1/projects/` - Create project
- `GET /api/v1/projects/{project_id}/status` - Get project status
- `GET /api/v1/projects/{project_id}/download` - Download PDF

### Figma Integration
- `POST /api/v1/figma/parse/{project_id}` - Parse Figma file (async)
- `GET /api/v1/figma/{project_id}/metadata` - Get design metadata

### Document Generation
- `POST /api/v1/generate/flow/{project_id}` - Generate SDLC flow (async)
- `POST /api/v1/generate/pdf/{project_id}` - Generate PDF (async)
- `GET /api/v1/generate/{project_id}/document` - Get document details

## 🔄 Workflow

1. **Create User**: Register a user in the system
2. **Create Project**: Submit a Figma link and project name
3. **Parse Figma**: Extract design metadata (colors, fonts, components)
4. **Generate Flow**: Create comprehensive SDLC documentation
5. **Generate PDF**: Produce professional PDF report
6. **Download**: Retrieve the final PDF document

## 🧪 Testing

Run the test script to validate all endpoints:

```bash
python test_api.py
```

## 📊 Database Schema

### Users
- `id` (UUID, PK)
- `name` (String)
- `email` (String, Unique)
- `created_at` (DateTime)

### Projects
- `id` (UUID, PK)
- `user_id` (UUID, FK)
- `figma_link` (Text)
- `project_name` (String)
- `status` (Enum: pending|processing|completed|failed)
- `created_at`, `updated_at` (DateTime)

### Design Metadata
- `id` (UUID, PK)
- `project_id` (UUID, FK)
- `colors`, `fonts`, `spacing`, `components`, `layout` (JSONB)
- `extracted_at` (DateTime)

### Generated Documents
- `id` (UUID, PK)
- `project_id` (UUID, FK)
- `pdf_path` (Text)
- `project_flow_text` (Text)
- `architecture_diagram` (Text)
- `generated_at` (DateTime)

## 🔧 Development

### Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head
```

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally (requires PostgreSQL)
uvicorn app.main:app --reload
```

## 🌟 Features in Detail

### Figma Integration
- Supports public Figma files
- Extracts color palettes, typography, spacing systems
- Identifies component libraries and layout patterns
- Graceful fallback with mock data when API fails

### SDLC Flow Generation
- Comprehensive project analysis and planning
- Technical architecture recommendations
- Development phase breakdown with timelines
- Quality assurance and testing strategies
- Deployment and DevOps guidelines
- Monitoring and maintenance plans

### PDF Generation
- Professional cover page with Figma link
- Design system analysis with color swatches
- Complete SDLC flow documentation
- Architecture diagrams (Mermaid support)
- Clickable links and proper formatting

### Background Processing
- Async task processing for long operations
- Real-time status updates
- Error handling and recovery
- Scalable architecture

## 🔒 Security

- Input validation with Pydantic
- SQL injection protection with SQLAlchemy
- CORS configuration
- Environment-based configuration
- Secure file handling

## 📈 Production Considerations

- Health check endpoints for monitoring
- Structured logging throughout
- Database connection pooling
- Error handling and recovery
- Docker containerization
- Environment-based configuration

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

---

**Built with ❤️ using FastAPI, SQLAlchemy, and modern Python practices**