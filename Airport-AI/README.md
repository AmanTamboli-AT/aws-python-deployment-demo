# Checkpoint AI - Airport Image Security Screening

A serverless web app that screens uploaded images for weapons using AWS. Upload an image on the web page, and within a few seconds you get a **CLEAR** or **ALERT** verdict. Every scan is logged, and weapon detections trigger an email/SMS notification.

## How it works

```mermaid
flowchart TD
    A[Web page<br/>index.html] -->|1. ask for upload link| B[API Gateway<br/>GET /get-upload-url]
    B --> C[Lambda<br/>GetUploadUrl]
    C -->|pre-signed URL| A
    A -->|2. PUT image| D[(S3 bucket<br/>airport-security-uploads)]
    D -->|3. S3 event| E[Lambda<br/>ImageSecurityScanner]
    E -->|4. detect_labels| F[Amazon Rekognition]
    E -->|5. save labels| G[(DynamoDB<br/>ImageScanResults)]
    E -->|6. weapon found| H[Amazon SNS<br/>email / SMS alert]
    A -->|7. poll result| I[API Gateway<br/>GET /get-scan-result]
    I --> J[Lambda<br/>GetScanResult]
    J --> G
```

## Project structure

```
airport-security-ai/
├── index.html                       # Upload page (HTML + CSS + JS)
├── config.js                        # API Gateway endpoint goes here
├── lambda/
│   ├── get_upload_url.py            # Makes pre-signed S3 upload links
│   ├── image_security_scanner.py    # S3-triggered: Rekognition -> DynamoDB -> SNS
│   └── get_scan_result.py           # Lets the page read the result
├── aws-config/
│   └── s3-cors.json                 # CORS rules for the S3 bucket
└── README.md
```

## AWS setup (region: ap-south-1)

1. **S3 bucket** - create `airport-security-uploads` (keep "Block public access" ON). Under *Permissions -> CORS*, paste `aws-config/s3-cors.json`.
2. **DynamoDB table** - `ImageScanResults`, partition key `imageId` (String), on-demand capacity.
3. **SNS topic** - create a Standard topic `WeaponAlertTopic`, add an Email (or SMS) subscription, and confirm it from your inbox.
4. **Lambda `GetUploadUrl`** (Python 3.12) - paste `lambda/get_upload_url.py`. Role needs S3 `PutObject` on the bucket.
5. **Lambda `ImageSecurityScanner`** (Python 3.12) - paste `lambda/image_security_scanner.py`.
   - Timeout: 30 seconds.
   - Environment variable `SNS_TOPIC_ARN` = your topic ARN.
   - Role needs: S3 read, `rekognition:DetectLabels`, DynamoDB `PutItem`, SNS `Publish`.
   - Add an **S3 trigger**: bucket `airport-security-uploads`, event *All object create events*.
6. **Lambda `GetScanResult`** (Python 3.12) - paste `lambda/get_scan_result.py`. Role needs DynamoDB `GetItem`.
7. **API Gateway (HTTP API)** named `airport-security-api`:
   - Route `GET /get-upload-url` -> `GetUploadUrl`
   - Route `GET /get-scan-result` -> `GetScanResult`
   - **CORS**: allow origin `*`, method `GET`, headers `*`. (CORS is set here only - do not also add CORS headers inside the Lambda code, or the browser sees duplicate headers and blocks the request.)
8. Put your API invoke URL in `config.js`:
   ```js
   window.APP_CONFIG = { API_ENDPOINT: "https://<api-id>.execute-api.ap-south-1.amazonaws.com/get-upload-url" };
   ```

## Run locally

Do not open `index.html` by double-clicking (`file://` pages have a `null` origin and get blocked). Serve it instead:

```bash
python -m http.server 8000
# then open http://localhost:8000/index.html
```

Leave `API_ENDPOINT` empty in `config.js` to try the page in **demo mode** (no AWS needed - file names containing "gun", "knife", "weapon" or "blade" simulate an alert).

## Host on GitHub Pages

Repo -> **Settings -> Pages** -> deploy from branch `main` / root. Then open `https://<your-username>.github.io/<repo-name>/`.

## Troubleshooting

| Problem | Fix |
|---|---|
| `Not Found` from the API | Route path must match exactly (`/get-upload-url`) and be attached to the Lambda. |
| `Internal Server Error` | Open the Lambda's CloudWatch logs; usually a missing `?filename=` or a wrong bucket/table name. |
| CORS error on the API call | Configure CORS in API Gateway and remove CORS headers from the Lambda code. |
| CORS error on the S3 upload | Add `aws-config/s3-cors.json` to the bucket, and keep `endpoint_url` in `get_upload_url.py` so the URL uses the regional hostname. |
| Always "no threat" | The scanner Lambda has no S3 trigger, or `GetScanResult` / its route is missing. Check DynamoDB for the item. |
| No alert email | Confirm the SNS subscription and set `SNS_TOPIC_ARN` on the scanner Lambda. |

## Notes

- Rekognition's general label detection is good for demos. For production-grade screening (e.g. X-ray baggage images) train **Rekognition Custom Labels** on your own dataset.
- Tighten IAM roles to the specific bucket/table/topic ARNs, and restrict `AllowedOrigins` in the S3 CORS rules to your real site URL.
- The upload endpoint has no authentication, so anyone with the URL can upload to your bucket. Add an API Gateway authorizer or rate limiting before sharing it publicly.

## Tech stack

HTML, CSS, JavaScript - AWS S3, Lambda, API Gateway, Rekognition, DynamoDB, SNS.
