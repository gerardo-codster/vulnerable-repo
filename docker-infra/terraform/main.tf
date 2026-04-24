provider "aws" {
  region = "us-east-1"
}

# IaC: S3 bucket without encryption, public access, no versioning
resource "aws_s3_bucket" "data" {
  bucket = "vulnerable-demo-data"
  acl    = "public-read"

  tags = {
    Environment = "demo"
  }
}

# IaC: Security group open to the world
resource "aws_security_group" "allow_all" {
  name        = "allow_all"
  description = "Allow all traffic"

  ingress {
    from_port   = 0
    to_port     = 65535
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

# IaC: RDS without encryption, publicly accessible
resource "aws_db_instance" "main" {
  allocated_storage      = 20
  engine                 = "mysql"
  engine_version         = "5.7"
  instance_class         = "db.t3.micro"
  username               = "admin"
  password               = "admin123456!"
  publicly_accessible    = true
  storage_encrypted      = false
  skip_final_snapshot    = true
  vpc_security_group_ids = [aws_security_group.allow_all.id]
}

# IaC: IAM user with admin access
resource "aws_iam_user" "deploy" {
  name = "deploy-user"
}

resource "aws_iam_user_policy" "deploy_policy" {
  name = "deploy-admin"
  user = aws_iam_user.deploy.name

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = "*"
      Resource = "*"
    }]
  })
}
