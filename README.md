# ExcelGen Pro - FastAPI Backend

A complete SaaS backend for Excel template management and dynamic Excel file generation with formulas, data validation, and bulk data processing.

## Features

- ✅ User authentication with JWT
- ✅ Template management (CRUD operations)
- ✅ Column definitions with data types (text, number, date, dropdown)
- ✅ Data validation against column rules
- ✅ Formula columns with Excel-like formulas (SUM, AVG, MIN, MAX, arithmetic)
- ✅ Summary rows (SUM, AVG, MIN, MAX)
- ✅ Bulk data upload
- ✅ Dynamic Excel (.xlsx) file generation
- ✅ Data preview as JSON
- ✅ Background task support for large file generation
- ✅ File download and management
- ✅ Comprehensive logging
- ✅ Error handling

## Tech Stack

- **FastAPI** - Modern Python web framework
- **MongoDB** - NoSQL database with Motor (async driver)
- **openpyxl** - Excel file generation
- **JWT** - Authentication
- **Pydantic** - Data validation
- **Python 3.11+**

## Project Structure

```
excelgen-pro-builder-server/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app entry point
│   ├── config.py               # Configuration settings
│   ├── database.py             # MongoDB connection
│   ├── exceptions.py           # Custom exceptions
│   ├── models/                 # MongoDB models
│   │   ├── user.py
│   │   ├── template.py
│   │   └── generated_file.py
│   ├── schemas/                # Pydantic schemas
│   │   ├── user.py
│   │   ├── template.py
│   │   ├── data.py
│   │   └── excel.py
│   ├── routers/                # API routes
│   │   ├── auth.py
│   │   ├── templates.py
│   │   ├── data.py
│   │   ├── excel.py
│   │   └── files.py
│   ├── services/               # Business logic
│   │   ├── auth_service.py
│   │   ├── template_service.py
│   │   ├── data_service.py
│   │   ├── excel_service.py
│   │   └── formula_evaluator.py
│   ├── utils/                  # Utilities
│   │   ├── security.py
│   │   ├── validators.py
│   │   └── logger.py
│   └── tasks/                   # Background tasks
│       └── excel_generation.py
├── storage/                    # Generated Excel files
├── tests/                      # Test data examples
├── requirements.txt
└── README.md
```

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd excelgen-pro-builder-server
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
   Create a `.env` file in the root directory:
   ```env
   MONGODB_URL=mongodb://localhost:27017
   DATABASE_NAME=excelgen_pro
   JWT_SECRET_KEY=your-secret-key-change-in-production
   JWT_ALGORITHM=HS256
   JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
   STORAGE_PATH=./storage
   DEBUG=True
   API_V1_PREFIX=/api/v1
   ```

5. **Start MongoDB**
   Make sure MongoDB is running on your system.

6. **Run the application**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

The API will be available at `http://localhost:8000`
API documentation (Swagger UI) at `http://localhost:8000/docs`

## API Endpoints

### Authentication

#### Register User
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

#### Login
```http
POST /api/v1/auth/login
Content-Type: application/x-www-form-urlencoded

username=user@example.com&password=securepassword123
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

### Templates

#### Create Template
```http
POST /api/v1/templates
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "Sales Report Q1 2024",
  "columns": [
    {
      "name": "Product Name",
      "type": "text",
      "required": true,
      "validation_rules": {
        "min_length": 1,
        "max_length": 100
      }
    },
    {
      "name": "Quantity",
      "type": "number",
      "required": true,
      "validation_rules": {
        "min": 0,
        "max": 10000
      }
    },
    {
      "name": "Unit Price",
      "type": "number",
      "required": true,
      "validation_rules": {
        "min": 0
      }
    },
    {
      "name": "Sale Date",
      "type": "date",
      "required": true,
      "validation_rules": {
        "format": "%Y-%m-%d"
      }
    },
    {
      "name": "Region",
      "type": "dropdown",
      "required": true,
      "validation_rules": {
        "options": ["North", "South", "East", "West"]
      }
    }
  ],
  "formula_columns": [
    {
      "name": "Total Amount",
      "formula": "B2*C2"
    }
  ],
  "summary_rows": [
    {
      "type": "SUM",
      "column_name": "Total Amount",
      "label": "Grand Total"
    },
    {
      "type": "AVG",
      "column_name": "Unit Price",
      "label": "Average Price"
    }
  ]
}
```

#### Get Template
```http
GET /api/v1/templates/{template_id}
Authorization: Bearer {token}
```

#### List Templates
```http
GET /api/v1/templates?skip=0&limit=100
Authorization: Bearer {token}
```

#### Update Template
```http
PUT /api/v1/templates/{template_id}
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "Updated Template Name"
}
```

#### Delete Template
```http
DELETE /api/v1/templates/{template_id}
Authorization: Bearer {token}
```

### Data

#### Upload Data
```http
POST /api/v1/templates/{template_id}/data
Authorization: Bearer {token}
Content-Type: application/json

