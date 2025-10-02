from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn
import json
from datetime import datetime
import os
from dotenv import load_dotenv
from simple_salesforce import Salesforce

# Load environment variables
load_dotenv()

# Initialize Salesforce connection
def get_salesforce_connection():
    try:
        username = os.getenv('SALESFORCE_USERNAME')
        password = os.getenv('SALESFORCE_PASSWORD')
        security_token = os.getenv('SALESFORCE_SECURITY_TOKEN')
        domain = os.getenv('SALESFORCE_DOMAIN')
        print(f"🔐 Connecting to Salesforce for: {username}")
        print(f"🔐 Domain: {domain}")
        print(f"🔐 Username: {username}")
        print(f"🔐 Password: {password}")
        print(f"🔐 Security Token: {security_token}")

        
        # Simple connection - let the library handle domain detection
        sf = Salesforce(
            username=username,
            password=password,
            security_token=security_token,
            domain=domain
        )
        
        print("✅ Salesforce connected successfully!")
        return sf
        
    except Exception as e:
        print(f"❌ Salesforce connection failed: {e}")
        return None

def store_in_salesforce(data):
    """Store call analysis data in Salesforce"""
    try:
        sf = get_salesforce_connection()
        if not sf:
            return None
        
        # Prepare data for Salesforce
        lead_data = {
            'FirstName': data.get('first_name', ''),
            'LastName': data.get('last_name', ''),
            'Email': data.get('user_email', ''),
            'Phone': data.get('user_number', ''),
            'Company': 'Retell AI Call',
            'LeadSource': 'AI Phone Call',
            'Status': 'New',
            'Description': f"Damage Type: {data.get('What Type of damage', 'N/A')}\nDamage Amount: {data.get('damage_amount', 'N/A')}\nCustomer Type: {data.get('customer_type', 'N/A')}"
        }
        
        # Remove empty fields
        lead_data = {k: v for k, v in lead_data.items() if v}
        
        # Create Lead in Salesforce
        result = sf.Lead.create(lead_data)
        return result.get('id')
        
    except Exception as e:
        print(f"❌ Salesforce storage error: {e}")
        return None

app = FastAPI(title="Retell AI Webhook Server", version="1.0.0")

@app.get("/")
async def root():
    return {"message": "Retell AI Webhook Server is running!", "status": "active"}

@app.post("/webhook/retell")
async def retell_webhook(request: Request):
    """
    Webhook endpoint to receive post-call analysis data from Retell AI
    """
    try:
        # Get the raw body
        body = await request.body()
        
        # Parse JSON data
        data = json.loads(body)
        
        # Print separator for better readability
        print("\n" + "="*60)
        print(f"📞 NEW CALL ANALYSIS RECEIVED - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        # Display all received data
        print("📋 RAW DATA FROM RETELL AI:")
        print(json.dumps(data, indent=2))
        
        # Extract and display the specific fields we're interested in
        print("\n🔍 EXTRACTED CALL ANALYSIS DATA:")
        print("-" * 40)
        
        # Check if the data contains the expected structure
        if 'call' in data and 'call_analysis' in data['call'] and 'custom_analysis_data' in data['call']['call_analysis']:
            extracted = data['call']['call_analysis']['custom_analysis_data']
            print("✅ Found data in call.call_analysis.custom_analysis_data")
        elif 'call_analysis' in data and 'custom_analysis_data' in data['call_analysis']:
            extracted = data['call_analysis']['custom_analysis_data']
            print("✅ Found data in call_analysis.custom_analysis_data")
        elif 'extracted_data' in data:
            extracted = data['extracted_data']
            print("✅ Found data in extracted_data")
        elif 'analysis' in data:
            extracted = data['analysis']
            print("✅ Found data in analysis")
        else:
            # If structure is different, show the main data
            extracted = data
            print("⚠️ Using main data structure")
        
        print(f"🔍 Extracted data keys: {list(extracted.keys()) if isinstance(extracted, dict) else 'Not a dict'}")
        
        # Display the specific fields we configured in Retell AI
        fields_to_display = [
            'first_name',
            'last_name',
            'user_email', 
            'user_number',
            'What Type of damage',
            'damage_amount',
            'customer_type'
        ]
        
        for field in fields_to_display:
            value = extracted.get(field, "Not provided")
            print(f"  {field}: {value}")
        
        # Store data in Salesforce
        print("\n💾 STORING DATA IN SALESFORCE:")
        print("-" * 40)
        salesforce_result = store_in_salesforce(extracted)
        if salesforce_result:
            print(f"✅ Successfully stored in Salesforce: {salesforce_result}")
        else:
            print("❌ Failed to store in Salesforce")
        
        # Check for additional metadata
        print("\n📊 ADDITIONAL METADATA:")
        print("-" * 40)
        
        # Display call metadata if available
        metadata_fields = ['call_id', 'call_duration', 'timestamp', 'call_status']
        for field in metadata_fields:
            if field in data:
                print(f"  {field}: {data[field]}")
        
        print("="*60)
        print("✅ Data successfully received and processed!")
        print("="*60 + "\n")
        
        # Return success response to Retell AI
        return JSONResponse(
            status_code=200,
            content={
                "status": "success",
                "message": "Data received successfully",
                "timestamp": datetime.now().isoformat()
            }
        )
        
    except json.JSONDecodeError as e:
        print(f"❌ JSON Decode Error: {e}")
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": "Invalid JSON data"}
        )
    except Exception as e:
        print(f"❌ Error processing webhook: {e}")
        return JSONResponse(
            status_code=500,
            content={"status": "error", "message": "Internal server error"}
        )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/test-salesforce")
async def test_salesforce():
    """Test Salesforce connection"""
    sf = get_salesforce_connection()
    if sf:
        try:
            # Try to get user info
            user_info = sf.query("SELECT Id, Name FROM User LIMIT 1")
            return {
                "status": "success", 
                "message": "Salesforce connection working!",
                "user_info": user_info
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Salesforce query failed: {e}"
            }
    else:
        return {
            "status": "error",
            "message": "Salesforce connection failed"
        }

if __name__ == "__main__":
    print("🚀 Starting Retell AI Webhook Server...")
    print("📡 Server will be available at: http://localhost:8000")
    print("🔗 Webhook URL: http://localhost:8000/webhook/retell")
    print("💡 Use ngrok to expose this locally for Retell AI")
    print("\n" + "="*50)
    
    # Get port from environment (for Render.com deployment)
    port = int(os.getenv("PORT", 8000))
    
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=port, 
        log_level="info"
    )
