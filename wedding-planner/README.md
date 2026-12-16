# Wedding Planner

A simple, responsive wedding invitation website built with **HTML** and **CSS**.
Guests can download the wedding invitation PDF with one click. The PDF is stored in an **Amazon S3** bucket.

## Features
- Clean, elegant, mobile-friendly design
- One-click invitation PDF download
- Invitation file served from Amazon S3
- No frameworks or build tools needed

## Project Structure
```
wedding-planner/
├── index.html      # Main page
├── style.css       # Styling
├── sample/
│   └── Wedding-Invitation.pdf   # Sample invitation (placeholder details)
├── .gitignore
└── README.md
```

## AWS Services Used
- **Amazon S3**: stores the invitation PDF
- **S3 Bucket Policy**: allows public read access to the PDF
- **S3 Static Website Hosting** (optional): hosts `index.html` and `style.css`

## Setup

### 1. Upload the PDF to S3
Upload your invitation PDF to your S3 bucket (for example `wedding-invitation.pdf`).

### 2. Allow public read access
In the S3 console, open the bucket, go to **Permissions**, and turn off **Block public access**. Then add this **Bucket policy** (replace `your-bucket-name` and the file name):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadInvitation",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::your-bucket-name/wedding-invitation.pdf"
    }
  ]
}
```

### 3. Update the download link
In `index.html`, replace the `href` of the download button with your S3 object URL:

```html
<a href="https://your-bucket-name.s3.amazonaws.com/wedding-invitation.pdf" ...>
```

### 4. Run locally
Open `index.html` in any browser.

## Deploy
**Option A: S3 static website hosting**
1. Create a bucket and enable **Static website hosting** (index document: `index.html`).
2. Upload `index.html` and `style.css`.
3. Make them publicly readable with a bucket policy.

**Option B: GitHub Pages**
1. Push this repo to GitHub.
2. Go to **Settings, Pages**, select the `main` branch and `/ (root)`, then Save.
3. Your site will be live at `https://<your-username>.github.io/<repo-name>/`.

## Upload to GitHub
```bash
cd wedding-planner
git init
git add .
git commit -m "Initial commit: Wedding Planner"
git branch -M main
git remote add origin https://github.com/<your-username>/wedding-planner.git
git push -u origin main
```

## Customize
- Change colors and fonts in `style.css`
- Edit the invitation text in `index.html`
- Replace the sample PDF with your real invitation in S3
