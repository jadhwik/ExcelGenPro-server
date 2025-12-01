"""
Sample test data examples for ExcelGen Pro API
These examples demonstrate how to use the API endpoints
"""

# Example 1: Create a Sales Report Template
SALES_TEMPLATE = {
    "name": "Sales Report Q1 2024",
    "columns": [
        {
            "name": "Product Name",
            "type": "text",
            "required": True,
            "validation_rules": {
                "min_length": 1,
                "max_length": 100
            }
        },
        {
            "name": "Quantity",
            "type": "number",
            "required": True,
            "validation_rules": {
                "min": 0,
                "max": 10000
            }
        },
        {
            "name": "Unit Price",
            "type": "number",
            "required": True,
            "validation_rules": {
                "min": 0
            }
        },
        {
            "name": "Sale Date",
            "type": "date",
            "required": True,
            "validation_rules": {
                "format": "%Y-%m-%d"
            }
        },
        {
            "name": "Region",
            "type": "dropdown",
            "required": True,
            "validation_rules": {
                "options": ["North", "South", "East", "West"]
            }
        }
    ],
    "formula_columns": [
        {
            "name": "Total Amount",
            "formula": "B2*C2"  # Quantity * Unit Price (for row 2)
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
        },
        {
            "type": "MAX",
            "column_name": "Quantity",
            "label": "Max Quantity"
        }
    ]
}

# Example 2: Sample data for Sales Report
SALES_DATA = {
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
        },
        {
            "data": {
                "Product Name": "Keyboard",
                "Quantity": 30,
                "Unit Price": 79.99,
                "Sale Date": "2024-01-17",
                "Region": "East"
            }
        },
        {
            "data": {
                "Product Name": "Monitor",
                "Quantity": 15,
                "Unit Price": 299.99,
                "Sale Date": "2024-01-18",
                "Region": "West"
            }
        }
    ]
}

# Example 3: Employee Attendance Template
ATTENDANCE_TEMPLATE = {
    "name": "Employee Attendance",
    "columns": [
        {
            "name": "Employee ID",
            "type": "text",
            "required": True,
            "validation_rules": {
                "pattern": "^EMP\\d{4}$"
            }
        },
        {
            "name": "Employee Name",
            "type": "text",
            "required": True
        },
        {
            "name": "Days Present",
            "type": "number",
            "required": True,
            "validation_rules": {
                "min": 0,
                "max": 31
            }
        },
        {
            "name": "Days Absent",
            "type": "number",
            "required": True,
            "validation_rules": {
                "min": 0,
                "max": 31
            }
        },
        {
            "name": "Department",
            "type": "dropdown",
            "required": True,
            "validation_rules": {
                "options": ["IT", "HR", "Finance", "Sales", "Marketing"]
            }
        }
    ],
    "formula_columns": [
        {
            "name": "Total Days",
            "formula": "C2+D2"  # Days Present + Days Absent
        },
        {
            "name": "Attendance Rate",
            "formula": "(C2/(C2+D2))*100"  # Percentage
        }
    ],
    "summary_rows": [
        {
            "type": "SUM",
            "column_name": "Days Present",
            "label": "Total Present Days"
        },
        {
            "type": "AVG",
            "column_name": "Attendance Rate",
            "label": "Average Attendance Rate"
        }
    ]
}

# Example 4: Sample data for Attendance
ATTENDANCE_DATA = {
    "rows": [
        {
            "data": {
                "Employee ID": "EMP0001",
                "Employee Name": "John Doe",
                "Days Present": 22,
                "Days Absent": 0,
                "Department": "IT"
            }
        },
        {
            "data": {
                "Employee ID": "EMP0002",
                "Employee Name": "Jane Smith",
                "Days Present": 20,
                "Days Absent": 2,
                "Department": "HR"
            }
        },
        {
            "data": {
                "Employee ID": "EMP0003",
                "Employee Name": "Bob Johnson",
                "Days Present": 21,
                "Days Absent": 1,
                "Department": "Finance"
            }
        }
    ]
}

# Example 5: Inventory Template
INVENTORY_TEMPLATE = {
    "name": "Product Inventory",
    "columns": [
        {
            "name": "SKU",
            "type": "text",
            "required": True
        },
        {
            "name": "Product Name",
            "type": "text",
            "required": True
        },
        {
            "name": "Stock Quantity",
            "type": "number",
            "required": True,
            "validation_rules": {
                "min": 0
            }
        },
        {
            "name": "Reorder Level",
            "type": "number",
            "required": True,
            "validation_rules": {
                "min": 0
            }
        },
        {
            "name": "Unit Cost",
            "type": "number",
            "required": True,
            "validation_rules": {
                "min": 0
            }
        }
    ],
    "formula_columns": [
        {
            "name": "Total Value",
            "formula": "C2*E2"  # Stock Quantity * Unit Cost
        },
        {
            "name": "Needs Reorder",
            "formula": "IF(C2<D2, 'Yes', 'No')"  # Note: IF function would need custom implementation
        }
    ],
    "summary_rows": [
        {
            "type": "SUM",
            "column_name": "Total Value",
            "label": "Total Inventory Value"
        },
        {
            "type": "MIN",
            "column_name": "Stock Quantity",
            "label": "Lowest Stock"
        }
    ]
}

# Example API Usage (cURL commands)
API_EXAMPLES = """
# 1. Register a new user
curl -X POST "http://localhost:8000/api/v1/auth/register" \\
  -H "Content-Type: application/json" \\
  -d '{
    "email": "user@example.com",
    "password": "securepassword123"
  }'

# 2. Login and get token
curl -X POST "http://localhost:8000/api/v1/auth/login" \\
  -H "Content-Type: application/x-www-form-urlencoded" \\
  -d "username=user@example.com&password=securepassword123"

# 3. Create a template (use token from login)
curl -X POST "http://localhost:8000/api/v1/templates" \\
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "name": "Sales Report Q1 2024",
    "columns": [
      {
        "name": "Product Name",
        "type": "text",
        "required": true
      },
      {
        "name": "Quantity",
        "type": "number",
        "required": true,
        "validation_rules": {"min": 0}
      }
    ],
    "formula_columns": [
      {
        "name": "Total",
        "formula": "B2*C2"
      }
    ],
    "summary_rows": [
      {
        "type": "SUM",
        "column_name": "Total",
        "label": "Grand Total"
      }
    ]
  }'

# 4. Upload data
curl -X POST "http://localhost:8000/api/v1/templates/{template_id}/data" \\
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "rows": [
      {
        "data": {
          "Product Name": "Laptop",
          "Quantity": 10,
          "Unit Price": 999.99
        }
      }
    ]
  }'

# 5. Generate Excel file
curl -X POST "http://localhost:8000/api/v1/templates/{template_id}/generate" \\
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{
    "include_formulas": true,
    "include_summary_rows": true,
    "background_task": false
  }'

# 6. Preview data as JSON
curl -X GET "http://localhost:8000/api/v1/templates/{template_id}/preview" \\
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# 7. List generated files
curl -X GET "http://localhost:8000/api/v1/files" \\
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# 8. Download Excel file
curl -X GET "http://localhost:8000/api/v1/files/{file_id}/download" \\
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \\
  --output sales_report.xlsx
"""

