# LINE Server Template - Domain-Driven Design FastAPI Application

A FastAPI application template built with Domain-Driven Design (DDD) architecture for LINE Bot message processing and user management. Use this template to quickly bootstrap your own LINE Bot server project.

## 🏗️ Project Structure

```
line_server_template/
├── main.py                          # FastAPI application entry point
├── requirements.txt                 # Python dependencies
├── .env                             # Environment variables (create from .env.example)
├── docker-compose.yml               # Docker services configuration
├── config/                          # Application configuration
├── shared/                          # Cross-domain shared components
│   ├── exceptions.py                # Custom exceptions
│   ├── middleware.py                # Custom middleware
│   └── dependencies.py              # Common dependencies
├── infrastructure/                  # Technical infrastructure
│   ├── logger.py                    # Application logger
│   └── database/                    # Database configuration and models
├── domains/                         # Business domains
│   ├── user_management/             # User management domain
│   ├── message_processing/          # Message processing domain
│   └── reply_functions/             # Reply functions domain
├── api/                             # API layer
│   └── v1/                          # API version 1
└── tests/                           # Test suites
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Docker & Docker Compose
- PostgreSQL (via Docker)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd line_server
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env file with your configuration
   ```

3. **Start services with Docker**
   ```bash
   docker-compose up -d
   ```

4. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run database migrations**
   ```bash
   python manage.py migrate
   ```

6. **Start the application**
   ```bash
   python main.py
   ```

## 📖 API Documentation

Once the application is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Testing

Run the test suite:
```bash
pytest tests/ -v
```

## 📁 Domain Architecture

This application follows Domain-Driven Design principles:

- **`shared/`** - Cross-cutting concerns (middleware, exceptions, dependencies)
- **`infrastructure/`** - Technical infrastructure (database, logging, external APIs)  
- **`domains/`** - Business logic organized by domain
- **`api/`** - REST API endpoints and routing

### Domain Structure
Each domain contains:
- **`models/`** - Domain entities and database models
- **`schemas/`** - Pydantic schemas for API serialization
- **`repositories/`** - Data access layer
- **`services/`** - Business logic and domain services
- **`routers/`** - API routes specific to the domain

## 🔧 Development Commands

### Database Management
```bash
# Create new migration
python manage.py makemigrations "Your migration message"

# Apply migrations
python manage.py migrate

# Check current migration status
python manage.py current

# View migration history
python manage.py history
```

### Code Quality
```bash
# Run tests with verbose output
pytest tests/ -v --tb=short

# Run specific test file
pytest tests/test_specific_file.py

# Check code coverage
pytest tests/ --cov=domains
```

## 🐳 Docker Commands

```bash
# Start all services
docker-compose up -d

# View service status
docker-compose ps

# View logs
docker-compose logs postgres
docker-compose logs pgadmin

# Stop services
docker-compose down

# Stop and remove volumes (reset data)
docker-compose down -v
```

## 📝 Import Order Guidelines

All Python files should follow this import order:

```python
# 1. Python standard library
import os
import sys
from typing import List, Dict

# 2. Third-party libraries
from fastapi import FastAPI
from sqlalchemy.orm import Session

# 3. Local application - infrastructure and config
from config.settings import Settings
from infrastructure.logger import AppLogger

# 4. Local application - same domain (relative imports)
from ..models.user import User
from ..repositories.user_repository import UserRepository

# 5. Local application - cross-domain (absolute imports)
from domains.user_management.services.user_service import UserService
```

## 🚨 Common Issues & Solutions

### Database Connection Issues
1. Ensure Docker containers are running: `docker-compose ps`
2. Check database logs: `docker-compose logs postgres`
3. Verify environment variables in `.env` file

### Import Errors
1. Check Python path and virtual environment
2. Verify all `__init__.py` files are present
3. Follow the import order guidelines above

### Migration Issues
1. Check if database is accessible
2. Ensure all models are properly imported in migration files
3. Use migration management commands above

## 🤝 Contributing

1. Follow the Domain-Driven Design principles
2. Write tests for new features
3. Follow the import order guidelines
4. Update documentation as needed

## 📄 License

[Add your license information here]
