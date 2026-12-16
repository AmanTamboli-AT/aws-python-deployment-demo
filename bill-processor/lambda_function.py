import os
import json
import urllib.parse
import boto3
import pymysql
import google.generativeai as genai

# Setup Gemini API
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))
s3_client = boto3.client('s3')

def get_db_connection():
    return pymysql.connect(
        host=os.environ['DB_HOST'],
        user=os.environ['DB_USER'],
        password=os.environ['DB_PASSWORD'],
        database=os.environ['DB_NAME'],
        cursorclass=pymysql.cursors.DictCursor
    )

def lambda_handler(event, context):
    try:
        # 1. Parse bucket and key from S3 Event
        record = event['Records'][0]
        bucket = record['s3']['bucket']['name']
        key = urllib.parse.unquote_plus(record['s3']['object']['key'], encoding='utf-8')
        
        # 2. Download bill image from S3 into memory
        s3_response = s3_client.get_object(Bucket=bucket, Key=key)
        image_bytes = s3_response['Body'].read()
        
        # 3. Call Gemini 3 Flash / 1.5 Flash model with image input
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        prompt = """
        Analyze this utility bill image and extract the following metrics in valid JSON format:
        {
          "energy_usage_kwh": <float or null>,
          "cost": <float or null>,
          "carbon_emissions": <float or null>
        }
        Do not output markdown code blocks or extra text, return ONLY raw JSON.
        """
        
        response = model.generate_content([
            prompt,
            {'mime_type': 'image/jpeg', 'data': image_bytes}
        ])
        
        # Parse output JSON
        cleaned_response = response.text.strip().replace("```json", "").replace("```", "")
        extracted_data = json.loads(cleaned_response)
        
        kwh = extracted_data.get("energy_usage_kwh")
        cost = extracted_data.get("cost")
        emissions = extracted_data.get("carbon_emissions")
        
        # 4. Save extracted metrics into RDS MySQL
        connection = get_db_connection()
        with connection.cursor() as cursor:
            sql = """
            INSERT INTO energy_logs (filename, energy_usage_kwh, cost, carbon_emissions)
            VALUES (%s, %s, %s, %s)
            """
            cursor.execute(sql, (key, kwh, cost, emissions))
        connection.commit()
        connection.close()
        
        print(f"Successfully processed {key}: kWh={kwh}, Cost={cost}, Emissions={emissions}")
        return {"statusCode": 200, "body": "Success"}

    except Exception as e:
        print(f"Error processing bill: {str(e)}")
        raise e
