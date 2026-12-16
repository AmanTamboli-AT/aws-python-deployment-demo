"""Lambda: ImageSecurityScanner
Trigger: S3 event (All object create events) on the uploads bucket.
Flow: read uploaded image -> Rekognition detect_labels -> save to DynamoDB -> SNS alert if a weapon label is found.

Environment variables (Configuration -> Environment variables):
  TABLE_NAME     default: ImageScanResults
  SNS_TOPIC_ARN  e.g. arn:aws:sns:ap-south-1:123456789012:WeaponAlertTopic
Timeout: set to at least 30 seconds.
"""
import os
import time
import urllib.parse
import boto3

REGION = 'ap-south-1'
TABLE_NAME = os.environ.get('TABLE_NAME', 'ImageScanResults')
SNS_TOPIC_ARN = os.environ.get('SNS_TOPIC_ARN', '')

# Labels that count as a weapon - extend as needed.
WEAPON_LABELS = {'Weapon', 'Weaponry', 'Gun', 'Firearm', 'Rifle', 'Handgun', 'Pistol', 'Knife', 'Blade', 'Dagger', 'Sword'}

rekognition = boto3.client('rekognition', region_name=REGION)
dynamodb = boto3.resource('dynamodb', region_name=REGION)
sns = boto3.client('sns', region_name=REGION)


def lambda_handler(event, context):
    table = dynamodb.Table(TABLE_NAME)

    bucket = event['Records'][0]['s3']['bucket']['name']
    key = urllib.parse.unquote_plus(event['Records'][0]['s3']['object']['key'])

    response = rekognition.detect_labels(
        Image={'S3Object': {'Bucket': bucket, 'Name': key}},
        MaxLabels=25,
        MinConfidence=70,
    )

    # DynamoDB does not accept Python floats, so confidence is stored as a string.
    labels = [{'Name': l['Name'], 'Confidence': str(round(l['Confidence'], 2))} for l in response['Labels']]
    weapon_found = any(l['Name'] in WEAPON_LABELS for l in response['Labels'])

    table.put_item(Item={
        'imageId': key,
        'bucket': bucket,
        'labels': labels,
        'weaponDetected': weapon_found,
        'timestamp': int(time.time()),
    })

    if weapon_found and SNS_TOPIC_ARN:
        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject='ALERT: Weapon detected in uploaded image',
            Message=f'Weapon detected in image: {key}\nBucket: {bucket}\nLabels: {[l["Name"] for l in labels]}',
        )

    return {'statusCode': 200, 'body': f'Processed {key}, weaponDetected={weapon_found}'}
