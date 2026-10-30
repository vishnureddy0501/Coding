# Configure S3 for a FastAPI app on EC2

Use S3 when your app needs to store uploaded files such as PDFs, images, or exports.

```text
User uploads file
       |
       v
FastAPI Docker container on EC2
       |
       v
S3 bucket
```

This guide configures AWS only. The current demo FastAPI app does not upload files yet; you can add the S3 code after this setup is complete.

## 1. Create an S3 bucket

1. AWS Console → search **S3** → **Create bucket**.
2. Choose a globally unique name, for example:

   ```text
vishnu-fastapi-demo-files-2026
```

3. Select the **same Region as your EC2 instance**.
4. Keep the remaining default settings.
5. Click **Create bucket**.

Bucket names are global: if AWS says the name is unavailable, choose a different one.

## 2. Create an EC2 role that can access only this bucket

1. AWS Console → **IAM** → **Roles** → **Create role**.
2. Select **AWS service** → **EC2** → **Next**.
3. Click **Create policy** in a new tab.
4. Open the **JSON** tab and paste this policy.
5. Replace `YOUR_BUCKET_NAME` in both places with your real bucket name.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:ListBucket"
      ],
      "Resource": "arn:aws:s3:::YOUR_BUCKET_NAME"
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject"
      ],
      "Resource": "arn:aws:s3:::YOUR_BUCKET_NAME/*"
    }
  ]
}
```

6. Click **Next** → give it a name such as `fastapi-s3-demo-policy` → **Create policy**.
7. Return to the role-creation tab, refresh policies, select `fastapi-s3-demo-policy`, and create the role.
8. Name the role `fastapi-s3-demo-role`.

## 3. Attach the role to your EC2 instance

1. AWS Console → **EC2** → **Instances** → select your app instance.
2. **Actions** → **Security** → **Modify IAM role**.
3. Select `fastapi-s3-demo-role`.
4. Click **Update IAM role**.

The EC2 instance now receives temporary AWS permissions automatically.

Do **not** create or put AWS access keys in `.env` for this deployed EC2 app.

## 4. Add only the bucket name to the EC2 `.env`

SSH into EC2 and edit the file:

```bash
cd ~/coding/devops/docker/fastapi-app
nano .env
```

Add:

```env
AWS_REGION=ap-southeast-2
S3_BUCKET_NAME=YOUR_BUCKET_NAME
```

Use your actual EC2/S3 Region for `AWS_REGION`.

Restart the app after changing `.env`:

```bash
docker compose up --build -d
```

## 5. How the FastAPI code will connect later

Install the AWS Python package:

```bash
pip install boto3
```

Then application code uses the bucket name and Region from environment variables:

```python
import os
import boto3

s3_client = boto3.client(
    "s3",
    region_name=os.environ["AWS_REGION"],
)

s3_client.upload_file(
    "local-file.pdf",
    os.environ["S3_BUCKET_NAME"],
    "uploads/local-file.pdf",
)
```

There is no `aws_access_key_id` or `aws_secret_access_key` here. On EC2, `boto3` automatically uses the attached EC2 role.

## 6. Test from EC2 (optional)

After attaching the role, install AWS CLI and list the bucket:

```bash
sudo apt install -y awscli
aws s3 ls s3://YOUR_BUCKET_NAME
```

If this works, the EC2 role can access the bucket. Do not run `aws configure`; that would create unnecessary permanent credentials on the server.

## Quick revision

```text
S3 bucket       = where files are stored
IAM policy      = exact allowed S3 actions
EC2 IAM role    = gives the policy to the EC2 instance
.env            = bucket name and Region only
boto3           = Python package that uploads/downloads files
```
