output "vpc_id" {
  description = "ID of the created VPC"
  value       = aws_vpc.main.id
}

output "public_subnet_id" {
  description = "ID of the public subnet"
  value       = aws_subnet.public.id
}

output "private_subnet_id" {
  description = "ID of the private subnet"
  value       = aws_subnet.private.id
}

output "ec2_instance_id" {
  description = "ID of the Ubuntu EC2 host"
  value       = aws_instance.app_host.id
}

output "ec2_public_ip" {
  description = "Public IP address of the EC2 host"
  value       = aws_instance.app_host.public_ip
}

output "ecr_repository_url" {
  description = "URI of the Amazon ECR repository"
  value       = aws_ecr_repository.app.repository_url
}

output "ssm_connect_command" {
  description = "Command to connect securely using AWS Systems Manager Session Manager"
  value       = "aws ssm start-session --target ${aws_instance.app_host.id}"
}
