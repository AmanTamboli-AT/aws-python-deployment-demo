# 📚 BookNook Notes

A serverless notes web app with a cozy library theme. Write, search, edit and delete notes from a simple web page. Everything is stored in the cloud on AWS.

Built with **HTML/CSS/JavaScript**, **Amazon API Gateway**, **AWS Lambda (Python)** and **Amazon S3**.

## Features

- Add a note
- Show all notes (with date and time)
- Search notes by keyword
- Edit a note and save it
- Delete a note
- No servers to manage

## Architecture

```
Browser (index.html)
        |
        v
Amazon API Gateway  (REST API, /notes: GET, POST, PUT, DELETE)
        |
        v
AWS Lambda  (Python, Lambda proxy integration)
        |
        v
Amazon S3  (notes.json)
```

## Project structure

```
booknook-notes/
├── frontend/
│   └── index.html          # the web page
├── backend/
│   ├── lambda_function.py  # Lambda code (CRUD logic)
│   └── iam-policy.json     # S3 permissions for the Lambda role
├── LICENSE
└── README.md
```

## API

All requests go to the `/notes` resource.

| Method | Body | What it does |
|--------|------|--------------|
| GET | none | Returns all notes: `{"notes": [...]}` |
| POST | `{"note": "text"}` | Adds a note |
| PUT | `{"id": "...", "note": "new text"}` | Edits a note |
| DELETE | `{"id": "..."}` | Deletes a note |

Each note is stored as `{ "id", "text", "timestamp" }` inside `notes.json`.

## Setup

### 1. Create an S3 bucket
Create a bucket (for example `my-booknook-notes`). Keep it **private**. Only Lambda needs access.

### 2. Create the Lambda function
1. Lambda → Create function → Runtime **Python 3.12**.
2. Paste the code from `backend/lambda_function.py`.
3. Change `BUCKET_NAME` at the top to your bucket name.
4. Click **Deploy**.

### 3. Give Lambda access to S3
1. Open the Lambda's execution role in IAM.
2. Add an inline policy using `backend/iam-policy.json`.
3. Replace `YOUR-BUCKET-NAME` with your bucket name.

### 4. Create the API in API Gateway
1. Create a **REST API**.
2. Create a resource `/notes`.
3. Add methods **GET, POST, PUT, DELETE**, each with **Lambda proxy integration** pointing to your function.
4. Select `/notes` → **Enable CORS** (include all four methods).
5. **Deploy API** to a stage such as `prod`.
6. Copy the **Invoke URL**.

### 5. Connect the front end
In `frontend/index.html`, set the API URL (remember the `/notes` at the end):

```js
const API_URL = "https://YOUR-API-ID.execute-api.YOUR-REGION.amazonaws.com/prod/notes";
```

Open `index.html` in your browser and start taking notes.

## Troubleshooting

| Error | Fix |
|-------|-----|
| `Failed to fetch` / CORS error | Make sure the URL ends with `/notes`, CORS is enabled, and you **redeployed** the API |
| `AccessDenied ... s3:ListBucket` | Add `s3:ListBucket` on the bucket itself in the IAM policy |
| 403 or 500 after adding methods | Redeploy the API to your stage |

## Limitations

- The API has **no authentication**. Anyone with the URL can read and change notes. Add an API key, Cognito or another authorizer before using it for private data.
- All notes live in one `notes.json` file, so two simultaneous writes could overwrite each other. Fine for personal use; use DynamoDB for multi-user apps.
- CORS is set to `*` for easy local testing. Restrict it to your own domain in production.

## Future ideas

- Move storage to DynamoDB
- Add user login with Amazon Cognito
- Host the front end on S3 static website hosting or CloudFront
- Add tags and pinned notes

## License

MIT, see [LICENSE](LICENSE).
