"""Lambda: GetScanResult
Route: GET /get-scan-result?imageId=photo.jpg
The web page polls this until the scanner Lambda has written the result to DynamoDB.
Do NOT add CORS headers here - API Gateway's CORS setting handles that.
"""
import json
import boto3

dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
table = dynamodb.Table('ImageScanResults')


def lambda_handler(event, context):
    params = event.get('queryStringParameters') or {}
    image_id = params.get('imageId')

    if not image_id:
        return {'statusCode': 400, 'body': json.dumps({'error': 'Missing "imageId" query parameter'})}

    item = table.get_item(Key={'imageId': image_id}).get('Item')

    if not item:
        return {'statusCode': 202, 'body': json.dumps({'status': 'pending'})}

    return {
        'statusCode': 200,
        'body': json.dumps({
            'status': 'done',
            'weaponDetected': item.get('weaponDetected', False),
            'labels': item.get('labels', []),
        }),
    }
