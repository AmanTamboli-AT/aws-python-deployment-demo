🎬 STREAMR — Netflix-style OTT Platform
A Netflix-inspired video streaming website built with HTML, CSS and JavaScript.
Videos are stored in an AWS S3 bucket and listed automatically on the page.
✨ Features
Dark Netflix-style UI with hero banner and sticky navbar
Video grid (4 videos) with hover zoom + play button overlay
Lightbox video player (click a card to play, `Esc` to close)
Videos auto-listed from S3 (`ListObjectsV2`) — new uploads appear automatically
Fully responsive (desktop, tablet, mobile)
🗂️ Project Structure
```
streamr/
├── index.html    # entire site (HTML + CSS + JS)
├── README.md
└── .gitignore
```
⚙️ Setup
Create an S3 bucket and upload videos to `videos/` and thumbnails to `thumbs/`
(e.g. `videos/clip1.mp4` ↔ `thumbs/clip1.jpg`).
Add a bucket policy allowing `s3:GetObject` and `s3:ListBucket`.
Enable CORS (GET, HEAD) on the bucket.
In `index.html`, edit:
```js
   const BUCKET_NAME = "streamerr";
   const REGION = "";   // e.g. "ap-south-1" (empty for us-east-1)
   ```
Open `index.html` (use VS Code Live Server for best results).
🔐 S3 Bucket Policy
```json
{
  "Version": "2012-10-17",
  "Statement": [
    { "Sid": "PublicReadGetObject", "Effect": "Allow", "Principal": "*",
      "Action": "s3:GetObject", "Resource": "arn:aws:s3:::streamerr/*" },
    { "Sid": "PublicListBucket", "Effect": "Allow", "Principal": "*",
      "Action": "s3:ListBucket", "Resource": "arn:aws:s3:::streamerr" }
  ]
}
```
🌐 CORS
```json
[{
  "AllowedHeaders": ["*"],
  "AllowedMethods": ["GET", "HEAD"],
  "AllowedOrigins": ["*"],
  "ExposeHeaders": ["Content-Length", "Content-Range", "ETag"],
  "MaxAgeSeconds": 3000
}]
```
🚀 Live Demo
Hosted with GitHub Pages: `https://<your-username>.github.io/<repo-name>/`
🛠️ Tech Stack
HTML5 · CSS3 · JavaScript · AWS S3
