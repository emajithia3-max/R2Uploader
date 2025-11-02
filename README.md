# Cloudflare R2 File Uploader

A production-ready Python script to upload files to Cloudflare R2 storage using the S3-compatible API. Perfect for hosting 3D models, images, videos, and other static assets.

## Features

- Upload single files or entire directories
- Real-time progress bar showing MB uploaded and percentage
- Automatic content-type detection for common file formats
- Public URL generation for uploaded files
- List all files in your bucket
- Custom domain support
- Cross-platform (Windows, Mac, Linux)
- User-friendly error messages
- Secure credential management

## Quick Start

### Option 1: Automated Setup (Linux/Mac)

```bash
./quick_start.sh
```

### Option 2: Automated Setup (Windows)

```cmd
quick_start.bat
```

### Option 3: Manual Setup

1. **Install Python 3.7+** (if not already installed)

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure credentials**:
   ```bash
   cp config.example.py config.py
   ```

4. **Edit config.py** with your R2 credentials:
   ```python
   R2_ACCOUNT_ID = "your_account_id"
   R2_ACCESS_KEY_ID = "your_access_key_id"
   R2_SECRET_ACCESS_KEY = "your_secret_access_key"
   R2_BUCKET_NAME = "your_bucket_name"
   CUSTOM_DOMAIN = ""  # Optional
   ```

## Getting R2 Credentials

1. **Sign up for Cloudflare** at https://dash.cloudflare.com/sign-up

2. **Navigate to R2**:
   - Go to your Cloudflare dashboard
   - Click "R2" in the left sidebar
   - Click "Create bucket" and name it

3. **Get your Account ID**:
   - Your account ID is visible in the R2 dashboard URL
   - Format: `https://dash.cloudflare.com/<ACCOUNT_ID>/r2`

