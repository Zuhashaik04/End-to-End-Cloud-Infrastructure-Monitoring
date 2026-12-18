variable "aws_region" {
  description = "AWS region to deploy infrastructure resources into"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Resource prefix and Project tag value"
  type        = string
  default     = "cloudops"
}

variable "environment" {
  description = "Deployment environment label (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "vpc_cidr" {
  description = "CIDR block for the VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  description = "CIDR block for the public subnet"
  type        = string
  default     = "10.0.1.0/24"
}

variable "private_subnet_cidr" {
  description = "CIDR block for the private subnet"
  type        = string
  default     = "10.0.2.0/24"
}

variable "instance_type" {
  description = "EC2 instance type (t3.micro is Free Tier eligible in most regions)"
  type        = string
  default     = "t3.micro"
}

variable "allowed_admin_cidr" {
  description = "Your trusted public IP/CIDR for SSH (22) and Grafana (3000) access (e.g., 203.0.113.10/32)"
  type        = string
  default     = "127.0.0.1/32"
}

variable "allowed_app_cidr" {
  description = "CIDR allowed to reach Flask application port 5000"
  type        = string
  default     = "127.0.0.1/32"
}

variable "ssh_key_name" {
  description = "Optional existing EC2 key pair name (leave null when using AWS SSM Session Manager)"
  type        = string
  default     = null
}

variable "ecr_repository_name" {
  description = "Name of the Amazon ECR repository"
  type        = string
  default     = "cloud-ops-app"
}
