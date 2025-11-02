#!/usr/bin/env python3
"""
Cloudflare R2 File Uploader
A Python script to upload files to Cloudflare R2 using the S3-compatible API
"""

import os
import sys
import argparse
import mimetypes
from pathlib import Path
from typing import Optional

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError, NoCredentialsError


# Try to load configuration from config.py, fallback to placeholders
try:
    from config import (
        R2_ACCOUNT_ID,
        R2_ACCESS_KEY_ID,
        R2_SECRET_ACCESS_KEY,
        R2_BUCKET_NAME,
        CUSTOM_DOMAIN
    )
except ImportError:
    print("⚠️  Warning: config.py not found. Using placeholder values.")
    print("   Please copy config.example.py to config.py and add your credentials.\n")
    R2_ACCOUNT_ID = "your_account_id_here"
    R2_ACCESS_KEY_ID = "your_access_key_id_here"
    R2_SECRET_ACCESS_KEY = "your_secret_access_key_here"
    R2_BUCKET_NAME = "your_bucket_name_here"
    CUSTOM_DOMAIN = ""


class ProgressPercentage:
    """Callback class to track upload progress"""

    def __init__(self, filename: str, filesize: int):
        self._filename = filename
        self._size = filesize
        self._seen_so_far = 0

    def __call__(self, bytes_amount):
        self._seen_so_far += bytes_amount
        percentage = (self._seen_so_far / self._size) * 100
        mb_uploaded = self._seen_so_far / (1024 * 1024)
        mb_total = self._size / (1024 * 1024)

        sys.stdout.write(
            f"\r📤 Uploading {self._filename}: "
            f"{percentage:.1f}% ({mb_uploaded:.2f}MB / {mb_total:.2f}MB)"
        )
        sys.stdout.flush()

        if self._seen_so_far >= self._size:
            sys.stdout.write("\n")