4. **Create API Token**:
   - Click "Manage R2 API Tokens"
   - Click "Create API Token"
   - Give it a name (e.g., "R2 Uploader")
   - Select permissions: "Object Read & Write"
   - Click "Create API Token"
   - **Save the Access Key ID and Secret Access Key** (you won't see them again!)

5. **Enable Public Access** (REQUIRED for public URLs):
   - Go to your bucket in R2 dashboard
   - Click the bucket name
   - Click **"Settings"** tab
   - Scroll to **"Public access"** section
   - Click **"Allow Access"** button
   - Confirm that you want to make objects publicly accessible
   - Your public domain will be shown (e.g., `pub-xxxxx.r2.dev`)
   - **Important**: All objects in the bucket will be publicly readable at the pub-xxxxx.r2.dev domain

## Important: Public Access Setup

**Before uploading files**, you MUST enable public access on your bucket:

1. In R2 Dashboard, click your bucket name
2. Go to Settings → Public access
3. Click "Allow Access" or "Enable public access"
4. Accept the confirmation dialog

Without this, you'll get **401 Unauthorized** errors when trying to access uploaded files via public URLs.

R2 uses **bucket-level** public access (not per-file permissions like S3 ACLs). Once enabled, all files in the bucket are publicly accessible.

## Usage

### Upload a Single File

```bash
python r2_uploader.py spaceship.glb
```

Output:
```
📁 File: spaceship.glb
📦 Destination: spaceship.glb
📏 Size: 2.45 MB
🏷️  Type: model/gltf-binary

📤 Uploading spaceship.glb: 100.0% (2.45MB / 2.45MB)
✅ Upload successful!
🌐 Public URL: https://pub-xxxxx.r2.dev/spaceship.glb
```

### Upload with Custom Path

```bash
python r2_uploader.py model.glb models/v2/spaceship.glb
```

This uploads `model.glb` to `models/v2/spaceship.glb` in your bucket.

### Upload Entire Directory

```bash
python r2_uploader.py --dir ./3d-assets
```

This uploads all files from `./3d-assets` while preserving directory structure.

### List All Files in Bucket

```bash
python r2_uploader.py --list
```

Output:
```
📋 Listing files in bucket: my-bucket

File                                               Size (MB)    Last Modified
================================================================================
spaceship.glb                                           2.45  2025-01-15 10:30:00
  🌐 https://pub-xxxxx.r2.dev/spaceship.glb

models/v2/spaceship.glb                                 2.45  2025-01-15 10:32:00
  🌐 https://pub-xxxxx.r2.dev/models/v2/spaceship.glb

================================================================================
Total: 2 file(s), 4.90 MB
```

### Get Help

```bash
python r2_uploader.py --help
```

## Supported File Types

The script automatically detects content types for:

- **3D Models**: `.glb`, `.gltf`
- **Images**: `.jpg`, `.jpeg`, `.png`, `.gif`
- **Videos**: `.mp4`, `.webm`
- **Audio**: `.mp3`, `.wav`
- **Documents**: `.pdf`, `.txt`, `.json`
- **Web**: `.html`, `.css`, `.js`
- And many more...

## Custom Domain Setup

If you want to use your own domain instead of the default `r2.dev` domain:

1. **Add your domain in Cloudflare**:
   - Go to your bucket settings in R2 dashboard
   - Click "Custom Domains"
   - Add your domain (e.g., `cdn.yourdomain.com`)
   - Follow the DNS setup instructions

2. **Update config.py**:
   ```python
   CUSTOM_DOMAIN = "cdn.yourdomain.com"
   ```

3. **URLs will now use your custom domain**:
   ```
   https://cdn.yourdomain.com/spaceship.glb
   ```

## Pricing

Cloudflare R2 offers generous free tier and competitive pricing:

- **Storage**: $0.015 per GB/month
- **Class A Operations** (writes): $4.50 per million requests
- **Class B Operations** (reads): $0.36 per million requests
- **Egress**: FREE (no bandwidth charges!)

**Free Tier**:
- 10 GB storage/month
- 1 million Class A operations/month
- 10 million Class B operations/month

For most small to medium projects, you'll stay within the free tier!

## Troubleshooting

### Error: "config.py not found"

**Solution**: Copy the example config and add your credentials:
```bash
cp config.example.py config.py
nano config.py  # or use any text editor
```

### Error: "Invalid or missing R2 credentials"

**Solution**:
- Verify your credentials in config.py are correct
- Make sure there are no extra spaces or quotes
- Regenerate your API token if needed

### Error: "Access Denied" or "403 Forbidden"

**Solution**:
- Ensure your API token has "Object Read & Write" permissions
- Verify the bucket name is correct
- Check that the bucket exists in your account

### Error: "Bucket not found"

**Solution**:
- Double-check the bucket name in config.py
- Ensure the bucket is created in your R2 dashboard
- Bucket names are case-sensitive

### Files upload but URLs don't work

**Solution**:
- Enable public access on your bucket in the R2 dashboard
- Go to bucket settings > Public access
- Enable the public URL domain

### Progress bar not showing

**Solution**:
- Some terminals don't support carriage returns
- The file will still upload; check for the success message
- Try a different terminal emulator

## Security Notes

- **NEVER commit config.py to version control** - it's already in `.gitignore`
- Store credentials securely
- Use API tokens with minimal required permissions
- Rotate API tokens periodically
- Consider using environment variables for production deployments

## Advanced Usage

### Environment Variables (Alternative to config.py)

You can also use environment variables:

```bash
export R2_ACCOUNT_ID="your_account_id"
export R2_ACCESS_KEY_ID="your_access_key_id"
export R2_SECRET_ACCESS_KEY="your_secret_access_key"
export R2_BUCKET_NAME="your_bucket_name"

python r2_uploader.py file.glb
```

### Batch Uploads with Shell Script

```bash
#!/bin/bash
for file in *.glb; do
    python r2_uploader.py "$file" "models/$file"
done
```

### Integration with CI/CD

```yaml
# Example GitHub Actions workflow
- name: Upload to R2
  run: |
    pip install -r requirements.txt
    python r2_uploader.py --dir ./dist
  env:
    R2_ACCOUNT_ID: ${{ secrets.R2_ACCOUNT_ID }}
    R2_ACCESS_KEY_ID: ${{ secrets.R2_ACCESS_KEY_ID }}
    R2_SECRET_ACCESS_KEY: ${{ secrets.R2_SECRET_ACCESS_KEY }}
    R2_BUCKET_NAME: ${{ secrets.R2_BUCKET_NAME }}
```

## Requirements

- Python 3.7 or higher
- boto3 >= 1.28.0
- botocore >= 1.31.0

## License

This project is provided as-is for use with Cloudflare R2 storage.

## Support

For issues or questions:
- Check the Troubleshooting section above
- Review Cloudflare R2 documentation: https://developers.cloudflare.com/r2/
- Verify your configuration and credentials

## Credits

Built with Python and boto3 for seamless Cloudflare R2 integration.
