"""Lambda: GetUploadUrl
Route: GET /get-upload-url?filename=photo.jpg
Returns a pre-signed S3 PUT URL (valid 5 minutes) so the browser can upload directly to S3.
Do NOT add CORS headers here - API Gateway's CORS setting handles that.
"""
import json
import boto3

REGION = 'ap-south-1'
BUCKET_NAME = 'airport-security-uploads'

# endpoint_url forces the regional hostname, which avoids the S3 "TemporaryRedirect" that browsers report as a CORS error.
s3 = boto3.client('s3', region_name=REGION, endpoint_url=f'https://s3.{REGION}.amazonaws.com')


def lambda_handler(event, context):
    params = event.get('queryStringParameters') or {}
    filename = params.get('filename')

    if not filename:
        return {'statusCode': 400, 'body': json.dumps({'error': 'Missing "filename" query parameter'})}

    url = s3.generate_presigned_url(
        'put_object',
        Params={'Bucket': BUCKET_NAME, 'Key': filename},
        ExpiresIn=300,
    )
    return {'statusCode': 200, 'body': json.dumps({'uploadUrl': url})}
