# WhatsApp Pharma - Field Insights Collection System

> **Sanitised reference implementation.** This is a public copy of a private client project. Client, product and people names, hosts, keys and all data are replaced with made-up values; no client data, screenshots or source files are included. Git history starts fresh.


A comprehensive WhatsApp Business API integration for collecting pharmaceutical field insights from Medical Representatives (MRs) through interactive forms and audio messages. The system uses AI-powered speech-to-text and summarization to process multilingual audio insights.

## 🚀 Features

### Core Functionality
- **WhatsApp Business Integration**: Seamless interaction through WhatsApp Business API
- **Interactive Forms**: Dynamic product and region selection using WhatsApp Flows
- **Audio Processing**: Upload and transcribe audio messages in Hindi/English
- **AI Summarization**: Generate intelligent summaries using Google Gemini AI
- **Multi-language Support**: Handles Hindi and English mixed content
- **User Management**: Complete user lifecycle management with status tracking
- **Backend Integration**: Direct audio forwarding to external backend systems

### Technical Features
- **FastAPI Backend**: High-performance async API framework
- **MongoDB Integration**: Robust data storage and retrieval
- **Google Cloud Services**: Speech-to-text, AI summarization, and cloud storage
- **Docker Support**: Containerized deployment with Docker Compose
- **Encrypted Flows**: Secure WhatsApp Flow data exchange
- **Background Processing**: Async audio processing and summarization
- **Duplicate Detection**: Smart handling of duplicate audio uploads

## 📋 Table of Contents

- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [API Documentation](#api-documentation)
- [Deployment](#deployment)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   WhatsApp      │    │   FastAPI       │    │   MongoDB       │
│   Business API  │◄──►│   Application   │◄──►│   Database      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │  Google Cloud   │
                       │  Services       │
                       │  - Speech API   │
                       │  - Gemini AI    │
                       │  - Cloud Storage│
                       └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │  Backend API    │
                       │  (Audio Upload) │
                       └─────────────────┘
```

## 🔧 Prerequisites

- Python 3.10+
- MongoDB (local or cloud)
- Google Cloud Platform account
- WhatsApp Business API access
- Docker (optional, for containerized deployment)
- Backend API endpoint for audio processing (optional)

## 📦 Installation

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Whatsapp_Pharma
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

### Docker Deployment

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# WhatsApp Business API
WHATSAPP_ACCESS_TOKEN=your_whatsapp_access_token
PHONE_NUMBER_ID=your_phone_number_id
WEBHOOK_VERIFY_TOKEN=your_webhook_verify_token

# WhatsApp Flows
FLOW_ID=your_flow_id
FLOW_TOKEN=your_flow_token

# Database Configuration
DB_USERNAME=your_mongodb_username
DB_PASSWORD=your_mongodb_password
DB_HOST=your_mongodb_host
DB_PORT=27017

# Google Cloud Services
GOOGLE_API_KEY=your_google_api_key
GCS_BUCKET_NAME=pharmagpt-transcripts

# Flow Encryption
PRIVATE_KEY_PATH=./private_key.pem
PRIVATE_KEY_PASSWORD=your_private_key_password

# Backend Integration (Optional)
NEXT_PUBLIC_AUDIO_UPLOAD=your_backend_audio_upload_endpoint
NEXTAUTH_JWT=your_backend_jwt_token

# Application
PORT=8005
```

### Google Cloud Setup

1. **Enable APIs**
   - Google Cloud Speech-to-Text API
   - Google Cloud Storage API
   - Google Generative AI API

2. **Create Service Account**
   - Download credentials as `accounts_key.json`
   - Place in project root directory

3. **Create GCS Bucket**
   - Create bucket for audio storage
   - Update `GCS_BUCKET_NAME` in environment

### WhatsApp Business Setup

1. **Create WhatsApp Business Account**
2. **Get API credentials** from Meta for Developers
3. **Create WhatsApp Flow** for product/region selection
4. **Set up webhook** pointing to your server

### Backend Integration Setup

1. **Configure Backend Endpoint**
   - Set `NEXT_PUBLIC_AUDIO_UPLOAD` to your backend API endpoint
   - Set `NEXTAUTH_JWT` for authentication (if required)

2. **Backend API Requirements**
   - Accept multipart/form-data with audio file
   - Handle product_name, region, and date parameters
   - Return appropriate status codes (409 for duplicates)

## 📚 API Documentation

### Endpoints

#### WhatsApp Webhook
- **GET** `/webhook` - Webhook verification
- **POST** `/webhook` - Handle incoming WhatsApp messages

#### Flow Handler
- **GET** `/flow` - Flow health check
- **POST** `/flow` - Handle encrypted flow data


### Message Flow

1. **User Registration**
   ```
   User sends message → Bot requests name → Name confirmation → Flow sent
   ```

2. **Form Submission**
   ```
   User fills form → Encrypted data received → Product/region stored → Audio request
   ```

3. **Audio Processing**
   ```
   Audio uploaded → Stored in GCS → Forwarded to backend → Transcribed → Summarized → Stored in database
   ```

### Backend Integration Flow

```
Audio Upload → WhatsApp API Download → Direct Forward to Backend → Duplicate Detection → Success/Error Handling
```

## 🚀 Deployment

### Production Deployment

1. **Using Docker Compose**
   ```bash
   docker-compose up --build
   ```

2. **Manual Deployment**
   ```bash
   # Install dependencies
   pip install -r requirements.txt
   
   # Run with Gunicorn
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8005
   ```

### Environment Setup

- **Development**: `uvicorn main:app --reload --host 0.0.0.0 --port 8005`
- **Production**: Use Gunicorn with multiple workers

## 💡 Usage

### User Journey

1. **Initial Contact**
   - User sends any message to WhatsApp number
   - Bot requests name and confirms
   - Interactive form is sent

2. **Form Completion**
   - User selects products and region
   - Form data is encrypted and processed
   - Audio upload request is sent

3. **Audio Submission**
   - User records and sends audio message
   - Audio is stored in Google Cloud Storage
   - Audio is forwarded to backend API (if configured)
   - Audio is transcribed using Google Speech API
   - AI summary is generated
   - Data is stored in MongoDB

4. **Follow-up Options**
   - User can upload more audio
   - Access to Acmevoice AI assistant
   - Session management and status tracking

### Admin Features

- **User Management**: Track user status and interactions
- **Data Analytics**: Monitor insights collection
- **Audio Storage**: Secure cloud storage of all audio files
- **Transcripts**: Access to all transcribed content
- **Backend Integration**: Monitor audio forwarding to external systems

## 📁 Project Structure

```
Whatsapp_Pharma/
├── main.py                 # FastAPI application entry point
├── whatsapp.py            # WhatsApp webhook and message handling
├── flowing.py             # WhatsApp Flow encryption/decryption
├── cities_endpoint.py     # Cities API for region selection
├── mongodb_handler.py     # Database operations
├── stt.py                 # Speech-to-text and AI summarization
├── gcs.py                 # Google Cloud Storage operations
├── whatsapp_templates.py  # WhatsApp message templates
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yaml   # Docker Compose setup
├── accounts_key1.json    # Google Cloud credentials
├── private_key.pem       # Flow encryption private key
├── public_key.pem        # Flow encryption public key
└── README.md             # This file
```

### Key Components

- **`main.py`**: Application entry point with router configuration
- **`whatsapp.py`**: Core WhatsApp integration with message handling and backend forwarding
- **`flowing.py`**: Secure WhatsApp Flow data processing
- **`mongodb_handler.py`**: Database operations and user management
- **`stt.py`**: AI-powered speech processing and summarization
- **`gcs.py`**: Cloud storage operations for audio files

## 🔒 Security Features

- **Encrypted Flows**: All WhatsApp Flow data is encrypted
- **Secure Storage**: Audio files stored in Google Cloud Storage
- **Environment Variables**: Sensitive data in environment variables
- **Input Validation**: Pydantic models for request validation
- **Error Handling**: Comprehensive error handling and logging
- **JWT Authentication**: Optional backend authentication support

## 🧪 Testing

### Running Tests

```bash
# Run all tests
python -m pytest

# Run specific test file
python -m pytest test_whatsapp.py

# Run with coverage
python -m pytest --cov=.
```

### Test Coverage

- Unit tests for all major functions
- Integration tests for API endpoints
- Mock tests for external services
- Backend integration tests

## 📊 Monitoring and Logging

### Logging Configuration

- **Level**: INFO for production, DEBUG for development
- **Format**: Structured logging with timestamps
- **Output**: Console and file logging

### Health Checks

- **Application**: `/health` endpoint
- **Database**: MongoDB connection status
- **External Services**: Google Cloud API status
- **Backend Integration**: Audio forwarding status

## 🔧 Troubleshooting

### Common Issues

#### Backend Integration Issues

**Error**: `409 Conflict` or `Duplicate detected`

**Solutions**:
- This is expected behavior for duplicate audio uploads
- System automatically skips duplicates and continues processing
- Check backend logs for duplicate detection logic

**Error**: `Connection timeout` or `Network error`

**Solutions**:
- Verify `NEXT_PUBLIC_AUDIO_UPLOAD` endpoint is accessible
- Check network connectivity to backend
- Ensure backend API is running and responsive

#### Google Cloud Storage Issues

**Error**: `400 Client Error: Bad Request`

**Solutions**:
- Verify service account permissions
- Check bucket access and object existence
- Ensure `GCS_BUCKET_NAME` is correctly configured

#### WhatsApp API Issues

**Error**: `403 Forbidden` or `401 Unauthorized`

**Solutions**:
- Verify `WHATSAPP_ACCESS_TOKEN` is valid and not expired
- Check `PHONE_NUMBER_ID` is correct
- Ensure webhook URL is accessible from internet

#### MongoDB Connection Issues

**Error**: `pymongo.errors.ServerSelectionTimeoutError`

**Solutions**:
- Verify MongoDB connection string
- Check network connectivity
- Ensure MongoDB is running and accessible

### Debug Mode

Enable debug logging by setting:
```env
LOG_LEVEL=DEBUG
```

### Health Checks

Test your endpoints:
```bash
# Application health
curl http://localhost:8005/health

# Flow health
curl http://localhost:8005/flow

# Webhook verification
curl "http://localhost:8005/webhook?hub.verify_token=YOUR_TOKEN&hub.challenge=test"
```

### Backend Integration Testing

Test backend integration:
```bash
# Test audio upload endpoint
curl -X POST http://your-backend-endpoint/upload-audio \
  -F "file=@test_audio.ogg" \
  -F "product_name=Test Product" \
  -F "region=Test Region" \
  -F "date=2024-01-01"
```


### Development Guidelines

- Follow PEP 8 style guidelines
- Add type hints to all functions
- Write comprehensive docstrings
- Include unit tests for new features
- Update documentation for API changes
- Test backend integration thoroughly

## 🔄 Version History

- **v1.0.0** - Initial release with basic WhatsApp integration
- **v1.1.0** - Added AI summarization and multi-language support
- **v1.2.0** - Enhanced security with encrypted flows
- **v1.3.0** - Docker support and production deployment
- **v1.4.0** - Simplified audio forwarding and backend integration
- **v1.4.1** - Improved duplicate detection and error handling
