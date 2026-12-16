# AWS Event-Driven AI Bill Processor

An automated cloud pipeline that extracts structured data from uploaded bills.
- **Storage & Trigger:** Amazon S3 triggers an AWS Lambda function on file upload.
- **AI Parsing:** Google Gemini API extracts vendor, date, and amount details.
- **Database:** Structured records are saved into Amazon RDS (MySQL) using a custom `pymysql` Lambda Layer