class R2Uploader:
    """Cloudflare R2 uploader using S3-compatible API"""

    def __init__(self):
        self.account_id = R2_ACCOUNT_ID
        self.bucket_name = R2_BUCKET_NAME
        self.custom_domain = CUSTOM_DOMAIN

        # Validate configuration
        if "your_" in self.account_id or "your_" in R2_ACCESS_KEY_ID:
            print("❌ Error: Please configure your R2 credentials in config.py")
            print("   Run: cp config.example.py config.py")
            print("   Then edit config.py with your actual credentials\n")
            sys.exit(1)

        # Configure boto3 for R2 with S3v4 signature and path addressing
        self.s3_client = boto3.client(
            's3',
            endpoint_url=f'https://{self.account_id}.r2.cloudflarestorage.com',
            aws_access_key_id=R2_ACCESS_KEY_ID,
            aws_secret_access_key=R2_SECRET_ACCESS_KEY,
            config=Config(
                signature_version='s3v4',
                s3={'addressing_style': 'path'}
            )
        )

    def get_content_type(self, filename: str) -> str:
        """Auto-detect content type based on file extension"""
        content_type, _ = mimetypes.guess_type(filename)

        # Add specific mappings for common 3D/media formats
        extension_map = {
            '.glb': 'model/gltf-binary',
            '.gltf': 'model/gltf+json',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.mp4': 'video/mp4',
            '.webm': 'video/webm',
            '.mp3': 'audio/mpeg',
            '.wav': 'audio/wav',
            '.pdf': 'application/pdf',
            '.json': 'application/json',
            '.txt': 'text/plain',
            '.html': 'text/html',
            '.css': 'text/css',
            '.js': 'application/javascript',
        }

        ext = Path(filename).suffix.lower()
        return extension_map.get(ext, content_type or 'application/octet-stream')

    def get_public_url(self, object_key: str) -> str:
        """Generate public URL for uploaded file"""
        if self.custom_domain:
            return f"https://{self.custom_domain}/{object_key}"
        else:
            return f"https://pub-{self.account_id}.r2.dev/{object_key}"

    def upload_file(self, local_path: str, remote_path: Optional[str] = None) -> bool:
        """
        Upload a single file to R2

        Args:
            local_path: Path to local file
            remote_path: Optional custom path in bucket (defaults to filename)

        Returns:
            True if successful, False otherwise
        """
        try:
            # Validate file exists
            if not os.path.isfile(local_path):
                print(f"❌ Error: File not found: {local_path}")
                return False

            # Determine remote path
            if remote_path is None:
                remote_path = os.path.basename(local_path)

            # Get file size and content type
            file_size = os.path.getsize(local_path)
            content_type = self.get_content_type(local_path)

            print(f"\n📁 File: {local_path}")
            print(f"📦 Destination: {remote_path}")
            print(f"📏 Size: {file_size / (1024 * 1024):.2f} MB")
            print(f"🏷️  Type: {content_type}\n")

            # Create progress callback
            progress = ProgressPercentage(os.path.basename(local_path), file_size)

            # Upload file with public-read ACL
            self.s3_client.upload_file(
                local_path,
                self.bucket_name,
                remote_path,
                ExtraArgs={
                    'ContentType': content_type,
                    'ACL': 'public-read'
                },
                Callback=progress
            )

            # Generate and display public URL
            public_url = self.get_public_url(remote_path)
            print(f"✅ Upload successful!")
            print(f"🌐 Public URL: {public_url}\n")

            return True

        except NoCredentialsError:
            print("❌ Error: Invalid or missing R2 credentials")
            print("   Please check your config.py file\n")
            return False
        except ClientError as e:
            print(f"❌ Error uploading file: {e}")
            return False
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return False

    def upload_directory(self, directory_path: str) -> None:
        """
        Upload all files from a directory to R2

        Args:
            directory_path: Path to local directory
        """
        if not os.path.isdir(directory_path):
            print(f"❌ Error: Directory not found: {directory_path}")
            return

        # Get all files recursively
        files = []
        for root, _, filenames in os.walk(directory_path):
            for filename in filenames:
                full_path = os.path.join(root, filename)
                # Calculate relative path for remote storage
                relative_path = os.path.relpath(full_path, directory_path)
                files.append((full_path, relative_path))

        if not files:
            print(f"⚠️  No files found in {directory_path}")
            return

        print(f"\n📂 Uploading {len(files)} file(s) from {directory_path}...\n")

        success_count = 0
        fail_count = 0

        for local_path, remote_path in files:
            # Normalize path separators for URLs
            remote_path = remote_path.replace('\\', '/')

            if self.upload_file(local_path, remote_path):
                success_count += 1
            else:
                fail_count += 1

        print(f"\n{'='*60}")
        print(f"✅ Successfully uploaded: {success_count} file(s)")
        if fail_count > 0:
            print(f"❌ Failed: {fail_count} file(s)")
        print(f"{'='*60}\n")

    def list_files(self) -> None:
        """List all files in the R2 bucket"""
        try:
            print(f"\n📋 Listing files in bucket: {self.bucket_name}\n")

            response = self.s3_client.list_objects_v2(Bucket=self.bucket_name)

            if 'Contents' not in response or len(response['Contents']) == 0:
                print("📭 Bucket is empty\n")
                return

            files = response['Contents']
            total_size = 0

            print(f"{'File':<50} {'Size (MB)':<12} {'Last Modified'}")
            print("=" * 80)

            for obj in files:
                size_mb = obj['Size'] / (1024 * 1024)
                total_size += obj['Size']
                modified = obj['LastModified'].strftime('%Y-%m-%d %H:%M:%S')

                # Truncate long filenames
                filename = obj['Key']
                if len(filename) > 47:
                    filename = filename[:44] + "..."

                print(f"{filename:<50} {size_mb:>10.2f}  {modified}")

                # Show public URL for each file
                public_url = self.get_public_url(obj['Key'])
                print(f"  🌐 {public_url}")
                print()

            print("=" * 80)
            print(f"Total: {len(files)} file(s), {total_size / (1024 * 1024):.2f} MB\n")

        except ClientError as e:
            print(f"❌ Error listing files: {e}\n")
        except Exception as e:
            print(f"❌ Unexpected error: {e}\n")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Upload files to Cloudflare R2 storage',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s file.glb                          Upload single file
  %(prog)s file.glb custom/path.glb          Upload with custom name
  %(prog)s --dir ./folder                    Upload entire directory
  %(prog)s --list                            List all files in bucket
        '''
    )

    parser.add_argument(
        'file',
        nargs='?',
        help='File to upload'
    )

    parser.add_argument(
        'remote_path',
        nargs='?',
        help='Optional custom path/name in bucket'
    )

    parser.add_argument(
        '--dir',
        metavar='DIRECTORY',
        help='Upload all files from directory'
    )

    parser.add_argument(
        '--list',
        action='store_true',
        help='List all files in bucket'
    )

    args = parser.parse_args()

    # Initialize uploader
    uploader = R2Uploader()

    # Handle different operations
    if args.list:
        uploader.list_files()
    elif args.dir:
        uploader.upload_directory(args.dir)
    elif args.file:
        uploader.upload_file(args.file, args.remote_path)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
