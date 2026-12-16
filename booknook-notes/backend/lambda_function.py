import json
import boto3
import uuid
from datetime import datetime

s3 = boto3.client('s3')
BUCKET_NAME = 'YOUR-BUCKET-NAME'  # change to your S3 bucket name
FILE_KEY = 'notes.json'

HEADERS = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Allow-Methods': 'OPTIONS,POST,GET,PUT,DELETE'
}


def lambda_handler(event, context):
    http_method = event.get('httpMethod', '')

    if http_method == 'OPTIONS':
        return {'statusCode': 200, 'headers': HEADERS, 'body': json.dumps('OK')}

    if http_method == 'POST':
        return add_note(event)
    if http_method == 'GET':
        return get_notes()
    if http_method == 'PUT':
        return update_note(event)
    if http_method == 'DELETE':
        return delete_note(event)

    return {
        'statusCode': 405,
        'headers': HEADERS,
        'body': json.dumps({'message': 'Method not allowed'})
    }


def read_notes():
    try:
        obj = s3.get_object(Bucket=BUCKET_NAME, Key=FILE_KEY)
        content = obj['Body'].read().decode('utf-8')
        return json.loads(content) if content else []
    except s3.exceptions.NoSuchKey:
        return []


def write_notes(notes):
    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=FILE_KEY,
        Body=json.dumps(notes, indent=2).encode('utf-8'),
        ContentType='application/json'
    )


def add_note(event):
    try:
        body = json.loads(event.get('body', '{}'))
        note_text = body.get('note', '').strip()

        if not note_text:
            return {'statusCode': 400, 'headers': HEADERS, 'body': json.dumps({'message': 'No note text provided'})}

        notes = read_notes()
        new_note = {
            'id': str(uuid.uuid4()),
            'text': note_text,
            'timestamp': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')
        }
        notes.append(new_note)
        write_notes(notes)

        return {'statusCode': 200, 'headers': HEADERS, 'body': json.dumps({'message': 'Note added successfully'})}

    except Exception as e:
        return {'statusCode': 500, 'headers': HEADERS, 'body': json.dumps({'message': str(e)})}


def get_notes():
    try:
        notes = read_notes()
        return {'statusCode': 200, 'headers': HEADERS, 'body': json.dumps({'notes': notes})}
    except Exception as e:
        return {'statusCode': 500, 'headers': HEADERS, 'body': json.dumps({'message': str(e)})}


def update_note(event):
    try:
        body = json.loads(event.get('body', '{}'))
        note_id = body.get('id', '')
        new_text = body.get('note', '').strip()

        if not note_id or not new_text:
            return {'statusCode': 400, 'headers': HEADERS, 'body': json.dumps({'message': 'id and note are required'})}

        notes = read_notes()
        found = False
        for n in notes:
            if n['id'] == note_id:
                n['text'] = new_text
                n['timestamp'] = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC') + ' (edited)'
                found = True
                break

        if not found:
            return {'statusCode': 404, 'headers': HEADERS, 'body': json.dumps({'message': 'Note not found'})}

        write_notes(notes)
        return {'statusCode': 200, 'headers': HEADERS, 'body': json.dumps({'message': 'Note updated successfully'})}

    except Exception as e:
        return {'statusCode': 500, 'headers': HEADERS, 'body': json.dumps({'message': str(e)})}


def delete_note(event):
    try:
        body = json.loads(event.get('body', '{}'))
        note_id = body.get('id', '')

        if not note_id:
            return {'statusCode': 400, 'headers': HEADERS, 'body': json.dumps({'message': 'id is required'})}

        notes = read_notes()
        new_notes = [n for n in notes if n['id'] != note_id]

        if len(new_notes) == len(notes):
            return {'statusCode': 404, 'headers': HEADERS, 'body': json.dumps({'message': 'Note not found'})}

        write_notes(new_notes)
        return {'statusCode': 200, 'headers': HEADERS, 'body': json.dumps({'message': 'Note deleted successfully'})}

    except Exception as e:
        return {'statusCode': 500, 'headers': HEADERS, 'body': json.dumps({'message': str(e)})}