{
  "rows": [
    {
      "data": {
        "Product Name": "Laptop",
        "Quantity": 10,
        "Unit Price": 999.99,
        "Sale Date": "2024-01-15",
        "Region": "North"
      }
    },
    {
      "data": {
        "Product Name": "Mouse",
        "Quantity": 50,
        "Unit Price": 29.99,
        "Sale Date": "2024-01-16",
        "Region": "South"
      }
    }
  ]
}
```

#### Get Data
```http
GET /api/v1/templates/{template_id}/data
Authorization: Bearer {token}
```

#### Validate Data
```http
POST /api/v1/templates/{template_id}/data/validate
Authorization: Bearer {token}
Content-Type: application/json

{
  "rows": [
    {
      "data": {
        "Product Name": "Keyboard",
        "Quantity": 30,
        "Unit Price": 79.99
      }
    }
  ]
}
```

### Excel Generation

#### Generate Excel File
```http
POST /api/v1/templates/{template_id}/generate
Authorization: Bearer {token}
Content-Type: application/json

{
  "include_formulas": true,
  "include_summary_rows": true,
  "background_task": false
}
```

**Response:**
```json
{
  "id": "file_id",
  "template_id": "template_id",
  "filename": "Sales_Report_Q1_2024_20240115_120000.xlsx",
  "status": "completed",
  "created_at": "2024-01-15T12:00:00",
  "download_url": "/api/v1/files/{file_id}/download"
}
```

#### Preview Data as JSON
```http
GET /api/v1/templates/{template_id}/preview
Authorization: Bearer {token}
```

**Response:**
```json
{
  "template_id": "template_id",
  "data": [
    {
      "Product Name": "Laptop",
      "Quantity": 10,
      "Unit Price": 999.99
    }
  ],
  "formulas": {
    "Total Amount": 9999.9
  },
  "summary_rows": [
    {
      "type": "SUM",
      "column": "Total Amount",
      "value": 9999.9,
      "label": "Grand Total"
    }
  ]
}
```

### Files

#### List Generated Files
```http
GET /api/v1/files?skip=0&limit=100
Authorization: Bearer {token}
```

#### Download Excel File
```http
GET /api/v1/files/{file_id}/download
Authorization: Bearer {token}
```

## Column Types

### Text
- **Type**: `text`
- **Validation Rules**:
  - `min_length`: Minimum character length
  - `max_length`: Maximum character length
  - `pattern`: Regex pattern

### Number
- **Type**: `number`
- **Validation Rules**:
  - `min`: Minimum value
  - `max`: Maximum value

### Date
- **Type**: `date`
- **Validation Rules**:
  - `format`: Date format (default: `%Y-%m-%d`)

### Dropdown
- **Type**: `dropdown`
- **Validation Rules**:
  - `options`: List of allowed values

## Formula Support

The formula evaluator supports:

- **Cell References**: `A1`, `B2`, `C3`
- **Cell Ranges**: `A1:A10`, `B2:D5`
- **Column Names**: Column names can be used in formulas
- **Functions**:
  - `SUM(range)` - Sum of values
  - `AVG(range)` - Average of values
  - `MIN(range)` - Minimum value
  - `MAX(range)` - Maximum value
  - `COUNT(range)` - Count of non-null values
- **Arithmetic**: `+`, `-`, `*`, `/`, `()`

**Examples:**
- `SUM(A1:A10)` - Sum of cells A1 to A10
- `B2*C2` - Multiply B2 by C2
- `AVG(Quantity)` - Average of Quantity column
- `(A1+B1)*C1` - Arithmetic expression

## Summary Rows

Summary rows are automatically added at the bottom of the Excel file:

- **SUM**: Sum of column values
- **AVG**: Average of column values
- **MIN**: Minimum value in column
- **MAX**: Maximum value in column

## Background Tasks

For large Excel files, you can generate them asynchronously:

```json
{
  "include_formulas": true,
  "include_summary_rows": true,
  "background_task": true
}
```

The API will return immediately with status `processing`. Check the file status later using the files endpoint.

## Error Handling

The API uses proper HTTP status codes:

- `200` - Success
- `201` - Created
- `400` - Bad Request (validation errors)
- `401` - Unauthorized
- `404` - Not Found
- `500` - Internal Server Error

Error responses include a `detail` field with the error message.

## Logging

All API requests and errors are logged. Logs include:
- Request method and path
- User ID (if authenticated)
- Response status code
- Error details with stack traces

## Testing

Sample test data is available in `tests/test_data_examples.py` with examples for:
- Sales Report template
- Employee Attendance template
- Inventory template

## Development

### Running in Development Mode

```bash
uvicorn app.main:app --reload
```

### Running Tests

```bash
pytest tests/
```

## Production Deployment

1. Set `DEBUG=False` in `.env`
2. Use a strong `JWT_SECRET_KEY`
3. Configure proper CORS origins
4. Use a production MongoDB instance
5. Set up proper file storage (consider cloud storage for production)
6. Use a production ASGI server like Gunicorn with Uvicorn workers:

```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## License

This project is licensed under the MIT License.

## Support

For issues and questions, please open an issue on the repository.

